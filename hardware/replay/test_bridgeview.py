"""The sky, the opening and the optical reader. No ROM or simulator required."""

from datetime import datetime, timedelta, timezone
from fractions import Fraction
from math import asin, degrees, dist, exp, fsum, hypot, pi
import unittest
from unittest.mock import patch

import bridge_photo as plate
from bridgeview import (AU, BLUE, C, DEC, DIAMETER, J2000, MIDNIGHT, RA, RANGE,
                        aperture, arrival, bearing, lag, minimum_pitch, of_date, pane,
                        project, site, sky)


class Bridgeview(unittest.TestCase):
    def test_date_and_direction(self):
        self.assertEqual(arrival(MIDNIGHT), datetime(2027, 9, 1, 11, tzinfo=timezone.utc))
        self.assertEqual(arrival(MIDNIGHT + timedelta(days=1)),
                         datetime(2027, 9, 2, 11, tzinfo=timezone.utc))
        self.assertEqual(arrival(arrival(MIDNIGHT)), datetime(2072, 8, 31, 17, tzinfo=timezone.utc))
        self.assertEqual(arrival(MIDNIGHT, 48), datetime(2030, 9, 1, 5, tzinfo=timezone.utc))
        self.assertAlmostEqual(of_date(J2000)[0], RA)
        self.assertAlmostEqual(of_date(J2000)[1], DEC)
        self.assertAlmostEqual(degrees(DEC), 77.533125)
        self.assertAlmostEqual(degrees(of_date(MIDNIGHT)[1]), 77.43702, places=4)
        example = sky(MIDNIGHT + timedelta(hours=20))
        self.assertAlmostEqual(degrees(asin(example[2])), 41.26, places=2)
        self.assertAlmostEqual(pane(example)[0], 302, delta=1)

    def test_all_minutes_and_aperture_extremes(self):
        # The proof covers the continuum. Sample an enclosing box at each minute.
        r = DIAMETER/(2*RANGE)
        for t in range(1440):
            e, n, u = sky(MIDNIGHT + timedelta(minutes=t))
            self.assertAlmostEqual(hypot(e, n, u), 1)
            self.assertTrue(abs(e) <= .225 and .575 <= n <= .885 and .478 <= u <= .822)
            x, top = pane((abs(e)+r, n-r, u+r), 100, 100)
            _, bottom = pane((0, n+r, u-r), 0, -100)
            self.assertTrue(x < 500 and 400 < bottom < top < 1550)
        with self.assertRaisesRegex(ValueError, "front"):
            pane((0, -1, 0))

    def test_decimal_point(self):
        dec = of_date(MIDNIGHT)[1]
        self.assertAlmostEqual(aperture(.8), 2451.39, places=2)
        for hour in (0, pi/2, pi, 3*pi/2):
            ray = bearing(hour, dec)
            pair = [project(ray, *site(19, row)) for row in (4, 5)]
            pitch = minimum_pitch(ray)
            self.assertAlmostEqual(pitch, dist(*pair))
            self.assertLess(aperture(pitch), DIAMETER)
            self.assertLess(aperture(pitch, BLUE), 3321)
            if hour == 0:
                self.assertGreater(aperture(pitch), 4180)
                self.assertGreater(pane(ray, up=100)[1], 1450)

    def test_path_difference(self):
        self.assertEqual(lag(0), 0)
        self.assertTrue(405.26 < lag() < 405.27)
        extra = lag()*C/AU
        self.assertAlmostEqual(extra*(2*RANGE+extra), (DIAMETER/2)**2, places=6)
        self.assertTrue(.05 < DIAMETER*AU/(2*C*(247*86400+lag())) < .051)

    def test_lambertian_fraction(self):
        # Independently integrate the centred source over rings of the pupil.
        # The off-axis term is odd and cancels on each ring.
        r = DIAMETER/(2*RANGE)
        for hour in (0, pi/2, pi):
            _, north, _ = bearing(hour, of_date(MIDNIGHT)[1])
            dr = r/100
            radial = [(j+.5)*dr for j in range(100)]
            fraction = north*fsum(2*x*dr/(1+x*x)**2 for x in radial)
            self.assertAlmostEqual(fraction, north*r*r/(1+r*r), delta=1e-16)
            self.assertTrue(3.2e-7 < fraction < 5.2e-7)


class Image(unittest.TestCase):
    def test_isolated_reader(self):
        # Add probabilities directly. For the infinite upper tail the ratio
        # after the threshold is at most 46/111.
        def probabilities(mean):
            p = exp(-mean)
            for k in range(111):
                yield p
                p *= mean/(k+1)
        self.assertLess(fsum(list(probabilities(215))[:110]), 2e-11)
        self.assertLess(list(probabilities(46))[110]/(1-46/111), 2e-11)

    def test_detector(self):
        own, dark, bright, bound = plate.budget()
        self.assertTrue(.608 < own < .610)
        self.assertTrue(dark < 12723 < plate.CUT < 15534 < bright)
        self.assertTrue(0 < bound < 7e-28)
        with patch.object(plate, "K", plate.K*4180/4300):
            with self.assertRaisesRegex(ValueError, "aperture"):
                plate.budget()
        with patch.object(plate, "STRAY", 20):
            with self.assertRaisesRegex(ValueError, "threshold"):
                plate.budget()

    def test_normalization(self):
        # Compare an independent radial integral to the Bessel series.
        for x in (Fraction(168, 100), Fraction(235, 100)):
            step = float(x)/(1000*plate.K)
            radii = [(i+.5)*step for i in range(1000)]
            energy = 2*pi*step*sum(r*plate.airy(r) for r in radii)
            self.assertAlmostEqual(energy, float(plate.energy_floor(x)), delta=2e-5)

    def test_blurred_images(self):
        dec = of_date(MIDNIGHT)[1]
        middle = 4*40 + 19
        for hour in (0, pi/2, pi):
            ray = bearing(hour, dec)
            coarse = plate.kernel(ray)
            weights = plate.kernel(ray, steps=2)
            self.assertLess(sum(abs(weights[k]-coarse[k]) for k in weights), .0002)
            for value in (0, 102):
                strip = bytearray([value])*320
                strip[middle] = 102-value
                counts = plate.image(weights, strip, plate.STRAY if value else 0)
                self.assertEqual(bytes(0 if m < plate.CUT/plate.SCANS else 102 for m in counts), strip)


if __name__ == "__main__":
    unittest.main()
