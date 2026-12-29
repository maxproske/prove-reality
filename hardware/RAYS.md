# How many Ataris would it take?

**300**, if you insist on one particular bit at one particular
moment and accept a very generous warranty.

Give each machine the same 27 seconds of play, over and over,
for [the age of the universe](https://science.nasa.gov/exoplanets/what-is-the-universe/).
Every reset restores the same starting conditions. An upset in
bit 1 of $BA at picture 1400 can move the car 512 units and
[leave it over the line at 5.51](../BITFLIPS.md). Ask for that
one change and no other RAM upset on the entire recording.

| Machines running for 13.8 billion Julian years each | Chance of at least one such recording |
| ---: | ---: |
| 1 | 0.2309216% to 0.2309217% |
| Up to 299 | At most 49.9053% |
| 300 or more | At least 50.0209% |

These are rigorous bounds for the experiment below. I had to
borrow a measurement from **a different memory chip**. A change
in the response to neutrons can move the answer from 300 to
18 without changing that measurement at all. The [actual
Atari question](../ROADMAP.md) is open.

## Specify the accident before you count

There are 128 bytes of RAM. Give each bit one slot in each
of 1,620 pictures, numbered from zero. Slot 0 comes before the
first instruction. The other opportunities are between instructions
at the start of a picture loop. The convention gives 1,658,880
slots. Settle every event in its slot at that boundary. A second
event counts, even if it would turn the bit back.

[RayTicket](RayTicket.antt) proves that packing and unpacking
these coordinates are inverse. The selected slot is

    1400 × 1024 + (0xBA − 0x80) × 8 + 1 = 1,434,065.

[RayHit](RayHit.antt) characterizes the winning lists of counts
in both directions. It also supplies an actual list that passes.
[RayReport.checked](RayReport.antt) consumes the following
[Flipped](../specs/Faults.antt) result of the fault checker.

* Run 5,839,841 instructions from the reset vector.
* Turn over bit 1 of RAM byte 58. Change nothing else.
* Run 882,141 more instructions. The first player is over the
  line, eligible, stopped and showing 05 51 in RAM.

The [driver](../src/witness.rt) supplies the count for picture 1400.
The theorem checks an execution with a sequence of external
answers. It doesn't establish that every instant in a 1/60 s
interval is equivalent to that instruction boundary. In particular
the driver can change its replies as the program takes a
different path. A miss on this tape says nothing about other plays.

## How much radiation?

Use independent Poisson counts across slots. For one selected
slot of mean x among N slots of equal mean, the exact probability
per recording is

$$p=x\exp(-Nx).$$

The factor x is important. It excludes two events even in the
correct place. The exponential pays for having no extra events
anywhere, including after the car stops. [RayMask.exact](RayMask.antt)
also handles unequal means and arbitrary sets of winning slots.
Multiply the sum of the winning means by the exponential of
minus the sum of **all** the means. The proof reuses the
[photon counter](PHOTONS.md) including its unbounded sums.

Could I improve my chances by putting the Atari in a stronger
uniform field? Up to a point. [RayPeak](RayPeak.antt) proves
the optimum occurs at **one expected upset per recording**.
Even there, the specified clean hit comes along only once per
4,509,303 to 4,509,304 recordings on average.

The [reference calculation](RayRate.antt) uses three inputs.

* 12.9 neutrons per square centimetre per hour above 10 MeV.
  That's the New York sea-level reference rounded as in
  [IBM's discussion of JESD89A, p. 40](https://www.ibm.com/support/pages/sites/default/files/inline-files/%24FILE/POWER8_RAS_whitepaper_POW03133USEN.PDF#page=40).
* An effective cross section of 2.4 × 10⁻¹⁵ cm² per bit.
  This is the mean in both directions for the 16 Kbit D446C-2
  SRAM in [Table 3 of the D–T neutron experiment](https://www.tandfonline.com/doi/pdf/10.1080/18811248.1993.9734459#page=9)
  ([paper](https://doi.org/10.3327/jnst.30.107)). Pretend it
  applies to every bit in the RIOT at every energy in the field.
* Exactly 1/60 s of exposure per slot. This is a round time
  convention for the recording. The cycle-timed board uses a
  different tape and an explicit oscillator.

Multiply and divide by 3,600 s/h to get x = 43 / (3 × 10²⁰).
The clean probability p is between 1.4333333333 × 10⁻¹⁹ and
1.4333333334 × 10⁻¹⁹. One machine gets exactly
16,129,440,000,000,000 independent recordings. For m independent
recordings the chance of one or more wins is $1-(1-p)^m$.
Ordinary binary64 rounds $1-p$ to one here.
[RayRepeat](RayRepeat.antt) brackets the power using
exponentials and [RayAge](RayAge.antt) bounds the series
remainders on both sides of the 50% mark.

## What if I take any of the 345?

Then **one Atari is enough for better than even odds** in this
model. Keep the same 27 seconds, radiation field, independence
and absurd warranty. Accept any one of the 345 successful
picture boundaries found for this bit. Still insist on no
other upset anywhere during the recording.

[RaySweep](RaySweep.antt) counts occurrences of slot 465 in
each prefix of $k$ slots by $\lfloor(k+558)/1024\rfloor$. It
uses differences of prefix counts and disjoint addition to
prove that the [24 ranges](RayDates.antt) select 345 slots.
[RayLifetime.result](RayLifetime.antt) bounds the per-recording
chance between $4.9449999\times10^{-17}$ and $4.9450000\times10^{-17}$.
For one machine over 13.8 billion years the chance of at least
one such recording is **54.95917% to 54.95918%**. Multiply
the probability per recording by 345 before taking the
repeated-trial probability.

The [report audit](../tools/audit_strikes.py) checks the positions
against the two sweeps, including the instruction-count reports
by digest. The sweeps share one case. Together they cover 2,643
of the 1,658,880 possible slots. The theorem `covers` takes the
individual `Flipped` witnesses as a premise. The association of
those counts with picture numbers comes from the driver. Other
winning slots might exist. The calculation concerns only this
specified set.

## What measurement would settle it?

The physically relevant rate integrates flux density times bit
cross section over energy. [RaySpectrum](RaySpectrum.antt) uses
a Riemann integral. Bounds on the response over a whole band
give bounds on the rate. A value at one energy is insufficient.

For a counterexample, keep the total flux and distribute it
uniformly from 10 to 18 MeV. Try two hypothetical memories.

1. Keep the cross section constant at the value above.
2. Multiply it by $1+3(E-14)^2$, with E in MeV.

At 14 MeV they agree. [RayCurve](RayCurve.antt) integrates both
and finds a factor of **17**. [RayChange](RayChange.antt)
checks the consequences. In the second model, 17 machines are
at or below 49%, while 18 are at or above 50.6%. Neither curve
is a measurement across that band.

Dependence matters separately. If all we have is the same
per-slot mean x, [RayLimit](RayLimit.antt) bounds the chance of
the specified isolated event by x for any joint count law on a
discrete sample space. When Nx ≤ 1, [RayBurst](RayBurst.antt)
constructs two arrangements with identical means. Make every
cell fire together and the chance is zero. Make the events
mutually exclusive and it reaches x.

For physical odds we'd need a measured response of the actual
6532 cells as a function of energy, stored state and write timing,
the local radiation spectrum and shielding, and the incidence of
clusters and other faults. The hypothetical machines keep running
under identical conditions throughout. No historical exposure or
actual race follows from this calculation.
