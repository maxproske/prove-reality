# How unlucky does Todd have to be?

He can let go of the gas **before the bit flips**. The rest of
the run takes care of itself.

On the [two-gear drive](HUMAN.md), his car normally stops at 14.66.
Change one stored bit of distance at the top of the loop on pass
295. At 5.4776 the car is still racing. The next 60 units put it
exactly on the line at **5.5110**. The TV drops the last two digits.

I moved the accident one pass earlier. Then one later. Then I tried
every loop visit from **175 through 502**. All 328 worked, from the
end of the countdown to the last visit before the finish. Every run
started at reset with the same controls. The original board, cartridge
and player need no permanent change. An electrical error in the
running board is essential to this particular result.

## When does it count?

* At the crossing the cartridge must write the distance before it
  stops the car. The score must belong to that car, with the countdown
  over and the disqualification byte clear.
* Through another 602,398 instructions the checker tests the car at
  **every instruction boundary**. Any change to the six digits,
  stopped flag, eligibility, countdown or distance fails.
* The first complete new picture is 504. We check the timed graphics
  writes for that score and independently inspect all 320 positions
  in each of pictures 504 through 623. That's **39,360 stopped clocks**
  across the sweep. A clock that just passes through 5.51 cannot pass.
* [CoastRest](CoastRest.antt) continues a parked state for any number
  of game updates, including idle mode, with no Reset, Select or
  stick-right restart. [CoastForever](CoastForever.antt) also returns
  to the CPU. At any later visit to the game loop the result must
  still hold unless the loop has reached the reset countdown or blanked
  the clock at or before that visit. This says what the next visit can
  show. It makes no promise that an arbitrarily old machine keeps
  producing pictures.

[CoastCost](CoastCost.antt) reuses the healthy execution bound for
**every** controller tape. An eligible car over the line at a loop
visit has a blank time or at least 5.57. So the minimum number of RAM
bit errors needed for a stored 5.51 in this experiment is **one**.
Nothing requires the rest of the RAM or the program counter to be
reset after the error.

The 328 opportunities are discrete. A real bit flip in the middle
of a CPU read, or before a write that immediately overwrites it, can
behave differently. We have no licence to count every nanosecond
between the visits as a win.

## What would that one bit cost?

Keep the [memory experiment](CELL.md) and cap collected current
at 300 µA. Allow any pulse duration. The chosen storage node starts
at zero, has capacitance 50 fF and loses charge through a conductance
of 50 µS. With time in ns, voltage in V and total incoming charge Q
in fC, the model is

    Q′ = 50 V′ + 50 V       0 ≤ Q′ ≤ 300.

Reaching 2 V takes at least 100 fC on the capacitor. Some of the
incoming charge leaks away while the voltage rises. Could a clever
waveform use less than a short pulse at the current limit?

[ChargeLimit.barrier](ChargeLimit.antt) proves that
(6 − V) exp(Q / 300) cannot fall below 6. This applies **at every
instant**, even on a pulse that peaks early and completely discharges.
Substitute 2 V. The least charge to touch the threshold is
300 ln(3/2) fC. A flat 300 µA pulse attains equality.
A latch right on the threshold may decide either way. Round the
budget up to a whole number of elementary charges and the result
becomes strict.

| Experiment | First budget in elementary charges | Budget in fC | Time at that setting |
| --- | ---: | ---: | ---: |
| 2 V threshold, exact 300 µA | 759,215 | 121.639653 | 0.405465511 ns |
| Threshold ±5 mV, command 295 µA with error ±5 µA | 794,245 | 127.252078 | 0.424173594 ns |

The second budget reserves enough for the highest allowed current.
Even if the entire pulse arrives at the lowest current, it must
beat 2.005 V. The proof allows the current error to vary throughout.
[ChargeLimitNoise](ChargeLimitNoise.antt) uses the worst trajectory
at 290 µA and proves a reserve of at least 300 ln(1160/759) fC.
[ChargeLimitSafe](ChargeLimitSafe.antt) gives a matching construction.
Its margin at the worst threshold is only 0.32 to 0.33 microvolts.
The decimal durations in the table are rounded. The constructions
use the exact charge divided by 300.

These minima are for the stated circuit and uncertainty set.
[CoastPulse](CoastPulse.antt) feeds its latch decision to the
distance update at each of the 328 visits. It assumes the excursion
affects just that node at that instruction boundary. The 6532's
actual capacitance, threshold, leakage, collection geometry and
timing sensitivity have yet to be measured. The table prices
**collected charge**. It gives no cost for selecting that bit or
delivering the pulse.

## Could this happen by accident?

Here is one fully specified bet. From visit 0 through 623 give
each of the 1,024 RAM bits one chance per visit. Require exactly
one upset, at bit 6 of byte 58, at one of the 328 visits above,
and none in the other slots. Even two hits that cancel lose the bet.

[CoastOdds](CoastOdds.antt) counts 638,976 slots and 328 winners.
For independent Poisson counts of equal mean x per slot the chance
per attempt is

    328 x exp(−638976 x).

Borrow [the existing example](RAYS.md#how-much-radiation) with
12.9 neutrons/cm²/hour, 1/60 s per slot and the cross section
of a [different SRAM at one neutron energy](https://doi.org/10.3327/jnst.30.107).
The result is between **one in 21.2706 quadrillion** and **one in
21.2705 quadrillion**. The inputs describe a proxy calculation.
They do not estimate the odds on Todd's console.

Even allowing any uniform rate, the best is one expected upset per
recording. Then the bet wins between once in 5,296 and once in 5,295
tries. More exposure makes multiple errors too common. Other
winning bits, other ways to play, correlated events and a different
choice of time slots all change the experiment.

## Reproduce the sweep

Use the same [local cartridge and emulator](replay/README.md#reproduce-it)
as for the control. From the project root run

    uv run --no-project python -B hardware/replay/window.py \
        --rom "$ROM" --gopher "$GOPHER" -- bazel-bin/dragster

The emulator remeasures the [three instruction counts](replay/window.txt)
at each visit. The `window` command independently runs the
[typed checker](../src/ntsc.rt) from reset 328 times. A row is a
hint about where to look. Passing requires the states and transitions
in [Coast](../specs/Coast.antt). Omit `--gopher "$GOPHER"` to run
just the checker, or omit the command after the separator to run
just the emulator.
