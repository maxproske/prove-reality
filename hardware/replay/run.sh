#!/usr/bin/env bash
# Run in an empty output directory. All five inputs are local paths.
set -euo pipefail
if [[ $# != 5 || -n $(ls -A) ]]; then
    echo "Run from an empty directory with ROM, project, perfect6502, Sim2600 and Gopher2600 paths." >&2
    exit 2
fi
src=$(dirname "$(realpath "$0")")
rom=$(realpath "$1")
project=$(realpath "$2")
cpu=$(realpath "$3")
tia=$(realpath "$4")
gopher=$(realpath "$5")
[[ $(shasum "$rom" | cut -c1-40) == 944c52de85464070a946813b050518977750e939 ]]
[[ $(git -C "$cpu" rev-parse HEAD) == 09fc542877a84318291aa42dab143a3e2c3db974 ]]
[[ $(git -C "$gopher" rev-parse HEAD) == b0ed48a385d1148fb77b982c275ddb648f63a86e ]]
uv run --no-project python "$src/prepare.py" "$cpu" "$tia"
flag=
case ${REPLAY_UPSET:-0} in
    0) ;;
    1) flag=--upset ;;
    *) exit 2 ;;
esac
meter=${REPLAY_MIX:-0}
[[ $meter == 0 || $meter == 1 ]]
if [[ $meter == 1 && -n $flag ]]; then
    echo "The mixer benchmark uses the intact race. Set just one replay option." >&2
    exit 2
fi
case ${REPLAY_FAST:-0} in
    0) solver=(solver.c) ;;
    1) solver=(-flto "$src/memo.c") ;;
    *) echo "REPLAY_FAST must be 0 or 1" >&2; exit 2 ;;
esac
cc -O3 -Wno-macro-redefined -DREPLAY_MIX="$meter" -I"$cpu" -I. "${solver[@]}" "$src/link.c" -o link
printf '#!/bin/sh\ntail -n 508\n' >inputs.sh
chmod +x inputs.sh
bash "$project/tools/timing.sh" "$rom" ./inputs.sh >keys
mkdir -p frames
out=$PWD
(cd "$gopher" && CGO_ENABLED=0 go run "$src/reference.go" "$rom" "$out/keys" "$out/frames" ${flag:+"$flag"})
./link "$rom" ${flag:+"$flag"} <keys >events 2>run.log
tail -8 events
if [[ $meter == 1 ]]; then
    uv run --no-project python -B "$src/mix.py" events
fi
if grep -q 'max iterations' run.log; then cat run.log; exit 1; fi
uv run --no-project python "$src/startup.py" "$rom" boot.bin
uv run --no-project python "$src/opcodes.py" "$rom"
uv run --no-project python "$src/compare.py" "$rom" ${flag:+"$flag"}
