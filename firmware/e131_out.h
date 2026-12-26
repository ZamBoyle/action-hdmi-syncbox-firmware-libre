#pragma once

// E1.31 (sACN) output for the 2nd-generation HDMI sync box (Action 3225765 / Eurodomest 6208000100, BK7238), added
// to vevsvevs's ESPHome `hdmi_syncbox` component: the box also sends the picture it captures over the network.
// The packet is modelled on send_e131_ of matiserv/action-hdmi-sync-box (MIT).
//
//  - the whole 16x16 grid is sent, raw: the receiver maps it and corrects its colours itself;
//  - by unicast, to one address;
//  - as two universes in order, 170 pixels (510 channels) then 86 (258 channels), R, G, B, row by row;
//  - with consecutive sequence numbers, one counter for all the packets.

#ifdef USE_BK72XX

#include <cstdint>
#include <cstring>
#include <memory>
#include <string>
#include <vector>

#include "esphome/components/network/util.h"
#include "esphome/components/socket/socket.h"
#include "esphome/core/log.h"

namespace esphome::hdmi_syncbox {

class E131Out {
 public:
  // The receiver's IPv4 address (empty disables the output) and the first universe.
  void set_address(const std::string &a) { this->address_ = a; }
  void set_universe(uint16_t u) { this->universe_ = u == 0 ? 1 : u; }

  // Called once per captured frame from SyncBox::process_frame_(). f holds w*h pixels, 3 bytes each; ir/ig/ib pick
  // the R, G and B byte inside a pixel (so this works for both the stock pixel order and SBG2). now_ms is millis().
  void send_grid(const uint8_t *f, int w, int h, uint8_t ir, uint8_t ig, uint8_t ib, uint32_t now_ms) {
    if (this->address_.empty() || f == nullptr || w <= 0 || h <= 0)
      return;
    // A receiver set for 16x16 would misread another size with the same pixel count (32x8): never send one.
    if (w != EXPECTED_W || h != EXPECTED_H) {
      if (!this->warned_size_) {
        this->warned_size_ = true;
        ESP_LOGW(TAG, "E1.31 output needs a %dx%d grid; got %dx%d, not sending", EXPECTED_W, EXPECTED_H, w, h);
      }
      return;
    }
    this->warned_size_ = false;
    const size_t npx = (size_t) w * (size_t) h;
    if (!network::is_connected())
      return;
    if (!this->ensure_socket_())
      return;

    // Build the RGB grid (row by row, R, G, B), reordering the source bytes to RGB.
    if (this->rgb_.size() < npx * 3)
      this->rgb_.resize(npx * 3);
    for (size_t i = 0; i < npx; i++) {
      this->rgb_[3 * i] = f[3 * i + ir];
      this->rgb_[3 * i + 1] = f[3 * i + ig];
      this->rgb_[3 * i + 2] = f[3 * i + ib];
    }

    // Split into universes of up to PX_PER_UNIVERSE pixels, in order, with consecutive sequence numbers.
    const size_t total_bytes = npx * 3;
    const size_t per = (size_t) PX_PER_UNIVERSE * 3;
    bool ok = true;
    uint16_t u = 0;
    for (size_t off = 0; off < total_bytes; off += per, u++) {
      size_t chunk = total_bytes - off;
      if (chunk > per)
        chunk = per;
      ok = this->send_one_((uint16_t) (this->universe_ + u), this->rgb_.data() + off, chunk) && ok;
    }
    // After a run of failing frames (a dead or changed network), drop the socket so it is recreated and the address
    // re-resolved next frame. A single EWOULDBLOCK (full buffer) does not cross the threshold.
    if (ok) {
      this->fail_streak_ = 0;
    } else if (++this->fail_streak_ >= FAIL_LIMIT) {
      this->sock_ = nullptr;
      this->fail_streak_ = 0;
    }
    (void) now_ms;  // Reserved for a future rate cap; the factory ESP32 sends ~10-12 fps, no throttle needed.
  }

