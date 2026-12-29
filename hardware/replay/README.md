# Both players have 5.51. Neither has finished.

I ran the CPU and TIA switch simulations together from reset, then
looked for the shape of the decimal point in the video output.
[compare.py](compare.py) finds both clocks and reads the glyphs
against the cartridge font before it looks at either car's RAM.

| Picture | Player 1 | Distance out of 24,832 | Player 2 | Distance |
|---:|---:|---:|---:|---:|
| 505 | 5.51 | 24,424 | 5.51 | 0 |
| 506 | 5.54 | 24,677 | 5.51 | 0 |
| 508 | 5.57 | 24,929 | 5.54 | 0 |

The first car finishes on picture 508 with no disqualification.
[The proof](../../PROOF.md) explains why the distinction matters.

## Check a 5.51 that stays put

There is a [different drive](../HUMAN.md) that stops exactly on the
line if a single distance bit changes. The unaltered control takes
14.66. [Replay both](SPEED.md) from reset and compare 120 complete
redraws after each finish. Neither car uses the recording above.

## Reproduce it

Use a new, empty output directory with at least 2 GB free. You'll need
Bash, Git, shasum, uv, a C compiler, Go and the [NTSC dump](../../PROOF.md#running-it).
Use clean source checkouts at these revisions.

- [perfect6502](https://github.com/mist64/perfect6502/tree/09fc542877a84318291aa42dab143a3e2c3db974)
- [Sim2600](https://github.com/gregjames/Sim2600/tree/af3bc453e253172503967ffb826377517b95a62a)
- [Gopher2600](https://github.com/JetSetIlly/Gopher2600/tree/b0ed48a385d1148fb77b982c275ddb648f63a86e)

For the standalone [proof cartridge](../../tools/pocket/README.md#make-it-fail),
use its separate command. It uses these same three chip and emulator
sources, starts at $F800 and needs no game or controller tape.

For the game, pass absolute paths. The second argument is this repository's root.

    bash /project/hardware/replay/run.sh /rom /project /perfect6502 /Sim2600 /Gopher2600

Set `REPLAY_FAST=1` to use the [local switch cache](SPEED.md#what-gets-reused).
The default still runs every solve. Both paths produce the same files.

The script builds the solver locally. The [controller tape](../../tools/timing.sh)
and cartridge are the gameplay inputs. The Gopher2600 frames are for
comparison only. Keep the cartridge, netlists and generated files local.

You can also feed the same capture to the [verified photograph
reader](../PHOTO.md). From the project root, set `REPLAY_DIR` to
the output directory and `ROM` to the original dump.

    uv run --no-project python -B hardware/replay/photograph.py \
        --rom "$ROM" --capture "$REPLAY_DIR" -- bazel-bin/dragster

This checks all 549 numeric strips, including the live 5.51s, using
the digital colour levels as input. The other 117 strips include
the G in GO, which the numeric reader doesn't recognize.

## Change one distance bit

Repeat the game run from a second empty directory. Leave
`REPLAY_MIX` unset. This run changes bit 1 of the distance
high byte between instructions at the top of the loop after
VSYNC 295. Both simulators apply the change independently.

    REPLAY_UPSET=1 bash /project/hardware/replay/run.sh /rom /project /perfect6502 /Sim2600 /Gopher2600

From the project root compare both result directories.

    uv run --no-project python -B hardware/replay/twins.py "$NORMAL" "$UPSET"

[The comparison](twins.py) requires identical controller tapes.
It checks the changed positions in every picture against the
independent Gopher2600 frames. Both clocks match across recordings
on pictures 504 and 505 with 351 differences elsewhere in each.
In all, 213 pictures change in 69,264 places, including 65 in
the clocks. [Which 5.51 won?](../TWINS.md) explains which parts
of this comparison are also proved for the timed board.

## Meter the sound circuit

Set `REPLAY_MIX=1` on the same run in a fresh directory.
[The meter](mix.h) checks both sets of gates and latches on
every half-colour sample. It compares each volume write to
the nibble previously presented by the CPU. The counters
start on the write that takes $8D from one to zero and stop
just before the write taking $BA from 96 to 97. The probe
changes no input and records only aggregate counts.

    REPLAY_MIX=1 bash /project/hardware/replay/run.sh /rom /project /perfect6502 /Sim2600 /Gopher2600

The script checks the observations against the natural-number
table in [SoundFilm](../SoundFilm.antt). The histogram is an
empirical input to the [mixer bill](../MIXER.md). The formal
error bound on CPU reads holds for every volume sequence.
To recheck an existing run, or test the aggregate format without
a recording, use

    uv run --offline --no-project python -B /project/hardware/replay/mix.py events
    uv run --offline --no-project python -B /project/hardware/replay/test_mix.py

## Find the floating wires

[islands.py](islands.py) searches every bit lane for the five
[charge-sharing shapes](../ISLANDS.md). It needs the same
[Visual6502 revision](https://github.com/trebonian/visual6502/tree/d8ecc129b34e0eaf320e0400fcf33329475bdb1e)
as the proof generator. It checks the switch file digest. Use
Python 3.10 or later. From the project root, with `V` and
`REPLAY_DIR` set to absolute paths, try these.

    uv run --offline --no-project python -B hardware/replay/test_islands.py
    VISUAL6502="$V" uv run --offline --no-project python -B hardware/replay/test_islands.py
    uv run --offline --no-project python -B hardware/replay/islands.py "$V" "$REPLAY_DIR/boot.bin" --query A0
    uv run --offline --no-project python -B hardware/replay/islands.py "$V" "$REPLAY_DIR/nodes.bin"

The first test uses a small synthetic graph. The second enumerates
all 16 previous bit patterns, eight switch settings and each
individual outside gate on the real lanes, comparing both scanners
with a graph walk. It also checks word and block boundaries,
partial final groups, flipped results and broken inputs.

The optional query name ends in the lane number, 0–7. `A0` is
the t53 pair. `B5` is the right pair on bit 5. `AC` and `CB`
are triples. `ACB7` includes all four nodes of the last lane.
By default the first tested sample is 712. Use `--start` to set
this for other release delays. `--stop` is exclusive. The row
before the first tested sample supplies the old bits. Each file
stands alone, so the first row of a late window is never tested
as a transition from an earlier capture.

`--probe` defaults to sample 18,424. The report shows how many
matches came before the probe, whether the probe matched, and
the number of matches with at least one unexpected low output.
A probe outside the tested range always reports zero. The bitmap
digest includes one bit per row up to the stop, starting at the
file's first row. Untested bits and unused high bits are zero.

### Optional packed history

The full-length measurements use a separate private witness
recording. `run.sh` produces two shorter raw windows. Its
controller file named `keys` is unrelated to the packed columns.
Set `FILM` to the directory with the original packed `keys` and
`columns`. Both hashes and lengths are pinned in the script.
The first word contains 61 samples and subsequent words contain
64. Each index points at a 57-word column. The final sample
closes the CPU loop. The packed reader requires a little-endian
machine. The RIOT anchor and cartridge are unnecessary for the
mask search.

    uv run --offline --no-project python -B hardware/replay/islands.py "$V" "$FILM"
    uv run --offline --no-project python -B hardware/replay/rotate.py "$V" "$FILM" "$ROM"

[rotate.py](rotate.py) independently selects `ROR zp,X` fetches,
checks the matching instruction starts, addresses, gate levels,
carry and RAM writes, and compares all predicted four-node hits
with the scanner. For the two gear locations it also checks the
preceding shift and carry command. It flips observations in
memory to test the checks. The original files stay read-only.

To compare throughput, first verify the files. Use `--skip-hash`
only for timing unchanged, already-checked inputs. Both searches
check the resulting pin levels as well as the candidate positions.

    scan="uv run --offline --no-project python -B hardware/replay/islands.py '$V' '$FILM'"
    hyperfine --warmup 1 --runs 4 "$scan --check"
    hyperfine --warmup 1 --runs 4 \
        "$scan --skip-hash --query A0 --scalar" \
        "$scan --skip-hash --query A0"
    hyperfine --warmup 1 --runs 4 \
        "$scan --skip-hash --scalar" "$scan --skip-hash"

The full scalar batch takes about two hours including the warmup
on the machine used for the [comparison](../ISLANDS.md#how-fast).
Compare the reports themselves from the project root.

    out=$(mktemp -d)
    uv run --offline --no-project python -B hardware/replay/islands.py "$V" "$FILM" --scalar > "$out/scalar"
    uv run --offline --no-project python -B hardware/replay/islands.py "$V" "$FILM" > "$out/packed"
    cmp "$out/scalar" "$out/packed"

## What I checked

[link.c](link.c) drives the CPU clock from TIA PH0 and connects RDY.
CPU PHI2 reaches TIA CLK2 one half-clock later. The startup state uses
seed 2 for the TIA, RAM cleared to zero and a behavioural RIOT timer.
[startup.py](startup.py) checks the sampled reset levels, both vector
reads, the first five opcode loads, the registers after SEI, CLD
and LDX, the LDX operand and counter signals, and both RSYNC writes.
For LDA it checks the operand, decimal adjustment controls, accumulator,
zero and negative flags and next PC at samples 51 and 53.
For STA zp,X it checks the operand, dummy read, indexed address,
accumulator write and TIA input one half-clock after the CPU drives it.
For the original cartridge it follows all 256 iterations of the clear
loop, including the 42 and 68 held CPU cycles after writes to $02 and $42.
It checks the WSYNC feedback and RDY pin at every intervening half-clock,
including the low phase where RDY has risen but the CPU still holds
the previous stop decision. Of the 76 initial CPU phases, only phase
zero predicts both waits in this trace. Ignoring RSYNC predicts 56
cycles for the second wait. Ignoring chip select introduces two
spurious waits at $82 and $C2. For both waits the replay also searches
backwards from the write for the horizontal counter seed, checks all
57 advances and predicts the accepted read from that seed.
For $42 it also checks the offset from the $03 RSYNC pulse, the
counter seed six half-clocks later and nine intervening lines
without another reset before the independently located line start.
It checks the stack transfer (TXS), increment and flags (INX), and
whether the read at $F00C is discarded or starts an instruction (BNE).

To vary the reset release by 0 through 75 CPU cycles, run this in
the output directory with the same cartridge and compiled solver.

    seq 0 75 | xargs -P 4 -n 1 sh -c './link /rom --reset-delay "$1" <keys' sh

Each run starts from the same switch initialization and stops at
the $43 store. It checks all 68 store addresses, values, cycle counts
and accumulated waits without writing capture files. At $02 the wait
is zero for phase 0 and 76 minus the phase otherwise. At $42 it is
always 68 in these runs. The probe also checks nodes 406 and 332
at the $02 write, including the late strobe at phase 1. From this
write through acceptance it checks the latch feedback and TIA ready
output every half-clock, and CPU RDY at each read attempt. This
samples one initial chip state.

[opcodes.py](opcodes.py) checks the two saved windows separately.
It compares accepted fetches with the cartridge and the instruction
register, checks the branch decision against the flags and reconstructs
each load address from the operands, index registers and pointer reads.
In the intact run it checks the destination, data and flags on
3,737 loads. The 12,063
fetches cover 69 of the 75 opcode bytes at the 778 starts in `Flow`.
The windows miss $16, $36, $66, $76, $79 and $F5. These counts describe
one run. They say nothing about what other inputs can reach.

The intact run used 10,290,865 CPU clocks, including 2,065,298
held clocks. The score in the switch simulation starts 83 colour
clocks after the start of horizontal blanking. I compared it with
visible column 15 on line 110 of the reference. All 213,120 samples in
the two 40 by 8 score strips matched over 333 pictures. The 160 by
192 crop still had 12,848 differences elsewhere.

These are digital video controls before analog output. This checks
one controller history. The [switch proofs](../README.md) spell out
what still has to hold for the general result.
