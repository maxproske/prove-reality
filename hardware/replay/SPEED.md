# Does the faster Atari still stop in the same place?

**Yes.** On the [one-bit drive](../HUMAN.md), the last running
position is 24,772. The next 60 units put the car exactly on
the line. After another 120 pictures the clock still holds
**5.5110**, the stopped flag is set and the car is eligible.

## Replay it

Use the [pinned checkouts and local NTSC cartridge](README.md#reproduce-it).
From the project root, set `OUT` to a directory that does **not** exist
yet. Use a new directory for each invocation. Start with just `line`
if you only want the short race.

    uv run --no-project python -B hardware/replay/held.py \
        --rom "$ROM" --cpu "$CPU" --tia "$TIA" --gopher "$GOPHER" \
        --out "$OUT" line control six twenty-five fifty-five seventy-five

[held.py](held.py) boots the CPU and TIA from scratch for each race.
Gopher2600 boots separately. Both get the same cartridge and controller
levels. For `line`, each independently changes bit 6 of the distance
high byte at loop visit 295. No clock byte is changed. Add `--plain`
to use the original uncached switch solver.

| Drive | Stopped time | Distance | Complete pictures checked |
| --- | ---: | ---: | ---: |
| line | 5.5110 | 24,832 | 504–623 |
| control | 14.6626 | 24,888 | 1,052–1,171 |
| six | 6.5130 | 25,026 | 564–683 |
| twenty-five | 25.5176 | 24,852 | 1,702–1,821 |
| fifty-five | 55.5108 | 24,836 | 3,498–3,617 |
| seventy-five | 75.5174 | 24,840 | 4,696–4,815 |

The switch trace counts CPU instruction fetches, excluding waits.
Its four segment counts must match the [timed board](../../src/drives.rt).
Both machines have to agree on the loop states around the crossing.
We start comparing the video on the **next** complete redraw.

All six passed. Each run matched all 38,400 score samples and all
3,686,400 samples in the 160 × 192 visible crop. The score is inside
that crop. The comparison checks the first eight positions of lines
105, 123, 202 and 220 for explicit blanking. The switch trace uses
`0x80` there and Gopher2600 uses `0xff`. A different blanking pattern
fails. No optical transfer is applied to either recording.

## What gets reused?

[memo.c](memo.c) learns how each chip settles after a drive. A miss
runs the pinned solver and records the node values and external pulls
it consulted. A hit requires the same work list and an exact match
on those inputs. The solver applies only the bit changes that the
original calculation made. Nodes outside the read set keep their
charge. An unchanged, isolated pin can also be left alone.

The tree, last result and phase hints only select candidates. A hash
collision cannot bypass the bit comparison. A newly driven pin or a
full table invalidates prior entries. Each process starts empty. The
default tables reserve about 1 GiB of address space per chip, with
pages used on demand. [prepare.py](prepare.py) only enables the
instrumentation for the exact solver source it knows how to observe.

This is an engineering check on the two digital chip simulations.
RAM and the RIOT timer still use the [board model](link.c). Rattle
uses its own checker. Its [proof](../LEDGER.md) has no cache premise.

## Measure it

For a prefix, give [speed.sh](speed.sh) the directory from the
`line` run and a number of CPU ticks. It needs hyperfine. It builds
both versions with the same compiler options, compares all 76 reset
phases and runs each timing in a fresh process. A third build with
2,048 slots forces evictions and reruns the original calculation on
each cache hit, checking every node word. The script compares the video,
events and diagnostics of all three. The prefix marker cannot qualify
as a finish.

    RUNS=2 bash hardware/replay/speed.sh "$ROM" "$CPU" "$OUT" 1250000

For the **whole** 12,580,598-tick drive, time the already-built
binary in a scratch directory. Use absolute paths. Repeat with
the `--plain` build for the reference. Allow enough time for it.

    export OUT ROM
    scratch=$(mktemp -d)
    (cd "$scratch" && hyperfine --runs 3 \
        '"$OUT/link" "$ROM" --line 1172 <"$OUT/line/keys" >events 2>run.log')
    for f in dual.bin events run.log; do cmp "$scratch/$f" "$OUT/line/$f"; done

### Measurements on an Apple M5 Pro

The original complete simulation took **1,878.3 s** in one timed
run. Two batches of three fast runs averaged **36.59 s** under load
and **18.37 s** with less competition. That is about 51× and 102×
against that single reference. The machine load changed. These are
observed wall times, with no guarantee of a fixed multiplier.

For a tighter comparison we built **both** solvers with `-O3 -flto`
and stopped at identical tick counts. Each time below is a mean.

| CPU ticks | Plain | Cached | Runs each, plain / cached | Speedup |
| ---: | ---: | ---: | ---: | ---: |
| 1,000,000 | 115.12 s | 2.415 s | 3 / 5 | 47.7× |
| 1,250,000 | 72.96 s | 2.022 s | 2 / 2 | 36.1× |
| 4,000,000 | 294.08 s | 6.458 s | 2 / 4 | 45.5× |

The 1,250,000-tick row is the `speed.sh` command above. It passed
the audit with forced evictions. The rows were timed under different
loads. The shortest two captures end before the first stored video
sample. The four-million-tick check compared 1,350,003 video bytes.

The speed ratios cover only the switch process. In the last batch,
generating sources took 0.05 s and compiling the fast C binary took
0.26 s. The separately built emulator took 1.43 s to replay the
drive. Comparing its output took 0.10 s. Building the emulator and
checking the proof are separate jobs.

We compared every saved video byte, event, input and log against the
uncached switch run for `line`, `control` and `six`. The three longer
uncached comparisons cover prefixes of 22, 36 and 36 million ticks
respectively. All six fast simulations went to the end against
Gopher2600. Both older [twin recordings](../TWINS.md) also matched the
uncached boot, node and video traces in full. Flipping one bit of a
cached change in a scratch build made the audit abort. Restoring it
passed. These checks cover the runs listed here.
