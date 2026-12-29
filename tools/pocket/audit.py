"""Check every intermediate cell on Gopher2600 and try bad certificates."""

import argparse
import struct
import subprocess
import tempfile
from pathlib import Path

from build import ORIGIN, build
from certificate import CAPS, columns, table
from display import BACKGROUND, screen

FRAME = struct.Struct("<HII128s")


def require(test, message):
    if not test:
        raise ValueError(message)


def run(tracer, image, points):
    proc = subprocess.run(
        [tracer, image, *(hex(pc) for pc in points)],
        stdout=subprocess.PIPE, check=True,
    )
    return list(FRAME.iter_unpack(proc.stdout))


def detail(records, names):
    # The diagnostic stops here before attempting to draw a single pixel.
    order = [*range(0, 254, 2), *range(1, 254, 2)]
    cols = list(columns(table()))
    require(len(records) == 254 + 166 + 167 + 1, "wrong number of checkpoints")
    for s, (pc, _, _, ram) in zip(order, records[:254], strict=True):
        require(pc == names["complete"] and ram[96] == s, f"speed {s}")
        require(ram[48:96] == cols[s], f"wrong cell at speed {s}")
        require(ram[:48] == (cols[s - 2] if s >= 2 else bytes(48)), f"old column {s}")
    total = 0
    for t, (pc, _, _, ram) in enumerate(records[254:420]):
        best = max(min(c, 2 * (t - k)) for k, c in enumerate(CAPS))
        require(pc == names["tally"] and ram[104] == t, f"turn {t}")
        require(ram[106] == best and int.from_bytes(ram[112:114], "little") == total,
                f"bad upper bound entering turn {t}")
        total += best
    distance = 0
    for t, (pc, _, _, ram) in enumerate(records[420:-1]):
        require(pc == names["witness"] and ram[104] == t, f"witness turn {t}")
        require(int.from_bytes(ram[114:116], "little") == distance, f"distance on turn {t}")
        distance += ram[96]
    pc, steps, cycles, ram = records[-1]
    require(pc == 0xFB00 and ram[116] == 1, "diagnostic failed")
    require(struct.unpack_from("<HH", ram, 112) == (total, distance) == (24816, 24854),
            "wrong bounds at report")
    print(f"{steps} instructions, {cycles} CPU clocks, {total} < 24832 <= {distance}")
    print("12192 cells, 166 maxima and 167 witness distances agree")
    return ram


def picture(tracer, path, names, page):
    # Compare 160 × 192 colour clocks on two consecutive frames.
    rows, ink = screen(page)
    expected = bytes(c if bit else BACKGROUND
                     for row, c in zip(rows, ink) for _ in range(4)
                     for bit in row for _ in range(4))
    capture = subprocess.run(
        [tracer, path, "--frames", hex(names["frame"])],
        stdout=subprocess.PIPE, check=True,
    ).stdout
    require(capture == expected * 2, f"wrong picture on page {page}")


def trials(tracer, rom, names):
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "test.a26"

        def change(label, index, value, want=False):
            image = rom.copy()
            image[names[label] - ORIGIN + index] = value
            path.write_bytes(image)
            result, = run(tracer, path, [names["report"]])
            ram = result[-1]
            require(ram[116] == int(want), f"{label}[{index}] = {value} gave {ram[116]}")
            return struct.unpack_from("<HH", ram, 112)

        for k, cap in enumerate(CAPS):
            total, won = change("caps", k, cap - 1 if cap else 1)
            require((total, won) == (0, 0), f"missed bad speed limit at {k}")
        require(change("caps", 3, 126, True) == (24831, 24854), "last passing sum")
        picture(tracer, path, names, 1)
        require(change("caps", 3, 127) == (24832, 0), "accepted a tie on turn 166")
        picture(tracer, path, names, 2)
        require(change("pulls", 0, 9, True) == (24816, 24852), "another winner")
        require(change("pulls", 0, 8) == (24816, 23396), "lost race accepted")
        require(change("pulls", 0, 11) == (24816, 892), "blown engine accepted")
        print("10 bad limits refused, 24831 accepted, 24832 refused")
        print("Moving the first pull to turns 8, 9, 11 gave 23396, 24852 and 892")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tracer", type=Path)
    parser.add_argument("image", type=Path)
    parser.add_argument("--chip", type=Path, help="also compare with a perfect6502 RAM dump")
    args = parser.parse_args()
    rom, names = build()
    require(args.image.read_bytes() == rom, "different diagnostic image")
    points = [names[k] for k in ("complete", "tally", "witness", "report")]
    ram = detail(run(args.tracer.resolve(), args.image, points), names)
    if args.chip:
        require(args.chip.read_bytes() == ram, "CPU switch replay disagrees")
        print("All 128 bytes agree with the switch replay")
    picture(args.tracer.resolve(), args.image, names, 0)
    trials(args.tracer.resolve(), rom, names)
    print("184320 visible colour clocks matched across the three report pages")


if __name__ == "__main__":
    main()
