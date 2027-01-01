#!/usr/bin/env bash
# The small payload (tools/tiny.py): song, picture and player in the 128 bytes of RAM, by the same fault and loader.
#   ./tiny.sh film [OUT.mp4] [SOURCE_FRAMES]    the whole film and song, one byte a field from the joystick port
#   ./tiny.sh alone [OUT.mp4] [FIELDS]          the song's loop and one picture; after the load the port never moves again
#   ./tiny.sh small [OUT.mp4] [FIELDS]          the film and song again as an Activision game at dusk, in 4 kB (tools/small.py; COST: what a write must be worth)
#   ./tiny.sh mini [OUT.mp4] [FIELDS]           the same in under 800 bytes
# EMU=stella replays it on Stella's core instead (no sound).
set -euo pipefail
cd "$(dirname "$0")"
mode=${1:-film}; emu=${EMU:-gopher}; video=video/bad-apple.mp4
out=${2:-out/bad-apple-128-$mode$([[ $emu == stella ]] && echo -stella || true).mp4}; n=${3:-0}
glitch=${GLITCH:-rom}; gframes=180; idle=${IDLE:-1317}
lines=${LINES_PAD:-220}; [[ $glitch == 0 ]] && lines=${LINES_PAD:-92}; top=36
tool=tiny.py; exact=; go=CF; thr=128; ptop=${PTOP:-56}; b=build/tiny-$mode; py="uv run --no-project python"
if [[ $emu == stella ]]; then export RIOT=stella; b=$b-stella; stop=${STOP:-14}; fi
[[ -x build/gref && -x build/boot && -x build/ramlog && -x build/cells && -x build/ring ]] || ./build.sh
flip=$(build/arm 159 621 2 $b.arm.rec 90 | awk '/^RTS cycle/{print $3; exit}')
flip=$(build/jsrs $b.arm.rec 6 "$flip" | awk '$5 == "F055" {print $2; exit}')
if [[ $mode == small || $mode == mini ]]; then tool=small.py; go=; thr="12 order=$b.order"; exact=$b.exact.mkv; [[ $glitch == 0 ]] || lines=${LINES_PAD:-211}; ptop=${PTOP:-21}; how="--fields $n --cost ${COST:-50}"; [[ $mode == mini ]] && how="--fields $n --cost ${COST:-720} --plain"
elif [[ $mode == film ]]; then how="--frames $n"; else how="--still ${STILL:-410} --fields $([[ $n == 0 ]] && echo 3600 || echo "$n")"; fi
(cd tools && $py $tool ../$video ../$b --lines "$lines" --top "$ptop" $how)
[[ -n $go ]] || go=$(cat $b.go)
first=
if [[ $glitch != 0 ]]; then (cd tools && $py kernel.py $glitch $gframes ../$b.viewer.bin > /dev/null); first="-first $b.viewer.bin -idle $idle"; fi
build/boot $b.arm.rec "$flip" $b.stage1.bin $b.rec -jsr -release $first -stream $b.stream > $b.cyc
entry=$(sed -n 1p $b.cyc); end=$(sed -n 2p $b.cyc)
build/ramlog $b.rec "$end" $b.ramlog $go | tee $b.first
head -c "$(stat -f %z $b.ramlog)" $b.ram | cmp - $b.ramlog && echo "RAM at the end of each of $(($(stat -f %z $b.ramlog) / 128)) fields: as tools/$tool predicted"
start=$(awk '{print $6; exit}' $b.first | tr -d ';')
echo "first stage entered at cycle $entry, stream ends at cycle $end, $(wc -l < $b.rec | tr -d ' ') line changes in all"
if [[ $emu == stella ]]; then
  build/sref -rec $b.rec -cycles "$end" -code code778.txt -frames $b.frames -video $b.gray -video-top "$stop" -video-lines 192 | tee $b.ref.txt
  ffmpeg -v error -y -f rawvideo -pix_fmt gray -s 160x192 -framerate 1193182/19912 -i $b.gray \
    -vf scale=640:480:flags=neighbor -c:v libx264 -crf 14 -pix_fmt yuv420p "$out" ${exact:+-c:v ffv1 $exact}; rm -f $b.gray; full=full
else
  rm -f $b.fifo; mkfifo $b.fifo
  ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 480x192 -framerate 1193182/19912 -i $b.fifo \
    -vf scale=960:480:flags=neighbor -c:v libx264 -crf 14 -pix_fmt yuv420p $b.silent.mp4 \
    ${exact:+-vf crop=320:192:0:0,scale=160:192:flags=neighbor,format=gray -c:v ffv1 $exact} &
  build/gref -rec $b.rec -cycles "$end" -code code778.txt -frames $b.frames -coll $b.coll \
    -video $b.fifo -video-top $top -video-lines 192 -panel -audio $b.s16 | tee $b.gref.txt
  wait; rm -f $b.fifo; full=
  late=$(awk -v e="$start" '$2 < e {x += $3 - 262} END {printf "%.4f", x / 15699.76}' $b.frames)
  ffmpeg -v error -y -i $b.silent.mp4 -ss "$late" -f s16le -ar 31400 -ac 1 -i $b.s16 -c:v copy -c:a aac -b:a 160k "$out"; rm -f $b.silent.mp4
fi
slack=0; [[ $emu == stella ]] && slack=$((8 * 76))   # Stella's log has the cycle a frame was seen complete, a few lines on
lead=$(awk -v e="$start" -v k="$slack" '$2 < e + k' $b.frames | wc -l | tr -d ' ')
echo "lead-in: $lead frames. Frame lengths from the eleventh after power-on (count, scanlines):"
awk 'NR > 10 {print $3}' $b.frames | sort | uniq -c
[[ -z $exact ]] || full=full          # small and mini: every pixel, from a lossless copy
ok=0; $py tools/compare.py "${exact:-$out}" $b.ref "$lead" $full each thr=$thr || ok=$?
[[ -z $exact ]] || rm -f "$exact"; exit $ok
