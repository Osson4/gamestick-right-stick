# GameStick right stick fix for Windows

[Guida in italiano](ITALIANO.md) · [USB investigation and measurements](INVESTIGATION.md) · [AI agent setup guide](AGENTS.md)

## [Download the Windows ZIP](https://github.com/Osson4/gamestick-right-stick/archive/refs/heads/main.zip)

**Right stick pressing buttons 1–4? Try `Activate.cmd` first.** This experimental workaround is for compatible Twin USB Joystick receivers with two wireless pads. It needs [Python 3.10+ for Windows](https://www.python.org/downloads/windows/) and runs without administrator privileges.

1. **Extract all** files from the ZIP. Keep `Activate.cmd` and `gamestick.py` together. Close the game and any virtual pad wrappers.
2. Plug in one receiver, wake both pads and wait a few seconds. Double-click **`Activate.cmd`** in the extracted folder.
3. **Only if prompted**, unplug the receiver for four seconds and reconnect it to the **same USB port**. Leave it connected. If you see `Windows error 31`, wait for the final message.
4. When the Windows controller panel opens, select each pad and choose **Properties → Test**. Move both sticks together. The right stick should move its own axes without lighting the face buttons. You can now close the tool and start your game.

If Python is missing, install it with the `python` or `py` command enabled and reopen `Activate.cmd`. No extra packages are needed. If the panel does not open after success, press **Win + R** and enter `joy.cpl`. [Troubleshooting](#if-it-does-not-switch)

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

## Using Steam

If Windows sees four working axes but the game does not, check the Steam controller test and the game’s Steam Input layout. Our test game was *Outward*.

The program can close after activation. It installs no driver or service, writes no registry values, sends no output reports and requires no Linux installation. A normal unplug and reconnect can restore the old profile. Run the tool again if needed.

## If it does not switch

- **No matching startup pair** — Plug the receiver in normally once before starting. Keep the same port. Some revisions do not expose the expected pair.
- **No receiver or more than one** — Connect only one matching receiver. Both pads may share it.
- **Startup missed or `0810` returned** — Retry once with the launcher already waiting. If it keeps failing, stop and report the IDs. Do not repeatedly reset the USB port.
- **Only one pad responds** — Wake each pad with a face button and test them separately. Detection of two interfaces alone cannot establish that the sticks work.

From a terminal in the extracted folder, `python -I -S gamestick.py --check` lists matching connected profiles and the count of cached pairs without requesting any HID reports. A cached pair can remain after unplugging. Run `python -B -m unittest -v` for the simulated tests.

### Share results

Open an issue with Windows and Python versions, receiver model, profile IDs before and after, and what each stick and the face buttons did. Omit serial numbers, full device paths, usernames, screenshots with account details and raw USB traces.

## Credits and license

Osson4 used **ChatGPT 6.3 Astra (medium reasoning)** for the investigation, code, tests and documentation. The owner performed the physical USB reconnections and controller movements and confirmed the result on the original setup.

The [MIT License](LICENSE) allows free use, modification and redistribution, including commercial use. Keep the copyright and permission notices with copies or substantial portions. This independent project uses product names only to identify the hardware and software tested.
