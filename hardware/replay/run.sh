#!/usr/bin/env bash
# Run in an empty output directory. All five inputs are local paths.
set -euo pipefail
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
flags=(-O3)
if [[ ${6:-} == free-running ]]; then flags+=(-DFREE_RUNNING); fi
cc "${flags[@]}" -Wno-macro-redefined -I"$cpu" -I. solver.c "$src/link.c" -o link
printf '#!/bin/sh\ntail -n 508\n' >inputs.sh
chmod +x inputs.sh
bash "$project/tools/timing.sh" "$rom" ./inputs.sh >keys
mkdir -p frames
out=$PWD
(cd "$gopher" && CGO_ENABLED=0 go run "$src/reference.go" "$rom" "$out/keys" "$out/frames")
./link "$rom" <keys >events 2>run.log
tail -8 events
if grep -q 'max iterations' run.log; then cat run.log; exit 1; fi
uv run --no-project python "$src/compare.py" "$rom"
