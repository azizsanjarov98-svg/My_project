#!/bin/bash
# «В мире пингвинов» — nature-documentary parody, real footage only (no AI): the user's SeaWorld videos + Mixkit stock,
# narrator voice-over, documentary music. Cut → mix → realism finish → emblem overlays.
set -e
cd "$(dirname "$0")/.."
S=${S:-/tmp}
ST='scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,fps=30,setsar=1'
HOT="$ST,colorbalance=rs=.07:gs=.01:bs=-.09:rm=.09:gm=.02:bm=-.11:rh=.05:bh=-.07,eq=contrast=1.06:saturation=0.92:gamma=1.04"
R='scale=1080:1920:flags=lanczos,fps=30,setsar=1,eq=contrast=1.04:saturation=1.05,colorbalance=bs=.03:rs=-.02'
ffmpeg -loglevel error -y \
 -ss 1.0 -t 4.4 -i stock/28705.mp4 \
 -ss 1.0 -t 1.6 -i stock/30972.mp4 \
 -ss 2.0 -t 1.6 -i stock/28641.mp4 \
 -ss 0.0 -t 2.0 -i src/sw2.mp4 \
 -ss 0.0 -t 6.6 -i src/sw3.mp4 \
 -ss 8.3 -t 3.5 -i src/sw3.mp4 \
 -ss 4.0 -t 3.3 -i src/sw2.mp4 \
 -ss 3.4 -t 2.2 -i src/sw1.mp4 \
 -ss 3.2 -t 6.2 -i stock/48904.mp4 \
 -ss 3.0 -t 2.6 -i stock/7282.mp4 \
 -loop 1 -t 5.5 -i clips/end_still.png \
 -filter_complex "
 [0:v]crop=405:720:437:0,$HOT,setpts=PTS-STARTPTS[a];
 [1:v]crop=405:720:440:0,$HOT,setpts=PTS-STARTPTS[b];
 [2:v]crop=405:720:600:0,$HOT,setpts=PTS-STARTPTS[c];
 [3:v]$R,setpts=PTS-STARTPTS[d];
 [4:v]$R,setpts=PTS-STARTPTS[e];
 [5:v]$R,setpts=PTS-STARTPTS[f];
 [6:v]$R,setpts=PTS-STARTPTS[g];
 [7:v]$R,setpts=PTS-STARTPTS[h];
 [8:v]crop=405:720:205:0,$ST,eq=contrast=1.04,colorbalance=bs=.03:rs=-.02,setpts=PTS-STARTPTS[i];
 [9:v]crop=405:720:330:0,$ST,eq=contrast=1.04,colorbalance=bs=.03:rs=-.02,setpts=PTS-STARTPTS[j];
 [10:v]fps=30,scale=4320:7680:flags=lanczos,zoompan=z='1+0.05*(on/165)*(on/165)*(3-2*on/165)':x='iw/2-iw/zoom/2':y='ih*0.4-ih/zoom/2':d=1:s=1080x1920:fps=30,setsar=1,eq=contrast=1.04:saturation=1.05,colorbalance=bs=.03:rs=-.02,setpts=PTS-STARTPTS[k];
 [a][b][c][d][e][f][g][h][i][j][k]concat=n=11:v=1:a=0,format=yuv420p[v]" \
 -map "[v]" -r 30 -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -an sw4_cut.mp4
python3 tools/mix4.py $S/m4.wav
ffmpeg -v error -y -i sw4_cut.mp4 -i $S/m4.wav -map 0:v -map 1:a -c:v copy -c:a pcm_s16le -shortest $S/sw4_mux.mov
python3 /root/.claude/skills/synced/673b5ad5-d7d7-4483-b48a-3f2a92aede74_bc05ee09-f0d7-451a-afd0-5dedc73dcb1b/cinematic-realism/scripts/finish.py \
  $S/sw4_mux.mov $S/sw4_fin.mp4 --look realism --format reels --no-scope --strength 0.5 --lufs -14
ffmpeg -loglevel error -y -i $S/sw4_fin.mp4 \
 -loop 1 -t 39.5 -i clips/logo_end.png -loop 1 -t 39.5 -i clips/logo_corner.png \
 -filter_complex "
 [1:v]format=rgba,fade=in:st=34.5:d=0.9:alpha=1[lo];
 [2:v]format=rgba,fade=out:st=33.8:d=0.3:alpha=1[wm];
 [0:v][wm]overlay=0:0:enable='lt(t,34.1)':shortest=1[b0];
 [b0][lo]overlay=0:0:enable='gte(t,34.5)':shortest=1,fade=out:st=39.0:d=0.45[v]" \
 -map "[v]" -map 0:a -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k v_mire_pingvinov.mp4
ffprobe -v error -count_frames -show_entries stream=nb_read_frames:format=duration -of csv=p=0 v_mire_pingvinov.mp4
