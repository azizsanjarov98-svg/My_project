#!/bin/bash
# Animatic (no new AI generation) of «Пингвин идёт на работу» — for approving the story before Higgsfield.
# mirror (code) → commute (existing Kling clip) → he walks into the cave to the glowing aquarium (code) → aquarium, rays (real) →
# dive, colleagues, pink Antarctica (real) → he waves to you on the ice (code) → wide shot + emblem
set -e
cd "$(dirname "$0")/.."
OUT=${1:-sw3_silent.mp4}
R='scale=1080:1920:flags=lanczos,fps=30,setsar=1,eq=contrast=1.04:saturation=1.04,colorbalance=bs=.03:rs=-.02'
HOT='scale=-2:1920:flags=lanczos,crop=1080:1920,fps=30,setsar=1,colorbalance=rs=.03:bs=-.04:rm=.04:bm=-.05,eq=contrast=1.04:saturation=0.97'
C='fps=30,setsar=1'
ffmpeg -loglevel error -y \
 -i clips/an_mirror.mp4 \
 -ss 0.0 -t 4.9 -i clips/ai_walk.mp4 \
 -i clips/an_entrance.mp4 \
 -ss 2.5 -t 2.5 -i src/sw3.mp4 \
 -ss 8.5 -t 2.8 -i src/sw3.mp4 \
 -ss 0.0 -t 2.0 -i src/sw2.mp4 \
 -ss 3.8 -t 2.4 -i src/sw1.mp4 \
 -ss 4.0 -t 2.2 -i src/sw2.mp4 \
 -i clips/an_wave.mp4 \
 -loop 1 -t 2.8 -i clips/end_still.png \
 -loop 1 -t 30.1 -i clips/logo_end.png \
 -loop 1 -t 30.1 -i clips/logo_corner.png \
 -filter_complex "
 [0:v]$C,setpts=PTS-STARTPTS[a];
 [1:v]$HOT,setpts=PTS-STARTPTS[b];
 [2:v]$C,setpts=PTS-STARTPTS[c];
 [3:v]$R,setpts=PTS-STARTPTS[d];
 [4:v]$R,setpts=PTS-STARTPTS[e];
 [5:v]$R,setpts=PTS-STARTPTS[f];
 [6:v]$R,setpts=PTS-STARTPTS[g];
 [7:v]$R,setpts=PTS-STARTPTS[h];
 [8:v]$C,eq=contrast=1.04:saturation=1.04,colorbalance=bs=.03:rs=-.02,setpts=PTS-STARTPTS[i];
 [9:v]fps=30,scale=4320:7680:flags=lanczos,zoompan=z='1+0.04*(on/84)*(on/84)*(3-2*on/84)':x='iw/2-iw/zoom/2':y='ih*0.4-ih/zoom/2':d=1:s=1080x1920:fps=30,setsar=1,eq=contrast=1.04:saturation=1.04,colorbalance=bs=.03:rs=-.02,setpts=PTS-STARTPTS[j];
 [a][b][c][d][e][f][g][h][i][j]concat=n=10:v=1:a=0,format=yuv420p[base];
 [10:v]format=rgba,fade=in:st=27.6:d=0.8:alpha=1[lo];
 [11:v]format=rgba,fade=out:st=27.0:d=0.3:alpha=1[wm];
 [base][wm]overlay=0:0:enable='lt(t,27.3)'[b0];
 [b0][lo]overlay=0:0:enable='gte(t,27.6)',fade=out:st=29.7:d=0.4[v]" \
 -map "[v]" -r 30 -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -an "$OUT"
ffprobe -v error -count_frames -show_entries stream=nb_read_frames:format=duration -of csv=p=0 "$OUT"
