# TIA write pads and the observed score log

The optional `Pads` module adds 89 Sim2600 transistor records to the
horizontal and graphics proofs. The log in `collect` selects stores by
the two physical strobe levels and packs the eight internal bus wires into
each value. It gets each timestamp from the existing NTSC replay.
The index for each pad pair is the elapsed tick count before that
access, computed by `Observe.schedule` with origin zero. In Glass
the quotient and remainder modulo 76 select a row and a CPU cycle
within that row. The phases are one half-clock apart.

## Checked statements

* `strobes` starts at the six address pads, chip selects, R/W and CLK2.
  It reuses `Tia.capture` and checks the missing complementary drivers
  1917, 2554, 658, 1765, 2130 and 850. For every pad pattern, 2060 and 902
  at CLK2 low indicate a selected write to 27 and 28 respectively at
  CLK2 high. This includes the no-write cases and all six-bit addresses.
* Given the additional switch equations, `strobes` also decodes both
  RESP, NUSIZ and HMP addresses, HMOVE and ENABL. `phase404` and
  `phase207` check the two latch clock drivers fed from node 1132. `clocks` checks the final
  player drivers against their pull-down controls. The motion proof
  uses these levels to count samples on the driven nodes. `normal`
  checks the driver of node 2286 before motion pulses are combined.
* `byte` follows each DB pin through its input inverter, storage switch,
  feedback and output drivers. The checker reduces the concrete undirected
  channel lists to ground paths and checks both supply drivers. `column`
  relates the packed bus to each MSB-first input of both graphics banks.
* `pads-latch` derives `Scan.latch` for a column under `Physical`. It
  replaces the previously assumed controls and data of `Graphics.Step`
  with the sampled pins and networks. A due write is selected. A future
  write is represented by a disabled sample with that address and byte.
* `replay` proves equality between the sampled log and `RasterTime.play`
  for every coupled history. Reads cannot add entries. `scheduled`
  transports this to `Observe.schedule` under its existing timing and
  validity conditions. `Glass.outputs` uses this equality at a reached row.
* `witness` constructs both phases for any external pad vector and old
  WSYNC latch. `realize` lifts such assignments to every history with
  matching pin vectors. These witnesses cover the pad and bus network.
  They make no claim of continuous chip execution or physical bank traces.

## From a logged write to a column

[Capture.captured](Capture.antt) locates every GRP entry of the
scheduled log at the pad pair indexed by its tick minus the origin
minus one. `Monitor.Shown` exposes the existing validity and duration
proofs for that same history. Thus `scheduled` transports the result
to the log observed on the beam. `Glass.derive` uses the pad edge,
address decode and eight input lanes to supply the due writes for
each column. Future writes need only retention. The caller still
provides the physical bank equations, stored state and retention.

## Audit of the remaining assumptions

The source hash, extraction, node identities, pull markings, and ideal
settled-switch interpretation are trusted. The data bus is modeled at its
drivers. Other loads must not contend. Storage retains across the falling
edge. Input pads are externally driven. The two clock samples, board wiring,
and agreement of pad address and data with CPU transactions are assumptions.
In particular, `Coupled` requires every recorded write to select the TIA,
which fits the score routine's allowed ports 2, 27, 28 and 31. It is not a
general decoder for arbitrary CPU histories. Read addresses remain erased.

The PLA proof covers branch products and the flag decision, leaving CPU
sequencing and pad generation open. Tia and Ready require aligned clocks,
retention and a sampling convention. They do not establish the full CPU
trace behind Monitor. Observe taps that trace. RasterTime supplies its
time and WSYNC schedule. The graphics proof still needs player alignment,
VDEL, reflection and counter phases. The per-store latch and log results
meet in `Glass.derive`. The proofs leave continuous execution from
boot and composite output open. The executable is unchanged.

## Clock and gaps on the PHI2 board

[ClockRun.advance](ClockRun.antt) advances the TIA horizontal counter
and PH0 divider by any number of full scanlines from one locked state
on one beam. The scanline spacing follows from the divider trace.
[Readout.digital](Readout.antt) uses the phase and elapsed time from the
setup code to apply this at the strip. It also accepts direct pad
evidence.

[StripSelect](StripSelect.antt) gets TIA selection from the schedule
validity produced by the instruction monitor. [StripBoard](StripBoard.antt)
recovers the edges and writes and proves WSYNC and GRP0/1 inactive
on reads, including the gaps after WSYNC. This requires the physical
read direction and link, switch constraints and write data at the
scheduled slots. The seven intervening waits accounted for 70 slots
per captured strip. The proof still needs the actual CPU to supply the
scheduled samples and the clock trace to exist.
