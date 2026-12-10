#!/usr/bin/env python3
"""Build the soundtrack (VO + Mixkit SFX + music) on the render timeline and mux with video.

python3 mix.py --vo vo_raw.wav --sfx SFX_DIR --video silent.mp4 --out final.mp4 [--no-music]
"""
import argparse, json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R  # noqa: E402


def sfx_events():
    ev = []  # (file_id, time, gain_db)
    for n in R.ORDER[1:-1]:
        ev.append(('1490', R.BOUND[n] - 0.05, -13))           # slide whoosh
    for n in ('L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7a'):
        ts = R.t_stamp(n) + 0.17
        ev.append(('2182', ts, -4))                            # stamp thud
        ev.append(('2149', ts, -10))
    ev.append(('2894', R.LE('L1') - 0.55, -6))                 # skirt snaps back: boing
    s2 = R.LS('L2')
    for k in (0.2, 0.45, 0.7):
        ev.append(('3005', s2 + k, -8))                        # socks pop up
    ev.append(('1489', R.LS('L3') - 0.05, -10))               # towel falls
    ev.append(('2161', R.LS('L3') + 0.42, -9))
    ev.append(('871', R.LS('L4') + 0.2, -12))                 # sun comes out
    ev.append(('2358', R.LS('L5') + 0.05, -10))               # model pose
    ev.append(('3005', R.LS('L6') + 0.25, -9))                # hands to the holes
    ev.append(('871', R.LS('L7b') - 0.02, -8))                # scarf on
    ev.append(('2870', R.LS('L7b') + 0.08, -9))               # x -> check
    ev.append(('951', R.LS('L8') + 0.5, -11))                 # couple checks
    ev.append(('1490', R.CTA_T - 0.05, -15))
    ev.append(('2354', R.LS('L10') + 0.15, -9))               # chat bubbles
    ev.append(('2354', R.LS('L10') + 2.0, -10))
    return ev


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        print(p.stderr[-3000:])
        raise SystemExit(1)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--vo', required=True)
    ap.add_argument('--sfx', required=True)
    ap.add_argument('--video', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--no-music', action='store_true')
    a = ap.parse_args()

    total = R.TOTAL
    inputs = ['-i', a.vo]
    fc = []
    # --- voice-over pieces
    vo_labels = []
    for i, (name, s, e) in enumerate(R.SEGS):
        st = R.LS(name)
        ms = int(st * 1000)
        fc.append(f'[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,aresample=48000,atempo={R.TEMPO},'
                  f'afade=t=in:d=0.02,afade=t=out:st={(e - s) / R.TEMPO - 0.04:.3f}:d=0.04,adelay={ms}|{ms}[v{i}]')
        vo_labels.append(f'[v{i}]')
    fc.append(''.join(vo_labels) + f'amix=inputs={len(vo_labels)}:normalize=0,'
              f'highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,'
              f'loudnorm=I=-16:TP=-2:LRA=7,apad=whole_dur={total:.3f},atrim=0:{total:.3f},asplit=2[vo][vosc]')
    idx = 1
    # --- sfx
    sfx_labels = []
    for k, (fid, t, g) in enumerate(sfx_events()):
        inputs += ['-i', os.path.join(a.sfx, f'sfx_{fid}.mp3')]
        ms = max(0, int(t * 1000))
        fc.append(f'[{idx}:a]aresample=48000,volume={g}dB,adelay={ms}|{ms}[s{k}]')
        sfx_labels.append(f'[s{k}]')
        idx += 1
    fc.append(''.join(sfx_labels) + f'amix=inputs={len(sfx_labels)}:normalize=0,apad=whole_dur={total:.3f},atrim=0:{total:.3f}[sfx]')
    # --- ambience (birds + light wind)
    inputs += ['-i', os.path.join(a.sfx, 'sfx_2472.mp3')]
    fc.append(f'[{idx}:a]atrim=20:{20 + total:.3f},asetpts=PTS-STARTPTS,aresample=48000,volume=-27dB,'
              f'afade=t=in:d=0.6,afade=t=out:st={total - 1.2:.3f}:d=1.2[amb]')
    idx += 1
    bed = ['[amb]']
    if not a.no_music:
        inputs += ['-i', os.path.join(a.sfx, 'music_1104.mp3')]
        fc.append(f'[{idx}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,aresample=48000,volume=-14dB,'
                  f'afade=t=in:d=0.3,afade=t=out:st={total - 1.3:.3f}:d=1.3[mus]')
        idx += 1
        bed.append('[mus]')
    fc.append(''.join(bed) + f'amix=inputs={len(bed)}:normalize=0[bed0]')
    fc.append('[bed0][vosc]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=350:makeup=1[bed]')
    fc.append('[vo][sfx][bed]amix=inputs=3:normalize=0,alimiter=limit=0.84:level=false[mix]')

    tmp = a.out + '.premix.wav'
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', '[mix]', '-ar', '48000', tmp])
    # two-pass loudness to -15 LUFS / -1.5 dBTP
    p = run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'])
    js = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', p.stderr, re.S).group(0))
    ln = (f"loudnorm=I=-15:TP=-1.5:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    run(['ffmpeg', '-v', 'error', '-y', '-i', a.video, '-i', tmp,
         '-filter_complex', f'[0:v]noise=alls=3:allf=t,format=yuv420p[v];[1:a]{ln},aresample=48000[a]',
         '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '16M', '-bufsize', '24M',
         '-profile:v', 'high', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', a.out])
    os.remove(tmp)
    print('ok', a.out)


if __name__ == '__main__':
    main()
