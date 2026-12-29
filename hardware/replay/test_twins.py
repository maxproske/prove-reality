"""Checks for the crop comparison using plain synthetic bars, without a cartridge."""

import contextlib
import io
import unittest

from twins import PERIOD, SCORE, WIDTH, changes, extended


class Crop(unittest.TestCase):
    def setUp(self):
        self.a = bytearray([1]) * PERIOD
        self.b = self.a.copy()
        # Six rows start at column 65. Put another 33 changes to the right.
        self.first = SCORE + 64 + WIDTH
        for i in range(6):
            self.b[self.first + WIDTH*i] = 0
        for j in range(33):
            self.b[SCORE + 65 + j%7 + WIDTH*(j//7)] = 0

    def compare(self):
        left = bytes(2*v + 1 for v in self.a)
        right = bytes(2*v + 1 for v in self.b)
        with contextlib.redirect_stdout(io.StringIO()) as report:
            extended(505, self.a, self.b, left, right)
        return report.getvalue()

    def test_cropped(self):
        self.assertEqual(len(changes(self.a, self.b)), 39)
        self.assertIn("first 64 columns match", self.compare())

    def test_different_column_same_count(self):
        self.b[self.first] = 1
        self.b[self.first - 1] = 0
        with self.assertRaisesRegex(ValueError, "distinguishing column"):
            self.compare()

    def test_one_row_later(self):
        self.b[self.first] = 1
        self.b[self.first + 6*WIDTH] = 0
        with self.assertRaisesRegex(ValueError, "distinguishing column"):
            self.compare()

    def test_reversed(self):
        self.a, self.b = self.b, self.a
        with self.assertRaisesRegex(ValueError, "polarity"):
            self.compare()

    def test_invalid_reference(self):
        left = bytearray([3]) * PERIOD
        right = bytes(2*v + 1 for v in self.b)
        for code in (2, 1):
            with self.subTest(code=code), self.assertRaisesRegex(ValueError, "indicator mismatch"):
                left[SCORE + 63] = code
                extended(505, self.a, self.b, left, right)

    def test_length(self):
        with self.assertRaisesRegex(ValueError, "incomplete"):
            changes(self.a, self.b[:-1])


if __name__ == "__main__":
    unittest.main()
