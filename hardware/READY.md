# RDY sampling and the NTSC wait count

`Ready.stall-law` connects the TIA horizontal timing proof to a Visual6502
revision D CPU circuit and the committed Rattle `Ntsc.stall` definition.
The result covers CPU pipeline control and the external R/W signal.
Address stability is conditional on the instruction bits described below.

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
hold bit. It requires that a read cannot strobe WSYNC. The indexed
read links are required only through the candidate endpoint. Timing
still quantifies over the full suffix. Its constraints give the two local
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
instruction addresses to the timed bus. The 13 PC storage bits at the
first low phase must match the low bits of the model PC. `Socket` supplies the cartridge
byte selected by A0 through A10 when A12 is high. The theorem assumes
retention across isolated phases and the PLA flag mapping. It leaves
the remaining instruction cycles open.

`Ready.stable-address` covers each high sample from the first read
through release, including a zero-length stall. The checked driver
model uses 210 device records for the thirteen pads. The 52-record
control cone derives that both update enables are off in the next low
phase when hold is high, IR2 is set and IR3 is clear. Those bits cover
all four zero-page store opcodes observed writing WSYNC ($84, $85, $86,
$95). Physical retention of isolated latches, recirculation from the
low-phase drivers, the IR bits at held samples and local settled gate
equations are premises. The theorem leaves the bus between samples open.

`Ready.origin` uses 52 additional devices to connect the 13 PC storage
bits through ADL and ADH to the initial address latches. A further 52 devices
derive selects 414 and 48 from the preceding high phase. The trigger
is active T0 (1536 low), branch product 1239, or product 660 with
delayed hold 1679 low. The trigger, the 265 and 1162 latch transfers
and low-byte load 639 remain premises. When node 821 disables
the high-byte load, the previous cycle must have loaded the page and
the upper five PC bits must be unchanged. Under those conditions the
retained page agrees with PC storage. Deriving the trigger, the PC
increment and the branch carry from the CPU sequencer remains open.

The read witness covers `ReadTrace` alone. In the local Perfect6502
replay the first SYNC record at $F000 has S=$BD, X=$C0 and Z set.
`Ntsc.reset_cpu` has S=$FD, X=0 and Z clear. `Wired` permits either
initial state. The flags in `Settled` must match the chosen run.
SYNC is an internal probe. The replay tags the preceding low phase
and uses a scheduled RDY input. It cannot witness every high-phase
SYNC condition or prove physical coupling to the TIA.


## Score loop entry

[Readout.fetch](Readout.antt) recovers the instruction immediately
preceding each selected $F1DE. The [tap](WsStore.antt) on that $F1DC
STA observes two reads followed by the accumulator write to $02. Its
end tick is exactly six times the entry clock on the global half-clock
axis. Contact therefore supplies the two TIA write samples at offsets
1 and 2. The [strobe proof](WsEdge.antt) checks offset 3 as well.

[EntryFetch.chain](EntryFetch.antt) constructs the ReadTrace used by
Access on the same CPU and TIA histories when entry phase modulo 76
is at least 2. This condition is open. At phase 1 the preceding write
would have sampled clear. Phase 0 needs the previous line's timing.
Neither case is silently excluded from the original Access result.

At offset 3 the write sees low RDY, with CPU hold false. Node 1482
then feeds the next TIA update six half-clocks later. Each subsequent
update uses the preceding sample. The first read now follows from the
internal request on CPU node 1131 and the phase equations. The link
from CPU 1156 to TIA 646 excludes WSYNC on reads. Pin timing, switch
settling, retention, the internal request, PC storage and cartridge
response still require justification. These are implications over wire
histories. They do not construct a reset witness.

The offsets +1/+2/+3 assume the clock convention in the overnight
replay, which drives TIA 124 from CPU 1163 (clk1out). Visual6502
names node 421 clk2out. The two pads have opposite phase. Connecting
421 with one half-clock of latency moves the falling edge to +5.
The replay result by itself cannot justify the board connection.

### PHI2 and the next instruction

[BoardSync](BoardSync.antt) and [BoardContact](BoardContact.antt) use
421, with a one-sample cable delay. A write spans +4/+5. The STA
samples RDY before capture. The latch then causes the first held read.
At the old offsets the edge has the opposite sign. The theorem
`no-contact` rules out using the old write premise together with the
PHI2 connections at the actual $F1DC store.

[EntryFetch.board](EntryFetch.antt) recovers the read trace on this
clock. Under the PC and switch conditions in `access`, the $EA fetch
advances the low PC, followed by a dummy read and the $B1 fetch at
$F1DF. `nop` also checks the corresponding timed machine step.
The second transfer has its own electrical conditions on the same
histories. This leaves the upstream storage, control, bus drives and
switch evolution conditional. Replacing $B1 by $B0 or forcing RDY
high at the new latch sample fails checking.
