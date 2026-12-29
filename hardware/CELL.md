# Can you win by playing one nanosecond backwards?

Give the same memory cell the same 150 femtocoulombs in the
same nanosecond. Start at 300 µA and wind down to zero, and
the car finishes at **5.57**. Play the current backwards and
the car finishes at **5.51**.

The restoring path has time to take more charge away from the
first pulse. Both pulses supply enough charge to raise an
isolated capacitor past the threshold. Only the second gets
there with the restoring path connected.

This is a deliberately small circuit. Its numbers are chosen
for the experiment. They have not been measured on Atari RAM.

## Two solutions to the same circuit

Look at the voltage excursion on an initially uncharged 50 fF
node with a 50 µS conductance back to zero. Use nanoseconds,
volts and microamps. For the first nanosecond let

$$50 V'(t) + 50 V(t) = I(t), \qquad V(0)=0.$$

[CellMotion](CellMotion.antt) verifies both solutions by
differentiation and integrates the two input currents.
[CellError.unique](CellError.antt) shows the voltage is forced
at every time in the interval.

| | Early charge | Late charge |
| --- | ---: | ---: |
| Current, µA | $300(1-t)$ | $300t$ |
| Voltage, V | $6(2-t-2e^{-t})$ | $6(t-1+e^{-t})$ |
| Maximum voltage, V | 1.8411168 to 1.8411170 | 2.207276 to 2.207277 |
| Voltage at 1 ns, V | 1.585446 to 1.585447 | 2.207276 to 2.207277 |
| Charge left at 1 ns, fC | 79.272 to 79.273 | 110.363 to 110.364 |
| Charge returned through the shunt, fC | 70.727 to 70.728 | 39.636 to 39.637 |

[CellPeak](CellPeak.antt) bounds the entire first waveform by
its value at $t=\log 2$. It proves that the second is increasing.
[CellCharge.split](CellCharge.antt) integrates the circuit law for
any such solution. The charge supplied equals the charge left
plus the charge returned. At least 31 fC changes sides when
you reverse the pulse.

With a 2 V threshold the falling current never trips the latch.
The rising current reaches it between **944.433521 and
944.433522 picoseconds**. [CellRoot](CellRoot.antt) constructs
the crossing and proves uniqueness on the whole nanosecond.
The enclosure is one attosecond wide. That says how precisely
we can solve the equation. It says nothing about the precision
of a physical memory.

## How fussy is the timing?

Pick any fixed threshold from 1.995 to 2.005 V. At every instant
let the current stray up to 5 µA either way. Only the two
nominal inputs have to deliver exactly 150 fC. We allow any
differentiable voltage histories satisfying the resulting
current bounds with the same initial zero.

* [CellError.ends](CellError.antt) bounds the voltage error at
  time $t$ by $0.1(1-e^{-t})$ volts, at most 63.3 mV.
* [CellGate.miss](CellGate.antt) keeps the early waveform at
  least 90 mV below threshold throughout.
* The late waveform is below threshold through 925 ps and
  above it from 965 ps. Between those times the slope is
  between 3 and 4 V/ns. [CellRoot.only](CellRoot.antt) proves
  there is exactly one crossing.
* [CellTrip](CellTrip.antt) allows either decision on a mere
  touch. Both waveforms have enough margin to force the choice.

## How much ionization?

The charge sitting on 50 fF at 2 V is 100 fC, or between
624,150 and 624,151 [electron equivalents](ELECTRONS.md).
Each 150 fC input amounts to between 936,226 and 936,227.
Assume [3.6 eV per electron–hole pair in silicon](https://ntrs.nasa.gov/api/citations/20080026149/downloads/20080026149.pdf#page=3)
and perfect collection. [CellCharge.incoming](CellCharge.antt)
gives **3.370414 to 3.370415 MeV** for either pulse.
These are continuous charge equivalents. The 100 fC on the
capacitor alone cannot tell us a sufficient deposited dose.
The energy calculation also leaves the [incident particle
spectrum and fault probability](RAYS.md) open.

## Put it in the race

Use the [two verified runs](TWINS.md) with one cartridge and one
controller tape. [CellFork.fork](CellFork.antt) cuts the ordinary
run at the exact CPU and board state reached by both paths
after 1,516,381 instructions. In the model the collection window
settles at this boundary. It does not run the CPU for a tick.
Only a tripped latch changes bit 1 of $BA. All other memory
remains reliable.

[CellReport.fixture](CellReport.antt) supplies concrete solutions
and a threshold. [CellReport.experiment](CellReport.antt) then
quantifies over the whole tolerance band. Every allowed latch
choice on the early waveform leads to the ordinary continuation
of 1,064,674 instructions. Every choice on the late one leads to
the changed continuation of 1,044,821 instructions. The crossing
times, finish states and impossibility of telling the two clock
crops apart follow on those same histories.

A real 6532 would need its own measured cell parameters,
charge-collection dynamics, regeneration and write timing.
There is no assertion that a particle can deliver either
waveform at this location, or that it would disturb only this bit.
