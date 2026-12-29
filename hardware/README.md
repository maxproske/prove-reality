# Switch-level checks

The [proof ledger](LEDGER.md) tracks the open premises of
`Broadcast.cold-television`, failed approaches, controls and measurements.
[NEXT.md](NEXT.md) lists what to do next.
The [charge-sharing proof](CHARGE.md) gives a separate, conditional
route from continuous voltages to the same result.
[The floating bit](ISLANDS.md) follows one such decision from
the carry flag through the ALU to an actual RAM write.
[The clutch](CLUTCH.md) compares heat in the three pass devices
with the energy delivered to one decimal point.
[The mixer](MIXER.md) follows both audio channels into
a shared supply and back into the CPU's read margin.
[The raster proof](RASTER.md) retains the 320 original scalar levels
for every selected score. [The beam proof](BEAM.md) gives a
relativistic trajectory to each position on a model CRT.
[The electron count](ELECTRONS.md) integrates the charge and
energy delivered at those positions. [The light calculation](LIGHT.md)
follows that energy through a phosphor and an exposure.
[The photograph reader](PHOTO.md) takes 320 intensities and
[the font checker](GLYPHS.md) measures all 121 ordered pairs of
digits and blanks on a supplied cartridge. [The shutter test](SHUTTER.md)
also covers partial exposures and moving curtains.
[The pupil calculation](PUPIL.md) integrates the light admitted
through a finite opening as the beam moves. [Counting photons](PHOTONS.md)
gives distances at which even the best reader will get the digit wrong.
[The diffraction proof](DIFFRACTION.md) locates the first dark ring
of the pupil and compares it with every pair of positions.
[The moving watch](WATCH.md) checks what can happen to the
timing and order of the impacts when you drive past the TV.
[The light delay](ECHO.md) compares reception of two scores
with the actual crossing write in a timed run.
[The black hole](BLACKHOLE.md) lets the driver come back
and compare clocks with the Atari in person.
[The radiation calculation](RAYS.md) reuses the photon counting
proof for faults over 1,658,880 possible bit and time pairs.
[Two runs](TWINS.md) put exactly the same 5.51 on the clock on
opposite sides of the line. [One nanosecond](CELL.md) connects
the choice between them to current through a model memory cell.

[The proof cartridge](../tools/pocket/README.md) puts a checker
for the minimum on the Atari. [PocketReceipt.framed](PocketReceipt.antt)
links the words it computes to the numbers the CPU writes to the
playfield on every subsequent frame.

