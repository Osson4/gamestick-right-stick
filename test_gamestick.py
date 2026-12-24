import unittest
from unittest.mock import Mock, patch
import gamestick as g


class Receiver:
    def __init__(self, final=g.ANALOG):
        self.now = 0
        self.final = final
        self.calls = []

    def advance(self, seconds):
        self.now += seconds

    def present(self, profile, port):
        if self.now < 1:
            return profile == g.LEGACY
        if 5 <= self.now < 5.265:
            return profile == g.BOOT
        return self.now >= 5.6 and profile == self.final

    def trigger(self, port, paths):
        self.calls.append((self.now, port, paths))

    def run(self):
        return g.activate(self, "port", ["a", "b"], lambda: self.now, self.advance)


class Tests(unittest.TestCase):
    def test_read_only_request(self):
        for report_id in (1, 2, 3):
            api = g.Windows.__new__(g.Windows)
            api.present = Mock(return_value=True)
            api.k, api.h = Mock(), Mock()
            api.k.CreateFileW.return_value = 123

            def prepare(handle, pp):
                pp._obj.value = 42
                return True

            def caps(pp, data):
                data[:3] = [4, 1, 8]
                return 0x110000

            def values(kind, data, count, pp):
                data[2] = report_id
                return 0x110000

            api.h.HidD_GetPreparsedData.side_effect = prepare
            api.h.HidP_GetCaps.side_effect = caps
            api.h.HidP_GetValueCaps.side_effect = values
            api.read_once("port", "test")
            api.k.CreateFileW.assert_called_once_with("test", 0x80000000, 3, None, 3, 0, None)
            request = api.h.HidD_GetInputReport
            if report_id == 3:
                request.assert_not_called()
            else:
                request.assert_called_once()
                self.assertEqual(bytes(request.call_args.args[1]), bytes([report_id]) + bytes(7))
            api.h.HidD_FreePreparsedData.assert_called_once()
            api.k.CloseHandle.assert_called_once()

    def test_pair(self):
        names = [f"##?#HID#VID_2563&PID_0555&Col0{i}#demo&000{i-1}#" +
                 g.HID.split("\\")[-1] for i in [1, 2]]
        paths = g.pair("DEMO", names[::-1])
        self.assertEqual(len(paths), 2)
        self.assertTrue(paths[0].startswith("\\\\?\\HID#"))
        self.assertEqual(g.pair("other", names), [])
        self.assertEqual(g.pair("demo", names[:1]), [])
        self.assertEqual(g.pair("demo", [n.replace("0555", "0556") for n in names]), [])

    def test_switch(self):
        r = Receiver()
        self.assertTrue(r.run())
        self.assertEqual(len(r.calls), 1)
        self.assertTrue(5 <= r.calls[0][0] < 5.265)
        self.assertEqual(r.calls[0][2], ["a", "b"])

    def test_legacy_returns(self):
        self.assertFalse(Receiver(g.LEGACY).run())

    def test_already_active(self):
        r = Receiver()
        r.now = 10
        self.assertTrue(r.run())
        self.assertEqual(r.calls, [])

    def test_unplug_timeout(self):
        r = Receiver()
        r.present = lambda *_: False
        self.assertFalse(r.run())
        self.assertEqual(r.calls, [])

    def test_two_interfaces_required(self):
        r = Receiver()
        r.present = lambda profile, _: profile != g.ANALOG + "&MI_01"
        with patch.object(g, "keys", return_value=["child"]):
            self.assertFalse(g.ready(r, "port"))
            r.present = lambda *_: True
            self.assertTrue(g.ready(r, "port"))


if __name__ == "__main__":
    unittest.main()
