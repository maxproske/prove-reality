"""Control, relay and stopping checks using only synthetic data."""

from fractions import Fraction
import unittest

from coast import CHECKS, PAIR, SHORT
from held import counts, switch_clock, visible
from optics import bundle, fixed, glare, guide, lamps, prism, quantize, split
from twins import FIRST_FRAME, SCORE, WIDTH, PERIOD
from window import TABLE, measured, packet, rows


class Controls(unittest.TestCase):
    def test_levels(self):
        keys = PAIR.controls()
        self.assertEqual(len(keys), 1172)
        self.assertEqual([(i, v) for i, v in enumerate(keys) if i and v != keys[i-1]], [
            (8, 1), (17, 0), (40, 2), (179, 4), (195, 6), (205, 4),
            (253, 6), (255, 2), (1063, 0)])
        self.assertEqual(SHORT.controls(), keys[:624])
        for d in CHECKS.values():
            self.assertEqual(d.turns*334, int(d.stored))
            self.assertEqual(len(d.controls()), d.crossing+121)
            self.assertLessEqual(max(d.controls()), 6)

    def test_all_rows(self):
        proposed = rows(TABLE.read_text())
        self.assertEqual(proposed[295-175], (295, 1516343, 1038467, 4999))
        self.assertEqual(proposed[-1], (502, 2546596, 0, 4991))
        payload = packet(bytes(2048), proposed)
        self.assertEqual(len(payload), 2048+1172+328*9)
        self.assertEqual(payload[2048:3220], PAIR.controls())
        for i, row in enumerate(proposed):
            for j, value in enumerate(row[1:]):
                k = 3220 + 9*i + 3*j
                self.assertEqual(int.from_bytes(payload[k:k+3], "little"), value)

    def test_last_boundary(self):
        log = "boundary 502 2546596\nboundary 503 2551587\nboundary 623 3153985"
        self.assertEqual(measured(502, log), (502, 2546596, 0, 4991))
        for error in (log[:-1], log.replace("502", "501"), log+"\nboundary 502 0"):
            with self.assertRaises(ValueError):
                measured(502, error)

    def test_bad_table(self):
        text = TABLE.read_text()
        for error in ("", text.replace("502 2546596", "501 2546596"),
                      text.replace(" 0 4991", " -1 4991"), text.replace("4991", "6001")):
            with self.assertRaises(ValueError):
                rows(error)


