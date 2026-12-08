#include "panel_screenshot.h"
#include <esp_heap_caps.h>

#ifdef USE_CAMERA

#include <lvgl.h>

#include "esphome/components/camera/buffer_impl.h"
#include "esphome/core/hal.h"
#include "esphome/core/log.h"
#include "screenshot_pixels.h"

namespace esphome {
namespace panel_screenshot {

static const char *const TAG = "panel_screenshot";

// A view of memory owned by someone else (the LVGL snapshot), for the encoder.
class BorrowedBuffer : public camera::Buffer {
 public:
  BorrowedBuffer(uint8_t *data, size_t size) : data_(data), size_(size) {}
  uint8_t *get_data_buffer() override { return this->data_; }
  size_t get_data_length() override { return this->size_; }

 protected:
  uint8_t *data_;
  size_t size_;
};

void PanelScreenshot::dump_config() { ESP_LOGCONFIG(TAG, "Panel Screenshot (software camera)"); }

void ScreenshotReader::return_image() {
  // The last chunk of the picture has been handed to the API connection.
  ESP_LOGI(TAG, "Screenshot sent (%u bytes) at %u ms", (unsigned) (this->image_ ? this->image_->get_data_length() : 0),
           (unsigned) millis());
  this->image_.reset();
}

void PanelScreenshot::request_image(camera::CameraRequester requester) {
  ESP_LOGI(TAG, "Screenshot requested (requester %d) at %u ms", (int) requester, (unsigned) millis());
  if (requester != camera::API_REQUESTER)
    return;
  this->pending_ = true;
  this->enable_loop();
}

void PanelScreenshot::loop() {
  if (!this->pending_) {
    this->disable_loop();
    return;
  }
  if (this->paused_)
    return;
  uint32_t start = millis();
  // Too soon after the last one: stay enabled and try again on a later pass. (Disabling and re-enabling the
  // loop from inside loop() does not restart it reliably.)
  if (!capture_due(start, this->last_capture_ms_, this->have_last_capture_))
    return;
  this->pending_ = false;
  this->last_capture_ms_ = start;
  this->have_last_capture_ = true;
  if (this->capture_()) {
    ESP_LOGI(TAG, "Screenshot taken in %u ms (%u bytes)", (unsigned) (millis() - start),
             (unsigned) (this->last_image_ ? this->last_image_->get_data_length() : 0));
  } else if (this->last_image_) {
    // A failure never affects the Panel: Home Assistant just gets the last Screenshot again.
    ESP_LOGW(TAG, "Screenshot failed after %u ms, serving the last one", (unsigned) (millis() - start));
    this->publish_(this->last_image_);
  } else {
    ESP_LOGW(TAG, "Screenshot failed after %u ms and there is no earlier one", (unsigned) (millis() - start));
  }
  this->disable_loop();
}

bool PanelScreenshot::capture_() {
  if (this->encoder_ == nullptr)
    return false;
  // LVGL RGB888 is stored B, G, R: the encoder's BGR888 layout.
  lv_draw_buf_t *snap = lv_snapshot_take(lv_screen_active(), LV_COLOR_FORMAT_RGB888);
  if (snap == nullptr) {
    ESP_LOGW(TAG, "Could not allocate the snapshot buffer");
    return false;
  }
  camera::CameraImageSpec spec{(uint16_t) snap->header.w, (uint16_t) snap->header.h, camera::PIXEL_FORMAT_BGR888};
  bool ok = false;
  std::shared_ptr<ScreenshotImage> image;
  do {
    camera::Buffer *pixels = nullptr;
    std::unique_ptr<camera::Buffer> packed;
    std::unique_ptr<BorrowedBuffer> borrowed;
    if (snap->header.stride == spec.bytes_per_row()) {
      borrowed.reset(new BorrowedBuffer(snap->data, spec.bytes_per_image()));
      pixels = borrowed.get();
    } else {
      packed.reset(new camera::BufferImpl(&spec));
      if (packed->get_data_buffer() == nullptr ||
          !pack_rows(snap->data, snap->header.stride, spec.bytes_per_row(), spec.height, packed->get_data_buffer(),
                     packed->get_data_length())) {
        ESP_LOGW(TAG, "Could not pack the snapshot rows");
        break;
      }
      pixels = packed.get();
    }
    camera::EncoderError err = camera::ENCODER_ERROR_RETRY_FRAME;
    for (int attempt = 0; attempt < 16 && err == camera::ENCODER_ERROR_RETRY_FRAME; attempt++)
      err = this->encoder_->encode_pixels(&spec, pixels);
    camera::EncoderBuffer *out = this->encoder_->get_output_buffer();
    if (err != camera::ENCODER_ERROR_SUCCESS || out == nullptr || !jpeg_size_ok(out->get_size())) {
      ESP_LOGW(TAG, "JPEG encoding failed (%s)", camera::to_string(err));
      break;
    }
    // Kept in PSRAM, and a failed allocation returns nullptr instead of aborting (exceptions are off in this build):
    // the last Screenshot is served again instead. The earlier check of the largest free block counted PSRAM but
    // the copy was made in the small internal heap, and aborted with voice running (firmware 0.18.3).
    image = ScreenshotImage::create(out->get_data(), out->get_size());
    if (image == nullptr) {
      ESP_LOGW(TAG, "Not enough free memory for the JPEG (%u bytes)", (unsigned) out->get_size());
      break;
    }
    ok = true;
  } while (false);
  lv_draw_buf_destroy(snap);
  if (!ok)
    return false;
  this->last_image_ = std::move(image);
  this->publish_(this->last_image_);
  return true;
}

void PanelScreenshot::publish_(const std::shared_ptr<camera::CameraImage> &image) {
  for (auto *listener : this->listeners_)
    listener->on_camera_image(image);
}

}  // namespace panel_screenshot
}  // namespace esphome

#endif
