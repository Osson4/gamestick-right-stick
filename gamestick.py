"""Activate the dual-gamepad profile of a compatible GameStick USB receiver."""
import argparse
import ctypes as c
import sys
import threading
import time

BOOT = "2563&PID_0555"
LEGACY = "0810&PID_0001"
ANALOG = "20BC&PID_5500"
USB = "SYSTEM\\CurrentControlSet\\Enum\\USB\\VID_"
HID = r"SYSTEM\CurrentControlSet\Control\DeviceClasses\{4d1e55b2-f16f-11cf-88cb-001111000030}"
P, U, I = c.c_void_p, c.c_ushort, c.c_uint


def pair(prefix, names):
    """Match only the two cached joystick collections of this USB parent."""
    if not prefix:
        return []
    found = {}
    for name in names:
        for i in (1, 2):
            stem = f"##?#HID#VID_{BOOT}&Col0{i}#{prefix}&000{i-1}#"
            if name.casefold() == (stem + HID.split("\\")[-1]).casefold():
                found[i] = "\\\\?\\" + name[4:]
    return [found[1], found[2]] if len(found) == 2 else []


def keys(path):
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
            return [winreg.EnumKey(key, i) for i in range(winreg.QueryInfoKey(key)[0])]
    except FileNotFoundError:
        return []


def discover():
    import winreg
    names = keys(HID)
    result = {}
    for port in keys(USB + BOOT):
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, USB + BOOT + "\\" + port) as key:
                prefix = winreg.QueryValueEx(key, "ParentIdPrefix")[0]
        except FileNotFoundError:
            continue
        paths = pair(prefix, names)
        if paths:
            result[port.casefold()] = paths
    return result


class Windows:
    def __init__(self):
        # Restrict DLL lookup to System32.
        self.k, self.h, self.cm = [
            c.WinDLL(name, winmode=0x800, use_last_error=True)
            for name in ("kernel32.dll", "hid.dll", "cfgmgr32.dll")
        ]
        self.k.CreateFileW.restype = P
        for fn in (self.h.HidD_GetPreparsedData, self.h.HidD_GetInputReport):
            fn.restype = c.c_ubyte

    def present(self, profile, port):
        instance = "USB\\VID_" + profile + "\\" + port
        return self.cm.CM_Locate_DevNodeW(c.byref(I()), instance, 0) == 0

    def read_once(self, port, path):
        # Hold a read-only handle just long enough for a single GET_REPORT.
        end = time.monotonic() + 0.35
        while time.monotonic() < end and self.present(BOOT, port):
            handle = P(self.k.CreateFileW(path, 0x80000000, 3, None, 3, 0, None))
            if handle.value != P(-1).value:
                break
            time.sleep(0.002)
        else:
            print("Could not open a startup collection in time.")
            return
        pp = P()
        try:
            if not self.h.HidD_GetPreparsedData(handle, c.byref(pp)):
                return
            caps = (U * 40)()
            if self.h.HidP_GetCaps(pp, caps) != 0x110000 or list(caps[:3]) != [4, 1, 8]:
                return
            # HIDP_VALUE_CAPS is 72 bytes. ReportID follows UsagePage.
            values = (c.c_ubyte * (72 * 40))()
            if self.h.HidP_GetValueCaps(0, values, c.byref(U(40)), pp) != 0x110000:
                return
            rid = values[2]
            if rid not in (1, 2) or not self.present(BOOT, port):
                return
            report = (c.c_ubyte * 8)(rid)
            ok = self.h.HidD_GetInputReport(handle, report, 8)
            status = "OK" if ok else f"Windows error {c.get_last_error()}"
            print(f"GET_REPORT {rid} - {status}")
        finally:
            if pp.value:
                self.h.HidD_FreePreparsedData(pp)
            self.k.CloseHandle(handle)

    def trigger(self, port, paths):
        for path in paths:
            threading.Thread(target=self.read_once, args=(port, path), daemon=True).start()


def ready(api, port):
    if not api.present(ANALOG, port):
        return False
    for suffix in ("&MI_00", "&MI_01"):
        profile = ANALOG + suffix
        if not any(api.present(profile, child) for child in keys(USB + profile)):
            return False
    return True


def activate(api, port, paths, clock=time.monotonic, sleep=time.sleep):
    if api.present(ANALOG, port):
        return True
    print("Unplug ONLY the gamepad receiver for 4 seconds. Reconnect to the SAME port.")
    deadline = clock() + 120
    while api.present(LEGACY, port) and clock() < deadline:
        sleep(0.02)
    while clock() < deadline:
        if api.present(BOOT, port):
            api.trigger(port, paths)
            break
        if api.present(ANALOG, port):
            break
        if api.present(LEGACY, port):
            return False
        sleep(0.002)
    else:
        return False
    deadline = clock() + 8
    while clock() < deadline:
        if api.present(ANALOG, port):
            sleep(1)
            return api.present(ANALOG, port)
        sleep(0.01)
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Inspect only, no HID requests")
    args = parser.parse_args()
    if sys.platform != "win32":
        sys.exit("Windows required.")
    api = Windows()
    cached = discover()
    print("Cached startup pairs:", len(cached))
    active = [(profile, port) for profile in (ANALOG, LEGACY)
              for port in keys(USB + profile) if api.present(profile, port)]
    for profile, _ in active:
        print("Connected:", profile.replace("&PID_", ":"))
    if args.check:
        return
    if len(active) != 1:
        sys.exit("Connect exactly one compatible receiver, wait a few seconds and retry.")
    profile, port = active[0]
    paths = cached.get(port.casefold())
    if profile == LEGACY and not paths:
        sys.exit("No matching startup pair. Reconnect once normally, then retry.")
    if not activate(api, port, paths):
        sys.exit("20BC:5500 not detected. Retry on the same port.")
    if not ready(api, port):
        sys.exit("20BC detected but both interfaces are not ready. Check joy.cpl.")
    print("20BC:5500 detected. Leave it plugged in. Verify both sticks in joy.cpl.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("Cancelled.")
    except OSError as exc:
        sys.exit(f"Windows access failed ({exc.winerror}).")
