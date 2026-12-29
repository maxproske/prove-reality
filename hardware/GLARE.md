# The slowest way to set a world record

**Take 75.51 seconds.** The car is stopped and the last four characters
on the TV already say **5.51**. The only problem is a seven on the
left. A well-placed reflection can wash it out.

All five cells have to be present. That includes the newly blank tens
cell and the complete decimal point. A cropped photograph would fail.
The light can stay on from power-up. It never needs to know when
the race ends.

## Why so slow?

On this palette the ink is dark. With the detector settings fixed,
extra light can erase a stroke. It cannot write one. The original
cartridge font has a wonderfully inconvenient property. Every glyph
other than a five lacks some ink needed for a five. The same holds
for a one. So the last three digits must already be correct.

The original [clock proof](../proofs/Clock.antt) requires a multiple
of 0.0334 s, at least 5.5778 s, with two hidden decimal places.
[PriceClock.suffix](PriceClock.antt) leaves only three possibilities.

| Game turns | Frozen game clock | Picture | Dark positions to wash out |
| ---: | ---: | ---: | ---: |
| 764 | 25.5176 | 25.51 | 25 |
| 1,662 | 55.5108 | 55.51 | 27 |
| 2,261 | 75.5174 | 75.51 | 20 |

[PriceGlare.minimum](PriceGlare.antt) proves that 20 is the fewest
changed decisions in this class. If you're willing to darken some
spots too, [PriceClock.floor](PriceClock.antt) lowers the price to
**nine**. Only 5.6112 and 6.5130 tie. Starting at the original
minimum, [5.5778 costs 21](GLYPHS.md). All these bills count binary
sample positions at fixed registration. They say nothing about the
number of phosphor grains or the price of the parts.

## One light

Use a [generalized Lambertian emitter](https://iopscience.iop.org/article/10.1088/2515-7647/aaf74a)
of order 17, facing a parallel plane 10 mm away. The angular
intensity contributes 17 powers of cosine, incidence one more,
and distance two more. In millimetres from the axis the added
signal per sample in one exposure is

    w × (100 / (100 + r²))¹⁰.

Here w is the collected on-axis signal in equivalent photons.
The [proof](GlareCone.antt) allows 21 to 22 billion. Those units
refer to the [model exposure](LIGHT.md), not the total output of
a lamp. A real setup would need to arrange that field on the
image plane, for instance through a combiner, without obstructing
the TV. Source size, scattering, spectral response, reflections off
the room and absolute optical efficiency remain engineering inputs.

Aim at the middle of the tens cell. [GlareSpot](GlareSpot.antt)
allows ±0.1 mm in each direction, plus the full uncertainty within
each of the 320 [beam footprints](BeamScan.antt). The same smooth
field illuminates all positions. There is no stencil. The outermost
columns of the offending digit are already paper. The next five
starts far enough away to stay dark.

Two quite different readers agree for **all three** slow times.

* [GlareRead](GlareRead.antt) permits a separate threshold anywhere
  from 614 to 646 million equivalent photons at every site. This is
  also the reader used for the lower bound.
* [GlarePhoto](GlarePhoto.antt) recalibrates from the illuminated
  decimal cell. The full [photo checker](PHOTO.md) still gets the
  entire mask, with unknown common pedestal, positive gain and up
  to 2.7% independent signal error including quantization. Counts
  must fit the instrument without clipping.

[CheapScreen.checked](CheapScreen.antt) takes the existing
transistor-to-TV result through both the direct and filtered
receivers, conditional on a recorded finish and the bright-paper
palette (156 for paper, 84 for ink). Each qualifying repeat of that
stopped display is covered. A saturated sensor or a person noticing
a conspicuously bright patch is a different experiment. This does
not establish the probability of an accidental reflection.

## Turn the lamp off

There's another reason to pick 75.51. Copy the tens digit into
two paths. Leave one registered. In the other, exchange opposite
quadrants, so row and column both advance by four modulo eight.
Combine them. On the original seven **no pair has two dark ends**.
Every dark position gets a share of bright paper. No other cell
moves. The same trick fails on the leading two and five.

[SplitLight](SplitLight.antt) accounts for the light in each pair.
[SplitFilm](SplitFilm.antt) allows each path to transmit at least
a quarter of the input with the sum at most one. Even two quarters
suffice for the fixed detector. The camera guarantee above belongs
to the lamp experiment. For the passive relay we test the camera
at equal halves on a nominal exposure.

## Check the font

Supply the original cartridge to the [proved checker](../src/lettering.rt).

    for check in glyphs prices; do
        od -An -v -tu1 "$ROM" | bazel-bin/dragster "$check"
    done

Require `glyphs: proved` and `prices: proved`. The [specification](../specs/Lettering.antt)
tests every ordered digit pair including the blank, directional
stroke costs, the empty edge columns and the opposite-quadrant
condition. The two checks supplement the full `screen` run.

## One piece of glass

Even the quadrant pattern can go. Put an optical mixer over the
entire tens cell. Leave the other 256 positions alone. A
[light mixing rod](https://www.politesi.polimi.it/bitstream/10589/177845/1/PhD%20Thesis_Calisesi.pdf#page=102)
illustrates the idea of spreading an uneven input over an exit
face. Here is the specification the imagined device has to meet.

Measure the mean light entering the 64 positions. Measure the
*dimmest* output position against that mean. Keep the total light
at or below the input total. [LightSpotGuide](LightSpotGuide.antt)
allows any spatial variation meeting those tests.

| Stopped display | Dimmest output for fixed reader | Dimmest output for direct camera |
| --- | ---: | ---: |
| 25.51, 55.51 or 75.51 | 45% | 85% |
| 75.51 alone | 38% | 74% |

The seven is the easiest because 44 of its 64 sites are already
bright. With perfect mixing every site gets the mean. The register
holds 75.5174 the whole time while both readers see a blank followed
by **5.51**. [LightSpotReport.checked](LightSpotReport.antt) uses
the existing recorded finish. [The replay](HUMAN.md#check-the-runs)
checks all three drives at the listed settings. The percentages are
sufficient specifications for the model. We have no measurement
of a particular rod in front of a CRT.
