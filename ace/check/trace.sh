#!/usr/bin/env bash
# Item 1: Gopher2600 and the fast emulator on the final input file (build/play.rec, made by play.sh).
# One 24-byte record per instruction: cycle, PC, A, X, Y, S, P (without the two unused bits), INTIM, the
# last value on the data bus and a 32-bit hash of the 128 bytes of RAM. From power-on to the first
# instruction of the player each record is followed by the 128 bytes of RAM themselves, and the two files
# are compared byte for byte; over the rest of the video both programs keep a 64-bit hash of the records,
# and the two hashes are compared.
# The fast emulator does not work out TIA collisions: it is given Gopher2600's log of the collision
# latches (build/play.coll, two changes in the ninth frame).
set -euo pipefail
cd "$(dirname "$0")/.."
b=build/play
entry=$(sed -n 1p $b.cyc); end=$(sed -n 2p $b.cyc)
build/gref -rec $b.rec -cycles "$entry" -trace build/trace.gopher.bin -fullram > /dev/null
build/emu  -rec $b.rec -cycles "$entry" -trace build/trace.emu.bin -fullram -coll $b.coll > /dev/null
n=$(($(stat -f %z build/trace.gopher.bin) / 152))
if cmp build/trace.gopher.bin build/trace.emu.bin; then echo "power-on to the player's first instruction (cycle $entry): $n instructions, registers, timer, bus and all of RAM IDENTICAL"; else echo "DIFFERENT"; exit 1; fi
rm -f build/trace.gopher.bin build/trace.emu.bin
g=$(build/gref -rec $b.rec -cycles "$end" | awk '/^trace hash/{print $3}')
e=$(build/emu -rec $b.rec -cycles "$end" -coll $b.coll | awk '/^trace hash/{print $3}')
echo "whole run to cycle $end: Gopher2600 $g, fast emulator $e"
[[ $g == "$e" ]] && echo "whole run IDENTICAL" || { echo "DIFFERENT"; exit 1; }
