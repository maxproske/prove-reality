#!/usr/bin/env bash
# Run after held.py line. Build fresh processes, with identical optimization
# flags and no stored transitions. Keep all timing runs outside the capture.
set -euo pipefail
if [[ $# != 4 || ! $4 =~ ^[1-9][0-9]{0,7}$ || $4 -gt 12580598 ]]; then
    echo "Usage: bash speed.sh ROM perfect6502 HELD_DIRECTORY TICKS" >&2
    exit 2
fi
src=$(dirname "$(realpath "$0")")
rom=$(realpath "$1")
cpu=$(realpath "$2")
held=$(realpath "$3")
[[ $(shasum "$rom" | cut -c1-40) == 944c52de85464070a946813b050518977750e939 ]]
[[ $(git -C "$cpu" rev-parse HEAD) == 09fc542877a84318291aa42dab143a3e2c3db974 ]]
[[ -f "$held/line/keys" && -f "$held/tia.h" && -f "$held/solver.c" ]]
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
export rom held
flags=(-O3 -flto -Wno-macro-redefined -DREPLAY_MIX=0 "-DREPLAY_BENCH_TICKS=$4" -I"$cpu" -I"$held")
cc "${flags[@]}" "$held/solver.c" "$src/link.c" -o plain
cc "${flags[@]}" "$src/memo.c" "$src/link.c" -o fast
cc "${flags[@]}" -DREPLAY_CAPACITY=2048 -DREPLAY_AUDIT=1 "$src/memo.c" "$src/link.c" -o audit
for ((n=0; n<76; n++)); do
    for sim in plain fast; do
        "./$sim" "$rom" --reset-delay "$n" <"$held/line/keys" >"$sim.out" 2>"$sim.log"
    done
    cmp plain.out fast.out
    cmp plain.log fast.log
done
echo "All 76 reset phases matched."
mkdir reference candidate
# The benchmark shells expand the exported paths, including spaces.
# shellcheck disable=SC2016
hyperfine --runs "${RUNS:-3}" \
    'cd reference && ../plain "$rom" --line 1172 <"$held/line/keys" >events 2>run.log' \
    'cd candidate && ../fast "$rom" --line 1172 <"$held/line/keys" >events 2>run.log'
./audit "$rom" --line 1172 <"$held/line/keys" >events 2>run.log
for f in events run.log dual.bin; do
    cmp "reference/$f" "candidate/$f"
    cmp "reference/$f" "$f"
done
if grep -q 'max iterations' run.log; then exit 1; fi
grep "^stop $4 " events
echo "Events, diagnostics and video matched through $4 ticks. Cache audit passed."
