#!/usr/bin/env bash
# Item 6: gives the arming race and the flip to the rattle-dragster checker in its own one-bit-flip
# format (tools/fault.sh: flip BYTE BIT PICTURE INPUTS). The checker's sources are not changed; its
# built binary is run inside the container it was built in, reading standard input.
#   check/rattle.sh [BINARY_IN_CONTAINER]
set -euo pipefail
cd "$(dirname "$0")/.."
rattle=..
bin=${1:-/work/proof28-latec1/bazel-bin/dragster}
mkdir -p build
# the race of emu/arm.c (159 621 2 90) as one line of five bytes per picture: stick, switches twice, fire 1, fire 2
uv run --no-project python - > build/rattle.inputs <<'PY'
print("RAM " + " ".join(["00"] * 128)); print("REG 00 00 00 FD"); print("FF 37 37 80 80")
for f in range(1, 701):
    t = f - 159 - 165
    a = 0xBB if 0 <= t < 20 and t % 10 < 5 else 0xBF
    b = 0x36 if f == 159 else 0x37
    print("%02X %02X %02X 80 %02X" % (a, b, b, 0x00 if f >= 621 - 90 else 0x80))
PY
feed() {  # the same bytes tools/fault.sh sends
    local byte=$((0x$1 - 0x80)) bit=$2 last=$3 inputs=$4
    echo "0 $byte $bit 0 $((last / 256)) $((last % 256))"
    od -An -v -tu1 rom.a26
    for hex in $(grep -o '\b[0-9A-Fa-f][0-9A-Fa-f]\b' "$inputs"); do printf '%d ' "0x$hex"; done
}
echo "== the checker's own example (BITFLIPS.md: flip BA 1 1400), to show the binary works"
feed BA 1 1400 $rattle/tools/557.inputs | docker exec -i dragster-rattle "$bin" fault
echo "== our race, bit 4 of \$FF turned over at the top of picture 621 (the only instant the format has)"
feed FF 4 621 build/rattle.inputs | docker exec -i dragster-rattle "$bin" fault
echo "== our race, same flip at the top of picture 622"
feed FF 4 622 build/rattle.inputs | docker exec -i dragster-rattle "$bin" fault
