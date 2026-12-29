# How the CPU writes a one without driving it

I looked for every time [stored charge decides a bit](CHARGE.md)
in one long recording. There were **42,344,066** matches. Of those,
only **1,731** involved an entire four-wire chain. Every one was
on bit 7. Why?

## One bit has a different switch

A right rotate takes the bottom bit of a byte out into the carry
flag. It puts the old carry in the vacated place at the top. The
6507 has to do both things even when those two bits differ.

The CPU has a common switch control, 129, for sending bits 0–6
of the ALU result onto the internal bus. There's a separate control,
214, for bit 7. Here are the actual nodes of that lane.

```
                     ┌──[214]── 765 ──[1123]── ground
                     │
     1522 ──[549]── 1001 ──[1060]── 493 ──[859]── 1535
     ALUA7           SB7            IDB7           ALUB7
```

During the rotate's last low phase, 129 is on and 1123 is high.
[RotateCarry](RotateCarry.antt) follows a copy of the original
carry through nodes 1321, 1447 and 1333. The flag itself can
already hold the next value. That saved copy controls 214.

* **Carry zero.** 214 turns on. IDB7 has a path through 1001
  and 765 to ground.
* **Carry one.** 214 stays off. Both buses were precharged.
  [The four terminals](RotateBus.antt) connect to each other.
  No conducting path leaves them. The electrical bounds force a
  one at the sampling time.

The processor still has to drive its output pad. The internal bus
sets a plate at node 158, which holds the inverted bit when the
bus starts changing again. [RotateOutput](RotateOutput.antt)
follows it through the output register and both pad drivers.

### What Rattle checks

[RotateMemory.rotate](RotateMemory.antt) applies to **any**
electrical history after the startup interval with the specified
[feedback](RotateFlag.antt), [timing and gate levels](RotateSequence.antt).
It starts with the carry at the fetch sample. It requires neither
value of the carry, nor the answer at any of the four terminals,
nor the new RAM contents.

| Sample relative to the opcode fetch | What to check |
| ---: | --- |
| 0 | Incoming carry on 32 |
| 18 | Operand read, carry saved on 1321 |
| 21 | Copy on 1447 |
| 24 | Inverted copy on 1333 during the old-value write |
| 25–27 | The four-node query matches exactly when the incoming carry is one |
| 27 | Node 158 samples the complement |
| 30 | Pin 1349 presents the original carry as D7 |
| 31 | After an addressed RAM write, bit 7 of that cell holds the original carry |

[RotateMemory.committed](RotateMemory.antt) uses the bit storage
law. The companion readback theorem uses the board contact law
after RAM initialization and requires no intervening write.
The proof is for this control window and the high bit. It doesn't
prove that every opcode fetch produces the window. The [replay](replay/README.md#find-the-floating-wires)
checks the window, the effective address, all eight bits of both
writes and the outgoing carry independently.

## Counting all the shapes

[ChargeBoundary](ChargeBoundary.antt) proves that if every node
on a list can be reached from the bus, the component is exactly
that list iff no conducting channel crosses its boundary.
[ChargeSearch](ChargeSearch.antt) builds the list from the three
pass gates, keeping a disconnected end off it. The search
no longer needs a graph traversal at every sample.

There are five [patterns](ChargePatterns.antt). A and B are the
load gates and C connects the two buses. Only an attached bus
needs to have been high. If A is the only load it must have been
low. B lacks the storage label, so it needs the test regardless
of its previous bit.

| Shape | Components counted across all eight lanes |
| --- | ---: |
| A, left pair | 12,171,383 |
| B, right pair | 30,170,952 |
| AC, left load and both buses | 0 |
| CB, right load and both buses | 0 |
| ACB, both loads and both buses | 1,731 |

Counts are **component-samples**. A connected chain has two
eligible bus roots and is counted once. One physical operation
can qualify on consecutive samples. No selected component had a
low result. The two triples are possible local switch settings
even though neither occurred in this recording.

[ChargeColumns](ChargeColumns.antt) translates the tests to
integer bit operations on whole columns. [ChargeBlock](ChargeBlock.antt)
checks the three-bit gap after sample 60, the predecessor across
block boundaries and equality with the electrical guard in both
directions. The theorem allows arbitrary column contents and
widths. Reading files, deciding which samples to feed it and
running the Python implementation remain outside the proof.

## One recording

I used the private 92,452,094-row packed joint history, with
the last CPU row closing the loop at row 61,867,261. I tested
samples 712 through 92,452,093. The last sample includes that
closing transition. The switch and storage tables matched all
201 incident channel entries on the 32 terminals.

I then searched separately for accepted fetches of `ROR zp,X`
using the external clock, read, SYNC, ready and data pins.
The cartridge and the instruction latches agreed. At the two
13-bit addresses where it runs I found the following counts.

| Address | Carry zero | Carry one |
| --- | ---: | ---: |
| `$144C` | 0 | 12 |
| `$14DB` | 536 | 565 |

Every one of the 577 set carries accounted for three matches.
The entire predicted bitmap agreed, with no extra or missing
samples. That's a fact about one recording. For the CPU's general
obligation we still need all five patterns.

The twelve writes at `$144C` [put the clutch in](CLUTCH.md).
The replay also checks that ALUA7 was high before each set-carry
pulse, selecting one of the two electrical profiles.

### Back to the fire button

The [t53 experiment](../COOL_THINGS.md#one-transistor) at 18,424
was the **133rd** two-node opportunity on SB0. Its first match
was at 724. The packed scan and an independent row-at-a-time
implementation both found 1,828,503 positions. They returned
the same SHA-256 of the bitmap, including zero bits before 712
and zero padding to a whole byte.

```
1c5766171ae957220c8da025c9884cc37d72068c5151b52b10d6900b68ea5b34
```

The fresh [switch simulation](replay/README.md) is a different
history. In its first 30,655 samples the first t53 match is at
718. Two matches moved six samples earlier. Across all 40 masks
there were 236 differing positions in this prefix, the last at
856. Both histories include the match at 18,424.

### How fast?

I timed four runs of each command with one warmup using hyperfine.
The packed files were already on disk. Preparing the queries and
verifying both file hashes took 0.518 s. Each timed search includes
launching Python, loading the switch graph, finding the matches,
checking the resulting levels and hashing the bitmaps.

| Search | Mean wall time | Candidate tests per second |
| --- | ---: | ---: |
| One lane and shape, scalar | 32.924 s | 2.81 million |
| Same inputs and result, packed | 0.403 s | 230 million |
| All 40 masks, scalar | 1,488.302 s | 2.485 million |
| All 40 masks, packed | 4.716 s | 784.2 million |

That's **81.7×** on one query and **315.6×** over all 40.
The complete scalar search took nearly 25 minutes. With bitmaps
the same 3,698,055,280 candidate tests fit in five seconds.
The reports, including all 40 bitmap hashes, matched byte for byte.
There were 42,344,066 matches and no unexpected low levels.

The [commands](replay/README.md#optional-packed-history) time the
search on a prepared history. Recording the history, compressing
it and checking the proof cost extra. The [ledger](LEDGER.md)
has the individual times and the separate proof checks.
