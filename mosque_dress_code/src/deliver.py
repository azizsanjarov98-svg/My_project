#!/usr/bin/env python3
"""Final delivery encode for messengers.

Puts the cover image as the very first frame (1 frame = 1/30 s), so WhatsApp / Telegram
show it as the preview, while on play the video starts at once. The audio is delayed by the
same single frame to stay in sync.

python3 deliver.py --video composed.mp4 --audio mix.wav --cover cover.png --out final.mp4 \
    [--crf 21] [--grain 0] [--hevc] [--abr 160k]
"""
import argparse
import subprocess

FPS = 30


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True, help='clean composed video (no grain, high quality)')
    ap.add_argument('--audio', required=True, help='final mixed audio (wav)')
    ap.add_argument('--cover', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--crf', type=float, default=21)
    ap.add_argument('--grain', type=float, default=0, help='temporal film grain strength, 0 = none')
    ap.add_argument('--hevc', action='store_true', help='H.265 instead of H.264 (smaller, less compatible)')
    ap.add_argument('--abr', default='160k')
    a = ap.parse_args()

    grain = f'noise=alls={a.grain}:allf=t,' if a.grain > 0 else ''
    one = 1.0 / FPS
    fc = (f'[0:v]scale=1080:1920:flags=lanczos,setsar=1,fps={FPS},format=yuv420p,trim=end_frame=1,setpts=PTS-STARTPTS[c];'
          f'[1:v]{grain}fps={FPS},format=yuv420p,setsar=1,setpts=PTS-STARTPTS[v];'
          f'[c][v]concat=n=2:v=1:a=0[vv];'
          f'[2:a]aresample=48000,adelay={int(round(48000 * one))}S:all=1[aa]')
    if a.hevc:
        vcodec = ['-c:v', 'libx265', '-preset', 'slow', '-crf', str(a.crf), '-tag:v', 'hvc1',
                  '-x265-params', 'log-level=error']
    else:
        vcodec = ['-c:v', 'libx264', '-preset', 'veryslow', '-tune', 'grain' if a.grain > 0 else 'film',
                  '-crf', str(a.crf), '-profile:v', 'high', '-level', '4.1']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-t', '0.2', '-i', a.cover,
                    '-i', a.video, '-i', a.audio, '-filter_complex', fc, '-map', '[vv]', '-map', '[aa]',
                    *vcodec, '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', a.abr,
                    '-movflags', '+faststart', '-shortest', a.out], check=True)


if __name__ == '__main__':
    main()
