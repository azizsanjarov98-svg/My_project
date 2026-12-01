#!/bin/bash
# «Даже пингвину жарко» — draft without AI generation: Mixkit stock for the heat, the user's real SeaWorld footage, code-drawn chat and titles.
# heat (highway) → towers in the sun → penguin «fanning itself» → chat with Aziz → cave → big aquarium with rays → penguin under water → king penguins → pink Antarctica → end card
set -e
cd "$(dirname "$0")/.."
OUT=${1:-sw_silent.mp4}
HOT='colorbalance=rs=.07:gs=.01:bs=-.09:rm=.09:gm=.02:bm=-.11:rh=.05:bh=-.07,eq=contrast=1.06:saturation=0.92:gamma=1.04'
ST="scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,fps=30,setsar=1,$HOT"
R='scale=1080:1920:flags=lanczos,fps=30,setsar=1,eq=contrast=1.04:saturation=1.04,colorbalance=bs=.03:rs=-.02'
ffmpeg -loglevel error -y \
 -ss 1.0 -t 2.3 -i stock/28705.mp4 \
 -ss 1.0 -t 1.4 -i stock/30972.mp4 \
 -ss 3.0 -t 2.9 -i stock/48904.mp4 \
 -i clips/chat.mp4 \
 -ss 0.0 -t 4.5 -i src/sw3.mp4 \
 -ss 8.3 -t 3.3 -i src/sw3.mp4 \
 -ss 0.0 -t 2.0 -i src/sw2.mp4 \
 -ss 3.8 -t 2.6 -i src/sw1.mp4 \
 -ss 4.0 -t 3.3 -i src/sw2.mp4 \
 -loop 1 -t 3.0 -i clips/end_still.png \
 -loop 1 -t 32.5 -i clips/t1_heat.png \
 -loop 1 -t 32.5 -i clips/t2_penguin.png \
 -loop 1 -t 32.5 -i clips/t3_place.png \
 -loop 1 -t 32.5 -i clips/t4_cta.png \
 -loop 1 -t 32.5 -i clips/t5_end.png \
 -loop 1 -t 32.5 -i clips/logo_card.png \
 -loop 1 -t 32.5 -i clips/logo_corner.png \
 -filter_complex "
 [0:v]crop=405:720:437:0,$ST,setpts=PTS-STARTPTS[a];
 [1:v]crop=405:720:440:0,$ST,setpts=PTS-STARTPTS[b];
 [2:v]crop=405:720:205:0,$ST,setpts=PTS-STARTPTS[c];
 [3:v]fps=30,setsar=1,setpts=PTS-STARTPTS[d];
 [4:v]$R,setpts=PTS-STARTPTS[e];
 [5:v]$R,setpts=PTS-STARTPTS[f];
 [6:v]$R,setpts=PTS-STARTPTS[g];
 [7:v]$R,setpts=PTS-STARTPTS[h];
 [8:v]$R,setpts=PTS-STARTPTS[i];
 [9:v]fps=30,scale=4320:7680:flags=lanczos,zoompan=z='1+0.05*(on/90)*(on/90)*(3-2*on/90)':x='iw/2-iw/zoom/2':y='ih*0.4-ih/zoom/2':d=1:s=1080x1920:fps=30,setsar=1,eq=contrast=1.04:saturation=1.04,colorbalance=bs=.03:rs=-.02,setpts=PTS-STARTPTS[j];
 [a][b][c][d][e][f][g][h][i][j]concat=n=10:v=1:a=0,format=yuv420p[base];
 [10:v]format=rgba,fade=in:st=0.25:d=0.5:alpha=1,fade=out:st=3.3:d=0.35:alpha=1[t1];
 [11:v]format=rgba,fade=in:st=4.1:d=0.5:alpha=1,fade=out:st=6.2:d=0.3:alpha=1[t2];
 [12:v]format=rgba,fade=in:st=14.6:d=0.6:alpha=1,fade=out:st=17.6:d=0.5:alpha=1[t3];
 [13:v]format=rgba,fade=in:st=26.6:d=0.6:alpha=1,fade=out:st=29.1:d=0.4:alpha=1[t4];
 [14:v]format=rgba,fade=in:st=29.8:d=0.7:alpha=1[t5];
 [15:v]format=rgba,fade=in:st=30.3:d=0.7:alpha=1[lo];
 [16:v]format=rgba,fade=out:st=29.2:d=0.3:alpha=1[wm];
 [base][wm]overlay=0:0:enable='lt(t,29.6)'[b0];
 [b0][t1]overlay=0:0:enable='lt(t,3.7)'[b1];
 [b1][t2]overlay=0:0:enable='between(t,4.0,6.6)'[b2];
 [b2][t3]overlay=0:0:enable='between(t,14.5,18.2)'[b3];
 [b3][t4]overlay=0:0:enable='between(t,26.5,29.6)'[b4];
 [b4][t5]overlay=0:0:enable='gte(t,29.8)'[b5];
 [b5][lo]overlay=0:0:enable='gte(t,30.3)',fade=out:st=32.1:d=0.4[v]" \
 -map "[v]" -r 30 -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -an "$OUT"
ffprobe -v error -count_frames -show_entries stream=nb_read_frames:format=duration -of csv=p=0 "$OUT"
