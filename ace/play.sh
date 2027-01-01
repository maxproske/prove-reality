#!/usr/bin/env bash
# One command: arming race, fault, loader, memory viewer, video player and the whole video, replayed headless in
# Gopher2600, written as an mp4 and compared with the source. EMU=stella does it all for Stella instead: its RIOT timer
# rule, its own loader steps, replayed on Stella's core (stella/build.sh), picture compared, no sound.
#   ./play.sh [VIDEO] [OUT.mp4] [SOURCE_FRAMES]
set -euo pipefail
cd "$(dirname "$0")"
emu=${EMU:-gopher}
video=${1:-video/bad-apple.mp4}; out=${2:-out/bad-apple-2600.mp4}; frames=${3:-0}
route=${ROUTE:-jsr}   # the fault: jsr (the transistor fault at a JSR) or flip (bit 4 of RAM $FF at an RTS)
glitch=${GLITCH:-rom} # the memory viewer run between the takeover and the video: rom, ram, bands, or 0 for none
gframes=180           # frames it runs for (60 a second)
idle=${IDLE:-1317}       # turns of the loader's loop before the viewer starts, so that its first frame starts 262 lines after the game's last
pad=111          # scanlines the player idles so that its first frame starts 262 lines after the game's last
[[ $route == flip ]] && pad=130
[[ $glitch != 0 ]] && pad=${PAD:-239}
top=36           # Gopher2600 scanline of the first picture line
b=build/play
if [[ $emu == stella ]]; then
  export RIOT=stella; b=build/stella; [[ -n ${2:-} ]] || out=out/bad-apple-2600-stella.mp4
  idle=${IDLE:-1317}; [[ $glitch != 0 ]] && pad=${PAD:-239} || pad=${PAD:-111}
  stop=${STOP:-14}   # line of Stella's picture area where the player's picture starts
  [[ -x build/sref ]] || stella/build.sh
fi
py="uv run --no-project python"
[[ -x build/gref && -x build/boot ]] || ./build.sh
mkdir -p build out
(cd tools && $py player.py ../$b.player.bin)
flip=$(build/arm 159 621 2 $b.arm.rec 90 | awk '/^RTS cycle/{print $3; exit}')
if [[ $route == jsr ]]; then
  flip=$(build/jsrs $b.arm.rec 6 "$flip" | awk '$5 == "F055" {print $2; exit}'); how=-jsr
  echo "fault: the JSR at \$F055 that starts at cycle $flip"
else
  how=; echo "fault: bit 4 of RAM \$FF at cycle $flip"
fi
$py tools/convert.py "$video" $b.stream --pad $pad --frames "$frames" --ref $b.ref
if [[ $glitch != 0 ]]; then (cd tools && $py kernel.py $glitch $gframes ../$b.viewer.bin); how="$how -first $b.viewer.bin -idle $idle"; fi
build/boot $b.arm.rec "$flip" $b.player.bin $b.rec $how -stream $b.stream > $b.cyc
entry=$(sed -n 1p $b.cyc); end=$(sed -n 2p $b.cyc)
echo "player entered at cycle $entry, stream ends at cycle $end, $(wc -l < $b.rec) line changes"
first=$((entry + pad * 76))
if [[ $emu == stella ]]; then
  build/sref -rec $b.rec -cycles "$end" -code code778.txt -frames $b.frames -video $b.gray -video-top $stop -video-lines 192 | tee $b.sref.txt
  ffmpeg -v error -y -f rawvideo -pix_fmt gray -s 160x192 -framerate 1193182/19912 -i $b.gray \
    -vf scale=640:480:flags=neighbor -c:v libx264 -crf 14 -pix_fmt yuv420p "$out"
  rm -f $b.gray
  # Stella's log has the cycle each frame was seen complete, a few lines into the next one's VSYNC: the frame that
  # ends where the player's first field starts is the last of the lead-in
  lead=$(awk -v e=$first '$2 <= e + 8 * 76' $b.frames | wc -l | tr -d ' ')
  echo "lead-in: $lead frames before the player's first field"
  echo "frame lengths from the eleventh frame after power-on to the end, race and takeover included (count, scanlines):"
  awk 'NR > 10 {print $3}' $b.frames | sort | uniq -c
  $py tools/compare.py "$out" $b.ref "$lead" full
  exit 0
fi
rm -f $b.fifo; mkfifo $b.fifo
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 480x192 -framerate 1193182/19912 -i $b.fifo \
  -vf scale=960:480:flags=neighbor -c:v libx264 -crf 14 -pix_fmt yuv420p $b.silent.mp4 &
build/gref -rec $b.rec -cycles "$end" -code code778.txt -frames $b.frames -coll $b.coll \
  -video $b.fifo -video-top $top -video-lines 192 -panel -audio $b.s16 | tee $b.gref.txt
wait; rm -f $b.fifo
# The picture starts at power-on. Frames before the player's first field: the race and the takeover.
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
