# GameStick right stick fix for Windows

[Guida in italiano](ITALIANO.md) · [USB investigation and measurements](INVESTIGATION.md) · [AI agent setup guide](AGENTS.md)

## Why the camera would not move

Moving the right stick lit up **buttons 1–4** in Windows (`joy.cpl`). The receiver sent the same signals for stick directions and face buttons, so a game like *Outward* could not tell a camera movement from a button press. The same pads exposed separate stick axes on the GameStick console.

On our Windows 11 PC, an early USB read during reconnection was followed by a switch to a different receiver profile. Steam recognized two **Betop BFM Gamepads**. Both pads then reported independent left and right sticks.

## What the code does

1. **Finds the receiver.** [Activate.cmd](Activate.cmd) starts [gamestick.py](gamestick.py) with Python 3.10+. The script reads Windows device records and checks for exactly one connected receiver matching either settled profile below. If the working profile is already active, it skips the reconnect.
2. **Prepares for the brief startup window.** For the legacy profile, the script looks up two cached HID collections (`Col01` and `Col02`) for that port. It asks you to unplug the receiver for four seconds and reconnect it to the same port.
3. **Requests input during startup.** When `2563:0555` appears, two threads try to open the collections for reading. Each checks for a joystick with an eight-byte input report and a report ID of 1 or 2, then calls `HidD_GetInputReport` once if those checks pass.
4. **Checks the outcome.** The script looks for `20BC:5500` on that port and checks that Windows reports both gamepad interfaces (`MI_00` and `MI_01`). The final check in `joy.cpl` tells you whether the physical sticks actually work.

The script sends no explicit mode-selection command. We observed the profile change twice after the early requests, even though Windows returned **error 31** on those reads. The firmware's decision rule remains unknown. Once active, the receiver sends the inputs directly to Windows. You can close the script.

**Experimental.** The original port-specific tool worked on one Windows 11 PC with one receiver. The portable code here replaces hard-coded device paths with automatic discovery. It passed simulated tests and found the original cached interfaces. A complete reconnect with this portable build still needs confirmation.

## Is this your receiver?

| USB VID:PID | What we observed |
| --- | --- |
| `2563:0555` | Brief startup identity, about a quarter of a second |
| `0810:0001` | Usual Windows profile. Right stick duplicated face buttons |
| `20BC:5500` | Working profile. Two gamepads with independent sticks |

Names and IDs can be shared by different products. The startup identity and the two matching HID collections matter. A generic `0810:0001` label alone does not establish compatibility.

## Try it

1. Install [Python for Windows](https://www.python.org/downloads/windows/) 3.10 or later with `python` or `py` available. The original setup used 64-bit Python 3.12. No pip packages are needed.
2. Choose **Code → Download ZIP** on GitHub and extract the entire folder. Close the game and any virtual pad wrappers. Plug in one receiver normally, turn on both pads and wait a few seconds.
3. Double-click **`Activate.cmd`** as a normal user. If it already reports `20BC:5500` with both interfaces ready, leave the receiver connected.
4. When prompted, unplug **only the controller receiver** for four seconds. Plug it back into **the same USB port** while the script runs. No button combination is required.
5. Wait for `20BC:5500 detected`. A preceding `Windows error 31` can occur during the switch. Check the final result before unplugging again.
6. Press **Win + R**, enter `joy.cpl` and open **Properties → Test** for each pad. Move the left stick, then the right, then both. On our pads X/Y and Z/Rz moved separately. Pressing the four face buttons left both sticks centered.
7. Launch Steam and your game. Our use case was *Outward*. If Windows sees four working axes but the game does not, check the Steam controller test and the game's Steam Input layout.

The program can close after activation. It installs no driver or service, writes no registry values, sends no output reports and requires no Linux installation. A normal unplug and reconnect can restore the old profile. Run the tool again if needed.

## If it does not switch

- **No matching startup pair** — Plug the receiver in normally once before starting. Keep the same port. Some revisions do not expose the expected pair.
- **No receiver or more than one** — Connect only one matching receiver. Both pads may share it.
- **Startup missed or `0810` returned** — Retry once with the launcher already waiting. If it keeps failing, stop and report the IDs. Do not repeatedly reset the USB port.
- **Only one pad responds** — Wake each pad with a face button and test them separately. Detection of two interfaces alone cannot establish that the sticks work.

From a terminal in the extracted folder, `python -I -S gamestick.py --check` lists matching connected profiles and the count of cached pairs without requesting any HID reports. A cached pair can remain after unplugging. Run `python -B -m unittest -v` for the simulated tests.

### Share results

Open an issue with Windows and Python versions, receiver model, profile IDs before and after, and what each stick and the face buttons did. Omit serial numbers, full device paths, usernames, screenshots with account details and raw USB traces.
