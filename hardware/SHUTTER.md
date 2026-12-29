# Can I photograph a seven as a one?

Suppose I point a camera at the screen and keep trying different
shutter speeds until I get the time I want. I can even rotate the
camera so its shutter chases the scanning beam.

**I can lose the seven. I can't get a good one.** In the model
below this works for *any* starting phase, exposure time or roll
angle. I can change film polarity, clip the highlights, get both
calibration spots wrong or use a threshold with no connection to
the one in [the photograph proof](PHOTO.md). Six patches of empty
space still give me away.

The result concerns a **single pass** of the beam. It excludes a
fully matching last digit of 1 when the score ends in 7. It says
nothing about whether a human might squint at a bad picture and
read it wrong. In fact, [one error](GLYPHS.md) can fool the fast
reader.

## Why look at the holes?

[The font check](../specs/Lettering.antt) picks six positions
on six different scanlines in the final digit. Read them in
scan order. Both coordinates start at zero within that digit.

| Row | Column | On a 7 | Required on a 1 |
| ---: | ---: | :---: | :---: |
| 1 | 5 | paper | paper |
| 2 | 4 | paper | ink |
| 3 | 3 | paper | ink |
| 5 | 5 | paper | paper |
| 6 | 5 | paper | paper |
| 7 | 5 | paper | ink |

All six flashes start out with the same power profile. If ink
means more light, positions three through six need a bright
flash, two darker ones, then another bright flash. If ink means
less light, positions one through four need exactly that.

Now consider four such exposures in time order, with the motion
of the shutter already taken into account. Of the two middle
flashes at least one must be entirely on one side of the opening.

* If the first middle flash is over before the opening, the first
  outer flash has faded **at least as much**. It can't look brighter.
* Otherwise the second middle flash starts after the opening.
  The last flash has **at most as long** to shine before the closing
  edge. It can't look brighter either.

This argument needs two middle flashes. If the shutter opens
during a flash we make no monotonicity assumption about that cut.

[ShutterCurve](ShutterCurve.antt) proves the two comparisons for
a single impact. [ShutterPass](ShutterPass.antt) integrates them
against the incident power, with the electron flight delay allowed
to vary during each pulse. [ShutterOrder](ShutterOrder.antt)
combines both phosphor components. The 100 ns gate plus the
3–5 ns flight envelope make 102 ns of separation sufficient.
[ShutterMask](ShutterMask.antt) excludes the required pattern.
[ShutterAcross](ShutterAcross.antt) connects this argument to
the terminal levels and the executable's full image check.

## Put a 1982 camera on it

Nikon gives [3.6 ms for the shutter travel and March 1982 for
the release of the FM2](https://imaging.nikon.com/imaging/information/chronicle/history-f3/).
Its fastest setting was 1/4000 s. The [vertical blades cross the
24 mm side of the frame](https://imaging.nikon.com/imaging/information/chronicle/rhnc11shut2-e/).
Take a straight curtain moving at constant speed and photograph
a 240 mm wide face at 1:10. The curtain takes 15 µs to cross
the image of a millimetre of glass, even at that fastest setting.
The exposure time at one point is a separate number.

[ShutterRoll](ShutterRoll.antt) uses the scan positions on the
[model tube](BEAM.md), including the slight downward slope along
a scanline. The height changes by about
3.5 µm per column. This matters when the shutter follows the beam.

For a position $(x,y)$ in millimetres relative to a reference
near the centre of the strip, the opening time in ns is

$$ L(x,y) = t_0 + a x + b y + e(x,y). $$

Both $a$ and $b$ can range independently from −20,000 to 20,000.
This includes the 15,000 ns/mm example at every roll angle, in
either direction. The error $e$ can vary by position up to ±8 µs.
The closing time is $L+w$ with the same nonnegative width $w$
everywhere. These are times referred back to the glass, so constant
light travel time merely changes the phase.

The six positions move sideways by at most one column per line
of advance. Even with all the leeway above, the shutter cannot
reverse their order or put two of their impact intervals astride
the opening. [There is a separate test on one line](ShutterStrip.antt)
for horizontal sweeps that can be much faster still. At the six
ink positions in that test, the opening advances by at most 177 ns
per column or at least 382 ns per column. Those two cases leave
a gap around the 279.365 ns colour clock. The six-line test
covers that gap for the camera above.

## What should I set the dial to?

These are sufficient timings for **one chosen pass**, with time
zero at the centre of its first sample. Opening times in the
table specify $t_0$, before the local corrections.

| Exposure | Reference opening | Checked result |
| --- | ---: | --- |
| 1/500 s | −651.05 µs | All 320 positions, any roll |
| 1/1000 s | −125 µs | All 320 positions if the horizontal gradient is at most 2 µs/mm in magnitude |
| 1/4000 s | Any | Can't be open for the actual impacts on both the first and last rows of any one column |

The first two settings catch at least 99.99% of each component
under [the light model](LIGHT.md). [ShutterSpeed](ShutterSpeed.antt)
puts the minimum time to overlap both impact intervals at
**317.764 µs**. Light from earlier impacts can still be visible
after this. Missing the impact doesn't imply a black photograph.

[ShutterFilm](ShutterFilm.antt) constructs a working one-bit
detector on a covered exposure. [PhotoPack](PhotoPack.antt)
produces the finite row-major list. All 320 entries are 0 or 1
and the full comparison accepts it.

## What I'd still have to measure

[ShutterReport.checked](ShutterReport.antt) attaches both
experiments to the same history and qualifying score. Run
[the normal checks](README.md) and [the glyph check](GLYPHS.md)
on the supplied cartridge. The negative result uses the direct
terminal signal and a specified gun with identical power profiles
for repeated colours. The film must preserve the order of the
six light amounts, or reverse it consistently. Quantization and
saturation are fine. Separate gain changes needn't be.

I treat the selected patches as resolved, each with a single
opening interval. The model doesn't cover defocus, camera motion,
grain, light spilling between positions, an oblique view of the
glass, a second visit of the beam, leftover light from another
frame or a change in the score during the exposure. The geometry
and timing above specify a testable design. I haven’t measured a
particular FM2 or CRT.
