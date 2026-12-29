# Dragster's RIOT timer

The projection in [specs/Riot.antt](specs/Riot.antt) answers two questions
about a bus access and gives the counter byte after a TIM64T load. It is
used by the timed board. The original untimed replay can still return zero.
[Riot](proofs/Riot.antt) checks the arithmetic below.

A12 low and A7 high select RIOT. A9 selects I/O over RAM. Within I/O,
INTIM reads ignore A1 and A3 upwards, and TIM64T writes ignore A3 and
A5 upwards. These are register bits, after chip selection. In particular
reading $0296 returns INTIM, while writing $0284 selects edge control.

Count elapsed CPU clocks from the write, with the loaded byte visible at
clock 0 and the first decrement at clock 1. For a positive load n the
first zero interval is inclusive from 64(n−1)+1 through 64n. Underflow
then gives $ff and the count falls by one per clock until another access
changes the mode. The formula permits reads through the zero interval,
but excludes intervening timer writes and reads of INTIM after underflow.

| Store | Load | Poll | First zero interval | First $ff after zero |
|---|---:|---|---|---:|
| $F223 | 33 | $F285 | 2049–2112 | 2113 |
| $F2C5 | 25 | $F046 | 1537–1600 | 1601 |

Both loops read $0284 with LDA absolute and branch back with BNE on
the same page. Given a first read at s ≤ 64n and seven clocks between
reads, `poll` proves the computed sample lies inside that interval and
returns zero. `earlier` proves every preceding sample is positive. This
arithmetic lemma alone assumes the poll spacing. [Period](proofs/Period.antt)
derives the two-instruction loop on the CPU bus. [BeamPoll](proofs/BeamPoll.antt)
and [BeamTail](proofs/BeamTail.antt) account for late polls and RDY holds.

## Minimum time between pictures

Use the opcode fetch at $F2C5 after the $F2C3 WSYNC hold as the reference.
The address may already be present on the pins while RDY is low.
[BeamStart.frame-time](proofs/BeamStart.antt) proves a lower bound of 262
lines to another such fetch. It counts at least 21 lines through the
first poll, 209 through the draw, 28 through the second poll and four
more to the next reference. The draw checker verifies lower bounds on
individual paths, including the absence of writes to RSYNC mirrors.
No fixed duration per picture is supplied by the caller.

[Intervals](proofs/Intervals.antt) finds these references in the CPU run.
[Pace.elapsed](proofs/Pace.antt) measures from one $F016 loop boundary
to another with a nonblank, nondisqualified finish in either lane.
[Elapsed](proofs/Elapsed.antt) gives two starting conditions.

| Starting boundary | Complete gaps guaranteed | Minimum CPU ticks |
|---|---:|---:|
| Countdown still positive | 332 | 6,610,784 |
| First boundary after such a picture, possibly one turn already taken | 331 | 6,590,872 |

The 331-gap bound is 5.523778 seconds at nominal frequency. The proof
allows the clock to run up to 0.25% fast. At that limit the bound is
5.5100034 seconds, just over 3 microseconds clear. This is a sensitivity
calculation. It makes no claim about crystal tolerances on actual boards.

These bounds apply between loop boundaries. The time of the crossing
write within the last picture is a separate question.
The timed board samples Reset, left and fire once per VSYNC and has a
100,000,000-tick limit. The unrestricted game bound has neither restriction.

The board assumes a normal TIM64T reload. On that model [Ntsc](proofs/Ntsc.antt)
proves that after a load at phase 3 modulo 4, stalls, INTIM reads and
ordinary writes preserve the divider phase modulo 4. A later load at
that phase cannot coincide with underflow or a 256-tick wrap. The two
normal slots are release+3 and release+11. This local argument requires
the indicated slots, no intervening RSYNC or other reload and a running
clock. It does not specify what a physical chip does on a collision.

## Evidence and conventions

