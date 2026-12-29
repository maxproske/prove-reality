# Can a 2600 check why it can't go faster?

The original [search](../../src/search.rt) fills 655,360
two-byte entries per turn. You can give the driver a different
car every turn and **still** prove the 167-turn minimum. This
version needs just 48 one-byte numbers at one speed and 48 at
the next. A 2600 has 128 bytes of RAM.

After 166 turns the most distance even this imaginary driver can
have covered is **24,816**. The line is at **24,832**. On turn
167 one real sequence of controls gets to **24,854** in the
[rules](../../specs/Rules.antt).

## A ten-number certificate

Count the times you failed to accelerate. Call that number k.
Successful accelerations add exactly two to your speed. Every
other turn loses ground on that schedule. After j turns your
speed is at most twice j minus twice k.

There's a second limit. Here is the entire claim the checker
has to establish about top speeds.

| Lost turns | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 or more |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Speed limit | 0 | 32 | 64 | 111 | 165 | 189 | 205 | 221 | 237 | 253 |

Take the smaller of the two limits, then the best of the ten
answers. Now imagine taking the best answer on **every** turn,
even if it takes a different gear, tachometer or history each
time. Add turns 0 through 165. The rules count speed at the
start of a turn, including one that blows the engine.

[PocketSum](../../proofs/PocketSum.antt) checks the addition.
[PocketProof](../../proofs/PocketProof.antt) proves it covers
arbitrary inputs, even shorter lists and blown engines.

## Why believe the ten numbers?

A shift takes a turn with no acceleration. With two such turns
you can't get past second. The top speed in second is 64,
including a possible overshoot. Even in fourth you can't get
past 253. That leaves just six numbers to check.

Keep a ceiling on the engine speed for each of the six counts
and eight engine phases. The value in a cell is one plus the
highest allowed tachometer. Zero means impossible. For three
lost turns track third gear. For four through eight track fourth.
The lower gears have their own speed limits.

At speed s there are two ways in.

* **Accelerate from s − 2.** Use the previous phase in the same
  row. Give the driver the biggest legal rev count. The extra
  drag penalty can cost one rev, so starting higher can never
  leave the engine worse off.
* **Lose a turn.** Use the previous phase one row up. Grant as
  many as three revs for coasting. Braking down from s + 1 in
  fourth leaves at most floor(s/8) revs. That fact removes any
  need to know the next column. Give away a full tachometer on
  entry from second at up to 64, and from third at up to 127
  after at least five lost turns.

Take the larger answer. If the claimed speed limit has been
exceeded, the cell must be zero. The columns for even and odd
speeds can be checked separately. Each depends only on the
previous column of the same parity and earlier rows of itself.

[PocketRule](../../proofs/PocketRule.antt) specifies that check.
[PocketStep](../../proofs/PocketStep.antt) proves the local facts
from the rules, and [PocketCap](../../proofs/PocketCap.antt)
proves by induction that the cells cover all 512 starts and
all four controls at every turn. The checker need never list
the histories of the losing drivers.

## Check it with Rattle

