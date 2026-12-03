#!/bin/bash
# SeaWorld v3 «Самое холодное место» — montage: new angle every 2-3 s, xfade transitions, no stills, no ticket line.
set -e
cd "$(dirname "$0")/.."
S=${S:-/tmp}; export S
python3 tools/build6.py
python3 tools/mix6.py $S/m6.wav $S/sw6_cuts.json
ffmpeg -v error -y -i $S/sw6_cut.mp4 -i $S/m6.wav -map 0:v -map 1:a -c:v copy -c:a pcm_s16le -shortest $S/sw6_mux.mov
python3 /root/.claude/skills/synced/673b5ad5-d7d7-4483-b48a-3f2a92aede74_bc05ee09-f0d7-451a-afd0-5dedc73dcb1b/cinematic-realism/scripts/finish.py \
  $S/sw6_mux.mov $S/sw6_fin.mp4 --look realism --format reels --no-scope --strength 0.5 --lufs -14
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $S/sw6_fin.mp4)
ffmpeg -loglevel error -y -i $S/sw6_fin.mp4 \
 -loop 1 -t $D -i clips/logo_end.png -loop 1 -t $D -i clips/logo_corner.png \
 -filter_complex "
 [1:v]format=rgba,fade=in:st=32.2:d=0.9:alpha=1[lo];
 [2:v]format=rgba,fade=out:st=31.2:d=0.4:alpha=1[wm];
 [0:v][wm]overlay=0:0:enable='lt(t,31.7)':shortest=1[b0];
 [b0][lo]overlay=0:0:enable='gte(t,32.2)':shortest=1,fade=out:st=$(python3 -c "print($D-.5)"):d=0.5[v]" \
 -map "[v]" -map 0:a -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k seaworld_kadry.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 seaworld_kadry.mp4
