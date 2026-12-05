#!/bin/bash
# SeaWorld v3 «Самое холодное место» — sales reel: hook, show, CTA "напишите SeaWorld".
set -e
cd "$(dirname "$0")/.."
S=${S:-/tmp}; export S
python3 tools/build7.py
python3 tools/mix7.py $S/m6s.wav $S/sw7_cuts.json
ffmpeg -v error -y -i $S/sw7_cut.mp4 -i $S/m6s.wav -map 0:v -map 1:a -c:v copy -c:a pcm_s16le -shortest $S/sw7_mux.mov
python3 /root/.claude/skills/synced/673b5ad5-d7d7-4483-b48a-3f2a92aede74_bc05ee09-f0d7-451a-afd0-5dedc73dcb1b/cinematic-realism/scripts/finish.py \
  $S/sw7_mux.mov $S/sw7_fin.mp4 --look realism --format reels --no-scope --strength 0.5 --lufs -14
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $S/sw7_fin.mp4)
ffmpeg -loglevel error -y -i $S/sw7_fin.mp4 \
 -loop 1 -t $D -i clips/logo_end.png -loop 1 -t $D -i clips/logo_corner.png \
 -filter_complex "
 [1:v]format=rgba,fade=in:st=27.3:d=0.9:alpha=1[lo];
 [2:v]format=rgba,fade=out:st=26.8:d=0.4:alpha=1[wm];
 [0:v][wm]overlay=0:0:enable='lt(t,27.3)':shortest=1[b0];
 [b0][lo]overlay=0:0:enable='gte(t,27.3)':shortest=1,fade=out:st=$(python3 -c "print($D-.5)"):d=0.5[v]" \
 -map "[v]" -map 0:a -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k seaworld_prodazha.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 seaworld_prodazha.mp4
