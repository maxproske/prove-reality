# Can one bad RAM bit give 5.51?

Yes. On the same NTSC cartridge, a single flip during play or a single bit stuck from power-on can leave a car over the line, stopped and eligible, with 05 51 in the first two clock bytes.

[Flipped and Stuck](specs/Faults.antt) are separate existence proofs. Each changes one assumption of [Bound](specs/Bound.antt), which requires RAM to keep the last value written. The solar flare is a what-if. The model changes a memory bit directly. It says nothing about the cause or likelihood of a fault, the pixels on a TV, or what happened in 1982.

## Check the three examples

After the [normal build](PROOF.md#running-it), set `ROM` to your cartridge dump. Each command should end in `proved`.

    bin="$(bazel info bazel-bin)/dragster"
    tools/fault.sh "$ROM" "$bin" flip BA 1 1400
    tools/fault.sh "$ROM" "$bin" stuck B7 2 0
    awk 'NR == 1610 { $1 = "FF" } NR <= 1618' tools/557.inputs > 561.inputs
    tools/fault.sh "$ROM" "$bin" flip B5 4 1408 561.inputs

- **Distance.** Flipping bit 1 of $BA at picture 1400 adds 2 to the high byte of the distance. That puts the car 512 units ahead on the [24,832-unit scale](hardware/replay/README.md). It finishes in 165 turns instead of 167. The clock counts normally to 5.5110.
- **Clock rate.** Hold bit 2 of $B7 low from power-on. The same driving takes 167 turns, but the hidden clock byte loses precision and the clock ends at 5.5110.
- **Clock digits.** The one-line edit omits the last shift, making a 168-turn run worth 5.61. Clearing bit 4 of $B5 at picture 1408 takes a tenth off the clock.

The [driver](src/witness.rt) supplies the bit, timing and inputs. The [proved checkers](src/fault.rt) replay the processor and verify the result. The checkers certify the specified bit, instruction counts and lane. The explanations above describe these particular runs.

## Which bit, when?

I ran two intersecting sweeps of the same 1,620-picture recording.
At picture 1400, I tried every bit in the 128 bytes of RAM. **One of
1,024 worked.** It was bit 1 of $BA. Then I held the address and bit
fixed and tried every picture boundary, including power-on.

**345 worked**, in 24 separate stretches from picture 1123 through
1607. All left player one at 5.51 on picture 1610. Even the longest
stretch, 1123 through 1331 inclusive, ends before the original
example. The next opportunity is picture 1350.

    out=$(mktemp -d)
    uv run --no-project python -B tools/strikes.py "$ROM" "$bin" one
    uv run --no-project python -B tools/strikes.py "$ROM" "$bin" bits > "$out/bits"
    uv run --no-project python -B tools/strikes.py "$ROM" "$bin" time > "$out/time"

[The script](tools/strikes.py) checks the file identities and asks
the usual checker about each case. It distinguishes a miss on this
tape from a failure to reach the next picture, and stops on a refused
proof. The positive answers each have their own CPU check. The
picture labels and counts are replay results. A different play or
a different instant within the same picture could change the answer.

Check both reports against the [24 ranges](hardware/RayDates.antt)
and the recorded instruction counts.

    uv run --no-project python -B tools/audit_strikes.py "$out/bits" "$out/time"
    uv run --no-project python -B tools/test_strikes.py

[How often could this happen?](hardware/RAYS.md) gives separate
answers for picture 1400 and for [any of the 345](hardware/RAYS.md#what-if-i-take-any-of-the-345).
The real hardware response is still unknown.

## Does a photograph settle it?

On a second, [cycle-timed recording](hardware/TWINS.md), changing
the same bit at the top of the loop after VSYNC 295 gets the car
104 units over the line while its intact twin is 408 short.
Both draw exactly the same 5.51 in the score strip.
[A one-node circuit](hardware/CELL.md) gives an example of two
pulses that decide between these outcomes.

## After the finish, exactly which clocks are one bit from 5.51?

[Recorded](specs/Bound.antt) is part of the normal cartridge proof. Every eligible nonblank finish is an exact multiple of 0.0334 seconds. Flipping one bit anywhere in its three stored clock bytes can give the visible bytes 05 51 **if and only if** the original clock is one of these three.

| Turns | Original clock | Player 2 bit to clear |
| ---: | ---: | --- |
| 171 | 5.7114 | $B6 bit 5 |
| 225 | 7.5150 | $B4 bit 1 |
| 764 | 25.5176 | $B4 bit 5 |

So a finished **5.57 needs two bits** ($57 XOR $51 = $06). The 5.61 example above changes a running clock, before a later carry.

To check all three cases, delay the ten-press run in neutral. Each replay checks the result immediately, with zero instructions after the flip.

    tools/fault.sh "$ROM" "$bin" flip B6 5 534  <(awk -v delay=4   -f tools/buttons.awk)
    tools/fault.sh "$ROM" "$bin" flip B4 1 646  <(awk -v delay=58  -f tools/buttons.awk)
    tools/fault.sh "$ROM" "$bin" flip B4 5 1718 <(awk -v delay=597 -f tools/buttons.awk)

This classification covers stored clock bits after a normal finish. A fault during play, a stuck bit, or a change to how digits are drawn is a different question.
