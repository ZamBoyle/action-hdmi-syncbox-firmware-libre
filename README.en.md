[Français](README.md) · **English**

# Free your Action HDMI Sync Box, without opening it

![A TV whose light spills onto the wall, with the HDMI box standing below it](images/accueil.png)

The "HDMI Sync Box" sold by the European discount store Action lights a strip behind your TV in the colours of the picture. As sold, it depends on an app and an online account.

This guide replaces the program inside it (its **firmware**) with an open one. **No screws, no soldering: everything goes over Wi-Fi.** After that, you adjust the box from a simple web page, in your own home.

**It is for you if** you can copy a command into a terminal and pick a Wi-Fi network on your phone. Each step tells you what you should see, and what to do if you see something else.

> [!IMPORTANT]
> **You make this change entirely at your own risk.** It can leave the box unusable ("bricked"). If that happens, the authors of this guide and of the tools are not responsible and owe you nothing, and the warranty will probably no longer apply. Only do it on a box that is yours, and that you accept to lose.

> [!TIP]
> **Would you rather have an AI do the work with you?** There is a [guide written for it](AGENTS.en.md). You need an AI that can run commands on your computer, such as Claude Code or Codex. Give it the address of this page and tell it: "Read README.en.md and AGENTS.en.md in full, then do this guide with me." It prepares and checks, but you keep the hands-on steps and the command that cannot be undone. An AI that can only chat can guide you too, without running anything.

---

## Before you start

### Is it the right box?

Look for the article number on the packaging or the label:

