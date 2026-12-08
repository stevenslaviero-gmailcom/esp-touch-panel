#pragma once

#include "esphome/core/defines.h"

#ifdef USE_CAMERA

#include <cstring>
#include <memory>
#include <new>
#include <vector>

#include "esphome/components/camera/camera.h"
#include "esphome/components/camera/encoder.h"
#include "esphome/core/component.h"

namespace esphome {
namespace panel_screenshot {

// One JPEG, shared between the entity (which keeps the last one) and the API connections sending it.
class ScreenshotImage : public camera::CameraImage {
 public:
  // A copy of the JPEG kept in PSRAM, so it never competes with the small internal heap that voice, Wi-Fi and
  // LVGL use. Returns nullptr when there is no memory for it (exceptions are off in this build, so an ordinary
  // std::vector that cannot be allocated would abort the Panel: seen with voice running, firmware 0.18.3).
  static std::shared_ptr<ScreenshotImage> create(const uint8_t *data, size_t length) {
    RAMAllocator<uint8_t> allocator(RAMAllocator<uint8_t>::ALLOC_EXTERNAL);
    uint8_t *copy = allocator.allocate(length);
    if (copy == nullptr)
      return nullptr;
    memcpy(copy, data, length);
    auto *image = new (std::nothrow) ScreenshotImage(copy, length);
    if (image == nullptr) {
      allocator.deallocate(copy, length);
      return nullptr;
    }
    return std::shared_ptr<ScreenshotImage>(image);
  }
  ~ScreenshotImage() override {
    RAMAllocator<uint8_t> allocator(RAMAllocator<uint8_t>::ALLOC_EXTERNAL);
    allocator.deallocate(this->data_, this->length_);
  }
  uint8_t *get_data_buffer() override { return this->data_; }
  size_t get_data_length() override { return this->length_; }
  bool was_requested_by(camera::CameraRequester requester) const override {
    return requester == camera::API_REQUESTER;
  }

 protected:
  ScreenshotImage(uint8_t *data, size_t length) : data_(data), length_(length) {}
  uint8_t *data_;
  size_t length_;
};

class ScreenshotReader : public camera::CameraImageReader {
 public:
  void set_image(std::shared_ptr<camera::CameraImage> image) override {
    this->image_ = std::move(image);
    this->offset_ = 0;
  }
  size_t available() const override { return this->image_ ? this->image_->get_data_length() - this->offset_ : 0; }
  uint8_t *peek_data_buffer() override { return this->image_->get_data_buffer() + this->offset_; }
  void consume_data(size_t consumed) override { this->offset_ += consumed; }
  void return_image() override;

 protected:
  std::shared_ptr<camera::CameraImage> image_;
  size_t offset_{0};
};

class PanelScreenshot : public camera::Camera {
 public:
  void set_encoder(camera::Encoder *encoder) { this->encoder_ = encoder; }
  // While paused a requested picture waits (the request stays pending) and is taken once resumed. A capture
  // blocks the main loop for about 350 ms, long enough for the voice pipeline to lose the start of a reply
  // (`Cannot receive audio, buffer is full`), so voice pauses it from the Listening screen until it goes.
  void set_paused(bool paused) { this->paused_ = paused; }
  void setup() override { this->disable_loop(); }
  void loop() override;
  void dump_config() override;

  void add_listener(camera::CameraListener *listener) override { this->listeners_.push_back(listener); }
  camera::CameraImageReader *create_image_reader() override { return new ScreenshotReader; }
  // Every request is fresh: the screen is captured on the next loop, in the same thread as LVGL.
  void request_image(camera::CameraRequester requester) override;
  // Home Assistant's open entity view asks for a stream. Each stream request gets one picture (spaced by
  // kMinGapMs), and Home Assistant asks again for as long as the view is open.
  void start_stream(camera::CameraRequester requester) override { this->request_image(requester); }
  void stop_stream(camera::CameraRequester requester) override {}

 protected:
  bool capture_();
  void publish_(const std::shared_ptr<camera::CameraImage> &image);

  camera::Encoder *encoder_{nullptr};
  std::vector<camera::CameraListener *> listeners_;
  std::shared_ptr<camera::CameraImage> last_image_;
  bool pending_{false};
  bool paused_{false};
  bool have_last_capture_{false};
  uint32_t last_capture_ms_{0};
};

}  // namespace panel_screenshot
}  // namespace esphome

#endif
