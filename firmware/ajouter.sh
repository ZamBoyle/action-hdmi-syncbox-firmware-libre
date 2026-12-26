#!/usr/bin/env bash
# Adds our E1.31 output (e131_out.h) and strip colours (rec2020.h) to vevsvevs's ESPHome `hdmi_syncbox` component.
#
# Usage: ./ajouter.sh [folder]     The folder is created: a fresh clone of vevsvevs at the commit this was read on.
#
# Every edit needs its anchor exactly once, or the script stops. It does not compile and never talks to the box.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
checkout="${1:-$here/action-hdmi-syncbox}"
comp="$checkout/components/hdmi_syncbox"
PIN=2786fc51f3d601e7acd4801f449f027c5cdb6acf

if [ -e "$checkout" ]; then
    echo "$checkout existe déjà : donne un dossier neuf. / already exists: give a new folder." >&2
    exit 1
fi
git clone -c core.autocrlf=false https://github.com/vevsvevs/action-hdmi-syncbox "$checkout"
git -C "$checkout" checkout --quiet "$PIN"

cp "$here/e131_out.h" "$here/rec2020.h" "$comp/"
echo "copié e131_out.h et rec2020.h"

python3 -I - "$comp" <<'PY'
import sys, pathlib
comp = pathlib.Path(sys.argv[1])

def edit(rel, anchor, addition):
    f = comp / rel
    s = f.read_text(encoding="utf-8")
    if s.count(anchor) != 1:
        raise SystemExit(f"accroche absente ou ambiguë dans {rel} ({s.count(anchor)}x) : {anchor[:60]!r}")
    f.write_text(s.replace(anchor, anchor + addition), encoding="utf-8")
    print("patché", rel)

def patch(rel, old, new):
    f = comp / rel
    s = f.read_text(encoding="utf-8")
    if s.count(old) != 1:
        raise SystemExit(f"motif absent ou ambigu dans {rel} ({s.count(old)}x) : {old[:60]!r}")
    f.write_text(s.replace(old, new), encoding="utf-8")
    print("patché", rel)

# 1) Config schema + code generation.
# A validator so e131_address is a unicast IPv4 (or empty to disable) — not multicast, not a hostname (no DNS here).
patch("__init__.py",
      'def _network_sockets(config):\n',
      'def _e131_address(value):\n'
      '    value = cv.string(value)\n'
      '    if value == "":\n'
      '        return value\n'
      '    parts = value.split(".")\n'
      '    if len(parts) != 4 or not all(p.isdigit() for p in parts):\n'
      '        raise cv.Invalid("e131_address doit etre une IPv4 unicast (celle du recepteur), p.ex. 192.168.1.60")\n'
      '    nums = [int(p) for p in parts]\n'
      '    if any(n < 0 or n > 255 for n in nums):\n'
      '        raise cv.Invalid("e131_address : octet hors plage 0-255")\n'
      '    if nums[0] in (0, 255) or 224 <= nums[0] <= 239:\n'
      '        raise cv.Invalid("e131_address doit etre unicast (ni 0.x, ni 255.x, ni multicast 224-239)")\n'
      '    return value\n\n\n'
      'def _network_sockets(config):\n')
# Account for our extra UDP socket so LibreTiny does not under-budget.
patch("__init__.py",
      '    socket.consume_sockets(1, "hdmi_syncbox_raw_udp", socket.SocketType.UDP)(config)\n',
      '    socket.consume_sockets(1, "hdmi_syncbox_raw_udp", socket.SocketType.UDP)(config)\n'
      '    if config.get("e131_address"):\n'
      '        socket.consume_sockets(1, "hdmi_syncbox_e131_out", socket.SocketType.UDP)(config)\n')
edit("__init__.py",
     '            cv.Optional("udp_port", default=5568): cv.port,\n',
     '            cv.Optional("e131_address", default=""): _e131_address,\n'
     '            cv.Optional("e131_universe", default=1): cv.int_range(min=1, max=63998),\n')
edit("__init__.py",
     '    cg.add(var.set_udp_port(config["udp_port"]))\n',
     '    cg.add(var.set_e131_address(config["e131_address"]))\n'
     '    cg.add(var.set_e131_universe(config["e131_universe"]))\n')

# 2) Header: include, setters, member.
edit("hdmi_syncbox.h",
     '#include "input_activity.h"\n',
     '#include "e131_out.h"\n'
     '#include "rec2020.h"\n')
edit("hdmi_syncbox.h",
     '  void set_udp_port(uint16_t port) { this->raw_port_ = port; }\n',
     '  void set_e131_address(const std::string &a) { this->e131_.set_address(a); }\n'
     '  void set_e131_universe(uint16_t u) { this->e131_.set_universe(u); }\n'
     '  void set_rec2020(bool on) { this->wide_ = on; }\n'
     '  void set_glow(float share) { this->glow_ = share * 255.0f; }\n')
edit("hdmi_syncbox.h",
     '  uint16_t raw_port_{5568};\n',
     '  E131Out e131_;\n'
     '  Rec2020 rec2020_;\n'
     '  bool wide_{false};\n'
     '  float glow_{0.0f};\n')

# 3) The call: send the raw captured grid once it is available in process_frame_(), only while the component holds its
# HDMI signal (signal_: three frames in a row, kept 3 s). With the player off, the factory ESP32 still delivers about
# one stray frame a second (seen on our box), which must not go out as a picture.
edit("hdmi_syncbox.cpp",
     '  const uint8_t ib = this->grid_sbg2_ ? 2 : this->pix_order_[2];\n',
     '  if (this->signal_)\n'
     '    this->e131_.send_grid(f, W, H, ir, ig, ib, millis());\n')
# After it was sent, as the receiver wants the values as they came; and after the black bars were
# looked for, as the correction brightens a nearly black one.
edit("hdmi_syncbox.cpp",
     '  this->hdmi_cadence_.observe(this->hdmi_received_us_);\n',
     '  if (this->wide_ && !this->grid_sbg2_)\n'
     '    this->rec2020_.apply(this->frame_buf_, (size_t) W * H, ir, ig, ib);\n')

# The strip's own glow on a black picture: white added to a zone darker than it. The same light whatever the brightness
# set for the picture, which comes after. With a picture only: without a signal the strip is dark (see 4).
patch("hdmi_syncbox.cpp",
      '    float *levels = &this->hdmi_levels_[s * 3];\n',
      '    const float shortfall = this->glow_ / std::max(vb, 0.05f) - std::max(fr, std::max(fg, fb));\n'
      '    if (shortfall > 0.0f) {\n'
      '      fr += shortfall;\n'
      '      fg += shortfall;\n'
      '      fb += shortfall;\n'
      '    }\n'
      '    float *levels = &this->hdmi_levels_[s * 3];\n')

# 4) No signal while the "Ambilight" effect is on: a dark strip, where vevsvevs shows the light's plain colour (white at
# full power by default). The light itself stays on, so the picture comes back by itself, a strip switched off by
# the user stays off, and with the effect off the light keeps its colour. Only render_output_() is concerned, which
# loop() calls when neither HDMI nor UDP is the source.
patch("hdmi_syncbox.cpp",
      '  const auto color = this->light_->normal_color();\n',
      '  const auto color = this->mode_ == MODE_VIDEO ? std::array<float, 3>{} : this->light_->normal_color();\n')
PY

echo "C'est prêt dans / Ready in: $checkout"
echo "Ajoute maintenant les réglages de reglages-en-plus.yaml à son fichier hdmi_syncbox.yaml, puis compile."
echo "Now add the settings of reglages-en-plus.yaml to its hdmi_syncbox.yaml file, then compile."