| Article number | This guide |
|---|---|
| **3225765** (Action, LSC) or **6208000100** (Eurodomest) | ✅ Yes, this is the 2nd generation |
| 3017060 or 6204000100 | ❌ No, this is the 1st generation, with another chip: [see the other projects](#for-the-1st-generation-box) |
| 3207950 | ❌ Very probably the 1st generation too: it has [the same manual](<https://help.calex.eu/hc/nl/articles/25297294810781>) as the 6204000100 |
| Any other number | ✋ Stop: we do not know which chip is inside |

Check it carefully: the tool used in step 2 cannot recognise the chip for you.

### For the 1st-generation box

The firmware in this guide is made for the BK7238 chip. The older box has a BK7231N: **send it nothing from here**, it might not start again. Other projects exist for it:

| Project | Without opening it? | Does the strip follow the box's picture? |
|---|---|---|
| [The guide by NassimDIB](https://github.com/NassimDIB/hdmi-sync-box-ambilight), in English | Yes, over Wi-Fi | No: the colours come from another program, Hyperion. Its author uses it with an LG TV |
| [AmbiHack](https://github.com/DeadMonkey428/AmbiHack), in English | No: you have to solder an ESP32 board in place of the Wi-Fi module | Yes. The project is still in progress |
| [The ready-made firmware by seb5594](<https://github.com/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection/releases/tag/3017060-eurodomest-hdmi-sync-box>), in English | Yes, if the box accepts the upload over Wi-Fi | Its page does not say |

We have tried none of the three: follow their instructions, not ours.

### What you gain, what you lose

| You gain | You lose |
|---|---|
| A settings page in your own home, with no account and no cloud | The original app: it will no longer work |
| Many more colour and light settings | The way back to the original program: it cannot be saved without opening the box |
| Home Assistant, HyperHDR and Hyperion, if you use them | Probably the warranty |

**Know this before you begin:**
- A "bricked" box no longer responds at all. You then have to open it and solder to try to repair it.
- Our box runs this firmware **plus [our additions](firmware/README.en.md)**. Without them, as in this guide, we built it with no errors but never sent it to a box. Its author did install it over Wi-Fi on this model.

If you like the box as it is, you can stop here. Nothing needs changing in a hurry.

### What you need

- **The box, never connected to the original app.** The app may offer an update that closes the door used here. If yours was connected already, you can still try: if the door is closed, its program is not replaced.
- **A computer with Wi-Fi, running Ubuntu 24.04, Debian 13 or newer.** The most comfortable setup: the computer on a network cable, and a USB Wi-Fi adapter just for the box.
- **[Docker Engine](https://docs.docker.com/engine/install/)** on that computer. Not Docker Desktop, which cannot hand over the Wi-Fi adapter.
- **A phone.**
- **A 2.4 GHz Wi-Fi network.** The box cannot see 5 GHz. Almost all home routers do both.

Step 2 takes over the computer's Wi-Fi. Without a network cable, the computer will have no Internet: open this guide on your phone, and work at the computer itself, not remotely.

<details>
<summary>I do not have Linux</summary>

- **With Home Assistant:** the [UnTuyaOS3 app by seb5594](https://github.com/seb5594/Home-Assistant-UnTuyaOS3-App) does step 2. It needs Home Assistant OS or Supervised, connected by cable, a spare USB Wi-Fi adapter, and the WiFi App Helper app by the same author.
- **With a Raspberry Pi:** the authors of the step 2 tool test it on Raspberry Pi OS.

We have tried neither.
</details>

### The route

![Five steps: prepare, open the door, give it Wi-Fi, send, adjust. Nothing is changed before step 2.](images/en/chemin.png)

Step 1 is the longest, and **it does not touch the box**. Do it the day before if you like: only the fun part will be left.

---

## Step 1: prepare

### 1.1 Try the box as it is

![The HDMI source goes into the box, the box goes into the TV, the strip and the 12 V supply go into the box](images/en/branchement.png)

Connect it between your player and your TV, and watch a film for a few minutes. Picture, sound, remote control: everything should work. **If it has a fault, take it back now**, while you still can.

Do not open the original app: a strip blinking red is normal, the box is waiting to be paired.

> [!WARNING]
> The box and its strip run on **12 V**. The strip's socket looks like USB: never plug a USB device into it, it would burn out.

### 1.2 Install ESPHome

ESPHome builds the new firmware. In a terminal:

```bash
sudo apt update
sudo apt install git iw openssl python3-venv
python3 --version
```

**You should see** `Python 3.12` or higher. If it is lower, your system is too old: upgrade it first. Then:

```bash
mkdir -p ~/hdmi-box && cd ~/hdmi-box
python3 -m venv tools
source tools/bin/activate
pip install "esphome>=2026.11.0,<2027.3"
esphome version
```

**You should see** a version number, `2026.11.0` or higher.

**Keep the `<2027.3` limit.** The first upload, in step 4, is not encrypted, and ESPHome says it will refuse that by default from this version on.

### 1.3 Get the open firmware

It is written by **vevsvevs**, building on the work of **matiserv**:

```bash
git clone https://github.com/vevsvevs/action-hdmi-syncbox
cd action-hdmi-syncbox
git checkout --quiet 2786fc5
cp secrets.yaml.example secrets.yaml
sed -i "s|^syncbox_api_key:.*|syncbox_api_key: '$(openssl rand -base64 32)'|" secrets.yaml
```

The third line picks the exact version we used. The last one writes a random key into `secrets.yaml`. Open that file with `nano secrets.yaml` and fill in **the three other lines**:

```yaml
wifi_ssid: 'My home'                        # the exact name of your 2.4 GHz Wi-Fi
wifi_password: 'my Wi-Fi password'
syncbox_api_key: '…'                        # already filled in, leave it alone
syncbox_fallback_password: 'a password you make up, at least 8 characters'
```

To save and leave: `Ctrl` + `O`, `Enter`, then `Ctrl` + `X`. Keep the straight single quotes around each value. If your password itself contains a single quote, write it twice: `'it''s me'`.

> [!IMPORTANT]
> Read the Wi-Fi name and password again, including capitals and spaces. This is the easiest mistake to make. Keep this file to yourself, and the firmware you build too: they contain your password.

### 1.4 Build the firmware

```bash
esphome compile hdmi_syncbox.yaml
```

The first time, the tool downloads a lot: let it work.

**You should see**, at the end, `Successfully compiled program.`

**Until you see that sentence, do not go on to step 2.** Most of the time, the cause is a typo in `secrets.yaml`.

### 1.5 Prepare the tool that opens the door

It is called **UnTuyaOS3**:

```bash
cd ~/hdmi-box
git clone https://github.com/tuya-cloudcutter/UnTuyaOS3
cd UnTuyaOS3
git checkout --quiet 14b56c3
sudo docker compose version
sudo docker compose build
```

**You should see** a version number, then a build that ends with no errors. If `sudo docker compose version` is refused, go back to installing Docker Engine.

Then find the name of your Wi-Fi adapter:

```bash
sudo iw dev | grep Interface
```

**You should see** a line such as `Interface wlan1` or `Interface wlx00c0ca123456`. Write that name down. If there are two, unplug the adapter and run the command again: the name that disappears is the right one. Then plug it back in.

✅ **Everything is ready, and the box is still as good as new.**

---

## Step 2: open the door

The strip talks to you. This is what ours said:

![Blinks fast: not ready yet. Blinks slowly: ready. Steady red: normal after step 2. Follows the picture: you did it.](images/en/ruban-dit.png)

1. Put the box near the computer and plug in its power supply, with the strip attached.
2. Wait until it **blinks slowly**. If it blinks fast or stays lit, switch its power off and on 3 times in a row. Sometimes it takes 3 more.
3. **Look at the list of Wi-Fi networks on your phone**, without connecting. You should see **only one** network like `SmartLife-XXXX`: that is your box. Write down its exact name.

> [!WARNING]
> If there are two, or another network without a password whose name ends in a dash and four characters (`-1A2B`), **do not run anything**. It is probably another device waiting to be paired, in your home or a neighbour's. The tool takes the first one it finds, and would put this firmware on it.

4. Read this box, then run the command.

> [!CAUTION]
> **This is the point of no return.** The command does not ask you to confirm: as soon as it finds the box, it replaces its program, with no backup.
>
> Until you see `Uploading`, you can stop with `Ctrl` + `C`. **After that, touch nothing**: not the box's power, not the Wi-Fi adapter, not the computer. An interrupted upload can leave the box unusable.
>
> By running the command, you accept this risk: nobody but you is responsible for it.

Replace `wlan1` with the name you wrote down in step 1.5:

```bash
cd ~/hdmi-box/UnTuyaOS3
nmcli radio wifi on
sudo docker/run-isolated.sh wlan1 -p T1 -f custom-firmware/T1/esphome-kickstart-bk7238-tuya-2026-10-01.ota.ug.bin
```

<sub>If you do not have `nmcli`, skip that line.</sub>

**Look at the name shown after `Found open network`.** If it is not the one you wrote down, press `Ctrl` + `C` at once: there are a few seconds left before the upload. Do the same if nothing is found within a minute. The tool searches forever, and could end up taking a neighbour's device.

<details>
<summary>My Wi-Fi adapter is refused</summary>

If the command says that the driver cannot go into a container (`can't be moved into a container`), use the tool's other mode, which asks its questions one by one:

```bash
sudo nmcli dev set wlan1 managed no
sudo docker compose run --rm untuyaos3 -i wlan1
```

The first line keeps the computer from taking the adapter back in the middle of the upload. Choose the **T1** chip, then the `esphome-kickstart-bk7238-tuya` file. The same point of no return awaits you after the last answer. When it is over, give the adapter back to the computer:

```bash
sudo scripts/restore-network.sh wlan1
```

This mode comes from the UnTuyaOS3 instructions. We have not tried it.
</details>

**You should see**, in about two minutes:

```text
Found open network: SmartLife-XXXX
Connected to SmartLife-XXXX
Uploading [########################################] 100.0%
OTA upload completed, but we didn't get a final confirmation packet.
```

**The last sentence looks alarming, but we got the same one, and all was well.** It only says that the box did not confirm the end. You may also see `Reported OTA finished!`, which is even better. The real proof comes within the next minute:
- the strip is **red and no longer blinks**;
- a new Wi-Fi network has appeared: **`kickstart-bk7238-tuya`**.

If you see that network, the hardest part is done. 🎉 If not, leave the box plugged in and go to [If you get stuck](#if-you-get-stuck).

---

## Step 3: give it Wi-Fi

![On the phone, pick the kickstart-bk7238-tuya network, then enter the name and password of your Wi-Fi](images/en/telephone.png)

Do this step right away, at home. This network is open and your Wi-Fi password travels over it unencrypted, but it disappears as soon as you are done.

1. On your phone, pick the **`kickstart-bk7238-tuya`** network. It has no password.
2. If the phone says there is no Internet, stay connected anyway.
3. A page opens. If not, go to `http://192.168.4.1` yourself.
4. Choose your 2.4 GHz Wi-Fi, enter the password and save.

**You should see** the `kickstart-bk7238-tuya` network disappear: the box has moved to your Wi-Fi. Put your phone back on yours.

<sub>The pictures are drawings: screens differ a little from one phone to another.</sub>

---

## Step 4: send the final firmware

Find the box's address on your router's page, in the list of connected devices. It is called `kickstart-bk7238-tuya` there, and its address looks like `192.168.1.50`. If your router does not show names, unplug the box for a moment: the address that disappears is the right one.

Then, on the computer, with **its address instead of the one in the example**:

```bash
cd ~/hdmi-box
source tools/bin/activate
cd action-hdmi-syncbox
esphome upload hdmi_syncbox.yaml --device 192.168.1.50
```

**You should see** `OTA successful`, then `Successfully uploaded program.` For us, the upload took 10 seconds. A warning about encryption may appear: for this first upload, it does no harm.

> [!IMPORTANT]
> **Leave the box plugged in and wait 5 minutes.** It restarts, and its page may stay silent all that time. Ours took 4 minutes. Do not cut the power meanwhile.

Then open `http://hdmi-syncbox.local`, or the box's address, in your browser.

✨ **If the "HDMI Sync Box" page appears, your box is free.**

---

## Step 5: adjust the light

Put the box back between your player and your TV, start a film, and open its page.

<img src="images/reglages.png" width="520" alt="The box's settings page, with four settings circled in orange">

Start with the settings circled in orange:

| Setting | What it does | Ours |
|---|---|---|
| **TV Backlight** | Switches the strip on. Choose **Ambilight** in the list | On, 255 |
| **Ambilight brightness** | How strong the light is during a film | 100% |
| **HDMI: dim on dark center** | Lowers the edges when the centre of the picture is dark. At 0, dark scenes stay brighter | 0% |
| **Color: level white** | The lower it is, the stronger the light. Too low, and colours turn white | 180 |

Change **one setting at a time**, and judge it over several films, in the evening. Tastes, walls and TVs differ.

Two tips:
- **Close the page when you are done.** On two occasions, our box took several seconds to respond, and all was well again once we closed a page left open on a phone. That was probably the cause: on another box, matiserv [measured](https://github.com/matiserv/action-hdmi-sync-box/issues/1#issuecomment-8097040812) that each log line sent to an open page keeps the program busy for about 5 milliseconds, which can also make the strip late.
- **The page has no password.** Anyone on your Wi-Fi can open it. Never expose the box to the Internet, and [protect the next uploads](#protect-the-next-uploads).

---

## Mounting the strip well

### Where to put the clips

Our strip is 258 cm long. This is how we mounted it on a 55-inch TV of 122 × 70 cm:

![Ten clips: five along the top, at 10, 35, 61, 87 and 112 cm from the edge, and the others on the sides, at 12, 36 and 60 cm from the top](images/en/supports.png)

- Start with the middle clip, at the top, then work towards the corners.
- Curve the strip in the corners, never fold it.
- With the TV off and unplugged, clean the places where you will stick the clips as its manual advises, and let them dry. Alcohol can damage some casings. Our supplied adhesive pads came off: good double-sided tape saves doing it twice.

### How many blocks on each side

The strip is made of 28 blocks. The firmware needs to know how many you have on the left, along the top and on the right. It assumes **7, 14 and 7**. On our 55-inch TV, it was **8, 12 and 8**:

![28 blocks of 3 LEDs: 8 on the left, 12 along the top, 8 on the right. The strip starts at the bottom left, seen from the front.](images/en/blocs.png)

To change this, edit these lines near the top of `hdmi_syncbox.yaml`. **The total must be 28.**

```yaml
  strip_leds_left: "8"
  strip_leds_top: "12"
  strip_leds_right: "8"
```

Our strip starts at the **bottom left**, seen from the front. If yours starts at the bottom right, also change these two lines, a little further down (we have not tried it):

```yaml
  strip_start_corner: bottom_right
  strip_direction: counter_clockwise
```

Then build and send, still with your own box's address:

```bash
cd ~/hdmi-box
source tools/bin/activate
cd action-hdmi-syncbox
esphome compile hdmi_syncbox.yaml && esphome upload hdmi_syncbox.yaml --device 192.168.1.50
```

### Check with the test picture

Show [this picture](outils/mire-coins.en.png) full screen on the TV, from the player connected to the box. Turn the lights off and count the lit LEDs on one side:

![With 6 LEDs lit on each side, it is set correctly. With 9, add one block on each side.](images/en/verifier.png)

| LEDs lit on one side | What to do |
|---|---|
| 3 | 1 block fewer on the left and on the right, 2 more along the top |
| **6** | **Nothing, it is set correctly** |
| 9 | 1 block more on the left and on the right, 2 fewer along the top |
| 12 | 2 blocks more on the left and on the right, 4 fewer along the top, then count again |

The total always stays at 28. We saw the 6 on our 55-inch TV; the other rows come from a calculation, valid for 6 to 10 blocks per side.

---

## Protect the next uploads

For now, the box accepts new firmware from anyone on your Wi-Fi. One line is enough to make it ask for your key.

**Only add it once step 4 has succeeded**: before that, the upload would be refused. In `hdmi_syncbox.yaml`, find the first two lines and add the third, with its four spaces:

```yaml
ota:
  - platform: esphome
    encryption: {}
```

Then build and send, with the commands from [the section on blocks](#how-many-blocks-on-each-side). This is what we did on ours.

**Keep a copy of `secrets.yaml`, and never repeat step 1.3.** It would create another key, and without the right one, the box refuses any new upload over Wi-Fi.

---

## If you get stuck

Take a breath: most problems are solved by repeating a step.

![Three cases: step 2 won't start, the program has not been replaced. Wrong Wi-Fi details, the box opens its fallback network. No answer at all, a serial cable is what remains.](images/en/secours.png)

| You see | Try |
|---|---|
| Step 2 finds no `SmartLife-XXXX` network | Is the box blinking **slowly**? Move it closer, and check the name of your Wi-Fi adapter |
| Step 2 stops before `Uploading` | The program has not been replaced, but the pairing may have changed. Get the box blinking slowly again, as at the start of step 2, and run it again. If it keeps failing, its factory firmware may be too recent |
| Step 2 is cut off during `Uploading` | First look for the `kickstart-bk7238-tuya` network. If it is there, go on to step 3. If not, see whether the box is still blinking and run it again |
| Step 2 reached 100%, but there is no `kickstart-bk7238-tuya` network | Leave the box plugged in for 5 minutes and look again. Still nothing? Get it blinking slowly again and repeat step 2, once only. This did not happen to us: if it changes nothing, open an issue before going further |
| The Wi-Fi adapter has disappeared from the computer | Unplug it and plug it back in. Ours came back by itself after a few minutes |
| `esphome` is not found | The terminal was closed. Run `cd ~/hdmi-box` again, then `source tools/bin/activate` |
| The `kickstart-bk7238-tuya` network comes back after step 3 | The password is wrong, or it is a 5 GHz network. Repeat step 3 |
| Nothing any more after step 4 | Wait 5 minutes, then look for the `hdmi-syncbox-fallback` network. Its password is the one you made up in step 1.3. Connect, open `http://192.168.4.1` and correct the Wi-Fi. Correct `secrets.yaml` too, or the mistake will come back with the next upload |
| The page works, but the strip stays dark | Check that **TV Backlight** is on and that the list shows **Ambilight** |
| The strip stays white when the TV is off | This is by design: with no picture, it shows its plain colour. A short press on the box's button switches it off, another switches it back on |
| The strip's colours are dull during an HDR film | This is probably a limit of the firmware, not a fault. An HDR film codes its colours differently ([measured by matiserv](https://github.com/matiserv/action-hdmi-sync-box/issues/1#issuecomment-8097040812)), and the firmware reads them like those of an ordinary film. If your player allows it, try the film without HDR |
| All the settings are a mess | Hold the box's button for 10 seconds: it forgets the settings made on its page and goes back to the Wi-Fi written in `secrets.yaml` |

**And if nothing responds any more?** What remains is a repair over a serial cable, with the box open and some soldering. We have never done it. [matiserv](https://github.com/matiserv/action-hdmi-sync-box) shows where to connect the wires, but do not use the write addresses in that example: they are for a different board definition, [as matiserv confirmed to us](https://github.com/matiserv/action-hdmi-sync-box/issues/1#issuecomment-8097040812). Ask for help before writing anything.

**Want to give the box away or sell it?** Your Wi-Fi password stays inside, even after holding the button for 10 seconds. Change the one on your router first.

---

## Why no ready-made firmware?

Because the firmware you build contains **your Wi-Fi password**, readable by anyone who has the file. Never share yours. And because it includes code from the chip's maker, and we have not checked whether it may be redistributed. So you build your own, in step 1.4: it is a single command.

A ready-made one exists, with no password inside, [by seb5594](<https://github.com/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection/releases/tag/3225765-eurodomest-hdmi-sync-box-2nd-generation>). We have not tried it, and its page does not say whether the strip follows the picture.

---

## What we really tested

This guide tells the story of a real installation, done on 25 December 2026 on **a single box**:

| | |
|---|---|
| ✅ Done and checked | Steps 2 to 5, two updates since then, mounting and the test picture on a 55-inch TV, a film on Netflix |
| 🔧 Different from yours | Our box runs the vevsvevs firmware plus [our additions](firmware/README.en.md), which also send the picture to other lamps. The original, without our additions, is the one in this guide: we built it with no errors, but did not send it to a box |
| ❔ Never tried | The fallback network, the repair by cable, a box already used with the original app, another TV size |

This result guarantees nothing for yours. If you succeed, or if you get stuck, open an issue, in English or in French: your attempt will help the next person.

## Thank you

None of this would exist without them:

- **[vevsvevs](https://github.com/vevsvevs/action-hdmi-syncbox)**, for the firmware that works without opening the box;
- **[matiserv](https://github.com/matiserv/action-hdmi-sync-box)**, for studying the box and writing the first firmware;
- **[UnTuyaOS3](https://github.com/tuya-cloudcutter/UnTuyaOS3)** and **[kuba2k2](https://github.com/kuba2k2)** (LibreTiny), for the way in over Wi-Fi;
- **[seb5594](https://github.com/seb5594)**, for the Home Assistant tools;
- **[ESPHome](https://esphome.io)**, for everything else.

## Licence

The text, the drawings and the test picture are under the [CC BY 4.0](LICENSE) licence: you may reuse, translate and change them, even to sell them, as long as you credit ZamBoyle and this repository, and say what you changed. The code in the [firmware](firmware/) folder builds on matiserv's and keeps its [MIT licence](firmware/LICENSE).

<sub>Independent project, not connected with Action, LSC, Eurodomest or Tuya. "Ambilight" is a trademark of Philips; here, it is the name of a setting in the firmware.</sub>
