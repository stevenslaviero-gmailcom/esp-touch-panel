// Pure helpers for the Screenshot: no ESPHome or LVGL dependencies, so they are unit tested on a computer
// (tests/firmware).
#pragma once

#include <cstddef>
#include <cstdint>
#include <cstring>

namespace esphome {
namespace panel_screenshot {

// A JPEG of the 480 x 480 screen is normally 20 to 80 KB. Anything beyond this is treated as a failure.
constexpr size_t kMaxJpegBytes = 512 * 1024;

inline bool jpeg_size_ok(size_t bytes) { return bytes > 0 && bytes <= kMaxJpegBytes; }

// Home Assistant's open entity view asks for a picture, gets it, and asks again at once. Space captures at least
// this far apart so the view stays current without hogging the main loop.
constexpr uint32_t kMinGapMs = 2000;

// True when a capture may run now: there has been none yet, or the last was at least kMinGapMs ago.
// Unsigned subtraction keeps this right when the millisecond counter wraps.
inline bool capture_due(uint32_t now_ms, uint32_t last_ms, bool have_last) {
  return !have_last || (uint32_t) (now_ms - last_ms) >= kMinGapMs;
}

// LVGL may pad each row of a snapshot to a stride; the JPEG encoder wants tightly packed rows. Copies `rows`
// rows of `row_bytes` useful bytes from `src` (rows `stride` bytes apart) into `dst`. Returns false, writing
// nothing, when the arguments cannot describe a valid copy.
inline bool pack_rows(const uint8_t *src, size_t stride, size_t row_bytes, size_t rows, uint8_t *dst,
                      size_t dst_size) {
  if (src == nullptr || dst == nullptr || stride < row_bytes || dst_size < row_bytes * rows)
    return false;
  for (size_t r = 0; r < rows; r++)
    std::memcpy(dst + r * row_bytes, src + r * stride, row_bytes);
  return true;
}

}  // namespace panel_screenshot
}  // namespace esphome
