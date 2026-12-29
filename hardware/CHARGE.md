# When two wires disagree

[The fire-button experiment](../COOL_THINGS.md#the-cpu-asked-the-fire-button-for-its-next-instruction)
changed how one pair of wires settled. Could both wires really read low?
There are two ways a high can be lost. Read too soon and the empty
capacitor is still charging. Wait too long and the charge has leaked away.

[ChargeCircuit.every](ChargeCircuit.antt) gives sufficient conditions for
a high throughout a **window of real time**. They apply to the 16 ALU input
connections in the sampled CPU proof. On every joint chip and board
solution meeting those conditions, the proof recovers the original
switch histories at every sample and the [same race and crossing
result](FinishPicture.antt) for both signals. The proof uses Dedekind
reals, differentiation and exponentials from the pinned Rattle toolchain.

**The 6507 still needs measurements.** A real console may fall outside
these bounds. Failure of a sufficient condition leaves the decision open.

## Which capacitors count?

One bit lane has at most four terminals.

```
ALUA ── 549 ── SB ── 1060 ── IDB ── 859 ── ALUB
load           bus           bus            load
```

[ChargeLane](ChargeLane.antt) checks the channel endpoints against the
extracted switches. With 1060 off there may be two independent pairs.
With 1060 on, both buses participate, but either end can still be
disconnected. [PrechargeLoads.ends](PrechargeLoads.antt) excludes an
alternate path to an end whose transfer gate is off. Missing ends have
zero weight in the calculation and acquire no new bit constraint.

The rule applies after the effective reset sample plus 103, when 943
is off, the component is isolated, and every connected bus was high.
A connected A requires priority only when it was low. B has no storage
label, so **both previous B values** count. The proof credits neither
input with any initial charge. It uses the ordinary sampled rules for
unanimous stored values and leaves the startup and drive laws intact.

[A right rotate](ISLANDS.md) uses the whole four-wire chain to
send a one to RAM. A zero takes a different route to ground.
The proof follows both paths from the original carry flag
through the output driver.

## What to measure

Use consistent units. For example, V, fF and ns give fC for charge,
µA for current and µS for conductance. Take time zero at connection,
after any initial charge injection included in the voltage bounds.

| Symbol | Bound needed |
| --- | --- |
| $U,H$ | Every voltage stays in $[0,U]$. Each precharged bus starts at or above $H$. |
| $S$ | A safe high voltage, strictly above the comparator trip level plus its error bound |
| $c,C$ | Lower bound on each populated capacitance and upper bound on total connected capacitance |
| $g$ | Lower bound on the instantaneous conductance of each connected pass device |
| $L$ | Upper bound on the sum of absolute external currents, including leakage and coupling |
| $a,b$ | Earliest and latest possible sampling times, including skew and jitter |

[ChargeSense.Reading](ChargeSense.antt) allows a different time, threshold
and signed error for every terminal. Equality at the comparator can go
either way. Each reading must agree with its own voltage plus error.
The proof must rule out the low branch.

Choose a voltage allowance $d>0$, a decay rate $r>0$ and an energy
allowance $F\geq0$. The following tests are independent of the voltages
at the time of the read.

1. For **each** adjacent bus and load of capacitances $B$ and $A$,
   require $BH\geq(B+A)(S+d)+Lb$. [ChargeLayout](ChargeLayout.antt)
   proves the paired inequalities also suffice when the buses join.
2. Require $5Cr\leq8g$ and $2UL\leq rF$.
3. Require $F+(CU^2/4)\exp(-ra)\leq cd^2$.
   [ChargeWindow.after](ChargeWindow.antt) also accepts a rational
   certificate. If $ra\geq k$ for a natural $k$, replacing the exponential
   by $2^{-k}$ is conservative.

These conditions trade faster settling against a smaller leakage budget.
Only the first charges for waiting until $b$. Only the last charges for
reading as early as $a$.

## Why it works

[ChargePath](ChargePath.antt) starts with the capacitor equations
$C_i V'_i=I_i+\sum_j g_{ij}(V_j-V_i)$ on the connected chain.
Each internal current leaves one capacitor and enters the next.
External currents can have either sign. Conductance may change with
time. [RealTime](RealTime.antt) uses a derivative with a uniformly
bounded quadratic remainder on the closed interval.

Let $Q=\sum C_i V_i$, $M=Q/\sum C_i$ and
$E=\sum C_i(V_i-M)^2$. This $E$ is twice the electrostatic energy
relative to the mean. [ChargeFlow](ChargeFlow.antt) constructs the
three curves from the terminal voltages and differentiates them.

* Internal currents cancel in $Q'$, so $Q(t)\geq Q(0)-Lt$.
  The first test gives $M(t)\geq S+d$ through the last read.
* In $E'$ the same currents contribute a negative squared voltage
  drop on each link. Let $D$ be the sum of those three squared drops.
  [ChargeEnergy](ChargeEnergy.antt) compares every voltage to the
  midpoint of the two bus voltages to get $4E\leq5CD$. Comparing
  instead to $U/2$ gives $E(0)\leq CU^2/4$.
* Hence $E'+rE\leq2UL\leq rF$. The integrating factor
  $\exp(rt)$ gives $E(t)\leq F+(CU^2/4)\exp(-rt)$.
  By the earliest read, every populated terminal is within $d$
  below the mean. It must read high throughout the aperture.

The [circuit equations](https://mtaylor.web.unc.edu/wp-content/uploads/sites/16915/2020/10/diffeq.pdf#page=193)
and [charge-sharing mechanism](https://www.cerc.utexas.edu/~jaa/vlsi/lectures/12-1.pdf#page=16)
motivate the model. The estimates above are checked in the repository.
The gate schedule, precharge, constant grounded capacitances, external
current bounds, rails, sampling model and applicability of the smooth
equations still need justification. A threshold drop that cuts off
a pass device can invalidate $g$. Coupled capacitances or a switching
transient can exceed $L$. The proof covers individual sharing intervals.
It does not derive the intervening drive phases, a clock frequency,
or the behavior of a slowly powered whole Atari.

## How long does a bit last?

[ChargeExperiment](ChargeExperiment.antt) closes gate 549 between
SB0 and ALUA0. Both the island and the precharge conditions are
checked on the extracted switch graph. There are three controls.

* A pair starting with a high bus and low input has a solution with
  both sampled high. [ChargeControl](ChargeControl.antt) proves that
  changing **any or all 32 current data pins**, keeping the other
  pins and previous sample fixed, preserves eligibility and membership.
  The proof follows paths of arbitrary length. No admissible curves,
  comparator errors or sampling times can give a low on the loaded
  input under those hypotheses.
* With 1060 on too, IDB0 joins the island. ALUB0 can still read low.
  The proof checks a pulse and proves there is no path to that input.
* [ChargeWitness.exhibit](ChargeWitness.antt) supplies consistent
  curves for **every** required experiment in the constructed chip
  histories, for arbitrary external samples, cartridge and release delay.
  It uses the digital result in this direction only. The forward proof
  [ChargeCircuit.every](ChargeCircuit.antt) derives the decision for
  every solution of the continuous model.

### An example with units

[ChargeBench](ChargeBench.antt) uses 10 fF, 1 V and 10 ns as base
units. These choices make the current unit 1 µA, the conductance
unit 1 µS and the charge unit 10 fC. Give each input 10 fF and each
bus 40 fF. Take a 5 V rail, at least 4 V of precharge, at least 10 µS
per active link, and at most 1 nA of external current in total.
Set $S=2.5$ V and $d=0.5$ V. The conservative certificate covers
**90 ns through 10 µs**, including a 2 V trip point with up to
0.25 V of error.

[Six solutions](ChargeProfiles.antt) cover both pairs, both triples
and the full chain with either old A value. Each loses 100 pA for
every 10 fF. The initial voltages and conductances vary with the
case. [ChargeFixture](ChargeFixture.antt) chooses the curves from
the switches and the old A bit. The pulses have separate time origins.
The construction does not claim continuous operation through the
unmodelled drive intervals between pulses.

For the isolated pair, take 16 µS and initial voltages of 4 and 0 V.
The weighted mean starts at 3.2 V. In volts, with $t$ in units of
10 ns, the voltage of the initially empty input is

$$V(t)=3.2(1-\exp(-20t))-t/10000.$$

[ChargePair](ChargePair.antt) rechecks the equations and rails through
150 µs. With an ideal 2 V comparator, there are exactly two crossings.

| Direction | Enclosure in picoseconds |
| --- | ---: |
| Charging | 490 to 491 |
| Leaking | 119,999,999 to 120,000,000 |

[ChargeAge](ChargeAge.antt) bounds the exponential with a Taylor
remainder near the first crossing and a geometric bound near the
second. At exactly 120 µs the linear term leaves 2 V, and a strictly
positive exponential still has to be subtracted. Rounding it to zero
would give a false equality. [RealRoot](RealRoot.antt) constructs each
time by a contraction on the indicated interval. [ChargeThreshold](ChargeThreshold.antt)
proves uniqueness there and excludes all other times in the experiment.
These are mathematical enclosures for the chosen components. They say
nothing about picosecond accuracy in a physical measurement.

## Which bit runs out of margin first?

In a **different** experiment, suppose each extracted channel end
contributes 10 fF and allow every terminal an independent relative
error up to $e$. [ChargeTolerance](ChargeTolerance.antt) checks the
counts on all eight lanes.

| Terminal | ALUA | SB | IDB | ALUB |
| --- | ---: | ---: | ---: | ---: |
| Incident channel ends | 2 | 12 or 13 | 7 or 8 | 3 |

Use $S=2.25$ V, $d=0.25$ V and an aperture of 220 ns through 10 µs.
Keep the same 4 V precharge, rail, conductance and leakage bounds.
For $e\ge 0$, all layouts in this box pass the sufficient test
**if and only if** $e\le 1/9$. At the extreme, shrink every
bus and enlarge every input. Only bit 5 has a seven-end IDB
(node 1503). Together with its three-end input it requires

$$4\cdot7(1-e)-2.5\,[7(1-e)+3(1+e)]=3-18e\ \geq\ 1.$$

The right side is the charge lost by the last possible read in
10 fC units. The proof checks all the other inequalities too, including
the layout at equality. Beyond that point the test can fail. An actual
bit error would require a separate argument. Counting connections
ignores wire geometry, diffusion areas and gate capacitance. This is
a sensitivity calculation. The chip's capacitances remain unknown.
