"""Exercise the stock all-program caller. Record results and compare exact stdout."""

from pathlib import Path
import argparse, json, subprocess, time, hashlib, sys

if not __debug__:
    raise SystemExit("Assertions required")
R = Path(__file__).resolve().parent
p = argparse.ArgumentParser(description=__doc__)
p.add_argument(
    "--controls",
    action="store_true",
    help="Invoke 19 one-token rejections before the genuine input",
)
p.add_argument("--input", type=Path, required=True)
p.add_argument("--logs", type=Path, required=True, help="fresh result directory")
p.add_argument("command", nargs=argparse.REMAINDER)
opt = p.parse_args()
cmd = opt.command[1:] if opt.command[:1] == ["--"] else opt.command
if not cmd:
    p.error("Supply the binary command after --")
out = opt.logs.resolve()
out.mkdir(parents=True, exist_ok=False)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def record(name, value):
    (out / name).write_text(json.dumps(value, indent=2) + "\n")


def digest_file(f):
    return sha(f.read_bytes())


expected = "88a763778f9e863eb1df10da9ca5a0ae47b99e103a2e5646e68d5875a730d7b3"
assert digest_file(opt.input) == expected
record("command.json", cmd)


def check(tag, path, digest, positive):
    assert digest_file(path) == digest
    start = time.monotonic()
    with path.open("rb") as f:
        proc = subprocess.run(cmd, stdin=f, capture_output=True)
    delta = time.monotonic() - start
    assert digest_file(path) == digest
    (out / (tag + ".stdout")).write_bytes(proc.stdout)
    (out / (tag + ".stderr")).write_bytes(proc.stderr)
    result = b"all paths accepted\n" if positive else b"all paths refused\n"
    ok = proc.returncode == 0 and proc.stdout == result
    record(
        tag + ".json",
        dict(
            path=str(path),
            sha256=digest,
            exit=proc.returncode,
            seconds=delta,
            matched=ok,
            positive=positive,
        ),
    )
    print(
        tag,
        f"{delta:.3f}s",
        proc.stdout[:72].decode("utf8", "replace").strip(),
        flush=True,
    )
    if not ok:
        raise SystemExit(f"{tag}: expected exit zero and {result!r}, inspect {out}")


if opt.controls:
    folder = out / "controls"
    subprocess.run(
        [
            sys.executable,
            "-B",
            str(R / "stock-controls.py"),
            str(opt.input),
            str(folder),
        ],
        check=True,
    )
    manifest = json.loads((folder / "manifest.json").read_text())
    assert manifest["input"] == expected
    n = 0
    for item in manifest["controls"]:
        if item["index"] == 0 or item["reason"] in ("die", "nodes", "anchor"):
            check(item["name"], folder / (item["name"] + ".txt"), item["sha256"], False)
            n += 1
    assert n == 19
check("genuine", opt.input, expected, True)