 protected:
  static constexpr int PX_PER_UNIVERSE = 170;      // 510 channels, the most one E1.31 universe carries.
  static constexpr int EXPECTED_W = 16, EXPECTED_H = 16;  // only this size is sent.
  static constexpr uint16_t E131_PORT = 5568;      // The usual sACN port.
  static constexpr uint16_t FAIL_LIMIT = 10;       // consecutive failing frames before recreating the socket.
  static constexpr const char *TAG = "syncbox.e131";

  bool ensure_socket_() {
    if (this->sock_)
      return true;
    this->sock_ = socket::socket_ip(SOCK_DGRAM, IPPROTO_IP);
    if (!this->sock_)
      return false;
    if (this->sock_->setblocking(false) < 0) {
      this->sock_ = nullptr;  // A blocking socket in the main loop could stall sendto; drop it, retry next frame.
      return false;
    }
    this->addrlen_ = socket::set_sockaddr((struct sockaddr *) &this->addr_, sizeof(this->addr_), this->address_,
                                          E131_PORT);
    if (this->addrlen_ == 0) {
      this->sock_ = nullptr;  // Bad address: try to resolve again next time.
      return false;
    }
    return true;
  }

  // One E1.31 (sACN, ANSI E1.31-2018) DATA packet: root + framing + DMP layers, DMX start code 0, then `channels`
  // bytes. The CID (bytes 22-37) is left at zero. Returns true on send.
  bool send_one_(uint16_t universe, const uint8_t *data, size_t channels) {
    if (channels > 510)
      channels = 510;
    uint8_t pkt[126 + 510];
    const uint16_t total = (uint16_t) (126 + channels);
    const uint16_t dmx = (uint16_t) (1 + channels);  // DMX start code + channels
    memset(pkt, 0, 126);
    // Root layer
    pkt[1] = 0x10;  // preamble size
    memcpy(pkt + 4, "ASC-E1.17\0\0\0", 12);
    uint16_t fl = (uint16_t) (0x7000 | (total - 16));
    pkt[16] = (uint8_t) (fl >> 8);
    pkt[17] = (uint8_t) (fl & 0xFF);
    pkt[21] = 0x04;  // VECTOR_ROOT_E131_DATA
    // CID (bytes 22-37) stays zero (memset above).
    // Framing layer
    fl = (uint16_t) (0x7000 | (total - 38));
    pkt[38] = (uint8_t) (fl >> 8);
    pkt[39] = (uint8_t) (fl & 0xFF);
    pkt[43] = 0x02;  // VECTOR_E131_DATA_PACKET
    pkt[108] = 100;  // priority
    pkt[111] = this->seq_++;
    pkt[113] = (uint8_t) (universe >> 8);
    pkt[114] = (uint8_t) (universe & 0xFF);
    // DMP layer
    fl = (uint16_t) (0x7000 | (total - 115));
    pkt[115] = (uint8_t) (fl >> 8);
    pkt[116] = (uint8_t) (fl & 0xFF);
    pkt[117] = 0x02;  // VECTOR_DMP_SET_PROPERTY
    pkt[118] = 0xA1;  // address and data type
    pkt[122] = 0x01;  // address increment = 1 (bytes 121-122 = 0x0001)
    pkt[123] = (uint8_t) (dmx >> 8);
    pkt[124] = (uint8_t) (dmx & 0xFF);
    pkt[125] = 0x00;  // DMX start code
    memcpy(pkt + 126, data, channels);
    const ssize_t sent = this->sock_->sendto(pkt, total, 0, (const struct sockaddr *) &this->addr_, this->addrlen_);
    return sent >= 0;
  }

  std::string address_;
  uint16_t universe_{1};
  std::unique_ptr<socket::Socket> sock_;
  struct sockaddr_storage addr_ {};
  socklen_t addrlen_{0};
  uint8_t seq_{0};
  bool warned_size_{false};
  uint16_t fail_streak_{0};
  std::vector<uint8_t> rgb_;
};

}  // namespace esphome::hdmi_syncbox

#endif  // USE_BK72XX
