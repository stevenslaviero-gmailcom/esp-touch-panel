// Unit tests for the Screenshot pixel packing (run by tests/firmware/test_screenshot.py).
#include <cstdio>
#include <vector>
#include "screenshot_pixels.h"

using namespace esphome::panel_screenshot;

static int failures = 0;
#define CHECK(cond) do { if (!(cond)) { printf("FAIL line %d: %s\n", __LINE__, #cond); failures++; } } while (0)

int main() {
  // Tight rows: copied through unchanged.
  { uint8_t src[6] = {1, 2, 3, 4, 5, 6}; uint8_t dst[6] = {};
    CHECK(pack_rows(src, 3, 3, 2, dst, sizeof(dst)));
    for (int i = 0; i < 6; i++) CHECK(dst[i] == src[i]); }
  // Padded rows (stride 5, 3 useful bytes): padding is dropped.
  { uint8_t src[10] = {1, 2, 3, 9, 9, 4, 5, 6, 9, 9}; uint8_t dst[6] = {};
    CHECK(pack_rows(src, 5, 3, 2, dst, sizeof(dst)));
    uint8_t want[6] = {1, 2, 3, 4, 5, 6};
    for (int i = 0; i < 6; i++) CHECK(dst[i] == want[i]); }
  // Destination too small, stride shorter than a row, or no source: refused, nothing written.
  { uint8_t src[6] = {1, 2, 3, 4, 5, 6}; uint8_t dst[4] = {7, 7, 7, 7};
    CHECK(!pack_rows(src, 3, 3, 2, dst, sizeof(dst)));
    CHECK(dst[0] == 7);
    CHECK(!pack_rows(src, 2, 3, 2, dst, 6));
    CHECK(!pack_rows(nullptr, 3, 3, 2, dst, 6)); }
  // A JPEG larger than the cap is refused (the entity then serves its last Screenshot).
  CHECK(jpeg_size_ok(50000));
  CHECK(!jpeg_size_ok(0));
  CHECK(!jpeg_size_ok(kMaxJpegBytes + 1));
  // Captures are spaced at least kMinGapMs apart (Home Assistant's open view asks back to back); the first is immediate.
  CHECK(capture_due(5000, 0, false));
  CHECK(!capture_due(1000 + kMinGapMs - 1, 1000, true));
  CHECK(capture_due(1000 + kMinGapMs, 1000, true));
  CHECK(capture_due(10, 4294965000u, true));
  CHECK(!capture_due(10, 4294967000u, true));  // the millisecond counter wrapped
  if (failures == 0) printf("all ok\n");
  return failures == 0 ? 0 : 1;
}
