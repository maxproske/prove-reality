"""Approximate a 1982 sight line and a reception date in the source frame.

The receiver is at a chosen range, on a fixed ray six arcminutes south of
Gamma Cephei in J2000 coordinates. This is not a stellar ephemeris.
Distances on the panel are in mm, solar system lengths in AU, angles in radians.
"""

from datetime import datetime, timedelta, timezone
from itertools import combinations
from math import asin, atan2, cos, degrees, hypot, pi, radians, sin


AU = 149_597_870_700
C = 299_792_458
YEAR = 365.25 * 86400
DISTANCE_LY = 45
FLIGHT = DISTANCE_LY * YEAR
RANGE = C * FLIGHT / AU
DIAMETER = 4300
YELLOW = 565e-6
BLUE = 440e-6
RAYLEIGH = 3.831705970207515 / pi

LAT = radians(41.7402851)
LON = radians(-87.8066456)
RA = radians(15 * (23 + 39/60 + 20.59/3600))
DEC = radians(77 + 37/60 + 59.25/3600 - 6/60)
J2000 = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
MIDNIGHT = datetime(1982, 9, 1, tzinfo=timezone(timedelta(hours=-5)))
WINTER = timezone(timedelta(hours=-6))


def of_date(when):
    """IAU 1976 precession from J2000. Ignore nutation, refraction and aberration."""
    t = (when - J2000).total_seconds() / (100*YEAR)
    arcsec = radians(t/3600)
    zeta = arcsec * (2306.2181 + t*(0.30188 + t*0.017998))
    z = arcsec * (2306.2181 + t*(1.09468 + t*0.018203))
    theta = arcsec * (2004.3109 - t*(0.42665 + t*0.041833))
    x = cos(DEC)*cos(RA+zeta)
    y = cos(DEC)*sin(RA+zeta)
    return ((atan2(y, x*cos(theta) - sin(DEC)*sin(theta)) + z) % (2*pi),
            asin(x*sin(theta) + sin(DEC)*cos(theta)))


def bearing(hour, dec):
    """Unit ray in local east, north, up coordinates. Hour angle increases westward."""
    a = cos(dec)*cos(hour)
    return (-cos(dec)*sin(hour), cos(LAT)*sin(dec) - sin(LAT)*a, sin(LAT)*sin(dec) + cos(LAT)*a)


def sky(when):
    ra, dec = of_date(when)
    days = (when - J2000).total_seconds()/86400
    gmst = radians(15*((18.697375 + 24.065709824279*days) % 24))
    return bearing(gmst + LON - ra, dec)


def pane(ray, east=0, up=0):
    """Intersection with the wall 1 m north of the TV, relative to screen centre."""
    e, n, u = ray
    if n <= 0:
        raise ValueError("no direct view of the front")
    return east + 1000*e/n, up + 1000*u/n


def project(ray, x, y):
    """Orthographic image with the projected scan direction as its horizontal."""
    e, n, u = ray
    h = hypot(n, u)
    return h*x - e*u*y/h, n*y/h


def site(column, row):
    # BeamWindow.X and Y 50 ns into each 100 ns exposure, relative to site 0.
    return 1.5*column, -0.8*(row + column/228)


def centres(ray):
    return [project(ray, *site(x, y)) for y in range(8) for x in range(40)]


def minimum_pitch(ray):
    return min(hypot(x-a, y-b) for (x, y), (a, b) in combinations(centres(ray), 2))


def aperture(pitch, wavelength=YELLOW):
    return RAYLEIGH*wavelength*RANGE/pitch


def lag(diameter=DIAMETER):
    r = diameter/2
    # Rationalise the difference of two very large, nearly equal lengths.
    return r*r*AU / (C*(hypot(RANGE, r) + RANGE))


def arrival(when, years=DISTANCE_LY):
    # Constant-length civil days. No prediction of leap seconds or orbital position.
    return when.astimezone(timezone.utc) + timedelta(seconds=years*YEAR)


def calendar():
    end = MIDNIGHT + timedelta(days=1)
    print(f"Listed local date at centre    {arrival(MIDNIGHT)} to {arrival(end)}")
    print(f"Immediate light-speed return   {arrival(arrival(MIDNIGHT))} to {arrival(arrival(end))}")
    for first, distance in ((1982, DISTANCE_LY), (1980, 48)):
        start = arrival(datetime(first, 1, 1, tzinfo=WINTER), distance)
        stop = arrival(datetime(1983, 1, 1, tzinfo=WINTER), distance)
        span = "1982" if first == 1982 else f"{first}–1982"
        print(f"Search {span} at {distance} ly    {start} to {stop} "
              f"({DIAMETER*distance/DISTANCE_LY:,.1f} AU across at the same angular size)")


def main():
    print(f"Range {RANGE:,.1f} AU. Receiver centre {degrees(RA):.6f}°, {degrees(DEC):+.6f}° J2000.")
    calendar()
    print(f"{DIAMETER} AU diameter, {DIAMETER*AU/1e12:.1f} billion km. "
          f"Flat rim lag {lag():.3f} s. Centre to rim {DIAMETER*AU/(2*C*86400):.3f} light days.")
    print(f"One extra light day at the same angular size costs {DIAMETER*AU/1000/(FLIGHT/86400):,.0f} km.")
    ra, dec = of_date(MIDNIGHT)
    print(f"Mean of date {degrees(ra):.5f}°, {degrees(dec):+.5f}°. "
          f"Face-on 565/440 nm thresholds {aperture(.8):.2f}/{aperture(.8, BLUE):.2f} AU.")
    for label, v in (("Low", bearing(pi, dec)), ("20:00 CDT example", sky(MIDNIGHT + timedelta(hours=20))),
                     ("High", bearing(0, dec))):
        pitch = minimum_pitch(v)
        e, n, u = v
        x, y = pane(v)
        print(f"{label}    altitude {degrees(asin(u)):.2f}°, east of north {degrees(atan2(e,n)):+.2f}°, "
              f"wall ({x:+.0f}, {y:+.0f}) mm, pitch {pitch:.4f} mm, 565 nm {aperture(pitch):.2f} AU.")


if __name__ == "__main__":
    main()
