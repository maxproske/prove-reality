#!/usr/bin/env bash
# The whole run as one video, from power-on: the race, a look at the transistor as it fails, the takeover and the demo, with
# the two joysticks and the RAM in the corners (tools/record.py). Needs what ./rave.sh DEMO leaves in build/.
#   ./record.sh DEMO [OUT.webm] [FROM TO]      FROM TO: only these frames of it
set -euo pipefail
cd "$(dirname "$0")"
demo=$1; out=${2:-out/$demo.webm}; b=build/rave-$demo; w=build/record-$demo; end=$(sed -n 2p $b.cyc)
[[ -f build/t53/nodes.txt ]] || T53_DUMP=build/t53/nodes.txt check/t53.sh > /dev/null
if [[ ! -f $w.rgb || $b.rec -nt $w.rgb ]]; then
  build/gref -rec $b.rec -cycles "$end" -code code778.txt -frames $w.frames -video $w.rgb -video-top 36 -video-lines 192 -rams $w.rams -audio $w.s16 > $w.txt
fi
fault=$(awk '$1 == "J" {print $2}' $b.rec); rm -f $w.fifo; mkfifo $w.fifo
(cd tools && uv run --no-project --with numpy --with pillow --with scipy python record.py ../$b.rec ../$w.frames ../$w.rgb ../$w.rams ../$w.s16 ../build/t53/nodes.txt ../$b.stream ../$b.stage1.bin "$fault" "$(sed -n 1p ../$b.cyc)" ../$w.cut.s16 ${3:-} ${4:-} > ../$w.fifo) &
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1120x768 -framerate 1193182/19912 -i $w.fifo -pix_fmt yuv420p \
  -c:v libvpx-vp9 -crf "${CRF:-44}" -b:v 0 -row-mt 1 -tile-columns 2 -threads 10 -deadline good -cpu-used 5 -g 300 $w.webm
wait $!; ffmpeg -v error -y -i $w.webm -f s16le -ar 31400 -ac 1 -i $w.cut.s16 -c:v copy -c:a libopus -b:a 128k "$out"
rm -f $w.fifo $w.webm $w.cut.s16
