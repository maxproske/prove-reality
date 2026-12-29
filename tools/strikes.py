"""Ask the existing fault checker about one bit at many times or all bits once."""

import argparse
import csv
import hashlib
import re
import subprocess
import sys
from pathlib import Path

TAPE = Path(__file__).with_name("557.inputs")
FRAMES = 1620
TARGET = (0xBA, 1, 1400)
NO = f"{FRAMES} pictures, and no car shows 05 51 over the line\n"


def inputs(cart):
    rom = cart.read_bytes()
    if len(rom) != 2048 or hashlib.sha1(rom).hexdigest() != "944c52de85464070a946813b050518977750e939":
        raise ValueError("expected the original NTSC image")
    tape = TAPE.read_bytes()
    if hashlib.sha256(tape).hexdigest() != "fa6e6ba7d5486788d2e7a072a0e40bc5f49f66307fe6119340a152713267dce9":
        raise ValueError("different input recording")
    data = bytes.fromhex(" ".join(re.findall(r"\b[0-9a-fA-F]{2}\b", tape.decode())))
    if len(data) != 132 + FRAMES * 5:
        raise ValueError("wrong number of pictures")
    return " ".join(map(str, rom + data)) + "\n"


def events(batch):
    byte, bit, frame = TARGET
    if batch == "time":
        for f in range(FRAMES):
            yield byte, bit, f
    elif batch == "bits":
        for a in range(128, 256):
            for b in range(8):
                yield a, b, frame
    else:
        yield TARGET


def parse(a, b, f, text):
    if text == NO:
        return ("miss", "", "", "", "")
    stopped = re.fullmatch(r"picture (\d+): the cartridge's code did not come back to the top\n", text)
    if stopped and f <= int(stopped[1]) < FRAMES:
        return ("stopped", stopped[1], "", "", "")
    proof = re.fullmatch(
        r"pictures: (\d+)\ninstructions: (\d+)\nbytes from the rest of the console: \d+\n"
        r"player: ([12])\ninstructions after the flip: (\d+)\n"
        rf"with bit {b} of byte {a - 128} of the RAM turned over once, after (\d+) instructions, "
        r"this cartridge can show 5\.51: proved\n", text)
    if not proof:
        raise ValueError(f"unrecognized or refused verdict for {a:02X} bit {b} picture {f}")
    end, steps, player, rest, first = map(int, proof.groups())
    if not (f <= end <= FRAMES and first + rest == steps and (f == 0) == (first == 0)):
        raise ValueError("inconsistent counters")
    return ("proved", end, player, first, rest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("binary", type=Path)
    parser.add_argument("batch", choices=("one", "time", "bits"))
    args = parser.parse_args()
    data = inputs(args.rom)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("address", "bit", "picture", "result", "end", "player", "before", "after"))
    for a, b, f in events(args.batch):
        header = f"0 {a - 128} {b} 0 {f // 256} {f % 256}\n"
        text = subprocess.run([args.binary.resolve(), "fault"], input=header + data,
                              stdout=subprocess.PIPE, text=True, check=True).stdout
        writer.writerow((f"{a:02X}", b, f, *parse(a, b, f, text)))
        sys.stdout.flush()


if __name__ == "__main__":
    main()
