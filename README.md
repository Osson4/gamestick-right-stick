# GameStick right stick fix for Windows

[Guida in italiano](ITALIANO.md) · [USB investigation and measurements](INVESTIGATION.md)

**Does the right stick press buttons 1, 2, 3 and 4 in `joy.cpl`?** On one GameStick kit with two wireless pads sharing a Twin USB Joystick receiver, we recovered independent camera control by requesting two HID reports during USB startup. Steam then detected two Betop BFM Gamepads. Both pads delivered four independent axes.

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
