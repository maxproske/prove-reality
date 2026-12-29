"""Check the two sweeps and their fault verdict reader without a cartridge."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import audit_strikes
import strikes

REPORT = """pictures: 1610
instructions: 6721982
bytes from the rest of the console: 100
player: 1
instructions after the flip: 882141
with bit 1 of byte 58 of the RAM turned over once, after 5839841 instructions, this cartridge can show 5.51: proved
"""


class Sweep(unittest.TestCase):
    def test_positions(self):
        bits = list(strikes.events("bits"))
        times = list(strikes.events("time"))
        self.assertEqual(bits, [(a, b, 1400) for a in range(128, 256) for b in range(8)])
        self.assertEqual(times, [(0xBA, 1, f) for f in range(1620)])
        self.assertEqual(set(bits) & set(times), {strikes.TARGET})
        self.assertEqual(list(strikes.events("one")), [strikes.TARGET])

    def test_ranges(self):
        source = (audit_strikes.ROOT / "hardware/RayDates.antt").read_text()
        hits = audit_strikes.intervals(source)
        self.assertEqual((min(hits), max(hits), len(hits)), (1123, 1607, 345))
        self.assertTrue({1331, 1350, 1400} <= hits)
        self.assertFalse({1332, 1349, 1608} & hits)
        for old, new in [
            ("1350 1363", "1331 1363"), ("1123 1331", "1123 1330"),
            ("1604 1607", "1604 1620"), ("append w23", "append w22"),
        ]:
            with self.subTest(change=(old, new)), self.assertRaises(ValueError):
                audit_strikes.intervals(source.replace(old, new))

    def test_outputs(self):
        self.assertEqual(strikes.parse(*strikes.TARGET, REPORT), ("proved", 1610, 1, 5839841, 882141))
        self.assertEqual(strikes.parse(*strikes.TARGET, strikes.NO), ("miss", "", "", "", ""))
        stopped = "picture 1401: the cartridge's code did not come back to the top\n"
        self.assertEqual(strikes.parse(*strikes.TARGET, stopped), ("stopped", "1401", "", "", ""))
        self.assertEqual(strikes.parse(*strikes.TARGET, REPORT.replace("player: 1", "player: 2"))[2], 2)
        with self.assertRaises(ValueError):
            strikes.parse(0xBA, 1, 1402, stopped)

    def test_not_a_miss(self):
        for old, new in [
            ("proved", "refused"), ("5.51", "5.57"), ("byte 58", "byte 59"), ("bit 1", "bit 0"),
            ("1610", "1621"), ("1610", "1399"), ("6721982", "6721981"), ("player: 1", "player: 0"),
            ("882141", "882140"), ("5839841", "5839842"), ("proved", "proved\nextra"),
        ]:
            with self.subTest(change=(old, new)), self.assertRaises(ValueError):
                strikes.parse(*strikes.TARGET, REPORT.replace(old, new))
        with self.assertRaises(ValueError):
            strikes.parse(0xBA, 1, 0, REPORT)
        with self.assertRaises(ValueError):
            strikes.parse(*strikes.TARGET, "")

    def test_pins(self):
        with tempfile.TemporaryDirectory() as d:
            fake = Path(d, "empty")
            fake.write_bytes(bytes(2048))
            with self.assertRaisesRegex(ValueError, "NTSC"):
                strikes.inputs(fake)
            with patch.object(strikes, "TAPE", fake), patch.object(strikes.hashlib, "sha1") as sha:
                sha.return_value.hexdigest.return_value = "944c52de85464070a946813b050518977750e939"
                with self.assertRaisesRegex(ValueError, "recording"):
                    strikes.inputs(fake)


if __name__ == "__main__":
    unittest.main()
