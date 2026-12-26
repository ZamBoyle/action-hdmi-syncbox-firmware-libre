#pragma once
// The colours of the captured picture, for the box's own strip.
//
// A player set to 4K HDR drives the TV in Rec.2020 all the time, SDR pictures too, and the factory ESP32 hands the
// values on: read as Rec.709 a pure green is pale. It also crushes dark pixels. The grays below were measured on one box,
// behind an NVIDIA Shield. In integers: this chip has no FPU.
#include <cmath>
#include <cstddef>
#include <cstdint>

namespace esphome::hdmi_syncbox {

class Rec2020 {
 public:
  Rec2020() {
    for (int i = 0; i < 256; i++) {
      const float c = i / 255.0f;
      this->light_[i] = (uint16_t) ((c <= 0.04045f ? c / 12.92f : powf((c + 0.055f) / 1.055f, 2.4f)) * 65535.0f + 0.5f);
    }
    // Gray codes of the box, and the codes the same grays should have.
    static const uint8_t GRAYS[][2] = {{0, 0}, {12, 28}, {35, 50}, {60, 71}, {84, 94}, {110, 117}, {134, 138}, {162, 160},
                                       {186, 184}, {210, 205}, {230, 227}, {242, 249}, {245, 255}, {255, 255}};
    for (size_t n = 1; n < sizeof(GRAYS) / sizeof(GRAYS[0]); n++) {
      const int x0 = GRAYS[n - 1][0], y0 = GRAYS[n - 1][1], x1 = GRAYS[n][0], y1 = GRAYS[n][1];
      for (int x = x0; x <= x1; x++)
        this->lift_[x] = (int8_t) ((int) floorf(y0 + (float) (y1 - y0) * (x - x0) / (x1 - x0) + 0.5f) - x);
    }
  }

  // Corrects count pixels of 3 bytes in place; ir, ig and ib tell where red, green and blue are.
  void apply(uint8_t *pixels, size_t count, uint8_t ir, uint8_t ig, uint8_t ib) const {
    for (; count > 0; count--, pixels += 3) {
      int r = pixels[ir], g = pixels[ig], b = pixels[ib];
      const int most = r > g ? (r > b ? r : b) : (g > b ? g : b), by = this->lift_[most];
      r = clip_(r + by);
      g = clip_(g + by);
      b = clip_(b + by);
      if (r != g || g != b) { // Gray is the same in both.
        const int32_t lr = this->light_[r], lg = this->light_[g], lb = this->light_[b];
        // BT.2020 to BT.709 in light, coefficients x 16384: no sum exceeds 32 bits.
        r = this->code_((27206 * (lr >> 1) - 9627 * (lg >> 1) - 1193 * (lb >> 1)) >> 13);
        g = this->code_((-2041 * (lr >> 1) + 18561 * (lg >> 1) - 136 * (lb >> 1)) >> 13);
        b = this->code_((-298 * (lr >> 1) - 1648 * (lg >> 1) + 18329 * (lb >> 1)) >> 13);
      }
      pixels[ir] = (uint8_t) r;
      pixels[ig] = (uint8_t) g;
      pixels[ib] = (uint8_t) b;
    }
  }

 protected:
  static int clip_(int v) { return v < 0 ? 0 : v > 255 ? 255 : v; }

  // The code whose light is nearest.
  int code_(int32_t light) const {
    if (light <= 0)
      return 0;
    if (light >= 65535)
      return 255;
    int low = 0, high = 255;
    while (high - low > 1) {
      const int middle = (low + high) / 2;
      if (this->light_[middle] <= light) {
        low = middle;
      } else {
        high = middle;
      }
    }
    return light - this->light_[low] <= this->light_[high] - light ? low : high;
  }

  uint16_t light_[256];
  int8_t lift_[256];
};

}  // namespace esphome::hdmi_syncbox
