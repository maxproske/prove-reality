"""Mutation tests on the aggregate report. No switch capture or cartridge needed."""

from pathlib import Path
import unittest

from mix import measure


# The two clock marks and the fourteen occupied bins of the pinned replay.
OBSERVATIONS = """event 175 3659871 8d 01 00
event 507 10270741 ba 60 61
mixer samples 61745842 writes 256 256 both 11350417 changes 15614
mixer level 0 intervals 8769736
mixer level 4 intervals 10694392
mixer level 5 intervals 87339
mixer level 6 intervals 72269
mixer level 7 intervals 70923
mixer level 8 intervals 1301952
mixer level 9 intervals 193203
mixer level 10 intervals 267853
mixer level 11 intervals 521656
mixer level 12 intervals 7816176
mixer level 13 intervals 216592
mixer level 14 intervals 180592
mixer level 15 intervals 550648
mixer level 16 intervals 8921889""".splitlines()
PROOF = (Path(__file__).resolve().parents[1] / "SoundFilm.antt").read_text()


class Mixer(unittest.TestCase):
    def test_match(self):
        counts, low, high = measure(OBSERVATIONS, PROOF)
        self.assertEqual((len(counts), max(counts), sum(counts.values())), (14, 16, 39665220))
        self.assertLess(low, high)

    def test_each_line_needed_once(self):
        for i, line in enumerate(OBSERVATIONS):
            with self.subTest(i=i):
                with self.assertRaises(ValueError):
                    measure(OBSERVATIONS[:i] + OBSERVATIONS[i + 1:], PROOF)
                with self.assertRaises(ValueError):
                    measure(OBSERVATIONS + [line], PROOF)

    def test_altered(self):
        for old, new in (
            ("11350417", "11350418"),
            ("15614", "15613"),
            ("level 16", "level 31"),
            ("level 0", "level 1"),
            ("level 11", "level -1"),
            ("intervals 72269", "intervals 72268"),
            ("10270741", "10270742"),
        ):
            lines = [s.replace(old, new) for s in OBSERVATIONS]
            with self.subTest(old=old), self.assertRaises(ValueError):
                measure(lines, PROOF)
        with self.assertRaises(ValueError):
            measure(OBSERVATIONS[1:2] + OBSERVATIONS[:1] + OBSERVATIONS[2:], PROOF)

    def test_same_duration(self):
        moved = [s.replace("8921889", "8921890").replace("8769736", "8769735") for s in OBSERVATIONS]
        with self.assertRaisesRegex(ValueError, "different histogram"):
            measure(moved, PROOF)
        for witness in ("8769736", "8921889", "39665220"):
            with self.assertRaisesRegex(ValueError, "different histogram"):
                measure(OBSERVATIONS, PROOF.replace(witness, "0"))


if __name__ == "__main__":
    unittest.main()
