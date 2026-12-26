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
| [Tia](TIA.md) | 259 | Horizontal divider, PH0 and WSYNC |
| [Graphics](GRAPHICS.md) | 430 | Player latches, delay, reflection and serial output |
| [Pads](PADS.md) | 74 | Graphics write strobes and internal data |

[Glass.outputs](Glass.antt) starts with the same program and game premises
as Monitor. For an eligible lane it locates the strip and uses the actual
timed board's post-WSYNC phase. Under the pad coupling, retention, player
configuration, timing and position hypotheses, four readouts on internal
nodes 1790 and 2115 give blanks or the recorded clock of at least 5.57.
No score log or glyph choices are supplied by the caller.

The local switch properties are separate from the
[continuous replay](replay/README.md). The proof does not generate a
complete CPU trace from transistor switches, prove the position of a copy
from its reset strobe, or establish priority, color, contrast or analog
output. The CPU source is a 6502 reconstruction with a 6507 wiring model.
