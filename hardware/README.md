# Switch-level checks

The generated proofs use pinned local copies of
[Visual6502](https://github.com/trebonian/visual6502/tree/d8ecc129b34e0eaf320e0400fcf33329475bdb1e)
and [Sim2600](https://github.com/gregjames/Sim2600/tree/af3bc453e253172503967ffb826377517b95a62a).
The generators use Bash, uv and sd. From the root of a disposable
checkout on this branch, with both paths absolute, run

    bash hardware/generate.sh /path/to/visual6502 /path/to/Sim2600
    bazel build //...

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
| [Luma](Luma.antt) | 118 additional | Player priority, palette selection and three luminance controls |
| [Positioning](Positioning.antt) | 272 additional | Player resets, counters, copy modes and enables |
| [Graphics](GRAPHICS.md) | 12 additional | Eight-pixel enable retention |
| [Motion](Motion.antt) | 173 additional | Motion writes, counter, comparators and extra player pulses |
| [Blank](Blank.antt) | 19 additional | Blanking latch and ordinary player clock |
| [Divider](Divider.antt) | 72 additional | Both player clock dividers |
| [Pads](PADS.md) | 83 | Address and data drivers, player clock outputs |

[Fetch.instruction](Fetch.antt) uses the cartridge proof at an arbitrary
instruction boundary. Given the low 13 PC bits in processor
storage and the routing conditions in `Ready.Origin`, the drivers select the cartridge after
any modeled stall. Held cycles require the two instruction bits
specified in [Ready](READY.md). On a released SYNC
read, the instruction register and branch decoder agree with the opcode
used by the timed board. The cartridge response, clock connections,
retention and CPU control state remain premises. The proof does not
derive the next program counter.

[Timer](Timer.antt) starts with the normalized power-on byte 0 and
1,023 ticks before the first borrow, then switches from a divider
of 1,024 to 64 on TIM64T writes. The byte, divider and bypass flag
agree with the board on every valid transition, including delayed
reads. Time to underflow is bounded by 262,144 clocks before loading
and 16,384 after. A restoring read restarts the prescaler before
the first load and preserves its phase afterwards. This models the
board's restoration rule. The board acknowledges INTIM at release.
Earlier acknowledgements have the same effect if the held samples
end by the first underflow byte (`holds`).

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
and the first $F226 after it. Both lane entries are located
within this interval when eligible. The proof does
not establish a unique strip, bound its last pixel by that endpoint,
or infer a finish from a photograph.

The same theorem also reads the clock from unblanked luminance controls
663, 1541 and 2464. [Luma](Luma.antt) follows four settled samples per
pixel. The player bits enter the first latches, transfer to 893 and 2164,
select a palette through the priority network, then drive the output
latches. With the score palette and no competing objects, the three
active-low controls encode luminance 0 for ink and 6 for background.
`possible` constructs compatible local samples for either player and
any digit bits. To test the proof, change only gate 992 to 743 on
device 775 in the generated Graphics file. The PassLight reduction fails.

`Glass.Cell` takes all four samples from the same beam as the player
counters. `historyAt` samples GRP transfers one colour clock after
their CPU ticks and holds the stored bits for future writes. Each
digit starts at its own clock (83, 91, 107 or 115).
For every one of its 64 pixels, the three luminance controls three
half-clocks later encode the corresponding bit of the ROM glyph.
The other player's disable signal follows from its terminal reset,
no fresh trigger during the gap, the latch gates and retention.
The first gap begins on the preceding line. The selector and the
reset and trigger schedule remain premises.
It assumes the specified colour bits, quiet missile and playfield
inputs, unblanked video and latch retention. The ball that supplies
the decimal point is outside the four cells.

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

The shared timeline starts on the RESP0 line. RESP1 follows two
lines later and HMOVE on the next line. With RESP at access 28
and a four-clock start delay, the enables precede clocks 83, 91,
107, 115 and 147. The last copy is the gear. The serializer derives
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
The proof does not exclude other starts. In generated Graphics, changing
gate 1444 to 1445 on device 654 breaks the Feedback0 reduction. Changing
gate 1657 to 614 on device 850 breaks Compare0.

The local switch properties are separate from the
[continuous replay](replay/README.md). The proof does not generate a
complete CPU trace from transistor switches, derive the phase schedule
from the CPU trace, or establish hue, composite sync or analog
output. The CPU source is a 6502 reconstruction with a 6507 wiring model.
