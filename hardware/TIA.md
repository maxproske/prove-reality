# TIA horizontal timing, PH0 and WSYNC

The standalone ANTT result `silicon-line` checks a 228-color-clock line and
76 CPU clock periods against three overlapping Sim2600 transistor networks.
It also connects the horizontal reset signal to RDY. The theorem starts in
an aligned state and applies to every line index under the assumptions below.

## What is checked

* `channels`, `horizontal` and `ph-net` contain 107, 115 and 49 transistor
  triples, respectively, with 259 distinct device indices. ANTT follows
  either terminal of an enabled channel to look for a path to VSS.
  The model gives ground priority. A node without a ground path is high
  when driven or pulled up. Dynamic storage is constrained only in its
  sampling phase, with separate retention hypotheses. The direct VCC
  checks include the PH0 pad driver and both horizontal clock enables.
* `color` derives the two-bit divider update (a,b) to (b,NOT a) from
  the cross-coupled gates. `four` connects four such clocks to the
  master and slave banks. The six bits, least significant first, are
  2408, 1011, 1103, 1275, 226 and 2339. The new low bit is XNOR of
  bits 4 and 5. The terminal decoder recognizes 10 and 63. At terminal,
  the next word is zero and node 406 is high.
* `line` uses 57 checked reductions of the feedback and terminal functions.
  From reset the first terminal word is 10 at index 56. At the next group
  the starting state recurs. `every-line` proves this for arbitrary line
  indices. At CLK0 low the clear condition is high on color clocks 0–3
  and low on 4–227. At CLK0 high the clear condition is disabled.
* `decode` uses another 13 devices for the two blanking decodes.
  At the sampled phase of each group, node 232 selects group 0,
  node 1274 selects group 16 and node 755 selects group 18.
  `next-line` carries the horizontal alignment over 57 four-clock
  transitions in a finite trace.
* `ph0-line` independently checks PH0 (node 1123) through its divider and
  synchronizer. Each `Cycles4` proof fixes all 24 half-clock pin levels
  to four repetitions of 001110. `Train` composes 19 such groups, with
  the same phase at the next line boundary. This gives 76 CPU periods.
  The separate `period76` and `second-sample` results describe low-phase
  sampling every three colors. Offset 0 samples clear twice at the start
  of a line, offsets 1 and 2 once. These are release windows, not a count
  of stalled cycles.
* `capture` and `falling` prove WSYNC from the six address bits, four chip
  selects and R/W with CLK2 high then low. A captured selected write to
  address 2 sets WSYNC when node 406 is low. `transition` checks an ordered
  feedback update and idempotence. `pad-high` proves that 406 high with
  CLK0 low forces RDY_lowCtrl (1482) low and RDY (769) high for every
  stable pad circuit regardless of the captured instruction or address.
* `wired-trace`, `wired-cpu`, `wired-stable` and `example-line` construct
  a joint infinite witness, so the hypotheses admit a solution. The
  witness uses an idle bus. The general result quantifies over traces.

## Assumptions and limits

Python identifies the device indices, checks the pin map and extracts
incident channels, pull-ups and path-depth bounds. ANTT checks the emitted
networks, with at most four switches per ground path for the horizontal and
WSYNC networks and two for the PH0 network. The extraction, identification
of internal wires and correspondence to fabricated silicon are trusted.

Read `Color`, `Four`, `CpuEdge`, `CpuFour`, `Trace` and `CpuTrace` for
the exact time model. One color clock consists of a low sample, a high
sample and the transition to the next low sample. The model assumes settled
Boolean switches, retained master/slave values across their closed phases,
no RSYNC or spontaneous setting of its latch, and an external RDY pull-up.
It checks the selected node equations at the specified samples. It does
not integrate charges, delays, glitches or clock overlap. Initial horizontal
nodes 56 and 398 are low, the count is zero, node 406 is high, and PH0
divider nodes 846 and 1968 start high and low respectively. There is no
power-up convergence proof. The WSYNC write theorem additionally assumes
retention of seven input storage nodes on CLK2 falling. The latch update
uses the stated order, because a static hold has two fixed points.
CPU recognition of RDY, bus coupling, reset behavior, other TIA functions
and complete console execution remain outside the claim.

## Negative controls

Change one gate at a time only in the generated triple list. Recheck after
each change, restoring the file between checks. The trailing comment gives
the zero-based transistor index in the pinned pickle.

| Device | Gate change | Expected rejected equation |
| --- | --- | --- |
| 4185 | 2142 to 423 | terminal decode into 1899 |
| 3297 | 693 to 2057 | node 406 |
| 1814 | 1471 to 2049 | PH0 pad 1123 |
| 3099 | 332 to 406 | WSYNC feedback 1907 |
