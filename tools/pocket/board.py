"""Check a linked CPU and TIA run, from first VSYNC to the last pin sample."""

import argparse
from pathlib import Path

from audit import require
from display import BACKGROUND, screen

LINES = 262
STRIDE = 228
PERIOD = LINES * STRIDE
START = 40 * STRIDE + 62
TOTAL = 681892


def compare(folder):
    events = ["report 651857 instructions 1772612 ticks 0 waits"]
    for i in range(12):
        events.append(f"page {i + 1} tick {1772703 + i * (PERIOD // 3)}")
    schedule = "".join(line + "\n" for line in events)
    require((folder / "events").read_bytes() == schedule.encode(), "unexpected VSYNC or CPU timing")
    require("max iterations" not in (folder / "run.log").read_text(), "switch solver did not settle")
    ram = (folder / "proof.ram").read_bytes()
    require(len(ram) == 128 and ram == (folder / "report.ram").read_bytes(), "wrong report RAM")
    frames = (folder / "proof.frames").read_bytes()
    rows, ink = screen(0)
    picture = bytes(c if bit else BACKGROUND for row, c in zip(rows, ink)
                    for _ in range(4) for bit in row for _ in range(4))
    require(frames == picture * 2, "wrong reference picture")

    # BL is high in blanking. Three luminance and four hue pins carry
    # the seven significant bits of each colour in the active window.
    period = bytearray([0x80] * PERIOD)
    for y in range(192):
        row = START + y * STRIDE
        period[row:row + 160] = bytes(c >> 1 for c in picture[y * 160:y * 160 + 160])
    pins = (folder / "dual.bin").read_bytes()
    require(len(pins) == TOTAL, "wrong recording length")
    for i, value in enumerate(pins):
        frame, offset = divmod(i, PERIOD)
        if value != period[offset]:
            line, clock = divmod(offset, STRIDE)
            raise ValueError(f"frame {frame + 1}, line {line}, clock {clock}: "
                             f"got {value:#04x}, expected {period[offset]:#04x}")
    print(f"All {TOTAL} linked colour clocks agree, including {pins.count(0x80)} blank clocks")
    print(f"{TOTAL // PERIOD} complete report frames and {TOTAL % PERIOD} clocks of the next")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    compare(parser.parse_args().folder)


if __name__ == "__main__":
    main()
