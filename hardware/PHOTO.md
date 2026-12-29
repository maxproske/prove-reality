# The decimal point calibrates its own photograph

Give the computer 320 integers. Don't tell it the colours, camera
gain, black level, car, lane, time or whether the race has finished.
It can read the digits using two landmarks in the middle cell.
The decimal point is one. A speck of empty space is the other.

[PhotoAudit.checked](PhotoAudit.antt) gives the experiment on both
versions of the [same picture](RASTER.md). With the light and
detector conditions below, the reader recovers every position.
For a qualifying finish it reports the car's own time in hundredths,
at least 557. The reader itself is quite happy to report 551.

## Try it

Build [the usual binary](README.md). The input to `photo` is an
**already registered** 8 by 40 array, row by row, left to right.
Use decimal integers 0 through 65535 separated by whitespace.
Each row has eight positions each for tens, seconds, the decimal
point, tenths and hundredths. Optionally prefix the 2048 decimal
bytes of the cartridge to check the whole image.

    bazel-bin/dragster photo < measurements.txt
    { od -An -v -tu1 "$ROM"; cat measurements.txt; } | bazel-bin/dragster photo

Without a cartridge, the first command uses two calibration
positions and four samples per digit. A valid-looking number
can be wrong. The second command also checks **all 320 positions**
against the supplied font and the exact shape of the decimal point.
Require the full match message. A mismatch can still print a
tentative number as part of a refusal.

[The total reader](../src/photo.rt) implements
[the specification](../specs/Photograph.antt). It proves the numeric
result, the digit validity test and both directions of the whole
image comparison. [Text input and output](../src/plate.rt) sit
outside those contracts. The input is a set of measurements, not
a JPEG. Registration, linearization, background subtraction and
locating the strip in a larger image have to be done separately.

## Why three sevenths?

Each position supplies light $N$ in [photon equivalents](LIGHT.md).
Assume a shared unknown real offset $b$, a shared gain $g>0$ and
a detector reading $m$ satisfying

$$ b+0.973gN \le m \le b+1.027gN. $$

This budget includes integer rounding, spatial variation and any
unremoved light. A saturated reading may violate the budget. The
earlier receiver, beam and phosphor errors are additional. Together
they give [a four-percent bound](PhotoSignal.antt) relative to the
nominal signal for the actual mixer or receiver level. The proof
doesn't assume a stochastic error distribution.

* Take $p$ at row 0, column 16 and $i$ at row 5, column 19.
  The ball hardware fixes these as paper and ink respectively.
* Call the smaller reading $l$ and the larger $h$. Set the threshold
  to $(4l+3h)/7$. Call a sample ink if it is on the same side as
  $i$. [PhotoThreshold](PhotoThreshold.antt) proves strict separation
  in both directions. The implementation uses integer products.
* The offset cancels because the weights sum to seven. The positive
  gain cancels because it multiplies both sides by the same amount.

A midpoint fails. [PhotoBench](PhotoBench.antt) gives a local test.
Take paper 2434, ink 5403 and a second ink sample 3914. The midpoint
is 3918.5. It would call the second ink sample paper. All three
readings are within the specified tolerances. This is a test of
the bounds on the three samples considered independently. We haven't
claimed the particular triple occurs in a game.

[PhotoRule](PhotoRule.antt) proves a small optimality result. For a
weighted mean with nonnegative integer weights that must work on
the local error intervals, **seven is the smallest total weight**.
At seven the only choice is four parts dim to three parts bright.
Two pairs of reference readings from just one palette force this.
The result doesn't try to optimize nonlinear classifiers or use
correlations between positions.

## Can those premises all hold?

Yes. For any of the allowed light outputs, including every exposure
in the constructive [tube example](LIGHT.md), [PhotoRead.build](PhotoRead.antt)
supplies a simultaneous set of integer readings, with a fixed gain
and zero offset. Use $(z-52)^2$ where $z$ is the sampled signal.
They fit in 0 through 11881. This witnesses the tolerances. The
decoder gets only the integers and never sees $z$.

A shape match says what the strip depicts. It cannot tell a live
clock from a record, establish the origin of a photograph or
verify a physical camera. In particular, [both cars can show
5.51](replay/README.md) without either having finished.

## Test the reader

Run the [controls](replay/photograph.py) with an original local dump.
They use all five palettes, extreme readings, malformed inputs and
a one-sample change that fools the four-sample decoder. The optional
replay adds both lanes of a [cold run](replay/README.md).

    uv run --no-project python -B hardware/replay/photograph.py \
        --rom "$ROM" --flips -- bazel-bin/dragster
    uv run --no-project python -B hardware/replay/photograph.py \
        --rom "$ROM" --capture "$REPLAY_DIR" -- bazel-bin/dragster

The replay uses raw digital colour classes as detector readings.
It exercises the arithmetic and font comparison independently
of the light model. It isn't a physical photograph.
