"""Build the instruction input and its checked AnTT arithmetic in a clean tree."""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TARGETS = {
    "EngineTruth": "pure",
    "EngineCalculated": "pure",
    "EngineConstants": "packing",
    "EngineTriples": "packing",
    "EnginePages": "packing",
}


def module_owners():
    owners = TARGETS.copy()
    for package in ("pure", "coupled", "packing", "packet"):
        for path in (ROOT / package / "lemmas").glob("*.antt"):
            if owners.setdefault(path.stem, package) != package:
                raise ValueError(f"Conflicting module name {path.stem}")
    return owners


def generate(folder, network, cards):
    def run(script, *args):
        subprocess.run([sys.executable, "-B", script, *args], cwd=folder, check=True)

    run(HERE / "generate.py", network, folder)
    anchor = ROOT / "hardware/engine/bne.json"
    if json.loads((folder / "bne.json").read_bytes()) != json.loads(
        anchor.read_bytes()
    ):
        raise ValueError("Startup template differs from the instruction checker")

    decode = Path("cpu/specs/Decode.antt")
    clone = folder / "clone" / decode
    clone.parent.mkdir(parents=True)
    shutil.copyfile(ROOT / decode, clone)
    for module in ("canonical", "rd"):
        shutil.copyfile(HERE / "family" / f"{module}.py", folder / f"{module}.py")
    for module in ("constants", "packing", "emit", "implied", "dispatch", "calculate"):
        shutil.copyfile(HERE / f"{module}.py", folder / f"{module}.py")
    (folder / "proof").mkdir()
    for script in ("constants.py", "packing.py", "calculate.py"):
        run(script)

    # Package names are determined by the audited module layout.
    owners = module_owners()

    def qualify(match):
        name = match.group(1)
        return f"from Rattle.{owners[name]}.specs.Lemmas.{name} use"

    results = {}
    for name, package in TARGETS.items():
        file = f"{name}.antt"
        source = (folder / "proof" / file).read_text()
        source = re.sub(
            r"^from Rattle\.dragster\.crate\.proofs\.(\w+) use",
            qualify,
            source,
            flags=re.MULTILINE,
        )
        if "Rattle.dragster.crate.proofs." in source:
            raise ValueError(f"Unresolved library import in {name}")
        results[ROOT / package / "lemmas" / file] = source.encode()
    results[cards] = (folder / "cards.txt").read_bytes()
    for path, content in results.items():
        if path.exists() and path.read_bytes() != content:
            raise ValueError(f"Refusing to replace {path}. Use a clean checkout.")
    for path, content in results.items():
        if not path.exists():
            path.write_bytes(content)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required for generation")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("network", type=Path, help="output of cpu-cells.py --network")
    parser.add_argument("cards", type=Path, help="destination for the fullcheck input")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="instructions-") as directory:
        generate(Path(directory), args.network.resolve(), args.cards.resolve())
