#!/usr/bin/env bash
# Run once in a disposable checkout, then build normally.
set -euo pipefail
cd "$(dirname "$0")/.."
for module in Pla Ready Fetch Timer Startup Tia Graphics Pads Luma Divider Blank Motion Positioning Glass; do
    if [[ -e proofs/$module.antt ]] || grep -qx "pub mod $module" proofs/Lib.antt; then
        echo "Use a clean checkout. Found $module" >&2
        exit 1
    fi
done
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
uv run --no-project python tools/branch-pla.py "$1" >"$temp/Pla.antt"
uv run --no-project python tools/cpu-ready.py "$1" >"$temp/Ready.antt"
uv run --no-project python tools/tia-timing.py "$2" >"$temp/Tia.antt"
uv run --no-project python tools/graphics.py "$2" >"$temp/Graphics.antt"
uv run --no-project python tools/pads.py "$2" >"$temp/Pads.antt"
cp "$temp"/*.antt hardware/Fetch.antt hardware/Timer.antt hardware/Startup.antt hardware/Luma.antt hardware/Divider.antt hardware/Blank.antt hardware/Motion.antt hardware/Positioning.antt hardware/Glass.antt proofs/
sd -F 'pub mod Runs' 'pub mod Pla
pub mod Tia
pub mod Ready
pub mod Fetch
pub mod Timer
pub mod Startup
pub mod Graphics
pub mod Luma
pub mod Divider
pub mod Blank
pub mod Motion
pub mod Positioning
pub mod Glass
pub mod Pads
pub mod Runs' proofs/Lib.antt