class Light(unittest.TestCase):
    def test_guide(self):
        first = [k for k in range(320) if k % 40 < 8]
        plate = [10*k for k in range(320)]
        level = Fraction(sum(plate[k] for k in first), 64)
        for a in (0, Fraction(38, 100), Fraction(85, 100), 1):
            out = guide(plate, a)
            self.assertEqual(out, [a*level if k in first else v for k, v in enumerate(plate)])
            self.assertEqual(sum(out), sum(plate)-64*(1-a)*level)
        with self.assertRaises(ValueError):
            guide(plate, Fraction(101, 100))

    def test_bundles(self):
        # Arbitrary layout with the right counts. Neither a ROM nor a clock recording.
        indices = [k for k in range(320) if k % 40 >= 32]
        f = bytes(k in indices[:20] for k in range(320))
        g = bytes(k in indices[:11]+indices[20:32] for k in range(320))
        for size in (21, 30, 31):
            device = bundle(f, g, size)
            for gain in (Fraction(1), Fraction(101, 100)):
                plate = [gain*(258_520_000 if bit else 2_730_617_500) for bit in f]
                out = device.route(plate)
                changed = {k for k in range(320) if out[k] != plate[k]}
                self.assertEqual(len(changed), size)
                self.assertEqual(changed, device.cleared | device.donors | device.extra)
                self.assertLessEqual(max(out), max(plate))
                self.assertEqual(fixed(out, 614_000_000) == g, size != 30 or gain == 1)
                if size == 21:
                    self.assertEqual(sum(plate)-sum(out), Fraction(5, 4)*max(plate))
                else:
                    self.assertEqual(sum(plate), sum(out))
            uneven = [Fraction(1000*k+1, 3) for k in range(320)]
            waste = Fraction(5, 48)*sum(uneven[k] for k in device.donors) if size == 21 else 0
            self.assertEqual(sum(uneven)-sum(device.route(uneven)), waste)
        for x, y, size in ((g, f, 21), (f, f, 30), (f, g, 29), (f[1:], g, 31)):
            with self.assertRaises(ValueError):
                bundle(x, y, size)

    def test_prism(self):
        source = lamps(bytes([102])*320)
        for cell in (1, 3):
            plate = list(source)
            x, y, z = (8*cell+1+40*row for row in (0, 4, 5))
            plate[x], plate[y], plate[z] = 12, 2, 4
            for a, b in ((0, 1), (Fraction(1, 4), Fraction(3, 4))):
                after = prism(plate, cell, a, b)
                self.assertEqual(sum(after), sum(plate))
                self.assertEqual([after[k] for k in (x, y, z)], [2*a+4*b, 4*a+12*b, 12*a+2*b])
                self.assertEqual({k for k in range(320) if plate[k] != after[k]}, {x, y, z})

    def test_loss_across_entire_cell(self):
        after = prism([1000]*320, 3, Fraction(251, 1000), Fraction(251, 1000))
        self.assertEqual(after, [502 if i % 40 // 8 == 3 else 1000 for i in range(320)])

    def test_reflection(self):
        plate = lamps(bytes(320))
        out = list(glare(plate))
        self.assertGreater(min(x-y for x, y in zip(out, plate)), 0)
        self.assertEqual(out[3+40*3], out[4+40*4])
        self.assertEqual(fixed(out)[3+40*3], 0)
        # The field reaches the empty edge of the next cell. Its
        # first possible ink is one column further in.
        self.assertEqual(fixed(out)[8+40*3], 0)
        self.assertEqual(fixed(out)[9+40*3], 1)
        self.assertEqual(quantize(plate), [259]*320)

    def test_opposite_quadrants(self):
        plate = list(range(320))
        out = list(split(plate))
        self.assertEqual(out[0], 82)
        self.assertEqual(out[164], 82)
        self.assertEqual(out[8:40], plate[8:40])
        self.assertEqual(sum(out), sum(plate))

    def test_bad_input(self):
        for strip in (bytes(319), bytes([1])*320):
            with self.assertRaises(ValueError):
                lamps(strip)
        with self.assertRaises(ValueError):
            prism([1]*320, a=1, b=1)


class Switch(unittest.TestCase):
    def test_visible(self):
        data = bytearray(FIRST_FRAME+PERIOD)
        other = bytearray([1])*PERIOD
        for y in (105, 123, 202, 220):
            k = y*WIDTH+68
            data[FIRST_FRAME+k:FIRST_FRAME+k+8] = b"\x80"*8
            other[k:k+8] = b"\xff"*8
        visible(data, 176, other)
        other[k+7] = 1
        with self.assertRaisesRegex(ValueError, "picture mismatch"):
            visible(data, 176, other)
        other[k+7] = 255
        data[FIRST_FRAME+k+7] = 127
        with self.assertRaisesRegex(ValueError, "blanking"):
            visible(data, 176, other)
        data[FIRST_FRAME+k+7] = 128
        other[225*WIDTH+227] = 3
        with self.assertRaisesRegex(ValueError, "picture mismatch"):
            visible(data, 176, other)

    def test_timing(self):
        events = ["top 295 020374 0 2208 0 0 ins 1 tick 10", "line 295 tick 10 distance 18592"]
        for p in range(493, 624):
            car = "054776 0 24772" if p < 503 else "055110 1 24832"
            events.append(f"top {p} {car} 0 0 ins {p} tick {p*10}")
        events.append("total 6230 active 6000 waits 230 ins 623 frames 623 time 055110 distance 24832 dq 0")
        text = "\n".join(events)
        self.assertEqual(counts(text, SHORT)[1], (1, 501, 1, 120))
        for error in (text.replace("18592", "18591"), text.replace("top 502", "top 501"),
                      text.replace("24772", "24773"), text.replace("ins 623", "ins 622"),
                      text.replace("tick 5010", "tick 5000"), text.replace("waits 230", "waits 229"),
                      text.replace("time 055110", "time 055111"), "\n".join(events[:-1]),
                      "\n".join(events[:-1] + ["stop 6230 6000 623 0 623 230 0 0"])):
            with self.assertRaises(ValueError):
                counts(error, SHORT)

    def test_raw_blanking(self):
        buf = bytearray(FIRST_FRAME + PERIOD)
        for y in range(8):
            i = FIRST_FRAME + SCORE + y*WIDTH
            buf[i-83:i-15] = b"\x80"*68
            buf[i:i+40] = bytes([y])*40
        self.assertEqual(switch_clock(buf, 176), bytes(y for y in range(8) for _ in range(40)))
        buf[i-15] = 128
        with self.assertRaisesRegex(ValueError, "blanking"):
            switch_clock(buf, 176)


if __name__ == "__main__":
    unittest.main()
