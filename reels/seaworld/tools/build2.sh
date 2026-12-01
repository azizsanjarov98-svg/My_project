#!/bin/bash
# «Пингвин идёт на работу» — realistic, no captions, no chat. One AI scene (Higgsfield/Kling) + the user's real SeaWorld footage.
# penguin commutes through the heat → cut: he «enters» — cave → giant aquarium with rays → penguin at work under water → colleagues (king penguins) → pink Antarctica → emblem
set -e
cd "$(dirname "$0")/.."
OUT=${1:-sw2_silent.mp4}
R='scale=1080:1920:flags=lanczos,fps=30,setsar=1,eq=contrast=1.04:saturation=1.04,colorbalance=bs=.03:rs=-.02'
HOT='scale=-2:1920:flags=lanczos,crop=1080:1920,fps=30,setsar=1,colorbalance=rs=.03:bs=-.04:rm=.04:bm=-.05,eq=contrast=1.04:saturation=0.97'
ffmpeg -loglevel error -y \
 -ss 0.0 -t 4.9 -i clips/ai_walk.mp4 \
 -ss 0.0 -t 4.5 -i src/sw3.mp4 \
 -ss 8.3 -t 3.3 -i src/sw3.mp4 \
 -ss 0.0 -t 2.0 -i src/sw2.mp4 \
 -ss 3.8 -t 2.6 -i src/sw1.mp4 \
 -ss 4.0 -t 3.3 -i src/sw2.mp4 \
 -loop 1 -t 3.0 -i clips/end_still.png \
 -loop 1 -t 23.6 -i clips/logo_end.png \
 -loop 1 -t 23.6 -i clips/logo_corner.png \
 -filter_complex "
 [0:v]$HOT,setpts=PTS-STARTPTS[a];
 [1:v]$R,setpts=PTS-STARTPTS[e];
 [2:v]$R,setpts=PTS-STARTPTS[f];
 [3:v]$R,setpts=PTS-STARTPTS[g];
 [4:v]$R,setpts=PTS-STARTPTS[h];
 [5:v]$R,setpts=PTS-STARTPTS[i];
 [6:v]fps=30,scale=4320:7680:flags=lanczos,zoompan=z='1+0.05*(on/90)*(on/90)*(3-2*on/90)':x='iw/2-iw/zoom/2':y='ih*0.4-ih/zoom/2':d=1:s=1080x1920:fps=30,setsar=1,eq=contrast=1.04:saturation=1.04,colorbalance=bs=.03:rs=-.02,setpts=PTS-STARTPTS[j];
 [a][e][f][g][h][i][j]concat=n=7:v=1:a=0,format=yuv420p[base];
 [7:v]format=rgba,fade=in:st=20.9:d=0.8:alpha=1[lo];
 [8:v]format=rgba,fade=out:st=20.3:d=0.3:alpha=1[wm];
 [base][wm]overlay=0:0:enable='lt(t,20.6)'[b0];
 [b0][lo]overlay=0:0:enable='gte(t,20.9)',fade=out:st=23.2:d=0.4[v]" \
 -map "[v]" -r 30 -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -an "$OUT"
ffprobe -v error -count_frames -show_entries stream=nb_read_frames:format=duration -of csv=p=0 "$OUT"
