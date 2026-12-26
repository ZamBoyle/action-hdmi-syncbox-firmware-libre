[Français](README.md) · **English**

# Our additions to the firmware

**You do not need them for the guide.** The vevsvevs firmware is enough for the strip. These files are for you if you want other lamps to follow the picture too, or if your Shield gives the strip pale colours.

| File | What it adds |
|---|---|
| `e131_out.h` | The box also sends the picture, as 16 × 16 points, to a device on your network |
| `rec2020.h` | Correct colours on the strip when the player stays in 4K HDR all the time |
| `ajouter.sh` | Downloads the vevsvevs firmware and puts these additions in ("ajouter" means "add") |
| `reglages-en-plus.yaml` | The lines to copy into `hdmi_syncbox.yaml` ("extra settings") |

Two other changes come with them: the strip goes dark when there is no picture any more, instead of showing its plain colour, and a setting keeps a faint glow on a black picture.

**The limit of `rec2020.h`:** it is made for an ordinary film on a player that stays in 4K HDR, like a Shield. With a real HDR10 film, the strip's colours will probably be wrong, whether the setting is on or off: the box then receives PQ-coded values (a white of 203 nits reads as 148 out of 255), [as matiserv measured](https://github.com/matiserv/action-hdmi-sync-box/issues/1#issuecomment-8097040812). It would take PQ to light, then BT.2020 to BT.709, as matiserv's ESP32 firmware does. We have not done it yet.

## Using them

First do the whole [guide](../README.en.md). Then download this repository and run the script:

```bash
cd ~/hdmi-box
git clone https://github.com/ZamBoyle/action-hdmi-syncbox-firmware-libre guide
cd guide/firmware
./ajouter.sh ~/hdmi-box/with-additions
cp ~/hdmi-box/action-hdmi-syncbox/secrets.yaml ~/hdmi-box/with-additions/
```

Copy the lines of `reglages-en-plus.yaml` into `~/hdmi-box/with-additions/hdmi_syncbox.yaml`. Also put back what you had changed in the other file: the strip's blocks and `encryption: {}`. Then build and send, with your own box's address:

```bash
cd ~/hdmi-box
source tools/bin/activate
cd with-additions
esphome compile hdmi_syncbox.yaml && esphome upload hdmi_syncbox.yaml --device 192.168.1.50
```

## What the box sends

The picture goes out as **E1.31** (also called sACN), a common format for lighting, on UDP port 5568:

- 256 points, line by line, in red, green, blue;
- 170 points in the first universe, 86 in the next one;
- the raw colours, with no correction;
- about 10 to 12 pictures per second, and only while there is an HDMI signal.

The picture is sent **unencrypted**: anyone on your network can see it, as 16 × 16 points. While `e131_address` is empty, nothing is sent.

At home, an app of our own receives it. We have not tried it with other software. A strict program may refuse it: the sender's identifier (the "CID") is all zeros, and both universes share the same counter.

## Licence

MIT, like the firmwares they build on. The E1.31 packet follows the model of the one by [matiserv](https://github.com/matiserv/action-hdmi-sync-box).
