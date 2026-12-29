# Can the Atari hear itself?

Imagine that the engine gets louder, the sound circuit draws
more current, the supply dips, and a CPU input that would have
read high reads low. Could the noise of the car change the race?

**In this circuit, there's a limit to how loud you can be.**
With a common supply resistance of at most 10 Ω, the loudest
possible combination of the two channels can cost the input
at most 24.876 mV. Muting both channels or replacing their
output with any other combination preserves the entire set of
admissible CPU histories under this coupling model.

At **500 Ω** there's a rather different laboratory experiment.
Use the same 2 V comparator, the same discharging CPU node
and the same read time. Run the audio circuit at a constant
setting for five time constants.

| Output banks at maximum | Comparator input | Result |
|---|---:|---|
| One | at least 2.20 V | 1 |
| Both | at most 1.99 V | 0 |

[SoundDuet](SoundDuet.antt) checks the two cases with a
deliberately poor supply, negative pickup and a −250 mV bias.
The voltages are solutions of two circuit models. This is a
local counterexample to extending the electrical claim without
a resistance limit. It doesn't demonstrate a game input that
makes a stock Atari misread a bit.

## Which wires are making the noise?

The [programmer's guide](https://www.atarihq.com/danb/files/stella.pdf#page=15)
gives each sound generator a four-bit volume register.
[SoundStrobe](SoundStrobe.antt) follows chip selection, address
and the low four data bits through the TIA clock edge.
[SoundMeter.edge](SoundMeter.antt) proves which of the registers
changes and what it contains, including when the pins have
already moved on to the next transaction.

The names in the [pinned switch data](README.md) cross over.
Here are the actual channels, least significant bit first.

| Write | Stored bits | Mute high | Output gates | Pin node |
|---|---|---:|---|---|
| $19, AUDV0 | 347, 909, 2207, 959 | 1287 | 676, 1567, 1924, 637 | 270, AU1 |
| $1A, AUDV1 | 472, 706, 1378, 1166 | 1553 | 1019, 905, 1554, 599 | 1414, AU0 |

[SoundGates.pins](SoundGates.antt) checks both incident lists
against the generated devices. All eight switches go to ground.
[TiaContacts](TiaContacts.antt) ties that index to the transistors.
The gate signals determine conductance even when the digital
pin would be floating. The proof doesn't need a sound emulator
or a prediction of the pitch.

## Where the physical assumptions enter

Take the 30, 15, 7.5 and 3.75 kΩ labels as exact resistances.
Tie both banks to one 1 kΩ pull-up. This gives the same
30-to-1 ratio used in [Stella's mixer](https://github.com/stella-emu/stella/blob/master/src/emucore/tia/Audio.cxx#L21-L31).
The resistances, connection, steady 5 V bias and incremental
supply model are design choices. None has been measured here.

Let n be the active conductance in units of 1/(30 kΩ). Let d
be the supply drop in volts. [SoundLoad](SoundLoad.antt)
solves the two resistor equations. Current in mA is

    i = (5 − d) n / (30 + n),      0 ≤ n ≤ 30.

At the same supply voltage, turning the second bank all the
way up when the first is already at maximum increases the
current by **50%**.

Feed this circuit through a common lead of resistance r in kΩ
with a bypass capacitor C. Hold the gates fixed between samples.
Measure time in units of the lead's RC time constant. On each
interval apply Kirchhoff's law

    d′ + d = r i.

[SoundRC](SoundRC.antt) constructs the exponential trajectory
and proves uniqueness among smooth solutions. [SoundSeries](SoundSeries.antt)
passes the final capacitor voltage into the next interval,
starting at zero drop. Any sequence of nonnegative durations
is allowed. A zero lead is the ideal zero-drop limit.

[SoundCap](SoundCap.antt) proves that a drop budget D between
0 and 5 V is invariant whenever r(5 − D) ≤ 2D. The full-load
DC point makes that condition necessary for a claim covering
every equilibrium. For 10 Ω, take D = 5/201 V. For a budget
of 250 mV, the corresponding resistance ceiling is 2000/19 Ω.

## What about the processor?

Use the [charge-sharing fixture](CHARGE.md), which gives at
least 2.5 V on the selected terminals throughout the aperture.
[SoundSense](SoundSense.antt) lets the trip point range up to
2 V. Each read gets its own timing, up to ±250 mV of other
offset, and a coupling gain anywhere from −1 to 1. Allow it
to pick the worst instant of the entire supply history. Total
error is bounded by 275 mV. This argument needs no alignment
between the two sampling clocks.

[SoundPickup](SoundPickup.antt) recovers the original read
contract from those equations. In reverse, any previously
admissible charged path works with every such comparator.
[SoundReport.every](SoundReport.antt) uses the two banks of
the same TIA that draws the score. It recovers both complete
chip histories, the crossing, and the [photograph audit](PHOTO.md).
[SoundReport.checked](SoundReport.antt) constructs a witness
for every cold run. The replacement theorem changes the gate
history **seen by the supply**, leaving the underlying program
and TIA alone.

The only path back to the processor in this experiment is
additive pickup at those comparators. The argument assumes
the bounds on precharge, capacitance, drive, leakage and clock
still hold. It leaves open rail-dependent changes in those
quantities, other circuits on the supply, inductive transients,
ground bounce and the receiver's own susceptibility.

## The electricity bill for a perfect race

The [aggregate replay meter](replay/README.md#meter-the-sound-circuit)
checked 61,745,842 TIA samples, including 256 writes to each
volume register. Between countdown expiry and the crossing
write it counted **39,665,220 half-colour periods**, including
11,350,417 with both banks conducting. The combined level
changed 15,614 times and peaked at 16 out of 30.

[SoundPower](SoundPower.antt) integrates the heat rate
(5 − d)i in the pull-up and output banks. At any instant it
lies between (200/201)² and 1 times the ideal rate. For fixed
half-colour periods of 44/315,000,000 s, [SoundTally](SoundTally.antt)
proves that the 31 natural-number counts suffice to compute
the ideal bill. [SoundFilm](SoundFilm.antt) uses those counts
as a separate input. The order matters to the exact voltage,
but every order obeys the same energy bounds.

**25.808318 to 26.067047 mJ** for that branch in that replay.
[SoundPrice](SoundPrice.antt) compares this with the kinetic
energy of the six spots of a [decimal point](ELECTRONS.md)
on any qualifying plate. The mixer spends between **80,296
and 561,234 decimal points**.

The histogram comes from an instrumented simulation, outside
the proof. The heat estimate concerns one timed run. It omits
the lead, audio generation logic, RF stages, TV speaker and
everything else on the console. No assertion about the minimum
electricity required by all possible ways of running the game
follows from this bill.
