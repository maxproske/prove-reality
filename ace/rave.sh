#!/usr/bin/env bash
# Three demos set to Kulor's "Sample Me Again!", each a few bytes of program fed from the joystick port (tools/rave.py).
#   ./rave.sh ribbons|drive|breakout|candy|tunnel|twister|visual [OUT.mp4] [FIELDS]
# EMU=stella replays it on Stella's core instead (no sound). Needs build/rave/kulor.json.
set -euo pipefail
cd "$(dirname "$0")"
demo=$1; emu=${EMU:-gopher}; n=${3:-6086}; b=build/rave-$demo; py="uv run --no-project python"
out=${2:-out/rave-$demo$([[ $emu == stella ]] && echo -stella || true).mp4}
(cd tools && $py rave.py "$demo" ../$b --fields "$n")
s=$b; [[ $emu == stella ]] && { export RIOT=stella; b=$b-stella; }
flip=$(build/arm 159 621 2 $b.arm.rec 90 | awk '/^RTS cycle/{print $3; exit}')
flip=$(build/jsrs $b.arm.rec 6 "$flip" | awk '$5 == "F055" {print $2; exit}')
glitch=${GLITCH:-$([[ $demo == visual ]] && echo rom || echo 0)}; first=()   # a second of the memory viewer before the demo (tools/kernel.py)
[[ $glitch == 0 ]] || { (cd tools && $py kernel.py "$glitch" 60 ../$s.viewer.bin C4 > /dev/null); first=(-first $s.viewer.bin -idle "${IDLE:-1317}"); }
build/boot $b.arm.rec "$flip" $s.stage1.bin $b.rec ${first[@]+"${first[@]}"} -jsr -release -stream $s.stream > $b.cyc
entry=$(sed -n 1p $b.cyc); end=$(sed -n 2p $b.cyc)
if [[ $emu == stella ]]; then
  build/sref -rec $b.rec -cycles "$end" -code code778.txt -frames $b.frames -rgb $b.rgb -video-top "${STOP:-14}" -video-lines 192 -video-from "$entry" > $b.ref.txt
  ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 160x192 -framerate 1193182/19912 -i $b.rgb -vf scale=960:576:flags=neighbor -c:v libx264 -crf 15 -pix_fmt yuv420p "$out"
else
  build/gref -rec $b.rec -cycles "$end" -code code778.txt -coll $b.coll -frames $b.frames -video $b.rgb -video-top 36 -video-lines 192 -video-from "$entry" -audio $b.s16 > $b.gref.txt
  from=$(awk -v e="$entry" '$2 >= e {print int($2 / 38); exit}' $b.frames)      # a sound sample every 38 cycles
  ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 160x192 -framerate 1193182/19912 -i $b.rgb -f s16le -ar 31400 -ac 1 -i $b.s16 \
    -vf scale=960:576:flags=neighbor -af "atrim=start_sample=$from,asetpts=PTS-STARTPTS" -shortest -c:v libx264 -crf 15 -pix_fmt yuv420p -c:a aac -b:a 192k "$out"
  build/sound $b.rec "$end" "$entry" > $b.sound
fi
awk -v e="$entry" '$2 > e {print $3}' $b.frames | sort | uniq -c
