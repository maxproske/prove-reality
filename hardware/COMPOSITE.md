# Reading the score from a sampled composite signal

[Composite.receive](Composite.antt) compares a monochrome receiver to
[Ports.ink](Ports.antt) on the **same eight scanlines**. It proves all
64 mask bits per digit, equality of the four-digit reading and horizontal
sync at half-clocks 44 through 75 on each line. The point uses the same
receiver and a further 64 comparisons given the point circuit and pin
drivers. Its shape still depends on the ball proof, including the
previous-line latch for the first row.

The receiver has a scalar sample stream and fixed sampling coordinates.
It tests for sync below 44 and for dark ink below 108 at half-clock
`k + 2*i + 3` for column `i` of cell `k`. It gets no pin values, font,
lane, timer or expected answer. As in the digital proof the four digit
origins are 170, 186, 218 and 234. The separator starts at 202.
`Visible` excludes four blank signatures on that signal. The proof
transfers this evidence to `Ports.Shown`. A nonblank signature alone
cannot authenticate a finish.

## Physical assumptions

`Channel` permits any scalar stream within seven ADC counts of `mix`
at each of the 456 half-clocks on each line. The ideal stream is an
explicit witness for every beam. Counts are a chosen scale. Sync clamps
the signal to 24. With sync released the pedestal is 64, plus a colour
term of either −12 or +12. Releasing blank adds 8 and enables a sum
with weights 12, 24 and 48 for released L0, L1 and L2. The colour bit
uses transistor 1243 on pad 1168 in the pinned Sim2600 TIA netlist.
Either state works independently at every sample.

| Sample | Range including error |
| --- | --- |
| Sync | 17–31 |
| Any sample outside sync | 45–175 |
| Active, luminance 0 | 53–91 |
| Active, luminance 6 | 125–163 |

The proof obtains these two active luminance codes from the clocks,
mixer and output drivers. In particular a single released L0 would fall
in the dark range even though the pin predicate would call it light.
The mixer proof rules this case out separately for players and ball.

The [Atari field service manual, 2600A motherboard schematic](https://www.valoroso.it/file-share/documenti-manuali/Atari-2600-service-manual.pdf#page=158)
shows the physical components between the TIA and RF output. The model's
weights, gating, sync clamp and error budget are design assumptions.
They have no measured calibration against that circuit. The theorem
for individual lines assumes the sample clock and line origins. It does not prove vertical
lock, RF modulation or reception, subcarrier phase, hue, filter settling,
or the visibility of one-clock features on a particular television.
For example, a filter averaging equally across a dark-to-light edge
can place the result exactly at the threshold. Such smearing can exceed
the channel budget.

A negative check changes both occurrences of threshold 108 to 79.
Rattle rejects `sample`. For active luminance zero and the positive
colour phase, the nominal count is 84 and an error of −5 gives 79,
which fails the modified strict inequality.

[ReceiverLock](ReceiverLock.antt) removes the precise horizontal
origin input to the receiver in the stream version of the theorem.
Given an anchor anywhere in the first row, it starts at anchor + 45
and searches 456 samples for a transition into sync. The pulse
description forces the result to be start + 500. Subtracting 500
recovers the raster, preserving the masks and score. Starting one
sample earlier can include the preceding edge and fails the proof.
Sampling rate, the vertical anchor and the transmitter and channel
assumptions remain necessary here.

## Causal filter

[Filter.beam](Filter.antt) constructs one scalar signal for a full
beam. At each half-clock it weights the current mix by 125..127
and the previous mix by 2, divides by 128, rounds ties up and adds
noise in −3..3. The first sample repeats at the left boundary.
`Filter.tolerance` proves that the difference is at most seven counts.
`tight` checks both extremes of the bounded scalar calculation.
`Readout.filtered-evidence` uses the resulting channel and horizontal
acquisition to turn a nonblank receiver reading into evidence about
the strip. `Filter.counterexample` checks the equal-weight smear at
the point. The numbers specify a receiver design. A particular NTSC
television would require a separate measurement or circuit argument.
