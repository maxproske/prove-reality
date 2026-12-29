"""Publish the generated contacts once, under shared stock Rattle libraries.

Move the CPU declarations into the library consumed by the execution
checker. The console imports and re-exports the very same declarations.
"""
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
COUPLED = "Rattle.coupled.specs.Lemmas."
GAME = "Rattle.dragster.crate.proofs."


def expose(text, module):
    names = [line.split("pub ", 1)[1].split()[0] for line in text.splitlines()
             if line.startswith(("pub ", "abbrev pub "))]
    assert names and len(set(names)) == len(names)
    return f"pub from {module} use " + ", ".join(names) + "\n"


def publish(package, name, text):
    target = ROOT / package / "lemmas" / (name + ".antt")
    target.parent.mkdir(exist_ok=True)
    assert GAME not in text
    target.write_text(text.rstrip() + "\n")


def separate(folder, name, imports, fields):
    """Extract complete named definitions. Keep private helpers local to callers."""
    path = folder / (name + ".antt")
    text = path.read_text()
    body = []
    public, internal = [], []
    for field in fields.split():
        private = field.startswith("_")
        field = field.removeprefix("_")
        start = "abbrev " + ("" if private else "pub ") + field + " :"
        assert text.count("\n" + start) == 1
        begin = text.index("\n" + start) + 1
        end = text.index("\n\n", begin)
        adjacent = text.find("\nabbrev ", begin, end)
        if adjacent != -1:
            end = adjacent
        block = text[begin:end]
        assert all(not line.startswith(("abbrev ", "pub ")) for line in block.splitlines()[1:])
        comment = text.rfind("\n\n", 0, begin) + 2
        if comment < begin and all(line.startswith("--") for line in text[comment:begin].splitlines()):
            block = text[comment:begin] + block
            begin = comment
        body.append(block.replace(start, "abbrev pub " + field + " :", 1))
        (internal if private else public).append(field)
        text = text[:begin] + text[end:].lstrip("\n")
    publish("coupled", name, imports + "\n\n" + "\n\n".join(body))
    header = f"from {COUPLED}{name} use "
    uses = "pub " + header + ", ".join(public) + "\n"
    if internal:
        uses += header + ", ".join(internal) + "\n"
    start = text.index("\nfrom ") + 1 if not text.startswith("from ") else 0
    path.write_text(text[:start] + uses + text[start:])


def generate(folder):
    for name, library in (("Tia", "coupled"), ("CpuSilicon", "physical")):
        path = folder / (name + ".antt")
        text = path.read_text().replace(GAME + "Tia ", COUPLED + "Tia ")
        text = text.replace(GAME + "CpuConduction ", "Rattle.physical.specs.Lemmas.CpuConduction ")
        publish(library, name, text)
        path.write_text(expose(text, f"Rattle.{library}.specs.Lemmas.{name}"))

    separate(folder, "Pla", "from RattleGenerated.Prelude use Bool, cond, ℕ, ◌+◌", "opcode")
    separate(folder, "Ready", """from RattleGenerated.Prelude use
  List, Bool, ℕ, true, false, [], cond, eqb, not, ◌∷◌, ◌&&◌, ◌||◌, ◌+◌, ◌≡◌
from Rattle.coupled.specs.Lemmas.Tia use Wire
from Rattle.coupled.specs.Lemmas.Pla use opcode""",
             "devices _rail _ground level Core pad-byte pads")
    separate(folder, "ClockPad", """from RattleGenerated.Prelude use
  List, Bool, ℕ, true, false, [], cond, eqb, not, ◌∷◌, ◌&&◌, ◌||◌, ◌≡◌
from Rattle.coupled.specs.Lemmas.Tia use Wire
from Rattle.coupled.specs.Lemmas.Ready use Core""",
             "_devices _rail Phi2Pad Phi2Link")

    for name, package in (("EngineUnion", "unified"), ("EngineBneTemplate", "packet")):
        path = folder / (name + ".antt")
        text = path.read_text().replace(GAME + "Cpu", "Rattle.physical.specs.Lemmas.Cpu")
        text = text.replace(GAME + "EngineSeed ", COUPLED + "EngineSeed ")
        publish(package, name, text)
        path.unlink()
    for path in folder.glob("Bdd*.antt"):
        publish("coupled", path.stem, path.read_text().replace(GAME + "Bdd", COUPLED + "Bdd"))
        path.unlink()
    for name in ("EngineBneFixed", "EngineBneStart"):
        path = folder / (name + ".antt")
        text = path.read_text()
        for shared, library in (("EngineUnion", "unified"), ("EngineBneTemplate", "packet"),
                                ("EngineInitialize", "unified"), ("EngineCycle", "coupled")):
            text = text.replace(GAME + shared + " ", f"Rattle.{library}.specs.Lemmas.{shared} ")
        path.write_text(text)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    generate(Path(sys.argv[1]))
