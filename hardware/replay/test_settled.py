"""A recurring number alone cannot certify a finish. No cartridge required."""

from pathlib import Path
import tempfile
import unittest

from settled import Finish, PERIOD, SCORE, WIDTH, settled


class Settled(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.finish = Finish(697, "055110", 24936, 0, 0, upset=True)
        # Leave the same number on the clock even before crossing.
        self.rows = {p: f"{p} 055110 0 24424 0 0" if p < 697 else f"{p} 055110 1 24936 0 0"
                     for p in range(490, 701)}
        self.expected = bytes(i % 2 for i in range(320))
        self.frame = bytearray(PERIOD)
        for k, bit in enumerate(self.expected):
            y, x = divmod(k, 40)
            self.frame[SCORE + y*WIDTH + x] = 1 if bit else 205
        for p in range(698, 701):
            (self.directory / f"{p}.bin").write_bytes(self.frame)

    def read(self):
        return list(settled(self.directory, "\n".join(self.rows.values()), self.expected, self.finish))

    def test_only_full_redraws(self):
        self.assertEqual(self.read(), [bytes([102, 0])*160]*3)

    def test_still_running_or_no_longer_eligible(self):
        for fields in ["0 24424 0 0", "1 24424 0 0", "1 24936 1 0", "1 24936 0 1", "1 24937 0 0"]:
            self.rows[699] = f"699 055110 {fields}"
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.read()

    def test_changed_hidden_digits(self):
        self.rows[700] = "700 055111 1 24936 0 0"
        with self.assertRaisesRegex(ValueError, "unstable finish"):
            self.read()

    def test_missing_visit(self):
        del self.rows[699]
        with self.assertRaisesRegex(ValueError, "missing loop"):
            self.read()

    def test_last_picture_wrong(self):
        self.frame[SCORE + 7*WIDTH + 39] = 205
        (self.directory / "700.bin").write_bytes(self.frame)
        with self.assertRaisesRegex(ValueError, "wrong settled picture at 700"):
            self.read()


if __name__ == "__main__":
    unittest.main()
