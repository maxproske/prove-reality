#!/usr/bin/env bash
# Stella's core (build/sref, Stella 7.0c) against the fast emulator with Stella's timer rule (RIOT=stella), on the
# Stella input file (build/stella.rec, made by EMU=stella ./play.sh). One line per instruction: cycle, PC, A, X,
# Y, S, P, INTIM, the last value on the data bus and a hash of RAM, from power-on to the player's first
# instruction, compared as text. Then the same file without the fault: it must stay in the cartridge's code.
# Stella works out the TIA collisions itself; the fast emulator is told the two latches that are set in the
# ninth frame (cycles measured in Gopher2600; nothing reads them before the slide).
set -euo pipefail
cd "$(dirname "$0")/.."
b=build/stella
entry=$(sed -n 1p $b.cyc); end=$(sed -n 2p $b.cyc)
printf '178801 2 80\n178802 3 80\n' > $b.coll
build/sref -rec $b.rec -cycles "$entry" -trace build/trace.stella.txt > /dev/null 2>&1
RIOT=stella build/emu -rec $b.rec -cycles "$entry" -trace build/trace.emu.txt -text -coll $b.coll > /dev/null
n=$(wc -l < build/trace.stella.txt | tr -d ' ')
if cmp build/trace.stella.txt build/trace.emu.txt; then echo "power-on to the player's first instruction (cycle $entry): $n instructions, registers, timer, bus and RAM hash IDENTICAL in Stella and the fast emulator"; else echo "DIFFERENT"; exit 1; fi
rm -f build/trace.stella.txt build/trace.emu.txt
build/sref -rec $b.rec -cycles "$end" -code code778.txt -noflip 2> /dev/null | tee build/stella.noflip.txt
grep -q "every instruction started inside the cartridge's code" build/stella.noflip.txt
