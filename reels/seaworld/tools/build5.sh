#!/bin/bash
# «Самое холодное место в Эмиратах» — v2 of the documentary cut: no road; straight into SeaWorld.
# Antarctica → penguins → aquarium → touch pools (rays, small sharks) → dolphin show → flamingos → rides → emblem.
# Real footage only: the user's SeaWorld videos + Mixkit stock (illustrative). Narrator VO, realism finish.
set -e
cd "$(dirname "$0")/.."
S=${S:-/tmp}
ST='scale=1080:1920:flags=lanczos,unsharp=5:5:0.55,fps=30,setsar=1,eq=contrast=1.04:saturation=1.03'
R='scale=1080:1920:flags=lanczos,fps=30,setsar=1,eq=contrast=1.04:saturation=1.05,colorbalance=bs=.03:rs=-.02'
ffmpeg -loglevel error -y \
 -ss 4.0 -t 3.3 -i src/sw2.mp4 \
 -loop 1 -t 1.6 -i clips/end_still.png \
 -ss 0.3 -t 2.7 -i src/sw1.mp4 \
 -ss 3.8 -t 2.7 -i src/sw1.mp4 \
 -ss 0.0 -t 2.2 -i src/sw2.mp4 \
 -ss 3.0 -t 0.8 -i stock/7282.mp4 \
 -ss 2.0 -t 3.3 -i src/sw3.mp4 \
 -ss 0.3 -t 3.0 -i stock/34713.mp4 \
 -ss 2.0 -t 2.3 -i stock/48366.mp4 \
 -ss 3.0 -t 2.0 -i stock/22048.mp4 \
 -ss 2.0 -t 1.7 -i stock/32410.mp4 \
 -ss 3.0 -t 1.8 -i stock/30677.mp4 \
 -ss 4.3 -t 2.2 -i stock/45182.mp4 \
 -loop 1 -t 5.2 -i clips/end_still.png \
 -filter_complex "
 [0:v]$R,setpts=PTS-STARTPTS[a];
 [1:v]fps=30,scale=4320:7680:flags=lanczos,zoompan=z='1+0.02*on/48':x='iw/2-iw/zoom/2':y='ih*0.4-ih/zoom/2':d=1:s=1080x1920:fps=30,setsar=1,eq=contrast=1.04:saturation=1.05,colorbalance=bs=.03:rs=-.02,setpts=PTS-STARTPTS[a2];
 [2:v]$R,setpts=PTS-STARTPTS[b];
 [3:v]$R,setpts=PTS-STARTPTS[b2];
 [4:v]$R,setpts=PTS-STARTPTS[c];
 [5:v]crop=405:720:640:0,$ST,setpts=PTS-STARTPTS[c2];
 [6:v]$R,setpts=PTS-STARTPTS[d];
 [7:v]crop=405:720:280:0,$ST,setpts=PTS-STARTPTS[d2];
 [8:v]crop=405:720:360:0,$ST,setpts=PTS-STARTPTS[e];
 [9:v]crop=405:720:0:0,$ST,setpts=PTS-STARTPTS[e2];
 [10:v]crop=405:720:470:0,$ST,setpts=PTS-STARTPTS[f];
 [11:v]crop=405:720:470:0,$ST,setpts=PTS-STARTPTS[g];
 [12:v]crop=405:720:450:0,$ST,setpts=PTS-STARTPTS[h];
 [13:v]fps=30,scale=4320:7680:flags=lanczos,zoompan=z='1+0.05*(on/156)*(on/156)*(3-2*on/156)':x='iw/2-iw/zoom/2':y='ih*0.4-ih/zoom/2':d=1:s=1080x1920:fps=30,setsar=1,eq=contrast=1.04:saturation=1.05,colorbalance=bs=.03:rs=-.02,setpts=PTS-STARTPTS[i];
 [a][a2][b][b2][c][c2][d][d2][e][e2][f][g][h][i]concat=n=14:v=1:a=0,format=yuv420p[v]" \
 -map "[v]" -r 30 -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -an $S/sw5_cut.mp4
python3 tools/mix5.py $S/m5.wav
ffmpeg -v error -y -i $S/sw5_cut.mp4 -i $S/m5.wav -map 0:v -map 1:a -c:v copy -c:a pcm_s16le -shortest $S/sw5_mux.mov
python3 /root/.claude/skills/synced/673b5ad5-d7d7-4483-b48a-3f2a92aede74_bc05ee09-f0d7-451a-afd0-5dedc73dcb1b/cinematic-realism/scripts/finish.py \
  $S/sw5_mux.mov $S/sw5_fin.mp4 --look realism --format reels --no-scope --strength 0.5 --lufs -14
ffmpeg -loglevel error -y -i $S/sw5_fin.mp4 \
 -loop 1 -t 34.8 -i clips/logo_end.png -loop 1 -t 34.8 -i clips/logo_corner.png \
 -filter_complex "
 [1:v]format=rgba,fade=in:st=30.0:d=0.9:alpha=1[lo];
 [2:v]format=rgba,fade=out:st=29.3:d=0.3:alpha=1[wm];
 [0:v][wm]overlay=0:0:enable='lt(t,29.6)':shortest=1[b0];
 [b0][lo]overlay=0:0:enable='gte(t,30.0)':shortest=1,fade=out:st=34.35:d=0.45[v]" \
 -map "[v]" -map 0:a -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k seaworld_holod.mp4
ffprobe -v error -count_frames -show_entries stream=nb_read_frames:format=duration -of csv=p=0 seaworld_holod.mp4
