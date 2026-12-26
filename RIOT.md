# Dragster's RIOT timer

The projection in [specs/Riot.antt](specs/Riot.antt) answers two questions
about a bus access and gives the counter byte after a TIM64T load. It is
separate from the arbitrary input stream in Atari and the zero returned by
the replay tool. [proofs/Riot.antt](proofs/Riot.antt) checks the results
below without changing the cartridge theorem.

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
reads, poll proves the computed sample lies inside that interval and
returns zero. earlier proves every preceding sample is positive. This
does not establish reachability, the initial read time, or the seven-clock
spacing from CPU execution. Include clocks while RDY stalls the CPU.
Exclude writes coincident with a previous underflow. IRQ status, port
values, other dividers and power-on state are outside this projection.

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
