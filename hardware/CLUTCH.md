# How hot does the clutch get?

**About 89.5 femtojoules in three switches.** That's a heat input.
To get a temperature we'd need a thermal model too.

I'm counting one local electrical experiment per clutch write.
The [model TV](ELECTRONS.md) puts at least **518,000 times** this
much energy into the six samples of a single decimal point. Both
numbers depend on the component choices. Neither is a measurement
of a console.

## Where to put the meter

In one [recording](ISLANDS.md), twelve of the right rotates
with the carry set wrote to player one's gear at `$CC`. The gear
started at 0, 1, 2 and 3 once each and at 4 eight times.

[The replay](replay/rotate.py) checks three instructions together.
Shift the byte left, set the carry, rotate the byte right through
the carry. Each time, the CPU wrote the same gear back with 128
added. Dragster uses bit 7 for the clutch.

Rattle proves the following part of that operation for **either**
player. Give it the control and address window and the instruction
register during the carry command. The starting carry is free.

1. [ClutchSet](ClutchSet.antt) follows the decode to node 1114.
   The difference between setting and clearing carry is one
   instruction bit. [ClutchFlag](ClutchFlag.antt) follows that
   bit through feedback until node 32 holds the new carry.
2. [ClutchContact](ClutchContact.antt) feeds the flag through
   [the rotate](RotateMemory.antt) to the D7 pad. It checks the
   write strobe and the RAM address from the external pins.
   With carry set, the four-wire experiment is active. With carry
   clear, D7 is driven low.
3. [ClutchGear](ClutchGear.antt) projects the resulting RAM
   snapshot into [the car](../specs/Frame.antt). With the clutch
   in, the engine calculation on this snapshot leaves speed
   unchanged for every frame count and controller input. Even
   the other seven bits of the gear can be arbitrary.

The proof starts at the carry command. The preceding shift,
the other seven bits written and the occurrence count are replay
checks. The closed circuit theorem doesn't require an entire
RAM history. The claim about a snapshot holds for any such
history satisfying the [RAM law](MemoryBoard.antt). Applying the
engine function here does not assert it runs at that instant.

## First count what stays on the wires

Use the [test circuit](CHARGE.md), with capacitances 10, 40,
40 and 10 fF in the order ALUA7, SB7, IDB7, ALUB7. Put the
meter on the three links between them. Use the first floating
sample of the rotate, 25 half ticks after the opcode fetch.
The next two reads of the same bit don't count as extra shifts.

For **every** allowed waveform, the two precharged buses alone
start with at least 320 fC and 640 fJ. [ClutchStock](ClutchStock.antt)
gives bounds for every real instant through 10 µs. Even with the
full leakage allowance, at least 310 fC remain, over 1.93 million
elementary charges. The four capacitors still store at least
480.5 fJ.

There needn't be any heat in the switches. Put all four wires at
4 V and leave them there. [ClutchCost.zero](ClutchCost.antt)
checks this counterexample to a positive lower bound from the
precharge conditions alone.

## Now count what leaves

Write $G$ for the conductance of a link and $V$ for a terminal
voltage. [ChargeHeat](ChargeHeat.antt) multiplies the four
Kirchhoff equations by the corresponding terminal voltages.

$$
\frac{d}{dt}\left(\frac12\sum C_i V_i^2\right)
+ \sum_{ij} G_{ij}(V_i-V_j)^2
= \sum_i V_i I_i.
$$

The second term is the rate of heating in the switches. The right
side accounts for **external** currents, positive into the chain.
The meter must integrate the heating rate from the same equations.
In the checker a unit of time is 10 ns. The factors 5 in field
energy and 10 in heating rate convert to fJ and fJ per time unit.

[ChargeSpread](ChargeSpread.antt) repeats the calculation relative
to the moving mean voltage. Suppose B starts at least $d$ volts
below 4 V. Completing squares at the two buses and B gives at
least $40d^2/9$ fJ above the common-voltage energy. By 90 ns the
residual spread and possible losses through the external ports
cost at most 0.501 fJ together. The meter can only go up thereafter.

| Extra information about B at connection | Minimum heat by 90 ns |
| --- | ---: |
| At most 2 V | 17.27 fJ |
| At 0 V | 70.61 fJ |

[ClutchReport.every](ClutchReport.antt) gives both implications
for any smooth meter satisfying the equations. Conductances can
vary throughout the pulse. A previous digital low by itself
doesn't supply an initial voltage bound.

## Solve one circuit completely

[ChargeWork](ChargeWork.antt) integrates the three squared drops
and the four leakage powers separately. In the [leaky fixture](ChargeProfiles.antt)
they sum exactly to the reduction in stored energy. The old A
bit selects the solution. For each row, B starts at zero.

| Old A | Initial volts | Conductances in µS | Initial charge | Stored energy | Switch heat by any read | Leakage loss at 10 µs |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 0 | 0, 4, 4, 0 | 16, 10, 16 | 320 fC | 640 fJ | 127.99–128 fJ | 31.5 fJ |
| 1 | 5, 4.5, 4, 0 | 44, 140, 19.5 | 390 fC | 850 fJ | 89.49–89.50 fJ | 38.5 fJ |

For time $t$ in 10 ns units, $Q(t)=Q(0)-0.01t$ in fC.
With $H$ the upper endpoint of the heat interval, the stored
energy in fJ is $Q(t)^2/200+H\exp(-40t)$. The switch heat is
$H(1-\exp(-40t))$. [ClutchHeat](ClutchHeat.antt) checks these
identities for all real times in the experiment. The heat
intervals in the table apply from 90 ns through 10 µs.

All twelve clutch writes had A high just before the floating
sample. [ClutchPrice.checked](ClutchPrice.antt) uses that bit
and compares the heat integral with the energy an electron
carries out of the [gun](BeamGun.antt). The heat lies between
43 and 44 such impacts. For the same constructed chip history
and any qualifying score, the decimal point receives between
518,000 and 3,600,000 times the heat of that pulse, allowing
the entire [receiver and gun tolerances](ELECTRONS.md).

The comparison requires the stated instruction window. It
doesn't prove every race uses such a window. Each local pulse
gets fresh initial voltages. A whole-race energy bound needs
charge continuity between pulses, their actual durations,
a count of necessary activations and the cost of recharging.
