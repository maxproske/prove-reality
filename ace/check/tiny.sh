#!/usr/bin/env bash
# The small payloads (./tiny.sh film, alone, small and mini must have run): the same files without the fault stay in the
# cartridge's code; Gopher2600 and the fast emulator agree on every instruction; how loosely the lines may be timed;
# whether the lead notes in Gopher2600's sound are the ones in RAM; whether the beats fall where the film's do.
set -euo pipefail
cd "$(dirname "$0")/.."
py="uv run --no-project python"
one() { b=build/tiny-$1; end=$(sed -n 2p $b.cyc)
  build/gref -rec $b.rec -cycles "$end" -code code778.txt -noflip > $b.noflip.txt &
  build/emu -rec $b.rec -cycles "$end" -coll $b.coll | awk '/^trace hash/{print $3}' > $b.hash &
  wait
  echo "$1, without the fault: $(rg -i "outside|inside" $b.noflip.txt)"
  g=$(awk '/^trace hash/{print $3}' $b.gref.txt); echo "$1, whole run: Gopher2600 $g, fast emulator $(cat $b.hash)"; [[ $g == "$(cat $b.hash)" ]]; }
one film & p1=$!; one alone & p2=$!; wait $p1; wait $p2
one small & p1=$!; one mini & p2=$!; wait $p1; wait $p2
$py tools/tiny_check.py jitter build/tiny-film.rec
$py tools/tiny_check.py notes build/tiny-alone
$py tools/tiny_check.py jitter build/tiny-small.rec "$(cat build/tiny-small.go)"
$py tools/sync.py video/bad-apple.mp4 build/tiny-small
$py tools/sync.py video/bad-apple.mp4 build/tiny-mini
