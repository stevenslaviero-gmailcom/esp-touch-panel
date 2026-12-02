#pragma once

#include "esphome/core/defines.h"

#ifdef USE_CAMERA

#include <memory>
#include <vector>

#include "esphome/components/camera/camera.h"
#include "esphome/components/camera/encoder.h"
#include "esphome/core/component.h"

namespace esphome {
namespace panel_screenshot {

// One JPEG, shared between the entity (which keeps the last one) and the API connections sending it.
class ScreenshotImage : public camera::CameraImage {
 public:
  explicit ScreenshotImage(std::vector<uint8_t> &&jpeg) : jpeg_(std::move(jpeg)) {}
  uint8_t *get_data_buffer() override { return this->jpeg_.data(); }
  size_t get_data_length() override { return this->jpeg_.size(); }
  bool was_requested_by(camera::CameraRequester requester) const override {
    return requester == camera::API_REQUESTER;
  }

 protected:
  std::vector<uint8_t> jpeg_;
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
  bool have_last_capture_{false};
  uint32_t last_capture_ms_{0};
};

}  // namespace panel_screenshot
}  // namespace esphome

#endif