- [Atari field service manual, motherboard schematic](https://www.digitpress.com/library/techdocs/Atari_2600_VCS_Domestic_Field_Service_Manual.pdf#page=43)
  and [Rockwell R6532, timer operation](https://datasheet.datasheetarchive.com/originals/scans/Scans-110/64.pdf#page=199)
  describe chip connections, register selection and the change of rate.
- [Stella Programmer's Guide, PIA](https://alienbill.com/2600/101/docs/stella.html)
  describes the zero interval. Its 100 × 64 example is coarse for the
  first edge. Here 6400 is the last zero clock, not the first.
- [Stella M6532](https://github.com/stella-emu/stella/blob/a1f17ecb22f23cf973169839adb21d852655d58a/src/emucore/M6532.cxx)
  sets the subcounter to divider minus one and accumulates elapsed clocks.
  [Gopher2600 memory mapping](https://github.com/JetSetIlly/Gopher2600/blob/5009f446bb942c404e8d7982883f1ba26c2fc2bb/hardware/memory/memorymap/memorymap.go)
  provides independent masks. Its [timer](https://github.com/JetSetIlly/Gopher2600/blob/5009f446bb942c404e8d7982883f1ba26c2fc2bb/hardware/riot/timer/timer.go)
  starts ticksRemaining at zero and decrements on the next step.
  [Hardware test reports](https://github.com/stella-emu/stella/issues/108)
  illustrate why exact read/write edge alignment remains a modeling assumption.

Run `uv run --no-project tools/riot.py /path/to/rom.bin` to check the
arithmetic against a clock-by-clock counter, compare decode with masks
on all 13-bit addresses, and check the four ROM patterns. Omit the path
to skip ROM inspection. The script checks a transcription of the formulas.
Bazel checks the AnTT proofs themselves.

## A timed run

Run `tools/timing.sh ROM BINARY` with the same 2048-byte NTSC dump and
binary as `tools/lowest.sh`. The script supplies just the ROM and switch
levels. The checked [sprint](src/ntsc.rt) computes the device reads,
including INTIM, and checks [Sprint](specs/Ntsc.antt) on the result of
2,581,055 instructions through the first picture of the result. An input row changes on a write asserting VSYNC.
Time starts at the first opcode fetch after reset. The CPU starts at
$F000 with S=$FD, I set and A, X, Y and RAM zero.

The optional `tools/timing.sh ROM BINARY upset` also checks
[a second run](hardware/TWINS.md) from that same start. It turns
over bit 1 of $BA between instructions at tick 6,049,942.
The timer and CPU receive no extra tick or bus transaction.
The following times describe the intact run.

The [proof](proofs/Ntsc.antt) relates counter samples to the timer formula
above, checks WSYNC alignment and proves the strict comparisons to 5.51
at a nominal 105,000,000/88 CPU clocks per second. There is no assumed
number of lines per picture. Both writes of a read-modify-write count.

| P1 event | Final write | Clock | Seconds to crossing |
|---|---|---:|---:|
| Countdown expires | $8D = 0 after 1 | 3,659,871 | 5.540539 |
| First nonzero speed | $C0 = 1 | 3,699,879 | 5.507008 |
| First distance increment | $C2 = 2 | 3,739,590 | 5.473727 |
| Crosses line | $BA = $61 | 10,270,741 | 0 |
| Stops | $D2 = 1 | 10,270,817 | — |

At $F016 after the result has been drawn the clock bytes are $05 $57 $78, with disqualification
clear. Starting at first speed omits the start of the game clock. The
result is for one input sequence and one timing model.

The model uses the 76-cycle line and read stalls described in the
[programmer's guide](https://www.atariage.com/2600/programming/2600_101/docs/stella.html).
After a TIM64T load, an INTIM read past underflow restores divided
counting with the original prescaler phase, following the [6532 timing
description in Altirra §10.7](https://www.atari800xl.eu/docs/reference/altirra-hardware-reference-manual.pdf#page=278).
Startup timer phase, the initial late read, RSYNC and the unused bits
of TIA reads follow the normalized [Gopher2600](https://github.com/JetSetIlly/Gopher2600/tree/b0ed48a385d1148fb77b982c275ddb648f63a86e)
run. Only the ports, divider and read addresses needed by this run are
modeled. Oscillator tolerance and analog video are outside this model.

[WatchTiming.run](hardware/WatchTiming.antt) uses this execution to compare [wristwatch time and light travel time](hardware/WATCH.md) for a driver passing the console.

## From writes to digits

In the timed replay, [Video](specs/Video.antt) checks two sets of 56
GRP0/GRP1 writes against the cartridge. [Picture](proofs/Picture.antt)
decodes 5.51 while P1 is still running short of the line and 5.57 after
the finish. [Ntsc.bands](proofs/Ntsc.antt) puts every earlier write before
the crossing and every final write after the stop. The final writes
(ticks 10,278,958 through 10,279,528) are all more than 5.51 seconds
after first speed and less than 5.51 seconds after first movement.
[Picture.windows](proofs/Picture.antt) checks both inequalities again
at every sample of the final 40 by 8 window for every allowed placement.
The whole earlier window falls before 5.51 seconds from countdown expiry.

The separate `screen` check supplies the premises for
[Monitor.monitor](proofs/Monitor.antt). Start from the reset vector on
any device satisfying [Wiring](proofs/Console.antt). For a picture that
reaches $F226, a lane over the line without disqualification has a score
loop entry after WSYNC. The proof derives this entry and the glyph
pointers from the game state. It follows 151 instructions to $F200.
[Span.complete](proofs/Span.antt) proves that all 151 instructions
finish strictly before the selected $F226 endpoint. This excludes
a strip truncated at the end of the picture.
The relative schedule has 523 active CPU clocks and 70 held clocks.
`Monitor.Shown` gives the 56 graphics writes and proves that no WSYNC
remains pending at the end of this schedule, for any time origin. Each row
writes graphics at offsets 10, 18, 26, 34, 37, 45 and 48. On the timed
board `Monitor.timed` derives the initial phase from the strobe and
checks 593 elapsed clocks, subject to the board limit.

[Scan](proofs/Scan.antt) checks each glyph bit with arbitrary incoming
graphics latches. Four samples distinguish the ten digits and blank in
this font. [Position](proofs/Position.antt) checks reset and setup stores
including NUSIZ0/1 = 6/1, HMP0/1 = $60/$E0, RESP on access 28 and HMOVE
on access 3 after their respective holds.

The decimal point is a ball. The same observed history contains eight
ENABL writes. For a numeric finish they are 0, 0, 0, 0, 2, 2, 2, 2 in
execution order. For a blank clock only the last write is 2. Each comes
after the digits on that row. With the ball initially off and correctly
placed, that gives a dot on the last three numeric rows and none on a
blank clock. This register-level argument proves the enable sequence
and assumes the ball's placement and initial state.

This argument also assumes delayed, unreflected player copies at
offsets 0, 8, 24 and 32, the first starting 81–84 colour clocks into
the line, and a transfer delay of 0–2 clocks. The separate
[switch-level proof](PROOF.md#from-the-cartridge-to-the-screen)
derives the score strip and decimal point from reset in the sampled
model. [Physical video and receiver behaviour](hardware/NEXT.md)
remain open. The register model follows the [TIA schematics](https://www.atariage.com/2600/archives/schematics_tia/)
and [Stella's graphics writes](https://github.com/stella-emu/stella/blob/a1f17ecb22f23cf973169839adb21d852655d58a/src/emucore/tia/TIA.cxx#L938).
