# Helping someone restore both GameStick analog sticks

Use this guide when an owner asks for hands-on setup or troubleshooting. Reply in their language. Read [the user guide](README.md) and [the implementation](gamestick.py) before running commands. [Investigation notes](INVESTIGATION.md) describe the original hardware trial.

## 1. Establish the symptom

Use the owner's existing observations. If necessary, ask once whether moving the right stick alone lights face buttons 1–4 in Windows and whether two wireless pads share a receiver. If both sticks already work independently in Windows, skip USB activation and go to the game checks below.

Keep the controller receiver distinct from any USB storage device. Leave storage, drivers, firmware, registry settings and security settings alone. No administrator access, virtual controller, background service or repeated port resets are part of this procedure.

## 2. Inspect locally before asking the user to act

Work on the Windows PC in the extracted repository folder. Inspect the scripts before running them. Use a normal user session. Run the following yourself when available.

```powershell
python --version
python -I -S gamestick.py --check
```

If needed, replace `python` with `py -3` throughout. Use Python 3.10+ and the standard library. If neither command works, direct the user to [Python for Windows](https://www.python.org/downloads/windows/) or use an existing installation. No pip install is needed.

`--check` reads Windows device records. It sends no HID requests and lists only **settled** profiles. The cached pair count covers all remembered ports. One cached pair with no connected profile is possible. An exit code of zero here only means the inspection ran.

| Observed state | Next action |
| --- | --- |
| No `Connected` line | Check that the receiver is plugged into this PC. Wait a few seconds and inspect again. If the session lacks device access, use the local launcher below. |
| More than one matching profile | Ask the owner to keep only the intended matching receiver connected. Do not select one arbitrarily. |
| `20BC:5500` | Leave it plugged in. Run the normal script once to check both interfaces. It skips activation when already in this profile. |
| `0810:0001` | Run the normal script. It checks whether the cached pair belongs to this port. |
| `No matching startup pair` | Allow one ordinary reconnect and wait for enumeration, then retry on the same port. Stop if the pair is still missing. A product name alone cannot identify a compatible revision. |

## 3. Perform one coordinated activation

Run `python -u -I -S gamestick.py` in a session that can remain open while the user reconnects the receiver. Read its output as it runs. If USB access is blocked or interactive execution is unavailable, ask the owner to double-click **Activate.cmd** once from the extracted folder. Avoid asking them to run each diagnostic separately.

Only when the program displays `Unplug ONLY`, relay this instruction.

> Unplug just the gamepad receiver for four seconds. Put it back in the same USB port and leave it there. Keep the program open. No MODE or SELECT button is needed.

The script allows 120 seconds for the unplug/reconnect sequence. During the brief `2563:0555` phase it attempts one input request per validated HID collection. It then waits up to eight seconds for `20BC:5500` and rechecks after one second on the switching path.

- `GET_REPORT … Windows error 31` appeared in the successful original trial. Wait for the final status. An individual `OK` is equally inconclusive.
- `20BC:5500 detected. Leave it plugged in.` means the target identity and both interface types were detected. Continue to physical checks.
- `20BC detected but both interfaces are not ready` means verification is incomplete. Leave it connected, wait a few seconds and rerun the normal script once. Check how many pads Windows sees.
- `20BC:5500 not detected` or a missed startup window warrants one coordinated retry. If it fails again, stop. Record the settled profile and error. Do not expand device filters or send arbitrary reports.
- If the session denies access, record the limitation. A failed open in a restricted session does not diagnose hardware failure.

## 4. Ask for one physical check per pad

`Activate.cmd` opens the Windows Game Controllers panel automatically on success. If it is already open, use it. When running Python directly, open `joy.cpl` if available, or ask the owner to press **Win + R**, enter `joy.cpl` and choose **Properties → Test**. Wake each pad with a face button and release it before the test. Send the following checks together and ask for results by pad. Axis names may vary.

| User action | Expected observation |
| --- | --- |
| Move only the left stick slowly, then release | One pair of axes moves through intermediate positions and returns near center. |
| Move only the right stick slowly, then release | A different pair moves, typically Z/Rz. Face buttons stay off. |
| Hold the left stick to one side and rotate the right | The held position remains visible while the other pair changes independently. |
| Release both sticks and press each face button separately | Each button lights separately. Both sticks remain near center. |

If one pad fails, check power, wake it and confirm the correct controller was selected. If Windows passes, check each pad in Steam's controller test. The original kit appeared twice as **Betop BFM Gamepad**. Test simultaneous movement and camera control in the game. If only the game fails, inspect the per-game Steam Input layout and any duplicate virtual pads before changing settings. Keep the working receiver connected.

## 5. Report evidence and remaining uncertainty

Use a short summary like this. Mark unobserved checks as **untested**.

```text
Windows / Python / receiver model
Profile before → after, interface result, any GET_REPORT errors
Pad 1 — left, right, simultaneous, buttons
Pad 2 — left, right, simultaneous, buttons
Steam — pad count and mapping
Game — movement and camera together
Remaining issue or next step
```

Avoid sharing serial numbers, full paths, raw traces or account details. Ask for a short redacted status line if needed. The program can close after activation. Repeat only if the legacy profile returns.

## For agents maintaining the code

Run `python -B -m unittest -v` from the repository root after changes. The tests simulate timing and devices. Their printed reconnect prompts and GET_REPORT lines are simulated too. Keep hardware confirmation separate. Record whether a trial used the original port-specific script or this portable version. Preserve the single-receiver guard, same-port matching, read-only handles, report validation and bounded waits.
