"""Independent reference vectors for specs/Riot.antt. Optional argument: ROM path."""
import sys
from pathlib import Path


def check_decode():
    reads = writes = 0
    for a in range(8192):
        io = a // 4096 % 2 == 0 and a // 128 % 2 == 1 and a // 512 % 2 == 1
        read = io and a // 4 % 2 == 1 and a % 2 == 0
        write = io and a // 16 % 2 == 1 and a % 8 == 6
        assert read == (a & 0x1285 == 0x284)
        assert write == (a & 0x1297 == 0x296)
        reads += read
        writes += write
    print(f"8192 addresses, {reads} INTIM reads, {writes} TIM64T writes")


def check_timer():
    for n in range(256):
        count, remaining, expired = n, 1, False
        for t in range(64 * n + 514):
            expected = n - (t + 63) // 64 if t <= 64 * n else 255 - (t - 64 * n - 1) % 256
            assert count == expected, (n, t, count, expected)
            remaining -= 1
            if remaining == 0:
                count = (count - 1) & 255
                expired |= count == 255
                remaining = 1 if expired else 64
    print("256 loads checked through two full wraps after underflow")
    for n in (25, 33):
        for s in range(64 * n + 1):
            t = s
            while n - (t + 63) // 64:
                t += 7
                assert t <= 64 * n
            assert t == s + 7 * ((max(0, 64 * (n - 1) + 1 - s) + 6) // 7)
        print(f"load {n}, {64 * n + 1} poll starts checked")


def check_rom(path):
    rom = Path(path).read_bytes()
    assert len(rom) == 2048
    for offset, pattern in [(0x221, 'a9 21 8d 96 02'), (0x2c1, 'a9 19 85 02 8d 96 02'),
                            (0x046, 'ad 84 02 d0 fb'), (0x285, 'ad 84 02 d0 fb')]:
        assert rom.startswith(bytes.fromhex(pattern), offset), hex(offset)
    print("Both loads and polling loops matched")


if __name__ == '__main__':
    check_decode()
    check_timer()
    if len(sys.argv) > 1:
        check_rom(sys.argv[1])
