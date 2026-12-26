# RDY sampling and the NTSC wait count

`Ready.stall-law` connects the TIA horizontal timing proof to a Visual6502
revision D CPU circuit and the committed Rattle `Ntsc.stall` definition.
The result covers CPU pipeline control and the external R/W signal.
It does not prove stability of the address bus or a complete CPU transition.

## CPU result

The extractor checks source hashes and follows both channel terminals.
The RDY network has 65 triples. A high gate conducts. Each modeled
output is low exactly when a conducting path to ground exists within two
channels. Pulled nodes otherwise rise. `driven` checks the corresponding
VCC paths for direct drivers. The Python extraction, pull markings, scope
and node map remain trusted.

* `clocks` derives internal phases 710 and 943 from CLK0 (1171).
  `Cycle` samples once with the clock low and once high. It retains
  nodes 402 and 759 across that edge.
* `sampled` proves that high-phase R/W (1156) equals the complement
  of low-phase prepad 187. Pipeline hold (248) equals R/W AND NOT RDY
  (89). Hold disables fetch (879). In particular a write never asserts
  that hold, even if RDY is low.
* `repeat-read` uses retention of node 197 into the following low phase.
  A held read suppresses fetch at both samples and forces R/W high again.
  The theorem leaves the incoming write request and reset gates free.
* `possible` constructs both phases for every requested direction,
  prior decision and ready level. `wsync` joins a CPU write to the
  TIA falling-edge theorem and `on_write`. For a selected write to
  low-six-bit address 2 outside the release window, it proves WSYNC,
  RDY low, a one-tick software write, and a pending software hold.

## Composed read result

For every `Beam` and every `ReadTrace`, the first read and all its
repetitions have R/W high. At every index i from zero through `stall a`,
RDY is low and CPU hold is high exactly when i is less than `stall a`.
Fetch is disabled throughout those held ticks. `finish-read` gives the
released decision at the final index and relates it to the committed
`on_read` time, including its existing cap through `base`.
`write-through` gives the corresponding one-tick write result.
`read-witness` constructs an admissible read trace for every Beam, with
an idle TIA bus and a synthetic requested read.

The index starts at the software phase modulo 76. Each CPU cycle uses
low-CLK0 TIA snapshots at color offsets 0 and 2 within a three-color
group. `phases` checks PH0 low then high directly from the proved TIA
waveform, including the next line boundary. The second snapshot is the
RDY sampling convention here. At offset 2 only cycle indices 0 and 76
see clear over this interval. Sampling at offset 0 instead would also see
clear at index 1.

`Link` assumes the physical pad connections, the specified indexing of
the line, and an ordered TIA latch update starting with the software
hold bit. There is no intervening WSYNC. The trace is required only
through the candidate endpoint. Its constraints give the two local
switch equations and latch retention, without assuming which indices
stall or that the R/W signal stays high after the initial read. The
witness establishes consistency, not reachability from a cartridge boot.
The WSYNC write result separately assumes matching software chip select
and address tests, captured input retention and a write outside clear.
The proof does not derive CLK2 from CPU outputs, all inter-sample
events, analog propagation or setup times, nor the equivalence of
revision D to a specific 6507. TIA timing assumptions are in TIA.md.


## Instruction fetch

`address` checks the complementary drivers of all 13 external
address bits (210 devices). `fetched` uses 84 additional devices.
With SYNC asserted and reset and interrupt inhibition inactive,
the final released read supplies the eight data bits to predecode.
The following low phase transfers the inverted bits into the
instruction register and `Pla.branch-switches` checks the decoder.

`Fetch.instruction` uses `Console.replay` to transport the bound on
instruction addresses to the timed bus. The 13-bit latch value must
match the low bits of the model PC. `Socket` supplies the cartridge
byte selected by A0 through A10 when A12 is high. The theorem assumes
retention across isolated phases and the PLA flag mapping. It leaves
the remaining instruction cycles open.
