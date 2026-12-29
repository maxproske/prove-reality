#!/usr/bin/env bash
# Reproduce the stand-alone checks with local chip and emulator sources.
set -euo pipefail
if [[ $# != 3 && $# != 4 ]]; then
    echo "Usage: $0 NEW-OUTPUT-DIRECTORY PERFECT6502 GOPHER2600 [SIM2600]" >&2
    exit 2
fi
src=$(dirname "$(realpath "$0")")
cpu=$(realpath "$2")
gopher=$(realpath "$3")
[[ $(git -C "$cpu" rev-parse HEAD) == 09fc542877a84318291aa42dab143a3e2c3db974 ]]
[[ $(git -C "$gopher" rev-parse HEAD) == b0ed48a385d1148fb77b982c275ddb648f63a86e ]]
paths=("$cpu" "$gopher")
if [[ $# == 4 ]]; then
    tia=$(realpath "$4")
    [[ $(git -C "$tia" rev-parse HEAD) == af3bc453e253172503967ffb826377517b95a62a ]]
    paths+=("$tia")
fi
for path in "${paths[@]}"; do
    git -C "$path" diff --quiet HEAD
done
mkdir "$1"
out=$(realpath "$1")
unset POCKET_PNG
uv run --no-project python -B "$src/build.py" --symbols "$out/proof.a26" > "$out/symbols.txt"
shasum -a 256 "$out/proof.a26"
cc -O3 -I"$cpu" "$src/chip.c" "$cpu/perfect6502.c" "$cpu/netlist_sim.c" -o "$out/chip"
(cd "$gopher" && CGO_ENABLED=0 go build -o "$out/trace" "$src/trace.go")
"$out/chip" "$out/proof.a26" > "$out/proof.ram"
frame=$(awk '/ frame$/ {print "0x" $1}' "$out/symbols.txt")
POCKET_PNG="$out/proof.png" "$out/trace" "$out/proof.a26" --frames "$frame" > "$out/proof.frames"
uv run --no-project python -B "$src/audit.py" "$out/trace" "$out/proof.a26" --chip "$out/proof.ram"
if [[ $# == 4 ]]; then
    cd "$out"
    replay="$src/../../hardware/replay"
    uv run --no-project python -B "$replay/prepare.py" "$cpu" "$tia"
    cc -O3 -Wno-macro-redefined -DREPLAY_MIX=0 -I"$cpu" -I. solver.c "$replay/link.c" -o link
    ./link proof.a26 --pocket >events 2>run.log
    uv run --no-project python -B "$src/board.py" "$out"
fi
