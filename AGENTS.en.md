[Français](AGENTS.md) · **English**

# For an AI helping someone follow this guide

The [guide](README.en.md) gives the commands and what to look for. This page says what changes when it is you, an AI, helping a person follow it. When in doubt, stop and ask them.

## First of all

1. Tell the person that step 2 is **irreversible**, that it can leave the box unusable, and that **the responsibility is theirs**. Wait for a clear yes.
2. Ask how the computer is connected to the Internet. Step 2 takes a Wi-Fi card for itself. If there is neither a network cable nor a second card, **you will be cut off during step 2**: give the person the command, what they should see, and what to do in each case, in advance.
3. Read the whole guide before the first command.
4. If you cannot run commands on that computer, say so, and only guide: one step at a time, reading what the person pastes to you.

## Who does what

| The person | You |
|---|---|
| Reads the article number on the label | Compare it with the table in the guide |
| Fills in `secrets.yaml` themselves, in their own terminal, with `nano` | Create it with the commands of step 1.3, then check it **without opening it** (see below) |
| Runs the `sudo` commands and pastes you the result | Run the other commands of step 1 and build the firmware |
| Switches the box off and on, says how the strip blinks | Tell them what to look for |
| Looks at the list of Wi-Fi networks on their phone | Tell them whether they can go on |
| **Runs the step 2 command in their own terminal** | Prepare the exact command, then read the result they paste |
| Does step 3 on their phone | Then find the box's address with them |
| Judges the light | Send the firmware (step 4), change one setting at a time |

**Why step 2 in their terminal:** many AI tools stop a command after a few minutes. A stop during `Uploading` can leave the box unusable. For the same reason, run step 4 with a time limit of at least 10 minutes.

**Checking `secrets.yaml` without seeing the password.** Never open this file with your reading tool. These two commands only show numbers:

```bash
cd ~/hdmi-box/action-hdmi-syncbox
grep -cE "^(wifi_ssid|wifi_password|syncbox_api_key|syncbox_fallback_password): *'.+'" secrets.yaml
grep -cE "your-wifi|replace-with|My home|my Wi-Fi password|a password you make up" secrets.yaml
```

The first must print `4`, the second `0`.

## Only go on if

| Before | Required |
|---|---|
| Step 1 | The article number is **3225765** or **6208000100**. Any other number: stop. For the 1st generation, the guide links to other projects |
| Step 2 | `esphome version` gives `2026.11.0` or higher, and lower than `2027.3` |
| Step 2 | `esphome compile` showed `Successfully compiled program.` with the real `secrets.yaml` |
| Step 2 | The file `custom-firmware/T1/esphome-kickstart-bk7238-tuya-2026-10-01.ota.ug.bin` exists |
| Step 2 | The strip blinks **slowly**, and the phone shows **only one** open network ending in a dash and four characters. The person wrote down its exact name |
| Step 2 | The person knows when to press `Ctrl` + `C`: if another name appears after `Found open network`, or if nothing is found within a minute. Never after `Uploading` |
| Step 2 | The person has just said yes again, right before the command |
| Step 3 | The `kickstart-bk7238-tuya` network is visible |
| Step 4 | The address really is the box's: its name is `kickstart-bk7238-tuya` in the router's list, or its address leaves the list when it is unplugged. Another address could belong to another ESPHome device |
| Step 5 | Five minutes have passed, and `curl -s -o /dev/null -w '%{http_code}\n' http://ADDRESS/` prints `200` |

## Never

- **Run step 2 again after `Uploading`** before the person has looked at the strip and the list of networks. The box may already have moved on.
- Cut the box's power, or ask for it, in the 5 minutes after an upload.
- Choose another file, a chip other than `T1` or a firmware found elsewhere because the first attempt failed.
- Recreate `secrets.yaml` or its key after step 4: the box would refuse later uploads.
- Add `encryption: {}` before step 4 has succeeded: the upload would be refused.
- Show, copy elsewhere or publish `secrets.yaml` or the firmware you built. They contain the Wi-Fi password.
- Write to the box over a serial cable by following this guide: it does not give the addresses to use.
- Say it worked without proof. The proof is the "HDMI Sync Box" page open and the strip following a film.
