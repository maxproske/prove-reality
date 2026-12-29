# Can we read the picture from 45 light years away?

[The observing plan](../BRIDGEVIEW.md) asks for the light that
left a finished race. There are three different checks here.
Rattle checks the geometry and an ideal counter. A separate
optical calculation lets neighbouring positions interfere with
the reading. A replay tests the reconstruction on known races.
None is an observation of a historical TV.

## Run the numbers

These commands run from the project root and need only the Python
standard library.

    uv run --no-project python -B hardware/replay/bridgeview.py
    uv run --no-project python -B hardware/replay/bridge_photo.py
    uv run --no-project python -B -m unittest discover -s hardware/replay

[The sky calculation](bridgeview.py) precesses the chosen
[J2000 direction](https://pure.au.dk/ws/files/428995730/ek_thesis.pdf#page=158)
to 1982 using the [IAU 1976 angles](https://github.com/liberfa/erfa/blob/master/src/prec76.c).
It uses the US Naval Observatory's approximations for
[sidereal time](https://aa.usno.navy.mil/faq/GAST) and
[local coordinates](https://aa.usno.navy.mil/faq/alt_az).
It's adequate for choosing a window. It omits aberration,
nutation, refraction and the difference between UT1 and UTC.
The time conversion uses constant-length days.

## What the checker knows

[BridgeReport.checked](../BridgeReport.antt) consumes the
[existing finish result](../SkyFinish.antt) and the
[light from the CRT](../GlowReport.antt). No new fact about
how the Atari works is assumed. The historical details and
the conversion from astronomical coordinates to these intervals
are outside Rattle.

* [BridgeSky](../BridgeSky.antt) takes sine and cosine pairs for
  latitude and declination. The stated location and direction
  fit the intervals. For every hour angle the east, north and up
  components of the unit ray satisfy $|e|\le 0.225$, $0.575\le n\le 0.885$
  and $0.478\le u\le 0.822$. The file also gives a rational example
  at upper transit.
* [BridgeWindow](../BridgeWindow.antt) intersects the ray from
  each panel point to each collector element with the wall.
  For a ray $r$ starting at $(x,0,y)$ in mm, the intersection
  has coordinates $x+1000r_e/r_n$ and $y+1000r_u/r_n$.
* [BridgeProjection](../BridgeProjection.antt) keeps each point's
  slant range. Multiply a point by the reference distance divided
  by its own range. Each coordinate changes by at most a millionth
  of a millimetre. Project the difference perpendicular to the
  sight line. At least the fraction $n$ of its length survives.
* [BridgeLens](../BridgeLens.antt) therefore has at least
  $0.575 \times 0.799998$ mm to work with. For projected separation $s$,
  range $d$, wavelength $\lambda$ and diameter $D$, the
  [existing diffraction calculation](../DIFFRACTION.md) tests
  $Ds \ge (x_0/\pi)\lambda d$, where $x_0/\pi$ is about 1.2196698912665.
  The lower bound on diameter uses a real pair of neighbours
  on the decimal point when $e=0$ and $n\le 0.586$. The Python
  calculation separately compares all 51,040 pairs in the
  orthographic approximation at each example angle.
* [BridgeDelay](../BridgeDelay.antt) uses radius $R=D/2$. The
  extra travel time to the rim for a central flash at a flat
  disk is $R^2/[c(\sqrt{d^2+R^2}+d)]$, between 405.26 and 405.27 s.
  This is before any delay for transmission between elements.

### If the light can be counted separately

Use the [Lambertian emission model](../PUPIL.md). For a vector
$r$ from the screen to an element, $v$ the central unit ray and
the disk perpendicular to $v$, the fraction intercepted is the
area average of $R^2 r_n (v\cdot r)/|r|^4$. The two angular factors
come from the two projected areas. [BridgeFlux](../BridgeFlux.antt)
bounds this expression at every element and every source point.
Any order-preserving average that fixes constants stays between
$3.2 \times 10^{-7}$ and $5.2 \times 10^{-7}$.

Take the [direct bright-paper palette](../FibreRead.antt), half
to three fifths of the emitted photon equivalents in the 565 nm
channel, 50% efficiency and at most five additional expected
counts per position. With individual registration, bright paper
gives at least 215 expected counts and dark ink at most 46.
Read ink below 110 counts. [BridgeCounts](../BridgeCounts.antt)
bounds each Poisson error by $2 \times 10^{-11}$. A union bound gives
at most $7.68 \times 10^{-7}$ for any error in 320 positions over
120 qualifying redraws. This assumes optical isolation. Resolving
two peaks alone doesn't give it.

## What happens when light spills across the picture?

This part is a **separate calculation** in [bridge_photo.py](bridge_photo.py).
Use a uniform circular pupil, incoherent light, perfect focus and
the same moving spot profile at every position. Register the scan
in each picture before adding counts. Work in projected millimetres
at the TV, with the horizontal axis along the projected scan.

Give each position a rectangle 1.20 mm wide and 0.45 mm high.
Write $h=\sqrt{1-e^2}$. A panel offset $(x,y)$ projects to
$(hx-euy/h,ny/h)$. There are 40 columns and eight rows. One
column steps 1.5 mm right and 0.8/228 mm down. One row steps
0.8 mm down.

The rectangles are disjoint. Two or more rows apart, their
vertical separation exceeds 0.84 mm even after the full sideways
scan. For neighbouring rows in one column it's at least 0.46 mm.
Within one row step and in different columns, $h>0.974$ and the
horizontal separation exceeds 1.28 mm.

During the 100 ns gate the [nominal beam](../BeamWindow.antt)
sweeps 0.537 mm horizontally and less than 0.0013 mm vertically.
Allow another 0.020 mm radius around its path. This is a tighter
spot assumption than the general CRT proof. Around each emission a
rectangle of half-width 0.30 mm and half-height 0.20 mm still fits.
It contains a circle of radius 0.20 mm. Half the angles, those
closer to horizontal, reach at least 0.28 mm.

For an ideal Airy image the [fraction of light](https://www.kathycreath.com/resources/pubs/1992_JCW_KC_ApplOptEng_aberrations.pdf#page=6)
inside radius $r$ is $E(x)=1-J_0(x)^2-J_1(x)^2$ with
$x=\pi Dr/(\lambda d)$. The two radii
give arguments above 1.68 and 2.35. Bracket the
[Bessel series](https://dlmf.nist.gov/10.2.E2) by consecutive
partial sums using fractions. Half the sum of these two energies
exceeds **0.608**. Keep only 60% for the estimate.

Here is the useful trick. Fix a detector. Instead of moving a
single spot to each neighbouring position, move the detector
the opposite way. Those translated rectangles are all disjoint
and the central one already has 60% of the light. **All the
neighbours together can use at most the remaining 40%**, even if
every one is bright. This needs a common response translated from
site to site. It doesn't assume independent errors between sites.

Calibrate the net signal to $8 \times 10^{-8}$ detected counts per
emitted photon equivalent before spatial mixing. That's the lower
collection fraction times a half for colour and a half for
efficiency. Assume a common throughput across the strip. Use the
[direct light intervals](../FibreRead.antt), and allow five
extra background counts in expectation at each site per scan.
Now add **120 identical, fully stopped redraws**. Even with
the worst neighbouring colours, dark means are at most 12,722.88
and bright means at least 15,534.72. Split at 14,100. For Poisson
totals of mean $m$ the relevant tail at $t$ is bounded by
$\exp(t-m+t\log(m/t))$. Taking the worse bound times 320 gives
less than $7 \times 10^{-28}$ for a wrong decision anywhere in this
one stacked image.

That's a shot-noise estimate conditional on the model. It
doesn't price the chances of finding the screen. An ordinary
TV may have wider spots, glare, reflections, a different spectrum
or other bright objects in view. The calculation assumes a clear
path and exact correction for motion and [atmospheric distortion](https://www.hq.eso.org/public/teles-instr/technology/adaptive_optics/).
It gives no way to measure that distortion from this signal.

## Try seven races

Use the [pinned chip sources and tools](README.md#reproduce-it)
and a local cartridge. Set `OUT` to a fresh directory. The first
command builds the local simulators there. The second uses them
for the original timing tape and reads the six saved races.
Replace `bazel-bin/dragster` with the [built checker](../../PROOF.md#running-it)
if needed.

    uv run --no-project python -B hardware/replay/held.py \
        --rom "$ROM" --cpu "$CPU" --tia "$TIA" --gopher "$GOPHER" \
        --out "$OUT" line control six twenty-five fifty-five seventy-five
    uv run --no-project python -B hardware/replay/bridge_photo.py \
        --rom "$ROM" --captures "$OUT" --drive classic --drive line \
        --drive control --drive six --drive twenty-five --drive fifty-five \
        --drive seventy-five -- bazel-bin/dragster

The numerical replay integrates the Airy intensity over each
rectangle and a uniformly moving point at upper transit.
It uses the [angular integral for the Bessel function](https://dlmf.nist.gov/10.9.E2)
independently of the series above. About **74.8%** lands in its
own rectangle. This replay uses expected counts with both zero
and five background counts per site. It passes the resulting
two-level image to the [verified reader](../PHOTO.md). Only the
score strip supplies light to this simulation.

On the original tape the two chip simulations and Gopher2600
agree on all 193 complete stopped redraws. We send one of each
identical set through the optics. Pictures 505 and 506 also go
through separately to test the tempting early readings. On the
[six held-control drives](SPEED.md) all 120 redraws per finish
are checked first. The recovered finishes are 5.51 with a deliberate
memory upset, and 14.66, 6.51, 25.51, 55.51 and 75.51 without one.
The reconstruction uses no digit edits.
