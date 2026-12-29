# Cool things

## The CPU asked the fire button for its next instruction

When a subroutine in Dragster finished, the CPU should have gone back to the cartridge for its next instruction. In one simulation it tried to fetch that instruction from **`$000C`** on the Atari's video chip (TIA). That's [`INPT4`](https://alienbill.com/2600/101/docs/stella.html#rsummary), the register that [reports the joystick's fire button](https://alienbill.com/2600/101/docs/stella.html#tiaprog12.2).

The CPU got both bytes of the return address right. **It left a gap between them.**

### One transistor

At sample 18,424, wire 549 switched on [transistor t53](https://maxproske.github.io/prove-reality/#t53), joining two electrical nodes inside the CPU. One held a 1 on an internal bus (`SB0`, node 54). The other held a 0 at the input to the arithmetic unit (`ALUA0`, node 1167).

The pair was **floating**. With no path to power or ground, the nodes had only their stored charge to share. The [switch model's priority rule](unified/lemmas/EngineUnified.antt#L68-L76) says both read as 1 here. What if they both read as 0 just this once?

### One skipped slot

Dragster was halfway through a [subroutine call (`JSR`)](cpu/specs/Step.antt#L232-L242). To remember where to resume, the CPU had to save `$F30B` on the stack, high byte first. With the pair low, the first write went to the usual place. At sample 18,435 the second write landed one slot too far down.

| After the call | Normal run | With the pair low |
| --- | --- | --- |
| `$01FF` | High byte `$F3` | High byte `$F3` |
| `$01FE` | Low byte `$0B` | Old value `$00` |
| `$01FD` | Unchanged | Low byte `$0B` |
| Stack pointer | `$FD` | `$FC` |

Both runs entered the same subroutine. On [return (`RTS`)](cpu/specs/Step.antt#L243-L253), the CPU still found `$0B` because the stack pointer had moved down with it. For the high byte it read the old zero in the gap. The saved `$F3` was sitting one slot further up.

### One very different read

The CPU put the two bytes together and got `$000B`. It read that address once, then added one to fetch the next instruction. On the 6507's [13 address pins](hardware/IoSelect.antt#L1-L2), the normal destination `$F30C` appears as `$130C`. The new destination `$000C` selects the TIA.

| Sample | Bus operation | Normal run | With the pair low |
| ---: | --- | --- | --- |
| 20,457 | Final read of the return instruction | `$130B` in the cartridge | `$000B` on the TIA |
| 20,463 | **Next instruction fetch** | **`$130C` in the cartridge** | **`$000C` on the TIA** |

How do we know it wanted an instruction? The CPU's internal `SYNC` signal was low on the first read and high on the second, 2,039 samples after the two nodes connected.

### Could a real Atari do this?

That's [an open electrical question](hardware/NEXT.md#seven-physical-questions). The experiment checked 2,054 CPU transitions and the board signals at 2,053 sample positions. Only the priority checks for those two nodes failed, both at sample 18,424.

The fire button supplies just one bit. For both new peripheral reads, the simulation kept the data pins at their original values and stopped at the fetch. We know which device the CPU selected in this experiment. We don't know what byte a physical Atari would see or what it would execute next.

The [5.57 proof](PROOF.md#from-the-cartridge-to-the-screen) uses the priority rule. To apply it to real chips, we need to know whether the bus holds enough charge for both nodes to read high here.
