#!/usr/bin/env bash
# One command: arming race, bit flip, loader, video player and the whole video, replayed headless in
# Gopher2600, written as an mp4 and compared with the source.
#   ./play.sh [VIDEO] [OUT.mp4] [SOURCE_FRAMES]
set -euo pipefail
cd "$(dirname "$0")"
video=${1:-video/bad-apple.mp4}; out=${2:-out/bad-apple-2600.mp4}; frames=${3:-0}
pad=130          # scanlines the player idles so that its first frame starts 262 lines after the game's last
top=36           # Gopher2600 scanline of the first picture line
py="uv run --no-project python"
[[ -x build/gref && -x build/boot ]] || ./build.sh
mkdir -p build out
b=build/play
(cd tools && $py player.py ../$b.player.bin)
flip=$(build/arm 159 621 2 $b.arm.rec 90 | awk '/^RTS cycle/{print $3; exit}')
echo "flip: bit 4 of RAM \$FF at cycle $flip"
$py tools/convert.py "$video" $b.stream --pad $pad --frames "$frames" --ref $b.ref
build/boot $b.arm.rec "$flip" $b.player.bin $b.rec -stream $b.stream > $b.cyc
entry=$(sed -n 1p $b.cyc); end=$(sed -n 2p $b.cyc)
echo "player entered at cycle $entry, stream ends at cycle $end, $(wc -l < $b.rec) line changes"
rm -f $b.fifo; mkfifo $b.fifo
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 480x192 -framerate 1193182/19912 -i $b.fifo \
  -vf scale=960:480:flags=neighbor -c:v libx264 -crf 14 -pix_fmt yuv420p $b.silent.mp4 &
build/gref -rec $b.rec -cycles "$end" -code code778.txt -frames $b.frames -coll $b.coll \
  -video $b.fifo -video-top $top -video-lines 192 -panel -audio $b.s16 | tee $b.gref.txt
wait; rm -f $b.fifo
# The picture starts at power-on. Frames before the player's first field: the race and the takeover.
first=$((entry + pad * 76))
lead=$(awk -v e=$first '$2 < e' $b.frames | wc -l | tr -d ' ')
# the first frames after power-on are longer than 262 lines; drop that much sound so the two stay together
late=$(awk -v e=$first '$2 < e {x += $3 - 262} END {printf "%.4f", x / 15699.76}' $b.frames)
ffmpeg -v error -y -i $b.silent.mp4 -ss "$late" -f s16le -ar 31400 -ac 1 -i $b.s16 -c:v copy -c:a aac -b:a 160k "$out"
rm -f $b.silent.mp4
echo "lead-in: $lead frames before the player's first field"
echo "frame lengths from the ninth frame after power-on to the end, race and takeover included (count, scanlines):"
awk 'NR > 8 {print $3}' $b.frames | sort | uniq -c
$py tools/compare.py "$out" $b.ref "$lead"
$py tools/compare_audio.py $b.s16 $b.stream $pad
