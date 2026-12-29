# How much light comes out of the decimal point?

Between **1.55 and 7.01 billion photon equivalents** for a nominal
dot. The smaller number belongs to a dot *darker* than the paper.
The six positions next door can put out more than 16 billion.

These are conditional predictions for [one example tube](BEAM.md).
We're counting the light contributed by the chosen 100 ns of beam
current at each position and emerging through the glass in **all**
forward directions during one exposure. We're still on the television
side of the living room.

## The calculation

Use the [same current and incident energy](ELECTRONS.md) as before.
Split one percent of the energy equally between two components of
visible light. The fraction is an explicit design choice. Approximate
each component by a single wavelength and a single exponential.
For scale I used the P4 row of the
[1974 Toshiba CRT manual](https://frank.pocnet.net/other/Toshiba/Toshiba_CathodeRayTubes%281974%29.pdf#page=4).

| Component | Wavelength | Time to 10% | Time to 0.01% |
| --- | ---: | ---: | ---: |
| Blue | 440 nm | 22 µs | 88 µs |
| Yellow-green | 565 nm | 60 µs | 240 µs |

The table motivates the two wavelengths and the times to 10%.
The exponential interpolation, extrapolation and conversion efficiency
would all need checking on a real tube. Even two white phosphors can
have different spectra and tails.

1. [BeamOrder](BeamOrder.antt) bounds how much the travel time
   changes as the spot moves. In the constructed scan, electrons
   emitted $s$ ns apart within a window land between $7999s/8000$
   and $8001s/8000$ ns apart. They can't overtake one another.
   [BeamArrival](BeamArrival.antt) makes this a continuous clock
   attached to the actual trajectories.
2. [GlowState](GlowState.antt) solves the
   [first-order decay law](https://chemistry.montana.edu/callis/courses/chmy374/374TimeResFluor17.pdf#page=3).
   A packet starts with energy $a$ in a reservoir, loses power
   $rR$ and emits that power. The remaining energy at age $t$
   is $R(t)=a\exp(-rt)$. Integrating the emitted power gives
   $a-R(t)$. [GlowDecay](GlowDecay.antt) sets $r=\log(10)/d$
   for the chosen time $d$ to 10%. This leaves exactly one part in
   ten thousand after $4d$.
3. [GlowClock](GlowClock.antt) measures age since **arrival** and
   clamps it to zero before impact. [GlowSum](GlowSum.antt) weights
   the response by the instantaneous incident power and integrates
   over all emission times. Subtract the cumulative light at shutter
   opening from the light at closing. [GlowResponse](GlowResponse.antt)
   checks the construction against the reservoir equations, including
   a solution and uniqueness of the resulting integral.
4. [GlowLight](GlowLight.antt) divides the two energies by
   $hc/\lambda$ using the [SI constants](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.330-2019.pdf#page=118).
   These [energy equivalents](https://cccbdb.nist.gov/wavenumberx.asp)
   are real numbers. An integer count at a detector will fluctuate.

## Photographing one pass

Set time zero to the centre of the first sample. Start the shutter
at −50 ns. The last window starts no later than 456,712 ns. Allow
100 ns of beam, 5 ns for the last electron and 240,000 ns of decay.
Close at 696,817 ns. This single **696.867 µs** exposure captures
at least 99.99% of both components from every window. An earlier
start and later close also work for this contribution. Each position
can even have a different shutter interval satisfying
[GlowFrame.Covers](GlowFrame.antt).

[GlowDot](GlowDot.antt) checks these bounds for a six-position patch,
the direct signal and the nominal integrated current.

| Level | At least | At most |
| ---: | ---: | ---: |
| 84 | 1,551,018,763 | 1,551,174,516 |
| 96 | 2,932,394,848 | 2,932,689,319 |
| 108 | 4,749,994,961 | 4,750,471,954 |
| 120 | 7,003,819,101 | 7,004,522,422 |
| 156 (background only) | 16,382,635,684 | 16,384,280,821 |

Allow the [receiver trim](RASTER.md), grid voltage and current to
vary through their full ranges. The dot and adjacent patch still
differ by **at least 1,794,000,000** photon equivalents. Both signs
are possible across the five palettes.

## Reading the result

Try a threshold of 630 million photon equivalents per position.
At each position independently it can be off by 16 million either
way. [GlowRead](GlowRead.antt) proves that every such detector
produces the same grid. Three known paper positions give the
polarity. [GlowDecode](GlowDecode.antt) applies the existing
four-sample recognizer to each digit. The result agrees with the
clock and is at least 557 hundredths.

[GlowReport](GlowReport.antt) supplies this experiment for both
signal paths and the same [finish and crossing](FinishPicture.antt).
It constructs a working schedule for every recorded picture. The
bounds also hold for any other drive and steering satisfying the
conditions with a continuous flight-time schedule.

The isolation of these contributions matters. Light from outside
the gates, scattered light, earlier scans, other rows, reflection,
lens blur and detector noise all need separate treatment before
applying the threshold to a photograph. The proof starts with a
qualifying score. It doesn't infer a finish from a picture of digits.
