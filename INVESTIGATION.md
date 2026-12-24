# How the second stick came back

The kit was sold as a TV Game Box / GameStick with EmuELEC 4.3 and two 2.4 GHz wireless pads using one receiver. The console configuration screen accepted axes 0/1 for the left stick and 2/3 for the right. That suggested separate signals were possible. The screen alone could not establish analog resolution or the USB identity used on the console.

## Why remapping failed

On Windows 11 the receiver normally settled on `0810:0001`. Each pad had its own eight-byte input report. In the successful baseline capture, these are representative bytes for pad 2.

| Action | Report, hexadecimal |
| --- | --- |
| Center | `02 80 80 80 80 0f 00 00` |
| One face button | `02 80 80 80 80 2f 00 00` |
| Left stick held left, right stick in the corresponding direction | `02 80 80 00 80 2f 00 00` |

The right stick produced the same four button masks as the physical buttons. The two bytes reserved for the other axes stayed at `80` hex (128). A remapper seeing identical reports could not reliably tell which physical control had moved. A modifier-based virtual pad could move the camera, but required holding another button.

MODE combinations, a zero-vibration request on the settled profile and a USB port restart did not recover four axes. Two configuration descriptor reads returned identical bytes. Deleting drivers was unnecessary.

## The short startup window

On a fresh physical connection Windows first saw `2563:0555`. This identity lasted about 250–267 ms in the recorded trials. No ordinary movement packets were captured from it. A port restart took roughly 218 ms to bring the device back in one run. Restarting every 255 ms would repeatedly interrupt input, with no evidence of usable movement reports in that window.

Instead, the working experiment issued **one [HidD_GetInputReport](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/hidsdi/nf-hidsdi-hidd_getinputreport) request per joystick collection during startup**, using two threads. Each opened a read-only handle, checked Generic Desktop / Joystick and an eight-byte input length, obtained the report ID from the input value capabilities and put that ID in byte zero.

Both calls returned Windows error 31. Our first diagnostic watched only `2563` and `0810` and reported both absent. The Steam controller log revealed the missing third identity. Two **Betop BFM Gamepad** entries appeared under `20BC:5500` until the next manual unplug. Repeating just the early reads reproduced this transition. The receiver stayed active after the tool closed.

This is an observed association on one kit. We do not know the firmware decision rule, whether both requests are needed, or whether the timing alone matters. The tool does not emulate a full Linux USB stack.

## What we measured

The first diagnostic for the new identity filtered Windows Raw Input by gamepad usage and by interfaces `MI_00` and `MI_01`. We decoded Generic Desktop X, Y, Z and Rz and checked the Button usage page independently. Both pads reached 0 and 255 on all four axes during the combined movement phase with no face buttons pressed.

| Test | Pad 1 | Pad 2 |
| --- | --- | --- |
| Right-stick Z values observed across movement phases | 0, 59, 128, 208, 255 | 0, 14, 43, 128, 227, 255 |
| Right-stick Rz values observed across movement phases | 0, 128, 194, 195, 255 | 0, 128, 194, 255 |
| Face buttons pressed separately, HID usages | 1, 2, 4, 5 | 1, 2, 4, 5 |
| All four axes during the button-only sample | 128 | 128 |

These are sampled values, not a resolution specification. A strict timed test marked both runs incomplete because it required more than three distinct levels on every axis within a single phase. Some movement on pad 2 also crossed a phase boundary. Reviewing the combined readings showed intermediate levels, independent button events and separate stick axes. The player confirmed the fix worked.

## What changed for distribution

The original experiment used fixed instance paths. The portable tool reads cached HID interface names from Windows and matches them against the startup parent's `ParentIdPrefix` for the active receiver's instance suffix. It expects two collections, `Col01` and `Col02`, on the same USB port. Other layouts or firmware revisions can fail detection.

The launcher sends no vibration or feature reports. The only HID command is a single input request on each matching startup collection. Success requires the new identity to persist and both gamepad interfaces to be present. Always verify movement in `joy.cpl`.

The automated tests use simulated devices and a virtual clock. They cover profile changes, missed connections, wrong interfaces, duplicate activation, report IDs and handle cleanup. Physical testing on additional kits is welcome.
