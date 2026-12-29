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
