# TIA player graphics and score digits

`Graphics.serial-digits` connects two internal player outputs to the four digit
readouts in `Scan`. It uses 430 distinct transistor records from Sim2600.
The theorem is conditional on sampled signals and a valid score log. It
does not change the executable's verdict.

## What the kernel checks

* `high` scans undirected channels for enabled paths of length one or two to
  ground. A driven data input can also discharge a directly connected node.
  `Bank`, `Controls`, `Selector0/1` and `Count0/1` require the observed nodes
  to agree with these equations. The kernel reduces the concrete networks,
  including both series devices on every selected-bit branch.
* `decode` derives GRP0 and GRP1 strobes and the hold and copy phases from
  captured rails. `step-ok` derives `Scan.latch` for one arbitrary column.
  A GRP0 write loads P0 and copies P1 into delayed P1. GRP1 exchanges the
  roles. `sample-ok` composes all seven events, using the address rails only
  for writes already due. Each later event preserves four column bits.
* `select0/1` handle all eight columns, either VDEL value and blanking.
  `count0/1` prove the three-bit down-count on an active edge. `reflect0/1`
  check both settings of the reflection switches. `ordered0/1` start with
  count seven and derive MSB-first selection across seven unreflected edges.
* `serial-digits` applies `Scan.copies` and `Scan.recognize` to the actual
  Boolean levels at 1790, 2115, 2115 and 1790 for the four windows at
  offsets 0, 8, 24 and 32. It assumes `Video.Sequence`, `Video.Font`, four
  glyph indices below 11, a starting sample in 81 through 84, and a common
  transfer lag of at most two color clocks.
* `realized` constructs a satisfying assignment for any previous wires,
  legal graphics store, column and sample time. `streaming-ok0/1` construct
  complete sampled witnesses for every valid score sequence from empty
  latches. They include the low and high counter phases. The digit theorem
  allows arbitrary initial latches and arbitrary qualifying traces.

## Boundary of the result

The extractor checks the pinned input hash before restricted unpickling.
It checks pull flags, incident channels, series intermediates and bit order
against the DB pin chains. File provenance, extraction, the node labels and
the correspondence with physical TIA silicon remain outside the kernel.

The ideal switch model assumes settled levels and an effective high source
where no discharge path conducts. In a storage cell the write or feedback
path must supply the value. The proof assumes retention on inactive storage
nodes, disabled counter masters and intervening phases. It omits analog
charge sharing, delays, races and any general network convergence argument.

For `serial-digits`, captured address rails, write time, data bus, VDEL enabled
(444 and 389), reflection off (186 and 1607), player enables, initial
alignment and clock edges are inputs. Each pixel has a seven-event history
for its sampling time. The counter steps link adjacent columns, but the
histories need not come from a single continuous chip execution. The proof
stops before player priority, color mixing, sync and composite output.

## From a copy start to eight pixels

`Glass.outputs` uses the more specific `band0` and `band1` at clock 85.
The high phases come from the row used by `Positioning.starts`. Each
low sample uses the four stored bits of its column after the last
applicable graphics transfer. The bus can change before the pixel.
`Glass` ties this low sample and the next three half-clocks to the
same beam. `Glyph` compares every output pixel with its ROM bit.
`sustain0/1` prove counter position and master state together. At counts
seven through one the terminal NOR stays low, so the master retains
its value. At count zero, `lit0/1` use the slave latch to obtain the
last pixel without requiring another master transfer. The twelve
extra devices cover the two slave feedback paths and terminal NORs.

For these bands, `restart0/1` derive count seven from an asserted
reset at the previous terminal count, the release edge and an arbitrary
number of inactive half-clocks. Glass derives terminal reset for the
inactive player from the preceding serializer sweep, except for the
initial P1 counter value. Connecting every restart to the next launch
remains open.

This depends on retention of the slave into each low phase, retention
of the master when reset is inactive and transfer back to the high
phase. The transfer lag, storage between writes and
external bus coupling are assumed. `Glass.derive` obtains the due
graphics inputs from pad samples on the same beam.
The local witnesses for `serial-digits` do not establish that stronger
premise.

## The continuous display path

[PlayerStrip](PlayerStrip.antt) derives the four sampled histories in
`Broadcast.screen`. It reads all four bytes from the row's initial
buffers. Each of the sixteen cells obeys its eight-switch bank at every
sample. The two feedback inverter gates in the storage equations also
use the charge from the preceding sample. These local settling and
feedback laws remain physical assumptions.

Only the first low sample of a CPU clock can change the buffers.
The next two lows have the same address, write flag and data, so
repeating the pulse gives the same stored bits. The other three
samples close the write gates. `lead` handles a preceding WSYNC or
its unlogged read retries. After release, `reported` puts every
graphics pulse in the actual history, using quiet gaps as well as
observed writes. The cartridge sequence fixes their times.

For a pixel at half-clock `2 * (x + i)`, the induction clips all
seven events to that sample. It needs pulse coverage only through
half-clock 248 of each of the eight rows. This argument supplies
both held and written samples. It still requires the serializer,
selector and VDEL conditions in `Windows`.
