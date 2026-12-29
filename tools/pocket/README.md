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