From the project root, regenerate the proposed witness and
check the theorem as part of the usual [build](../../PROOF.md#running-it).

    uv run --no-project python -B tools/pocket/certificate.py | cmp - proofs/PocketData.antt
    bazel build //:dragster

The Python calculation is outside the trust boundary.
[PocketCheck](../../proofs/PocketCheck.antt) checks all 12,192
cells of [PocketData](../../proofs/PocketData.antt) including
zeros. [PocketResult](../../proofs/PocketResult.antt) combines
the bound with the [ten-press route](../../proofs/Routes.antt)
and proves the original `Fastest 167`, `GameHalf` and conditional
screen theorems.

This work depends only on the fixed rules. The [normal
checker](../../src/lowest.rt) still has to check that **your**
cartridge implements those rules. It still has to replay a
witness on those bytes to prove that 5.57 occurs. To rerun the
old exhaustive calculation as an independent check, use

    "$(bazel info bazel-bin)/dragster" search

### Did this make the big check faster?

I couldn't measure an improvement to the full `dragster screen`
command. Three hyperfine runs on the same dump took 472.94 ± 9.06 s
with the old search and 466.66 ± 38.73 s with the new certificate
on a busy Mac running the x86-64 binary in Docker. Both still
check the cartridge. What changed is that the whole argument
about the car now fits in front of me on a 2600.

## Run it on the Atari

The Atari can check why it can't go any faster **before the
car could have finished**. The checker takes about 1.49 seconds
at the nominal [clock rate](../../hardware/BEAM.md). The race
clock would need 5.5778. The two clocks count different things.

Build a standalone 2 KiB NTSC diagnostic in a new file.

    uv run --no-project python -B tools/pocket/build.py proof.a26

Open `proof.a26` as a standard 2K cartridge in an NTSC emulator.
No controls are needed. There's no vertical sync while it's
doing the math. Give the TV a moment to lock when it starts
drawing. The screen should read

    PROVED
     5.57

    166   24816
    END   24832
    167   24854

The SHA-256 of this build is
`89db96aad1b61292f884845117f9ea0822a1c401ef6be6313ee11d62ce36a1b9`.
The cartridge contains an original [assembly program](check.s),
the limits, a way to win and [three report pages](display.py).
It needs no game dump. The first 707 bytes contain the computation
and its data. Most of the rest goes to typesetting the answer.

### What's the processor actually checking?

At reset it clears all 128 bytes of RAM. It keeps two 48-byte
columns in $80–$DF. It fills 254 columns, verifies the limits,
then adds the 166 best speeds. If the sum even **ties** the
finish line, the proof fails. Only then does it try to drive a
car over the line following the ten-press route.

| At the first fetch at $FB00 | Little-endian value |
| --- | ---: |
| $F0–$F1, upper bound | 24,816 |
| $F2–$F3, winning distance | 24,854 |
| $F4, accepted | 1 |

The program only selects the page with those numbers if it
accepted **and** both computed words match. Another passing
pair gets “NEW PROOF”. A failed check gets “REFUSED”.

### How do I know the Atari did the work?

[Generate the hardware proof](../../hardware/README.md).
[proof.py](proof.py) embeds every byte of the assembled image
and proposes cut points using [hints.py](hints.py). A wrong
guess makes a proof fail. No execution log is an input.

1. [PocketBoot](../../hardware/PocketBoot.antt) runs the first
   713 instructions from the reset vector with **any** RAM,
   registers, flags and stream of replies from the rest of the
   console. The indexed stores consume 38 peripheral reads.
   Their contents don't matter.
2. The kernel executes the [6507 spec](../../cpu/specs/Step.antt)
   between consecutive checkpoints. It checks the PC, registers,
   flags, all RAM, read index and ticks at each join.
   [PocketBus](../../hardware/PocketBus.antt) shows that packing
   RAM into one integer preserves the ordinary 13-pin Atari bus.
3. [PocketColumn](../../hardware/PocketColumn.antt) reads the
   table back **from that Atari's RAM** as the columns go by.
   [PocketTurns](../../hardware/PocketTurns.antt) checks every
   maximum and prefix sum and every state entering a turn of the
   winning tape. After **651,857 instructions and 1,772,612 active
   CPU clocks** the [verdict](../../hardware/PocketVerdict.antt)
   supplies a safe table for the same proof of `Fastest 167`.
4. [PocketPoster](../../hardware/PocketPoster.antt) gives a
   separate drawing of the desired page, with a reader for the
   small and large numerals. [PocketReceipt](../../hardware/PocketReceipt.antt)
   relates the printed numbers to the actual words in RAM, the
   limit on every shorter run and the distance of the winner.
5. [PocketShow](../../hardware/PocketShow.antt) proves that
   another 26 instructions set up the page. On **every** lap
   through the display loop [a passive observer](../../hardware/PocketTap.antt)
   sees the [required writes](../../hardware/PocketPaint.antt)
   at their exact CPU cycles. That includes the mid-line switch
   to the right half, every sync and blanking change, and the
   wait at the end of each line. There are 4,054 instructions
   and 12,711 active clocks per frame. Releasing each WSYNC at
   the next line boundary gives 262 × 76 = 19,912 clocks.

This proves execution of **this** certificate and program from
the reset vector on the instruction model. The kernel supplies
the general argument that the table covers every play. The Atari
doesn't run the Rattle kernel or inspect a second cartridge.
The numeric page is fixed artwork selected by the result.
The proof reaches the writes to the video chip. The check below
goes further on a particular simulated board. A test on a real
console is still open.

### Make it fail

With the [pinned local sources](../../hardware/replay/README.md#reproduce-it),
run the following in the project root. The output directory must
not already exist. Omit the last argument to skip the linked
switch replay.

    bash tools/pocket/check.sh /tmp/pocket-test /perfect6502 /Gopher2600 /Sim2600

This also produces `proof.png` from Gopher2600's NTSC colours.
[The audit](audit.py) checks the emulator's intermediate
numbers against the certificate and compares all 128 final
bytes with a CPU switch replay. The independent
CPU counts 1,772,621 clocks including reset and the report fetch.

* Change the zero limit to one, or lower any of the other nine
  by one. Each change fails before the addition.
* Replace 111 by 126. The sum becomes 24,831 and still passes.
  Try 127. The sum becomes 24,832. The checker refuses to certify
  a win on turn 167 because turn 166 might suffice.
* Move the first pull from turn 10 to turn 9. It still wins, by
  20. Try turn 8 and it falls short at 23,396. Turn 11 blows
  the engine with 892 on the odometer.

The emulator comparison covers two full visible pictures on
each of the three pages, 184,320 colour clocks. With the CPU
and TIA switch models [wired together](../../hardware/replay/link.c)
the unmodified program reaches the verdict with zero waits and
identical RAM. The [pin check](board.py) starts at the first
VSYNC write. All **681,892** colour clocks agreed including
332,982 blank ones. That's eleven complete frames and the first
24,796 clocks of the next, with no search for a favourable
alignment.
