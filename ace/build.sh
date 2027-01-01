#!/usr/bin/env bash
# Builds build/gref (the Gopher2600 replayer) and build/emu (the fast search emulator).
set -euo pipefail
cd "$(dirname "$0")"
g=ref/Gopher2600; want=b0ed48a385d1148fb77b982c275ddb648f63a86e
[[ -d $g ]] || { git clone --filter=blob:none https://github.com/JetSetIlly/Gopher2600 $g; git -C $g checkout -q $want; }
[[ $(git -C $g rev-parse HEAD) == "$want" ]]
mkdir -p build $g/acecmd
uv run --no-project python tools/genops.py $g/hardware/cpu/instructions/definitions.json emu/ops.h
cp gopher/*.go $g/acecmd/
(cd $g && CGO_ENABLED=0 go build -o ../../build/gref ./acecmd)
for c in emu/*.c; do n=$(basename "$c" .c); [[ $n == main ]] && n=emu; /usr/bin/cc -O2 -Wall -Wno-unused-function -Wno-unused-result -o "build/$n" "$c" -lm; done