The generated proofs use pinned local copies of
[Visual6502](https://github.com/trebonian/visual6502/tree/d8ecc129b34e0eaf320e0400fcf33329475bdb1e)
and [Sim2600](https://github.com/gregjames/Sim2600/tree/af3bc453e253172503967ffb826377517b95a62a).
The generators use Bash, uv, sd and clang++ with C++20. From the root of a disposable
checkout on this branch, with both paths absolute, run

    bash hardware/generate.sh /path/to/visual6502 /path/to/Sim2600
    bazel build //:dragster //fullcheck:fullcheck
    bazel-bin/fullcheck/fullcheck < cards.txt
    od -An -v -tu1 "$ROM" | bazel-bin/dragster screen

Set `ROM` to the path of the original 2,048-byte cartridge dump.
Require both `all paths accepted` and `screen: proved`. The first
checks a CPU certificate independent of the cartridge. The second
checks the game on those bytes. The physical assumptions in the
ledger remain open even when both checks pass.

The [generator](../tools/instructions/proofs.py) uses the local
switch extraction and instruction templates, including shared
column proposals in `tools/instructions/family/classes.txt`.
The [checker](../driver/src/lib.rt) verifies a proposed network,
the instruction cases and the seed row. The command-line reader
and verdict printing are outside its total proof. To exercise the
rejection controls and then check the original input again, use a
fresh output directory.

    uv run --no-project python -B tools/instructions/verify.py --controls \
        --input cards.txt --logs /path/to/new-directory -- bazel-bin/fullcheck/fullcheck

For repeated edits in that generated checkout, use
`bazel run //:dragster.dev`. Edit the copies under `proofs/` there
or copy each changed hardware module into that directory before
running the trial. Rattle reuses previously checked work. A trial
doesn't link proofs or issue a verdict. Put the changes back in
`hardware/` and regenerate in a clean checkout for the full build.

Generation adds the modules to the proof target. No cartridge is needed.
The build checks the generated networks. The extraction, netlist identity,
interpretation of the wires and correspondence to the chips remain trusted.
Keep the generated files local and respect the source notices, including
the Visual6502 credits to Greg James, Brian Silverman and Barry Silverman.

| Module | Transistor records | Scope |
|---|---:|---|
| [Pla](PLA.md) | 60 | Branch selection and flag logic on 6502 rev D |
| [Ready](READY.md) | 65 | CPU read stalls and write progress |
| [Fetch](Fetch.antt) | 450 additional | Address drivers and hold, SYNC, predecode and instruction register |
| [Tia](TIA.md) | 272 | Horizontal divider, blanking decodes, PH0 and WSYNC |
| [Graphics](GRAPHICS.md) | 430 | Player latches, delay, reflection and serial output |
| [Luma](Luma.antt) | 127 additional | Player priority, palette selection and three luminance controls |
| [Positioning](Positioning.antt) | 272 additional | Player resets, counters, copy modes and enables |
| [Graphics](GRAPHICS.md) | 12 additional | Eight-pixel enable retention |
| [Motion](Motion.antt) | 173 additional | Motion writes, counter, comparators and extra player pulses |
| [Blank](Blank.antt) | 19 additional | Blanking latch and ordinary player clock |
| [Divider](Divider.antt) | 72 additional | Both player clock dividers |
| [Pads](PADS.md) | 89 | Address and data drivers, player clock outputs, player and light latch clocks |
| [Graphics](GRAPHICS.md) | 15 additional | Blank control latches |
| [Graphics](GRAPHICS.md) | 8 additional | ENABL address decode |
| [Ball](Ball.antt) | 36 additional | ENABL storage, delayed selection and output latches |
| [DotWidth](DotWidth.antt) | 69 additional | Ball divider, decode, transfer and size |
| [BallCount](BallCount.antt) | 42 additional | Counter feedback and shift |
| [BallClock](BallClock.antt) | 5 additional | Ball divider clocks |
| [Ctrl](Ctrl.antt) | 12 additional | CTRLPF address decode and width storage |
| [Sync](Sync.antt) | 33 additional | Horizontal sync decode, storage and pad pull-down |
| [Luma](Luma.antt) | 15 additional | Horizontal and vertical blanking input gates |
| [Ports](Ports.antt) | 16 additional | L0, L1, L2 and BL drivers and pad pull-downs |
| [Colour](Colour.antt) | 84 additional | Colour address decode and twelve brightness cells |

## What the top-level proof requires

Start with [FinishScreen.checked](FinishScreen.antt). Its inputs are the
two successful checker postconditions, the initial machine, arbitrary
raw sources for both chips and a reset delay. For every such input,
[CpuBoard.mounted](CpuBoard.antt) constructs a complete switch-level
run and the proof rules out a legitimate reading below 5.57 at every
sample. [FinishScreen.every](FinishScreen.antt) covers *every* solution of
the joint equations, including other resolutions of internal feedback.
The construction alone cannot establish that those equations cover
all physical consoles. See [NEXT.md](NEXT.md) for the seven places
where an actual console or television could differ.

[ScreenTest](ScreenTest.antt) gives the test at an arbitrary sample
and timer write. [ScreenLane](ScreenLane.antt) provides the converse,
from a reload and either clean completed lane to a unique row. The
direct terminal decoder and every setting of the filtered receiver
[agree](ScreenAgreement.antt) there, including when the row is blank.

[Broadcast.television](Broadcast.antt) applies the digital proof to
one pair of CPU and TIA histories and a single scalar receiver stream
for both lanes. The PC comes from the two reset-vector reads.
The four 8-bit registers and the six status bits are read from storage
nodes. The tick count starts at zero. The initial RIOT model state,
RAM and beam phase are arbitrary.

[Broadcast.cold-television](Broadcast.antt) proves the indexed
`FrameFor true` conclusion for both lanes. The [ordinary startup
proof](ColdRun.antt) and [one-clock opening](OneClock.antt) cover
both orders of a reset release coincident with the falling clock.
[StartupMatch](StartupMatch.antt) links the first four instructions,
256 iterations of the clearing loop and the next fetch to the
behavioral bus. [ReleaseHistory](ReleaseHistory.antt) identifies the
phase and CPU window from the same physical histories.

The cold theorem derives the startup store and fetch paths, the
instruction relation at 1,028 and the running proof with retries.
[Broadcast.cold-readings](Broadcast.antt) also lets the caller give
an arbitrary ADC stream. [ReleaseScreen](ReleaseScreen.antt) states
the marker, local signal, lane and completion conditions for that
decoder. See the [ledger](LEDGER.md) for the seven physical questions
and the known limits of the sampled circuit rules.

The cartridge check includes all twelve startup bytes. [StartupPad](StartupPad.antt)
uses the read driver and WSYNC feedback for the two pre-loop steps.
[ReadDirection](ReadDirection.antt) and [ChipPad](ChipPad.antt)
use the direction request, phase transfers and instruction decoder.
They supply the read direction, held control and two opcode lines in
the stack path. [LoopControl](LoopControl.antt) uses the same continuous
circuit to derive the entry reads and all the read slots between
stores. The proof follows the held fetches, TXS, INX and the branch
through both the taken and final untaken cases. Its input timing and
opcode constraints are proved as part of the startup walk.

The order of the proofs matters.

1. [Erase](Erase.antt) uses the 128 RAM stores in the second half of
   the clearing loop. The CPU simulation starts at instruction 1,028.
   [HeldFetch](HeldFetch.antt) supplies the hold at node 248 and the
   clean fetch boundary. [EngineBneBoard](EngineBneBoard.antt)
   establishes the CPU data relation at that boundary. The checked
   certificate covers its preservation on a stalled fetch and the
   instruction laws for all 151 documented opcodes. Each output law
   can use only successful earlier accesses and RDY on its own clock.
2. [FetchCycle](FetchCycle.antt) recovers the opcode and the PC+1
   read, even for discarded operands. The checked graph puts every
   intermediate write outside the TIA. [Wsync](Wsync.antt) therefore
   keeps RDY high after every nonfinal access. No stall on a
   provisional page-crossing read has to be simulated.
3. [Untimed.certified](Untimed.antt) carries the graph and RAM
   relation through the resulting instruction. A held fetch consumes
   one clock and preserves RAM. Induction on the requested interval
   proves that RSYNC remains quiet, even without a bound on retry
   length. This is enough to derive the free-running scan.
4. [FetchWait](FetchWait.antt) uses that scan to count down the
   actual hold latch. It derives `Processor.Instruction` and its
   wait function. [Release](Release.antt) derives the device
   simulation. At phase 75 a WSYNC does not hold RDY low. The model
   sets its hold flag but assigns zero delay at phase zero. The next
   read reconciles the two.

* `Broadcast.power-on` needs only the gated switch and retention laws,
  the common clock cable, and CPU reset cells with RES low through
  sample 527. With any RSYNC activity allowed by those switches, the
  first high of a repeating PH0 waveform occurs by sample 517 and
  the CPU has loaded reset and inhibited writes by 527. These are
  sufficient bounds. The frame proof also needs a horizontal origin.
* [FreeClock](FreeClock.antt) computes an even origin `O` from the
  horizontal divider and counter. All four phases and all 64 words
  reach a terminal count within 62 shifts after phase acquisition.
  [GatedClock](GatedClock.antt) assumes alternating CLK0 with sample 1
  low and switch and retention laws at each low/high/low transfer.
  For this origin node 826 must be inactive from sample 3 through
  `O + 11`. The first CPU divider phase is arbitrary.
  `Broadcast.first-pulse` proves a high
  pulse at `O + 10 ≤ 512` and a synchronized low at `O + 11`.
  [The gated update](TIA.md#power-up-and-rsync) carries the running
  clock forward through later RSYNC writes.
* [ResetHold](ResetHold.antt) uses the pin and adjacent CPU switch
  samples. Relative to `O`, the proof samples a PH0 high at
  `k = 1` if node 846 at sample 3 is high, otherwise `k = 3`.
  PH0 is low at `k + 3`, high at `k + 6`, low at 12 and high at 13.
  Reset node 1036 is high and direction node 402 low from 13 through
  the last asserted RES sample. `Broadcast.settle` clears WSYNC at 15.
  The three-half-clock CPU offset applies to the reset sequencer.
* `Broadcast.common-clock` takes one clock cable from cold sample zero.
  It derives the reset PH0 links and the running PH0 and PHI2 links
  from it. CPU and TIA samples now use the same absolute index.
  At running sample zero the CPU offset is 3 + 54 + 9, exactly the
  TIA offset of 66. The clock pad equations and the one-sample delay
  from PHI2 to CLK2 are still physical assumptions.
* Any number of additional reset cycles may follow. `unblocked`
  propagates the clear through each of them. The final reset window
  uses the same two histories shifted by `6 * (extra + 2)` half-clocks.
  `Broadcast.release-slot` exposes the normalization. RES must be low
  from `O + 1` through `O + 32 + 6 * extra`, then high one sample
  later. Both samples bracketing the release have PH0 high. An
  arbitrary asynchronous release is outside this result.
  `Broadcast.drive` and `vectors` use PH0 to derive the 24 reset samples
  and the six vector clock levels. The first opcode fetch reuses the
  final cycle and takes the next falling clock, ground and inverter
  equations from the running cable. The running beam begins at offset
  66 in this window. No horizontal latch hold is imposed across the
  two startup RSYNC writes.
* `Broadcast.released` derives eleven reset RDY samples and the first
  opcode RDY sample. `ResetStart.read1` through `read11` derive the
  direction latch at node 402 from the reset sequencer using only
  earlier RDY samples. They derive node 926 for the first ten reads
  and node 1131 for the last. The two vector reads reuse the direction
  driver and retention equations in `VectorLaws`.
* Each call to `Broadcast.six` follows PHI2 to CLK2 one half-clock
  later. The final high captures R/W. Three low samples retain it
  and two more highs block WSYNC regardless of R/W. This needs no
  initial value for the TIA write latch (1813) or R/W levels before
  the first capture. [The cold check](replay/startup.py) tests a
  trace with TIA origin 186, CPU origin 189 and 64 extra cycles.
  The final reset window starts at TIA sample 582, CPU sample 585.
* [ResetStart](../tools/reset-start.py) uses the RES waveform, RDY high
  at sampling edges, ground, switching and charge retention to derive
  the forced BRK sequence. [ResetVector](../tools/reset-vector.py)
  derives the read addresses, direction and initial PC using the
  cartridge response. With the additional `First` switch and data
  equations, `Broadcast.first-read` proves that the latched opcode is
  the byte at that PC. Cartridge selection follows from `Bound` at
  instruction zero. The fetch premises are unchanged by the flag proof.
* `Broadcast.Mask` compares the first instruction's full CPU register
  record with `Step`. It uses the ROM byte at the reset PC, the same clock cable and
  the additional `FlagPath` switch and charge retention equations. For
  SEI ($78) and CLI ($58), SYNC is low during the dummy cycle. Node
  1292 decodes the instruction at running sample 15. At sample 17 the
  select signal on 1662 is high and the I latch on 1553 equals opcode
  bit 5. The original ROM starts with SEI. The reset trace already has I
  set, so just observing an unchanged flag would miss a broken write.
  For any entry PC in the startup range $F000–$F7FD, the theorem
  uses `PcPath` and two `NextPc.Counter` instances to prove the
  16-bit PC advances once and holds through the dummy cycle. The PC
  at sample 17 agrees with `Step`. With the address latches, buffers,
  direction driver and cartridge pin laws, the dummy cycle reads the
  byte at PC + 1 ($1001 on the original 13-bit bus). The counter
  controls follow from the switch equations. `NextPc.count-pc-general`
  covers both increment and hold for all 16-bit inputs, including wraparound. The equations themselves
  are premises.
  With `BytePath` and two instances of `Cells`, A, X, Y and the stack
  pointer at sample 17 also agree with `Step`. The input bytes are
  symbolic. Decoder outputs disable writes to A, X and Y and select
  stack feedback in both cycles. The proof assumes the cell switch
  and charge retention equations.
  `StatusPath` adds switch and retention laws for carry, zero, decimal,
  overflow and negative, plus two inactive SO samples (node 1672).
  It derives preservation of those five flags. With the dummy read
  laws, the resulting `Step` triple contains the registers at sample
  17, the abstract device state after reads at the pin addresses from
  samples 9 and 15, and a count of two CPU cycles.
  [RiotPair.mask-pair](RiotPair.antt) derives RIOT deselection and
  agreement between pin data and bus reads at both samples. In the
  device model RAM is unchanged, the beam advances to release + 2,
  and the timer ticks twice without acknowledgement after any stall.
  This result is a conditional conclusion of `television`. Agreement of
  every physical register and timer with the device after these reads
  is a separate question.
* `Broadcast.NextFetch` follows the same clock cable into the next
  instruction. `released` supplies the inactive WSYNC latch at beam
  sample 9 as a conclusion of `television`. Two more `Six` intervals
  and the direction and driver equations give RDY at samples 15 and
  21 and show that the latch stays clear through sample 21.
  `NextPath` takes the switch and retention equations and inactive
  RES, IRQ and NMI pin samples. It derives SYNC at 21 and the load
  strobe at 23. With the address, data and cartridge pin laws, the
  instruction register at 23 equals the model's bus value at the PC
  returned by `Step`. On the original cartridge both reads at samples
  15 and 21 see $D8 at $1001. Only the latter loads the next opcode.
  With the additional `Resume` and `DecimalPath` switch laws, the
  same load leads to SYNC low and decoder 1419 high at 27. At 29,
  select 1492 is high and decimal latch 348 agrees with the second
  `Step`. CLD ($D8) clears it and SED ($F8) sets it.
  `DecimalCounter` and two more `Counter` instances give the PC at
  29, including the carry from $F001 to $F002. With the latch,
  buffer, direction and cartridge laws, the dummy read at 27 sees
  $1002 on the original cartridge. `RiotPair.read-pair` gives the
  two pin reads at 21 and 27 and their device effects starting from
  the first step's result. Two more `Six` intervals give RDY high
  and WSYNC clear at 27 and 33.
  With the first instruction's register laws, `DecimalBytes`,
  `DecimalStatus` and two more instances of `Cells`, all registers
  at 29 equal the CPU returned by two successive calls to `Step`.
  The first result supplies the second step's CPU and device state.
  The old instruction bits still drive the first half of the second
  instruction. On the second half the decimal write replaces the
  interrupt-mask write, so the I latch has to feed back through
  334 and 1078 with the BRK signal low. The switch laws and inactive
  SO samples are inputs.
* `Broadcast.Third` follows those same wires to the fetch after
  the two flag instructions. Both boundaries use the same
  `ResetStart.Refetch` proof. It carries forward the timing and
  interrupt latches without fixing bit 7 of the old opcode. That bit
  changes between SEI and CLD. With the next instance of `NextPath`
  and the latch, driver and cartridge laws, sample 33 is a read
  with SYNC high. The instruction register at 35 loads the byte
  addressed by the PC after two steps, $A2 at $1002 on the original
  cartridge.
* When that byte is $A2 (LDX immediate), another `Resume` and
  `ImmediatePath` derive SYNC low, PLA output 985 high at 39 and
  X write enable 1186 high at 41. The eight data pins at 39 feed
  the data latches, internal data bus and special bus through the
  switch and retention laws. They determine all eight X bits at 41.
  The operand is symbolic. With `Counter` and the read wiring laws,
  this read is at PC + 1 ($1003 on the original cartridge).
  [RiotPair.load-pair](RiotPair.antt) relates both reads to the
  third `Step`, starting from the CPU and device state after two
  steps. The X register at 41 equals the X field of that result.
  Under `NzPath`, the same internal bus supplies both result flags
  at 41. Node 627 is high exactly for a zero operand and node 69
  carries bit 7. Both agree with the third `Step`.
* LDX consumes two bytes. On the operand read neither 862 nor
  273 is high in the replay. `AdvancePath` derives the alternate
  route through 1286 and 646. The two `Counter` instances give
  the full PC at 41 ($F004 for this cartridge) and its low 13 bits.
  `HoldPath` and two instances of `Cells` preserve A, Y and the
  stack pointer. `CidvPath` preserves carry, interrupt mask, decimal
  and overflow. Together these give equality of the entire CPU
  register record at 41 with the third `Step`. The proof still
  takes switch and retention equations and inactive SO samples.
  Two more `Six` intervals carry the clear WSYNC latch at 33
  through both reads. With the same clock and direction signals
  they give RDY high and WSYNC clear at 39 and 45.
* `Broadcast.Fourth` follows the next fetch from that PC and the
  model's device state after LDX. `ReturnPath` supplies the switch
  and retention equations for the decoder and two delayed controls.
  `ResetStart.reenter` uses the same timing and interrupt proof
  after both implied and immediate instructions. Different PLA
  inputs pull the same rows low. The LDX case uses nodes 194, 996,
  1182 and 1328. At 45 the CPU reads with SYNC high. At 47 the
  IR equals both the bus value and the selected cartridge byte
  ($A9 at $1004 on the original cartridge). `CartridgeRead` rules
  out RIOT selection and gives the model timer tick for that read.
* For $A9 (LDA immediate), `Broadcast.Fourth` continues through samples
  51 and 53. The opcode comes from the preceding fetch. The operand
  read has SYNC low and uses the next address. `AccumulatorPath` gives
  switch and retention laws. `ResetStart.accumulator` derives the write
  enable and follows the byte through the data bus. Bits 0 and 4 go
  straight to A. For the other six the proof shows that the decimal
  adjustment gates pass the bit unchanged. `RiotPair.load-a` relates
  both reads to one model step. With the flag and counter laws the
  sampled A, Z, N and PC agree with that step.
* Starting with WSYNC clear at 45 from the two LDX reads, two more
  `Six` intervals give RDY high and WSYNC clear at 51 and 57.
  `Broadcast.Fifth` takes the PC and device state after LDA. With the
  return, bus and cartridge laws it gives a read with SYNC high at
  57 and the corresponding cartridge byte in the IR at 59 ($95 at
  $1006 on the original cartridge).
* For $95 (STA zp,X), `Broadcast.StoreCycle` follows the operand
  address at 63 from the PC counter and derives RDY at 63 and 69.
  `ResetStart.store-pins` follows the retained instruction bits into
  the store decoder at 69. Gate 1331 connects the accumulator to the
  internal data bus at 71. The eight output stages drive the byte at
  75 with R/W low. The accumulator comes from LDA through three
  refresh cycles. For a TIA address, the board transfer laws then
  give a write at 76–77 with that byte.

  `ResetStart.x-idle` derives the four disabled X writes after LDX.
  The X storage cells carry that byte from 41 to 65. The processor
  puts the operand on the low address bus and grounds the high bits
  for the dummy read at 69. `ResetVector.binary` proves addition
  modulo 256 from the sum and carry gates with carry-in and decimal
  adjustment disabled. `ResetVector.zero-page` follows the result
  through the low address latches while the high latches retain zero.
  Thus even a carry out of bit seven leaves the write in page zero.

  `RiotPair.indexed` now gets both addresses and the read direction
  from those paths. One more `Six` interval yields RDY high and WSYNC
  clear at 75. The proof still needs the switch, storage and control
  conditions in `IndexHold`, `IndexedPath`, `StorePath` and `ZeroSelect`,
  including the bus enables, adder mode and read control at 65.
  The write is timed relative
  to the physical fetch. The model gives four ticks after release.
  The cold entry point derives the absence of a pending WSYNC and
  matches these time origins. Establishing the complete device and
  register state from transistor operation remains open.
* For $9A (TXS), the same `StoreCycle` gives `StackResult` under
  `StackPath`. The two inverted instruction bits from STA at sample
  69 keep X writeback disabled at 71, 77 and 83. The cartridge drives
  the opcode at 81. SYNC and RDY let it enter the instruction register
  at 83. The two-cycle decoder drops SYNC for the dummy read at 87.
  The TXS decoder opens the X-to-bus and bus-to-stack switches, blocks
  stack refresh and leaves X alone. At 89 both X and S equal the X
  used to index the store.

  `StorePc` follows the PC from the STA operand through the write.
  While the address buses carry the zero-page accesses, the counter
  feeds its result back through switches 898 and 741. The same carry
  chain advances the PC once and holds it through the dummy read and
  write. The address latches then drive the TXS address at 81.
  `ImpliedPc` follows each fetch and dummy read pair, giving the INX
  address at 93 and BNE address at 105. All three addresses are
  conclusions on the same wires as the register transfers.

  The proof uses the unstalled timing, counter controls including
  increment inhibition, bus selection and latch laws, ROM range and
  cartridge response, opcode bytes, SYNC and RDY at 81, interrupt and
  reset inhibits, timing nodes 596 and 959 at 83, and the specified
  switch and storage equations.

  `StoreCycle` also gives `ResumedStack` under `DelayedStack` for
  any number m of held reads. The first attempt is at 81, the
  accepted read at 81 + 6m. For a positive wait, `WaitPort` supplies
  board transfer, chip selection and address modulo 64 equal to 2.
  This covers both $02 and $42. The same store that drives the data
  pins gives the captured write at 76–77. If horizontal clear masks
  the first strobe sample, the port also needs the retained write,
  stable gates, low PHI2 and inactive terminal bit at 78.

  `WaitInputs` supplies the latch and cable equations, no horizontal
  clear from 78 up to but excluding 77 + 6m, a clear there for a
  positive wait and no new strobe from that clear through acceptance.
  For zero waits the latch must already be clear or clear at 77.
  `wait-pulse` derives either a set latch at 77 or a strobe at 78.
  Both precede the first CPU read. The induction starts at 78.

  For a held read, `scanned-wait` constructs `WaitInputs` from a
  horizontal scan and CPU phase p in 1 through 75. It gives m = 76 − p.
  `Tia.scan-quiet` follows the 57 groups of four colour clocks. After
  the initial pulse, clear stays low from half-clock 8 through 455.
  On the next low sample, 456, the terminal latch and the colour clock
  together clear WSYNC. Node 406 alone can rise a half-clock earlier.

  This route replaces the two clear timing premises with the counter
  seed and circuit laws in `Tia.Scan`, alignment of the store window
  with that scan and five gate equations. It still needs the board,
  latch and strobe conditions above.

  `first-alignment` starts at the terminal word found by
  `FreeClock.found`. The first reference group seeds the counter at
  offset 11. With RSYNC idle across the intervening scans, the $02 strobe
  slot after two unstalled iterations has phase (extra + 46) mod 76.
  Here `extra` counts reset cycles beyond the first two. The replay
  has extra = 64, hence phase 34. The lemma locates the slot and
  derives its line seed. It does not require the counter to keep
  scanning past a later RSYNC or establish that the CPU writes there.

  `first-wait` uses that alignment on the cold histories shared by
  the two chips. At phase 0, `zero-wait` uses just the first group.
  The terminal bit masks all five samples through the first read,
  which proceeds immediately. At phase 1, `seventh` derives the
  falling terminal bit on the high sample between offsets 6 and 8.
  The decoder sees the retained write at 78 and holds 75 reads.
  Phases 2 through 75 use the original falling-edge write.

  The result supplies `WaitInputs` and proves RDY low for exactly
  the held attempts and high on the next. `unique-wait` rules out
  two distinct such counts on one CPU trace. The proof still takes
  the $02 write at the expected slot, the clock and transfer laws,
  finite RSYNC inactivity and `WaitCircuit`.

  For both positive waits, `release-mask` takes the seed proved
  at the end of the scan and reuses the phase-zero argument. The
  first group of the next line and the clear and write gates force
  node 332 low from release through the accepted read. This removes
  the separate no-strobe premise from `first-wait` and `second-wait`.

  For the second window, `second-wait` takes two CPU writes ($03 and
  $42) 693 CPU cycles apart on the same wires. It derives RSYNC from
  the first write and the counter seed six half-clocks later. Nine
  complete lines consume 4,104 of the 4,152 half-clocks from that seed
  to the WSYNC pulse. The remaining 48 give phase 8, so RDY is low
  for 68 read attempts and high on the next. The proof needs the
  board and clock laws, RSYNC inactivity for ten lines and the first
  group of the following line, clear gates, latch and RDY links.
  The local reset, line seeds and counter steps are derived.

  On each blocked read, the CPU keeps reading, inhibits opcode
  loading and holds all 13 address bits. Under `RetryPc`, the
  internal PC advances once on the first attempt. The old stop
  decision survives at the next low phase even if RDY has risen.
  The retained address still selects TXS. On release the CPU loads
  $9A with A preserved, then copies X to S while retaining X.
  This uses register write inhibits, switch and storage equations,
  the first read direction, opcode and ROM response, SYNC, timing
  and interrupt controls. The proof ends at the TXS dummy cycle.

* For $E8 (INX), `IncrementResult` follows that X value through
  the adder. The internal data bus precharges at 99 and stays
  isolated at 101. Its complement supplies zero. With binary carry-in
  set, `ResetVector.binary-carry` gives (X + 1) modulo 256. The
  instruction decoder enables X writeback at 107. The negative and
  zero flags sample the same byte through the circuit used for LDX.
  Under `BranchRead`, the $D0 (BNE) fetched at 105 reaches the
  instruction register at 107. `Pla.branch-switches` gives node 1544
  high exactly when the increment wraps, so BNE exits on that value.

  This uses the counter paths above, cartridge and load laws, fetch
  strobes and interrupt inhibits, X write inhibit at 95, internal
  timing, bus isolation, ALU controls and settled branch gates.

* For $D0 (BNE), `BranchCycles` continues from the same PC at 101.
  Both outcomes put the operand address on the pins at 111 and the
  sequential address at 117. The SYNC pad at 117 follows node 1544
  through the 1085, 596 and 666 path. Only the wrap fetches an
  instruction there.

  When X does not wrap, `Backward` supplies the cartridge response
  and $FA displacement, same-page range, switch equations, retained
  values and control levels for the taken path. `ResetVector.relative`
  follows the byte through IDB and SB to the adder. Adding $FA to
  the low address byte subtracts six modulo 256. The high latches
  hold. The result at 123 is the original STA address with SYNC high.

  Under `ReturnBus`, the low 13 bits of the stored PC are back at
  the STA address at 119. Nodes 832 and 899 are both high. The
  bypass lets the counter advance as the CPU accepts $95 at 125.
  The operand address appears on the pins at 129.

  Under `NextStore`, including register retention and the $00
  operand, `next-write` follows the incremented X and unchanged A
  through the next STA. At 141 the CPU drives X as the address,
  A as the data and R/W low. With board transfer and TIA selection,
  the TIA takes the write at 142–143.

  `following-stack` moves the clock and cable forward eleven cycles
  on the same streams. It uses the PC at 125, X at 131, A at 137
  and write at 141 to invoke `resume-stack` again. This allows a
  wait after the next store without assuming the LDA that precedes
  only the first iteration. The updated record supplies PC, X and A
  only. The other CPU fields are outside this result.

  `delayed-next` starts with the PC after the accepted read. This
  avoids counting the first increment twice. It takes the TXS
  dummy cycle and reuses the INX and branch proofs at the shifted
  times. `clear-loop` then proves by induction that every index i
  from 0 through 255 writes zero to address i. At $F00C the SYNC
  pin is high only on the wrap. All 255 earlier branches return
  to $F006 with SYNC high. These are 13-bit pin addresses.

  The induction starts with `StoreCycle` at $F006, X and A zero,
  operand $00 and the first indexed access paths. Each subsequent
  window advances by eleven CPU cycles plus that iteration's waits.
  `ClearInputs` requires the read, register, timing, bus and switch
  laws for those windows. In particular it supplies the horizontal
  clear conditions for each wait, directly or via `scanned-wait`.
  The cold trace gives 42 and 68 waits at $02 and $42 respectively
  and zero elsewhere. `ordinary-store` excludes any other delay
  under the loop's port conditions, including at $82 and $C2.
  `middle-gap` converts this restriction into the 693-cycle offset
  from $03 to $42.

  `startup-loop` derives the timing for all 256 iterations. It
  takes the reset duration and circuit conditions on the two
  continuous chip histories. It returns the same write and branch
  results as `clear-loop`, plus RDY at every held and accepted
  read. The caller supplies neither a wait function nor the later
  write addresses. At each step `timed-walk` proves the store pins
  before it uses the timing proof. It saves the $03 pins for the
  $42 case.

  `timed-walk` carries the cleared WSYNC latch from each accepted
  TXS read into the next iteration. Sample 81 plus the wait becomes
  sample 15 there. `through-store` follows ten read cycles to sample
  75 and proves the latch is still clear at 76. The first iteration
  starts at sample 69 from the entry proof and needs just one read.
  `startup-loop` also returns RDY high at each following cycle boundary.

  This removes 254 separate initial latch assumptions. The same
  read chain supplies RDY at sample 69, which is sample 135 in the
  preceding window after its waits. `startup-loop` uses this before
  proving the next store's pins. That removes 255 RDY premises from
  the startup path. The separate `clear-loop` still takes them.

  `ResetStart.loop-read` derives CPU node 1131 for the two entry
  reads and the ten reads between consecutive stores. It follows
  the three control latches, the decode rows feeding 1352 and the
  pass transistor t1203. The opcode alone would be insufficient.
  The same $95 must allow a read and then a write. `ReadDecode`
  requires the instruction register to hold one of $A9, $95, $9A,
  $E8 or $D0, with 1357 or 644 high for $95. It also needs the two
  timing conditions inhibiting T4 and T5 and the switch and storage
  laws.

  `startup-loop` derives the levels on 1039, 1438 and 56 from one
  initial high on 24 at sample 51. `ResetStart.loop-carry` follows
  the pull-downs and transfers through the next low phase, then
  restores 24 for the following high. `Broadcast.controls` repeats
  this on the original CPU clock through every intervening cycle,
  including held reads. `frame-sample` translates each local offset
  back to that clock, adding eleven cycles per completed iteration
  and every wait. The last required low is sample 59 in iteration
  255. The cold trace covers 2,917 transitions.

  This still requires the instruction register to stay in the five
  opcode family on each high, including stalls. Deriving the initial
  latch, instruction bits and timing conditions remains open.

  `GapReads` also needs direction and driver laws, TIA gate behavior
  and pin connections. For each ordinary store, `ordinary-wait`
  uses the captured address and chip
  select for three low samples. PHI2 inhibits the decoder for the
  next two. The other two stores use `first-wait` and `second-wait`.

  `LoopPaths` specifies CPU paths at offsets computed from reset
  duration, including TXS after the derived wait. Deriving those
  paths and the first store's prerequisites from chip operation
  remains open. The prefix establishes the clearing writes. Relating
  CPU registers and pending writeback at the next fetch remains open.

* `ResetStart.read-a`, `read-x` and `read-y` cover the final read
  of all twelve LDA, LDX and LDY forms in the cartridge. The opcode
  in the instruction register selects the destination. The proof
  follows the byte on the data pins through the internal buses and
  gives the register write enable, stored byte, zero and negative
  flags. It uses the switch and retention laws, clock phases, timing
  node 732 and, for A, decimal adjust inputs 725 and 1499. Reaching
  that phase with the right opcode, effective address and memory
  response remains a separate obligation for each addressing mode.
* [Refine](Refine.antt) transports an instruction across two buses
  using agreement only on its ordered accesses. [Processor](Processor.antt)
  applies this to a port reading input pads at release. It checks each
  retry, read and write and obtains instruction-final TIA writes.
  [Coupling](Coupling.antt) derives `Transfer` at all falling edges
  from the running clock, R/W and pad connections, switch equations
  and low-phase feedback. Only selected writes need the data bus
  to propagate from the CPU to the TIA.
  The cold check tests direction, address retention and the decoder
  at 5,001 falling edges, including 140 selected writes. Requiring data
  agreement throughout a write fails at 33 other samples in that capture.
  [Horizontal](Horizontal.antt)
  derives both startup RSYNC pulses at instruction indices 16 and 272.
  [StartupLock](StartupLock.antt) establishes the counter reset.
* [RasterLock.no-reset](RasterLock.antt) rules out every modeled RSYNC
  after instruction 272. The [raster checker](../src/scope.rt) computes
  a closed set starting at $F008 with A=0 and X=67. [Position](../proofs/Position.antt)
  proves that entry state from reset. [Quiet](../proofs/Quiet.antt)
  lifts closure to arbitrary run lengths. [BeamPins](../proofs/BeamPins.antt)
  covers all the bus accesses of a step, including stack and dummy writes.
  [Sweep](Sweep.antt) covers every physical slot after the cut, including
  retries. [Coupling.quiet](Coupling.antt) then rules out every later
  physical RSYNC. [GatedClock.origin](GatedClock.antt) derives the
  local reset and both timing traces using the same switch laws
  that govern power-up.
* [FinalWrite](../proofs/FinalWrite.antt) uses the same graph to check
  both writes of modifying instructions and both JSR pushes. After
  instruction 272 all intermediate writes have A7 high. Every TIA write
  is the final bus cycle of its instruction. [WriteStream](WriteStream.antt)
  proves this for an arbitrary interval with its own log and the same
  continuous device clock. [StripSelect](StripSelect.antt) recovers the
  score write pads and times from `CpuOutput` and the checked schedule.
  `Screen` returns those writes and the direction for all ordinary
  and extra read cycles. The shared transfer equations give the TIA
  samples.
* [PlayerPrefix](PlayerPrefix.antt) traces every mirrored clear from
  register 3 through 63 to its own last write in the loop. The cold
  path uses the actual intervals between those stores, including the
  final wrap. [PlayerGuard](PlayerGuard.antt) protects both aliases of
  REFP, VDELP, VDELBL and ENAM after startup. [PlayerSources](PlayerSources.antt)
  checks all entries into the score code for the two NUSIZ writes.
  The excursion from $F177 changes NUSIZ but skips the score.
* [RasterCommands](RasterCommands.antt) recovers the position and
  motion writes and their timing from the same execution.
  [RasterCircuit](RasterCircuit.antt) builds the counter and motion
  histories. It still needs the two disarmed comparator latches at
  setup sample 4. [PlayerClear](PlayerClear.antt) uses the configuration
  cells, divider feedback and serializers to construct all four
  player windows for the lane.
* [IoSelect](IoSelect.antt) decodes 13 address pads and supplies
  the cartridge interface. Its `read` and `write` lemmas check against
  the behavioral RAM and timer. Other peripheral responses remain
  inputs. The finite playback model misses some input mirrors.
* For a clean completed race, `Screen` uses the lane's actual schedule,
  causal filter, free-running decoder and four ROM glyphs. It proves
  that every number emitted at that lane's readout is the recorded
  time with a positive finish flag and at least 557 hundredths. It
  distinguishes blanking from a visible picture, with a deadline for
  **every** visible row. Showing that the decimal point is present
  and the decoder will emit a number also needs clear retention,
  network and ball timing. [MissileCells](MissileCells.antt) derives
  both enable states and the absence of later selects from the same
  bus and continuous storage laws.
* [FieldWrite](FieldWrite.antt) traces the three zero stores to PF0,
  PF1 and PF2. [PfStore](PfStore.antt) and [Playfield](Playfield.antt)
  use storage and column transfer equations to exclude playfield ink.
  [FieldColumns](FieldColumns.antt) obtains the column values from
  the pass gates and retained bits over the eight rows.
* The local processor law, memory pin responses, row and latch equations, register
  feedback, priority, output gates and sync circuitry
  are still conditional. In particular the
  proof does not inductively derive every instruction from CPU
  switches, every chip drive from reset, or the scalar filter from
  an analog NTSC circuit. The nonblank condition alone cannot
  qualify a running or disqualified lane.

[Readout.finish](Readout.antt) is a conditional digital result.
It calls [Install.display](Install.antt) on the machine at reset.
For each of the two selected lanes, `Digital` concludes that the number
decoded from four digital luminance masks equals that car's time divided
by 100 and is at least 557. It takes evidence that the car finished
without disqualification and that the four masks do not all read as
blanks. [Glass.Codes](Glass.antt) retains the correspondence between
each decoded mask and its ROM glyph index. A nonblank readout rules
out the $AA/$AA branch of the panel invariant. The result includes
`Recorded` for this car, a positive stop flag, its four BCD digit
indices (including leading-zero suppression), and the eight ENABL
values. The arithmetic uses hundredths. A separate implication in the same
result derives the decimal mask on the three digital luminance controls.

[Ports.Shown](Ports.antt) accepts nonblank evidence at the control
nodes or at the open-drain outputs with their switch equations.
With `Ports.Output`, the number decoded from the four pin masks
equals the same recorded car's time divided by 100 and is at least
557. For each of the 256 digit positions the pin mask equals the
ROM bit of that car's BCD glyph, including the suppressed leading
zero. With the separator circuits and drivers, the pin result also
gives its 64 bits. The first row follows from the prior clear under
the retention conditions below.
For both the digits and separator, ink means all three luminance
pull-downs conduct and the blank pull-down is off.

[Ports.solid](Ports.antt) checks a negative control. A uniform
ink mask gives signature 15 for each cell and reads as 8888. It
satisfies `Shown` in isolation. Only the rest of the proof connects
the full masks to glyphs and the corresponding car. The witness
supplies no CPU or circuit history. Rattle rejected
substituting the hundredths byte for the ones digit and changing the
separator by moving its left pixel from column 3 to 2. On the capture,
direct comparisons at nodes 949, 1425, 1139 and 2372 matched all 640
pixels against RAM-selected glyphs and the separator pattern. Swapping
lanes or moving the separator by one column failed the comparison.

The caller still identifies a TOP and an endpoint. For each lane, the
theorem constructs the earlier positioning beam by offsetting the
absolute beam to the WSYNC release immediately before RESP0. [Readout.room](Readout.antt)
proves the strip release is at least 231 ticks later. The cartridge checker
checks each instruction on both parts of the pointer path with
`BeamTime.quiet_at`. [Display](../proofs/Display.antt) retains a
matching abstract state for each instruction from $F10C to $F1DC.
[Position](../proofs/Position.antt) transfers these facts to the
continuous CPU at the same instruction indices. [Phase.row-phase](Phase.antt)
uses the existing store, stack and read rules in `BeamPins.safe-step`
to preserve the horizontal origin from HMOVE, including through stalls.
`Monitor.sync` handles the final STA WSYNC separately. Thus
`Readout.release-phase` derives equal residues modulo 76. The caller
supplies neither a quiet history nor a line count. The previous
`Phase.aligned` proof remains an independent history-based check.

Changing only the operand at $F529 from $02 to $03 or $43 makes
`pointers` refuse the altered dump. The earlier checker accepted the
$43 variant. This comparison concerns the pointer contract alone.
The following table separates the intermediate interfaces from the
remaining physical conditions in `Broadcast.Screen`.

| Condition | Where used |
|---|---|
| Instruction-final writes on TIA pins | `Contact`, derived from the board |
| Pad agreement for every access of the actual strip, including reads | `Coupled`, derived from the board |
| Low-phase feedback, motion gates and HMP storage | [RasterEntry.Switches](RasterEntry.antt) |
| Counter transfers, local raster gates and divider feedback | `RasterEntry.Switches` and [PlayerSpacing.Switches](PlayerSpacing.antt) |
| Continuous live, delayed and configuration storage, selector and serializer circuits | [PlayerClear.Electrical](PlayerClear.antt) |
| Competing objects, palette, gaps, blanking and output switch conditions | `Cell` |
| Output mixer, player gaps and ball decoder | [DigitCircuit.Circuit](DigitCircuit.antt) |
| Ball counter, divider and motion switches | [BallCircuit.Circuit](BallCircuit.antt) |
| Nine ball levels at each strip origin | [BallCircuit.Seed](BallCircuit.antt) |
| ENABL select decode and live cell at every sample | [BallStorage.Circuit](BallStorage.antt) |
| Sync transfer phases, latch settling and retention, inactive vertical sync, driver switches | `Sync.Continuous` |

The four `Glass.Strip` histories are now conclusions. Each uses the
same physical register bank and bus for every pixel on a line.
[Graphics storage](GRAPHICS.md) describes the exact feedback boundary.

[Composite](Composite.antt) models a scalar signal from the output
pins. [Filter](Filter.antt) weights the preceding sample by 2/128 and
the current sample by 125/128 to 127/128, with up to three counts of
additive error after rounding. [ReceiverLock](ReceiverLock.antt) retains
the earlier anchored search. [Acquisition](Acquisition.antt) supplies the
receiver used by `Broadcast`. It clocks every input sample into a delay
line of length 3,648. The decoder checks the eight sync patterns, the
separator and the four characters. No lane number or start time enters
the decoder. The transmitter proof identifies when the receiver sees
this particular lane. A blank readout gives `None`. The same scalar
stream can contain another lane with a different value.

[Calibration](Calibration.antt) adds a causal contrast stage for all
cartridge palettes. The checker inspects all 88 glyph rows for a clear
left edge. At sample n, the stage finds the preceding sync edge at or
before n−1 by looking back at most 208 steps. For a glyph sample, the
edge is at offset 44 and the background reference is at offset 174 of
the same scanline. A difference exceeding 11 counts indicates ink.
The receiver consumes this normalized stream with one sample of delay.
No palette, phase or row information is passed to the algorithm.

[Spectrum](Spectrum.antt) derives the light and blanking pins for ink
and paper. [Carrier](Carrier.antt) follows those outputs through the
next latch phase. It uses a high DEL input and settled switch laws
for the delay taps, the colour selector and the feedback paths.
The resulting levels differ by at least 24 counts. After the channel
each reading can be six counts low or five high. These are bounds in
the normalized signal model. Neither physical settling times nor the
response of a particular NTSC receiver have been established.

[VerticalFlow](VerticalFlow.antt) follows the last retrace before a
qualified TOP. [VerticalSync.both](VerticalSync.antt) proves that the
cartridge wrote zero to VSYNC at least 231 CPU clocks before release.
When both lanes qualify, their clear is the very same instruction.
Every later instruction through release plus 607 clocks misses VSYNC
on every access. [VerticalMargins](VerticalMargins.antt) locates each
of the 16 clocks immediately outside the strip in an instruction and
checks all writes in those instructions. [Transmitter](Transmitter.antt)
relates this region to the physical writes and both sync signals using
the same clock and continuous video circuit equations. The sync timing
and receiver lock are available before the player position proof.

The cartridge checker `screen` supplies `Bound`, `Lift`, `Fastest 167`,
`Stages`, `Kernel`, `Font` and `Program` for accepted bytes. Its
[contract](../src/scope.rt) also returns `Screen` and `Hardware`.
The theorem uses the position, delay, initialization, palette and raster
certificates in `Hardware`. The `raster` argument checks the closed
graph alone. [Continuous.display](Continuous.antt) still provides
the strip result without that certificate. The cartridge identity is checked
outside Rattle. The local 2,048-byte dump with the SHA-1 in the
[proof notes](../PROOF.md) was accepted. A 2,047-byte prefix was refused.

The CPU starts with byte registers at the ROM reset vector. Flags, RAM,
timer state and horizontal phase are arbitrary. `power` gives one
normalized instance. `device` fixes the cartridge, decodes memory,
advances the tick timer during WSYNC waits and acknowledges INTIM at
release. `Continuous.timed` gives the instance with this timer's
replies. The general proof allows any reply even at INTIM.
[SocketBus](SocketBus.antt) instantiates all peripheral replies with
the sampled data pins at release. Only the cartridge and RIOT RAM
need explicit data-pin laws on ready reads. RAM contents are defined
by preceding writes to any mirror. There is no replay length or input
tape bound.
The proof constructs the wiring, WSYNC and clock laws for this device.
The CPU still executes [Step](../cpu/specs/Step.antt). The reset
proof reaches the initial PC. The memory wiring and the subsequent
6507 execution producing all these accesses remain open.

Given a TOP and a subsequent draw endpoint, the theorem picks the
latest TOP and its first subsequent $F226. It retains equality of the
device state reached from reset and by continuing from that TOP.
Both lane claims use that TOP's RAM. For each lane the caller must
establish `out = 0` and `far ≥ $61`. They are implications, so the
theorem neither asserts a finish occurred nor classifies a photograph.
[Picture.Result](../proofs/Picture.antt) allows four blanks or a value
equal to the same car's clock divided by 100 and at least 557.
The running 5.51 and a faulted machine do not establish those premises.

[Span.complete](../proofs/Span.antt) follows PC, Y and the branch
after DEY. From $F1DE with Y = 7 it takes strictly more than 151
instructions to reach $F226. [Monitor.Shown](../proofs/Monitor.antt)
applies this to the actual suffix. `Continuous.Lane` joins the
151-instruction stop to the same run, proves it reaches $F200 at
release + 593 ticks, then proves time cannot go backwards.
For every absolute half-clock beam, the pad and pixel functions use
the same slice starting at six times the release tick. Every sample of
each digit through the final luminance latch is strictly before that
stop and the selected endpoint. The last offset is 3439 half-clocks
against 3558 to the stop.

[After.through](After.antt) extends this to the full eight lines.
The program check verifies the opcodes at $F200, $F201, $F203,
$F205, $F207 and $F209. From the loop exit, INY, four zero-page
stores and a zero-page load consume at least 17 ticks before the
selected $F226. The proof joins the CPU and machine at the exit to
the original reset run. Each lane's `Through` bound needs only its
finish and disqualification checks once installed. It is independent
of the pixel and sync hypotheses. The endpoint is at least 610 ticks
from release. Even offset 461 of row seven, the next line's horizontal
counter sample at relative half-clock 3653, precedes half-clock 3660.

The beam remains universally quantified. [Glass.Image](Glass.antt)
requires pad agreement with the history, positioning and storage
conditions for internal pixels, then inactive gaps, object and
colour inputs and settled latch networks for luminance. Neither a
physical witness of all these conditions nor uniqueness of a strip
has been proved. Both lanes can use one absolute beam. The same
instruction-final pad agreement applies to both lanes' setup writes.

`Install.Ordered` retains the selector, eleven positioning stores and CTRLPF for
each lane. Its row comes from the same `Position.Followed` witness.
The selector plus 296 instructions strictly precedes the strip entry.
[Alignment.timed](Alignment.antt) proves both RESP stores finish at
phase 28 and HMOVE at phase 3 after their respective WSYNC releases.
For either installed lane, `Readout.strobes` joins the instruction's
final access from reset to the device reached by running from TOP.
Given `Contact`, it supplies the two RESP writes on the absolute beam
at half-clocks 172 and 173 relative to their own releases. It supplies
the HMOVE write at 22 and 23.

[Overlay.same](Overlay.antt) exposes the checked bytes from $F4EB
through $F525 without changing the bus. [Spacing.releases](Spacing.antt)
follows the taken branch across the page boundary after the first
RESP. The code reaches a WSYNC at phase 49. The PC at the second
HMP store rules out the longer path at $F504. The release before
RESP1 is exactly 152 ticks after the release before RESP0.
[SpacingMove.following](SpacingMove.antt) uses X = 1 at RESP1.
INX and CPX force the loop exit, so the next WSYNC occurs at phase
44. Its release for HMOVE is exactly 76 ticks later.

`Readout.locate` places those three writes on lines 0, 2 and 3.
[Retention.extend](Retention.antt) carries the address and write
selection from each RESP through half-clock 175, given the inverter
feedback at 174 and 175, stable low clock and settled driver and
control equations. `Motion.actual` uses the HMP0 and HMP1 writes at
instructions 225 and 267 in all fifteen comparisons. The HMOVE
request uses samples 23, 24 and 28 on line 3. No independent RESP
address, motion write or request sample is supplied to `Digital`.
The fifteen settling transfers use samples 368 and 372 on line 2,
then every eighth half-clock through the first counter sample on
line 3. The caller no longer chooses an independent preamble.
Storage and physical clock and gate behavior still require evidence.

Four startup stores and the conditional [Fetch](Fetch.antt)
checks use this same machine from reset. The fetch checks still need
the processor state, switch conditions and response on the data bus.

`Install.Installed` indexes the setup stores from reset. The passive
observer in [Contact](Contact.antt) proves the full per-instruction
access log, including each indexed dummy read. `Install.precedes`
bounds the two pad samples before the first digit decode, at offset
163. Physical correspondence is separate. `Contact` requires every
instruction-final TIA write to satisfy the pad equations at offsets
4 and 5 after its machine tick. It does not cover earlier accesses
within the instruction or derive the chip inputs from CPU switches.

Given that correspondence, `Install.row` supplies the two NUSIZ
writes for all five copy starts from instructions 293 and 295 of
this selector. It uses the selected strip's absolute beam and removes
the choice of unrelated write samples in `Mode0` and `Mode1`.
The remaining `CircuitRow` conditions include storage from those exact
samples, settled decoders, the counter transfer streams and the raster.
The result supplies the `Row` argument of `Image`. The other arguments
of `Image` still have to hold simultaneously.

## Circuit details

[Fetch.instruction](Fetch.antt) uses the cartridge proof at an arbitrary
instruction boundary. Given the low 13 PC bits in processor
storage and the routing conditions in `Ready.Origin`, the drivers select the cartridge after
any modeled stall. Held cycles require the two instruction bits
specified in [Ready](READY.md). On a released SYNC
read, the instruction register and branch decoder agree with the opcode
used by the timed board. The cartridge response, clock connections,
retention and CPU control state remain premises. The proof does not
derive the next program counter.

[Readout.fetch](Readout.antt) applies [EntryFetch.access](EntryFetch.antt)
to the $F1DE entry of each clean, completed lane on the same run.
For CPU tick t it samples PH0 at half-clocks 6t + 5 and 6t + 9,
with the TIA address sample at 6t + 7. It derives $11DE on the
address pins throughout the wait, RDY high only on the releasing
read, $EA on the data pins then and $EA in the instruction register
at 6 × release + 11. The extended proof in [Ready](READY.md) also
checks PC advance and the next $B1 fetch under additional electrical
conditions. Changing the register conclusion to $EB fails.

These conclusions require a wire history satisfying the divider
and CPU clock traces from the chosen line onward, the initial
counter and phase lock, read links, PC storage, CPU switch and
control conditions, and a responding cartridge. The entry and
pixel implications can be applied to the same TIA history. Neither
constructs a joint witness. The capture matched the divider holds
and PH0/RDY samples over both strips, with 60 and 59 held reads
respectively. In the earlier capture the preceding WSYNC write also had low RDY.
With PHI2, the CPU samples RDY before the latch pulls it down.

[Timer](Timer.antt) starts with the normalized power-on byte 0 and
1,023 ticks before the first borrow, then switches from a divider
of 1,024 to 64 on TIM64T writes. The byte, divider and bypass flag
agree with the board on every valid transition, including delayed
reads. Time to underflow is bounded by 262,144 clocks before loading
and 16,384 after. A restoring read restarts the prescaler before
the first load and preserves its phase afterwards. This models the
board's restoration rule. The board acknowledges INTIM at release.
Earlier acknowledgements have the same effect if the held samples
end by the first underflow byte (`holds`). `Timer.continuous` lifts
the tick comparison through all modeled instructions from the finite
board's normalized reset. Its `Tracks` conclusion requires a live clock
below 100 million ticks. The unbounded device above uses ticks directly.

[Startup](Startup.antt) assumes the first INTIM poll at tick 3,669,
then one every seven ticks. In the board's 1024-clock mode, for
initial due times from 0 through 262,144, the first zero occurs by
tick 262,746. Initial due time 84 attains the bound. The replay's
1,024 gives tick 176,730. These are digital timer results under the
board's restoration rule. The physical RIOT implementation is open.

[Glass.outputs](Glass.antt) starts with the same program and game premises
as Monitor. The device may return different peripheral bytes on
every read. It must satisfy `Console.Wiring` and arm its beam hold on
writes to address 2. `board-sync` discharges the latter for the timed
board. The preceding WSYNC supplies the score strip's initial phase.
The 151 instructions produce a valid relative schedule ending at
$F200. Both pad phases use the same beam as the pixels, including
WSYNC holds. For a store at relative tick `76*y + delta j`,
`store-time` identifies the low sample with the GRP transfer time.
The pixel result uses this schedule at any origin. The physical pads
must still agree with bus accesses.

[StripTime.actual](StripTime.antt) also tracks the device clock if
each read advances from release and each allowed write advances one
tick and updates WSYNC. The strip ends 593 ticks after entry release,
at horizontal phase 61 with no pending hold. For the bounded NTSC
replay, `board-clock` proves the access laws when
`origin + 593 < 100000000`. This limit applies only to that instance.

Under the pad coupling, retention, player configuration, timing and
position hypotheses, four readouts on internal
nodes 1790 and 2115 give blanks or the recorded clock of at least 5.57.
The caller supplies neither a score log nor glyph choices. The four
digit enables follow from the shared setup and sampled latch circuits.

[Glass.latest](Glass.antt) starts at an observed $F226 with at least
one prior TOP. [Provenance.cut](Provenance.antt) finds the latest TOP
and the first $F226 after it. Both complete instruction strips are
inside this interval when eligible. The additional elapsed-time
conclusion uses the unbounded device above.

The same theorem also reads the clock from luminance controls
663, 1541 and 2464. [Luma](Luma.antt) follows four settled samples per
pixel. The player bits enter the first latches, transfer to 893 and 2164,
select a palette through the priority network, then drive the output
latches. With the score palette and no competing objects, the three
active-low controls encode luminance 0 for ink and 6 for background.
`Positioning.carrier` derives node 1132 from the horizontal divider.
The drivers for 404 and 207 determine the phases of both latch pairs.
`Blank.unblank` and `Positioning.active` supply the horizontal release
on node 2379 for each digit and separator sample. With vertical blank
inactive at 2431, the two phases of 404, the gates and retention at
239 and 1404, `Luma.unblank` derives the low field input at 1404.
`Luma.output` then derives low blank control 10 using the switch
equations and retention of 1232. `possible-circuit` constructs
local assignments for all pairs of player bits, including blank control
and all four pin drivers. [Ports.match-pixel](Ports.antt) checks the
paths through 949, 1425, 1139 and 2372 to ground at pads 2390, 2367,
1526 and 107. The two captures matched all 2,560 sampled paths.
No load impedance, released voltage, colour encoding, RF modulation
or receiver behavior follows from these driver equations.
To test the proof, change only gate 992 to 743 on
device 775 in the generated Graphics file. The PassLight reduction fails.

`Glass.Cell` takes all four samples from the same beam as the player
counters. `historyAt` samples GRP transfers five half-clocks after
their CPU ticks and holds the stored bits for future writes. Each
digit starts at its own clock (85, 93, 109 or 117).
For every one of its 64 pixels, the three luminance controls three
half-clocks later encode the corresponding bit of the ROM glyph.
The other player's disable signal follows from its terminal reset,
no fresh trigger during the gap, the latch gates and retention.
The first gap begins on the preceding line. The beam supplies both
players' clock levels at all digit pixels and the preceding high phases.
The last serializer count now supplies terminal reset within the strip.
Only the P1 gap before row zero needs an initial counter value.
The selector, inactive stop signals and absence of fresh triggers remain premises.
The priority circuit derives nodes 46 and 785 from the inactive
playfield at 2508. In the digit cells it derives 595 from the
playfield and the inactive ball at 2043, then 735 from 595.
These four node values are no longer inputs. Both captures matched
the expanded priority circuit at all 640 sampled positions.
The direct field path assumes the specified colour bits, quiet
competing objects and inactive vertical blank. Latch retention is assumed.

### Colour writes and storage

The setup checker now checks the PC $F16F at step 296 and that RAM
$AA, $D4 and $D5 still hold the values seen at the lane entry.
[Install](Install.antt) transports the lane and its disqualification
flag from that entry. For a completed, clean lane,
[Readout.colours](Readout.antt) proves these writes with both pad
samples earlier than the first launch sample at offset 163.

| Module | RAM read | Instruction | TIA register |
|---|---|---:|---|
| [Tint](Tint.antt) | $86 at 192 | 193, 194 | COLUP0, COLUP1 |
| [Back](Back.antt) | $89 at 288 | 290 | COLUBK after WSYNC |
| [Paint](Paint.antt) | $8C at 300 | 301 | COLUPF after the clean branch |

For the alternative path through `Readout.Source`, the caller supplies
`PlainCell` and `PlainNetwork` without per-pixel colour bits.
[Colour.retained](Colour.antt) takes three bits from each write and
follows twelve storage cells through offset 250 of the eighth row.
Each unpulled node samples either the current data bus or the preceding
half-clock's output. Both inverter stages use the generated channels.
The decoder can remain selected for two more half-clocks.
[PortHold](PortHold.antt) locates every asserted select within a CPU
write and proves identical data at all three low samples. The direct
paths through `Cell` and `Network` remain available.

[PaintSupply](PaintSupply.antt) derives all four colour histories
and the three playfield histories. The checker tracks the instruction
index on each path starting at $F10C. For the suffix starting at
$F1BF, all seven stores are already protected. It checks both low-byte
aliases of each register after its store. [PaintHistory](PaintHistory.antt)
extends the test to all accesses, including stack writes and the first
write of a read-modify-write instruction. [PaintFlow](PaintFlow.antt)
covers the intervening clocks and the complete score strip. The
television theorems take continuous local decoder and cell equations
in [ColourAccess](ColourAccess.antt) and [FieldAccess](FieldAccess.antt).
They derive isolation from later writes, even with WSYNC retries.

[Broadcast.Screen](Broadcast.antt) derives the three colour bytes
for the selected lane before asking for any pixel observations. At
the latest $F016 before the endpoint, let `flip` be RAM at $84 and
`mask` be RAM at $85. The player and playfield bytes are both
`flip AND mask`. The background is `($CC XOR flip) AND mask`.

[Palette](Palette.antt) follows the indexed loop at $F018 from X = 6.
[Held](Held.antt) checks the exit at $F024 and proves the three
stores survive until their reads. The [palette checker](../src/palette.rt)
closes an abstract search from $F024 to $F226 and checks that every
visited state preserves $86, $89 and $8C. It runs as part of `screen`.
The checker can also be run separately with the `palette` argument.

`Palette.equivalent` proves both directions of the contrast test.
For ink luminance 0 and background 6, bits 2 and 3 of `flip` must
be clear, bits 2 and 3 of `mask` must be set and bit 1 cannot be set
in both operands. This holds for $00/$FF and $00/$0F. The initial
$00/$00 and any mask with bit 3 cleared fail the test.

[TopPalette.choices](TopPalette.antt) classifies the actual pair at
the TOP that supplies both strips. The distance test excludes the
initial TOP. The last VSYNC clear starts the proof. The checker tracks
every exit from the palette builder ($F298 through $F2BF) and checks
every other instruction with RAM cells 4 and 5 marked relative to
their current values. The other cells retain their meanings, including
stack bytes read by RTS. The proof admits both normal pairs and
arbitrary phase with mask $07 or $F7. The latter two masks occur in
attract mode. Only the fixed threshold branch requires the normal
contrast condition. The calibrated branch in both television theorems
uses all four masks and handles reversed contrast. Both branches keep
the nonblank check and the car's finish and disqualification tests.

On both captured lanes the loads were $00, $CC and $00 in execution
order. The switch check matched 154,188 cell transitions. Flipping
one select, feedback gate, storage node, inverter or output at a time
failed in all twelve trials. Rattle also rejected pairing node 361
with column 5 instead of 6. Toggling bit zero in each of
the 24 added ROM checks separately caused `position` to refuse in
all cases. An earlier standalone `position` check refused only
the changes at $F15C and $F526. This comparison concerns one
subcommand and says nothing about acceptance by `screen` on the
mutated cartridges.

[Swatch.possible](Swatch.antt) constructs one wire function with all
four pad writes, their decoded selects, the storage intervals up to
any end time and the twelve resulting colour bits. It uses the
captured time differences between writes, starting at a local origin.
The witness starts with the target levels already present. It checks
compatibility of the shared samples and feedback, without modelling
an entire CPU run or the intervening bus and clock transitions.
Reversing the polarity of the feedback gate at node 74 failed the
decoder check.

### Decimal point

[Capture.separator](Capture.antt) reads the internal byte when node 682
selects ENABL. Under the ball decoder equations and pad coupling this
gives the eight CPU writes in newest-first order. The last write is
after the digits. For a nonblank finish `Readout.digital` proves the
list is `[2, 2, 2, 2, 0, 0, 0, 0]` in the tapped CPU history. Only
the additional conclusion about internal data at node 682 requires
`SettledBall`.

[DotStore.writes](DotStore.antt) proves the writes occur at ticks
`76*y + 55`, on samples 331 and 332 of the very same beam as the
digits. [Ball.held](Ball.antt) carries bit 1 from the store through
336 further half-clocks using a delayed feedback sample. The circuit
premises include the data hold while ENABL conducts, isolation after
the strobe, undelayed mode, and latch settling. [Point.render](Point.antt)
uses that bit on the **next** row. The last write comes too late to
make a fourth dark row. [Luma.dot](Luma.antt) follows the ball signal
through priority, palette and blanking. [Glass.quiet](Glass.antt)
derives both inactive player outputs at the separator. P0 uses the
prefix of the gap already required at x = 107. P1 uses the terminal
count at x = 98. Both use the actual row clocks and serializer starts.
Selectors, dynamic retention, absence of new triggers, other inactive
objects and the ball and background colours remain inputs to the
direct path. The alternative uses the same colour stores as the digits.

The mask covers all eight rows and columns 99 through 106.
The original result expresses row zero in terms of node 1683.
The additional pin result uses the preceding CPU clear and
`Ball.Carry`, now derived in [BallEnable](BallEnable.antt), to prove
a clear top row. Its only ink pixels are
at x = 102 and 103 on rows 5, 6 and 7.

[Previous.prior](Previous.antt) searches the same run from reset.
It selects the latest recognized clearing instruction through step
226 of this lane's setup. The two reset stores at instructions 128
and 384 clear ENABL at $1F and its mirror $5F. The first is always
within the search bound. The other recognized clears are the STYs
four instructions after an exit at $F200 with Y = 255. The index
in `Prior` counts from four instructions before the write.
The proof uses the first positioning WSYNC and the strip's minimum
separation to place the selected write before release.

[Readout.clears](Readout.antt) provides this witness for each clean
finish. Independently, it proves the current strip exits with Y = 255
and no outstanding hold. [Clear.clear](Clear.antt) follows INY and
four stores. The checked operands $1B, $1C and $1B exclude a WSYNC
stall before the final $1F write. Both pad samples of the latter
are at release + 607 CPU ticks with half-clock offsets 1 and 2.
The instruction precedes the selected $F226. Selecting the earlier
clear does not depend on whether the preceding car finished.

The theorem still needs contact at instruction-final writes, the
cell equations, data hold during the strobe and isolation afterwards.
Maximality among recognized clears does not exclude a different
ENABL write. On this capture the preceding clears were at access
8206554 in the previous frame and 8216694 in the current frame.
There were no intervening writes to ENABL or its mirrors. The same
wire file passed 112,186 transfers over these two intervals.

`Readout.digital` retains a local width proof and also accepts a
continuous [BallCount.Stream](BallCount.antt). The latter replaces
three sampled counter positions on each row with one initial six-bit
state, then uses the player polynomial recurrence for 289 transfers.
Seven complete rows use 40 steps each. The last uses nine through
half-clock 208, inside the strip. [BallClock](BallClock.antt) derives
the transfer phases and local divider samples from one two-bit seed,
the horizontal blanking waveform and the divider circuit. Both
captures matched all 1,158 rises per strip. Initial phase, reset
inhibition, absence of ball motion and dynamic storage remain premises.

The final implication of `Digital` also derives the two width bits.
The position checker verifies instruction 191 from $F10C, a store
of $10 to CTRLPF at $F15A. [Install](Install.antt) transports its
receipt to the reset run. The store precedes the first width sample
by the same bound used for the positioning strobes. [Ctrl](Ctrl.antt)
follows both feedback cells at every half-clock through sample 212
of row seven. This replaces per-row width values and sampled retention
with switch equations, isolation after the write and stable bus data
while selected. Absence of intervening writes is still a premise.
Both captures matched across 15,734 half-clocks in total.

[Sync.full](Sync.antt) uses the horizontal counter from the same
positioning proof. The decodes at groups four and eight drive the sync
latch. Group eight clears either incoming state, so the preceding line
supplies the latch across the boundary without a per-line seed.
For every half-clock on each of the eight rows, the path from node
1782 to ground conducts exactly at offsets 44 through 75 inclusive.
This requires the vertical sync bit at node 596 to be low, the
sampled transfers, latch retention and driver equations. The capture
matched 1,026 transfers and 7,296 driver samples across both lanes.
The open-drain path does not determine the released pad voltage.
Vertical timing, the analog composite signal and television decoding
remain open.

An independent capture check compared all 64 output bits per glyph
with the cartridge and the four-bit readout. At the same TOP, lane
zero read 5.57 with BCD $055778, distance $61, stop 1 and out 0.
Lane one read 5.54 with BCD $055444, distance 0, stop 0 and out 0.
The latter fails the finish test. Both had the same ENABL pattern.
The local switch capture used a spliced tape. Its final segment agrees
with the full CPU log from TOP through $F226. This is a consistency
check only. The [cold replay](replay/README.md) runs the two chips together from startup.

`Positioning.starts` follows both six-bit counters for a finite interval
after RESP. A write on the pads to $10 or $11 clears the corresponding
counter on the next transfer, regardless of its previous state. Writes
to $04 and $05 supply the three retained NUSIZ bits for each decode.
The two-phase switch equations imply the shift and feedback on each
transfer. Forty transfers bring the cleared state back to zero.

`Divider.afterResp0/1` derive the player phases from the same RESP
writes. Each rising edge takes the two divider bits from (a,b) to
(b,NOT a). The counter samples and transfers two edges apart.

`Blank.waveform` determines node 2286 at all 456 half-clocks of a
scanline. The horizontal counter selects groups 16 and 18. The
blanking latch releases at group 17 normally and 19 on the motion
line, giving 160 and 152 ordinary pulses respectively. The proof
counts the partial lines at RESP and at each copy as well.

`Motion.totals` allows any four-bit state before 15 quiet transfers.
It proves the counter settles to zero. Given writes of $60 to HMP0,
$E0 to HMP1 and a strobe on HMOVE, the driven player clocks at 90
and 1219 are high on 14 and 6 of the 15 selected samples. The
ordinary clock is low at those samples by `Blank.waveform`.

The positioning model starts on the RESP0 line. The CPU proofs place
RESP1 two lines later and HMOVE on the next line. With RESP at access 28
and a four-clock start delay, the enables precede clocks 85, 93,
109, 117 and 149. The last copy is the gear. The serializer derives
its starting count of seven from a prior release and retention
through the idle interval.

`Tia.next-line` carries the initial alignment between adjacent
scanlines. `Positioning.clocks` determines both driven clock levels
at every half-clock. The formula includes two high half-clocks per
extra pulse. `edges` maps every rise from each RESP to a sample index,
and `ordered` proves that the indices visit increasing times.
The divider samples are taken directly from that beam.

The proof assumes the initial horizontal alignment, input clock,
settled switch equations, storage and transfer timing, disarmed
motion latches at the start of each line, the HMOVE request schedule,
player configuration and pad correspondence.
`Positioning.decodes` checks all forty states. `exact0` and `exact1`
exclude other counter decodes at covered indices in the ordinary
visible interval with the specified sizes. The second stream need
only reach its last required copy. These results do not rule out
extra physical launches from latch inputs outside the model.

In generated Graphics, changing
gate 1444 to 1445 on device 654 breaks the Feedback0 reduction. Changing
gate 1657 to 614 on device 850 breaks Compare0.

The [continuous replay](replay/README.md) is a separate experiment.
The proof does not generate a complete CPU trace from transistor switches, derive the phase schedule
from the CPU trace, or establish hue, composite sync or analog
output. The CPU source is a 6502 reconstruction with a 6507 wiring model.

## Clock convention and checks

The PHI2 version uses node 421 with one half-clock of propagation
to TIA CLK2. [BoardContact](BoardContact.antt) derives the setup
writes from bus pins, clock and linkage conditions. The former
+1/+2 write times are retained in `Replay` for the incompatibility
proof. [EntryFetch.Joint](EntryFetch.antt) uses one CPU history and
one TIA history from the STA through the $B1 fetch. It obtains the
first read trace and initial PC controls from the same WSYNC
transition. `EntryFetch.following` carries the clock through the
second read. Instruction requests, storage, bus responses and
switching still require evidence.

Two separate simulations from reset used the same controller history
and software RIOT. Across 333 timed pictures and both lanes, all
213,120 score samples agreed with reference frames when shifted two
colour clocks right on PHI2. With zero shift 89,307 differed. Swapping
lanes gave 9,164 differences. On the last picture the first lane
finished at 5.57 with distance 24,929 and no disqualification. The
second showed 5.54 with distance zero. The two simulations used
separate CPU reset and TIA warmup, and supply no universal reset proof.
The [cold replay](replay/README.md) instead starts both simulations
together and reproduces the same score samples. Earlier capture
checks below refer to the old convention.

## Adversarial checks

Replacing the two NOPs at $F024 with STA zero page and varying
only the operand gives seven tests. The standalone `palette` check
refuses $86, $89 and $8C and accepts $87, $88, $8A and $8B.
Flipping bit zero separately at each of the 17 palette instruction
and table offsets makes `position` refuse all 17 modified cartridges.

In separate generated copies the checker rejected these changes.

| Change | Failed obligation |
|---|---|
| Start the span recursion with Y = 6 and retain the full bound | `Span.complete` only gets 133 instructions instead of 152 |
| Skip the timer ticks during WSYNC | Timer agreement after a read |
| Move the absolute beam slice forward one half-clock | The sampled wire no longer has the required time in `Continuous.Lane` |
| Replace gate 1232 with 1233 on transistor 2257 | `reduceBlankOutput` |
| Advance the late release by one half-clock | `Blank.unblank` |
| Invert vertical blank or retain 238 instead of 239 | `Luma.unblank` |
| Invert the L0 pull-down or wire pad 2390 to the L1 driver | `Ports.match-pixel` |
| Use the hundredths blank proof for the tenths column | `Ports.nonblank` |
| Replace gate 1765 with 1766 on transistor 648 | `reduceBallPort` |
| Move P0's residue 15 to 14 | The 40-state decode table |
| Require one more instruction of separation after setup | `Install.ordered` |
| Change a RESP delay to 27 ticks | `Alignment.timed` |
| Shift the P1 gap by one half-clock | Previous row's terminal count |
| Shift the separator gap by one half-clock or use the tenths launch for the ones column | `Glass.quiet` |
| Move the sync decode to group five | `Tia.hit5` |
| Shift the line boundary, shorten the sync pulse or invert the pad sink | `Sync.full` |
| Replace any of the six checked opcodes from $F200 through $F209 with NOP | `screen` refuses each |
| Charge four ticks for LDA zero page, demand 611 ticks or extend the last row through offset 468 | `After` |
| Remove the indexed dummy read from the expected log | `Contact.recorded` |
| Change NUSIZ0 data from 6 to 7 | `Install.row` |
| Use lane 0's setup for lane 1 | `Readout.finish` |
| Advance the setup beam one half-clock | `Readout.same` |
| Decode tenths from the seconds byte | `Readout.digital` |
| Require three enabled writes instead of four | `Readout.digital` |
| Read ENABL bit 2 instead of bit 1 | `Ball.held` |
| Move feedback from node 1683 to 1682 | `Ball.transfer` |
| Change the initial counter bit, blanking pause or clock threshold | `BallCount`, `BallClock`, `Positioning` respectively |
| Change $F15B to $0B or $F159 to $20 | `position` refuses either mutation |
| Change gate 1765 to 1766 in the CTRLPF decode | `reduceFieldPort` |
| Delay node 721 instead of 720, or use bus column 2 for bit 4 | `Ctrl.step` or `Ctrl.retained` |
| Enable the decimal one row early | `Point.live` |
| Demand 558 instead of 557 | `Readout.digital` |
| Treat zero in the ones column as the blank code | `Readout.digital` |
| Replace the RESP0 sample at 170 with the transfer at 172 | `Readout.strobes` |
| Use the first release instead of the second for RESP1 | `Readout.strobes` |
| Shorten the RESP release interval to 151 ticks | `Spacing.releases` |
| Shorten the HMOVE release interval to 75 ticks | `SpacingMove.following` |
| Test register 4 instead of RSYNC | `Phase.aligned` |
| Begin motion settling at 367 instead of 368 | `Readout.prepare` |
| Advance the high HMOVE sample from 19 to 18 | `Readout.strobes` |

A separate, shortened switch trace put the two strip origins 97 lines
apart. Both strips had 452 reads and 71 writes each. At all 1,046
accesses the ENABL decode matched, yielding four zeroes then four twos
in each lane. All 512 digit pixels passed the player clocks, latch
phases and blank control checks. The glyphs read 5.57 and 5.54.
This is a check for incompatible sample requirements on one capture.
It neither establishes every premise jointly nor supplies evidence
that the second lane had finished.

The same capture matched all 80 NUSIZ retention samples and both
lanes' RESP and HMOVE address, data and pad checks. Six half-clock
offsets per row (164, 175, 181, 212, 223, 229) coincide with both a bus
sample and a decode, launch or enable sample. Across both lanes, the
switch checks for the overlapping cones, bus edges and write selection
agreed at all 96 coincidences, including 16 writes. Flipping node 90 at
the first coincidence broke the launch equation for node 1163.

[Overlap.possible](Overlap.antt) constructs a single function of
half-clock and node for all six overlaps on one row. It checks five
read edges and a GRP1 write with arbitrary data bits, together with the
corresponding launch, enable or decode and size circuits. Rattle rejected
a high player clock at offset 164 on node 1163's equation. This witness
does not impose the intervening transitions, a CPU history or all of
`Row`, `Strip` and `Cell`.
