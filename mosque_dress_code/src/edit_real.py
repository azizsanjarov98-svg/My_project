#!/usr/bin/env python3
"""Mosque dress-code reel, realistic version: Higgsfield clips + captions + branding + sound.

python3 edit_real.py --clips DIR --assets BRAND_DIR --vo vo2_raw.wav --sfx SFX_DIR --out final.mp4 [--no-music]
python3 edit_real.py ... --stills 1,5,9   (overlay check frames into --outdir)
"""
import argparse, json, math, os, re, subprocess, sys

import numpy as np
import skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R  # noqa: E402  (drawing helpers, branding, CTA)

W, H, FPS = 1080, 1920, 30
TEMPO = 1.07

# voice-over pieces in vo2_raw.wav: (scene, in, out)
VO = [('S1', 0.05, 3.88), ('S2', 4.45, 7.56), ('S3', 8.05, 11.00), ('S4', 11.42, 13.60),
      ('S5', 14.15, 15.30), ('S6', 15.98, 16.80), ('S6b', 17.38, 19.50), ('S7', 19.98, 22.62),
      ('S8', 22.80, 24.62), ('S9', 24.62, 26.95), ('S10', 27.42, 31.95)]
GAP = {'S1': .30, 'S2': .30, 'S3': .30, 'S4': .30, 'S5': .30, 'S6': .30, 'S6b': .45, 'S7': .28,
       'S8': .22, 'S9': .40, 'S10': .95}

SCENES = [  # scene, clip file, caption, icon, sub-caption
    ('S1', 'c1_skirt.mp4', 'Короткая юбка', 'x', None),
    ('S2', 'c2_shortsleeve.mp4', 'Короткие рукава', 'x', None),
    ('S3', 'c3_sheer.mp4', 'Прозрачная ткань', 'x', None),
    ('S4', 'c4_tight.mp4', 'Обтягивающая одежда', 'x', None),
    ('S5', 'c5_noscarf.mp4', 'Без платка', 'x', None),
    ('S6', 'c6_ok.mp4', 'Так можно', 'v', 'Свободно, до щиколоток, руки закрыты, платок'),
    ('S7', 'c7_tank.mp4', 'Майка без рукавов', 'x', None),
    ('S8', 'c8_shorts.mp4', 'Шорты выше колена', 'x', None),
    ('S9', 'c9_ok.mp4', 'Так можно', 'v', 'Футболка и брюки до щиколоток'),
]


def build_timeline():
    t = 0.22
    tl = {}
    for name, a, b in VO:
        d = (b - a) / TEMPO
        tl[name] = (t, t + d)
        t += d + GAP[name]
    return tl, t


TL, TOTAL = build_timeline()
CUT = {}  # scene -> (start, end) on screen
names = [s[0] for s in SCENES]
for i, n in enumerate(names):
    st = 0.0 if i == 0 else TL[n][0] - 0.14
    CUT[n] = st
SC_RANGE = {}
for i, n in enumerate(names):
    end = CUT[names[i + 1]] if i + 1 < len(names) else TOTAL
    SC_RANGE[n] = (CUT[n], end)
CTA_T = TL['S10'][0] - 0.30

# hand the CTA timing to the shared drawing code
R.CTA_T = CTA_T
R.TOTAL = TOTAL
R.TL['L10'] = (TL['S10'][0], TL['S10'][1], 0, 0)


# ------------------------------------------------------------------ base video
def build_base(clips_dir, out):
    inputs, fc, labels = [], [], []
    for i, (n, f, *_rest) in enumerate(SCENES):
        a, b = SC_RANGE[n]
        win = b - a
        src = os.path.join(clips_dir, f)
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                                   capture_output=True, text=True).stdout.strip())
        dur -= 0.06
        speed = 1.0
        pre = 0.0
        if win > dur:
            speed = max(0.82, dur / win)          # slow down at most to 0.82x
            pre = max(0.0, win - dur / speed)     # rest: hold the first frame
        inputs += ['-i', src]
        fc.append(f'[{i}:v]scale=1086:1920:flags=lanczos,crop=1080:1920,setsar=1,'
                  f'setpts=PTS/{speed:.4f},fps={FPS},'
                  f'tpad=start_duration={pre:.3f}:start_mode=clone:stop_duration=2:stop_mode=clone,'
                  f'trim=0:{win:.4f},setpts=PTS-STARTPTS[v{i}]')
        labels.append(f'[v{i}]')
    fc.append(''.join(labels) + f'concat=n={len(labels)}:v=1:a=0,format=rgba[out]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', '[out]',
                    '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-r', str(FPS), out], check=True)


# ------------------------------------------------------------------ overlays
def scene_at(t):
    for n, (a, b) in SC_RANGE.items():
        if a <= t < b:
            return n
    return names[-1]


def tag_pill(c, text, dot, x, y, t, t_in, t_out):
    if t < t_in or t > t_out + 0.25:
        return
    u = R.seg(t, t_in, t_in + 0.3)
    v = R.seg(t, t_out, t_out + 0.25)
    al = int(255 * R.clamp(u * 2) * (1 - v))
    f = R.font('Inter-SemiBold.otf', 38)
    tw = f.measureText(text)
    hgt, wdt = 70, tw + 84
    c.save()
    c.translate(x + (1 - R.e_out(u)) * -40, y)
    c.saveLayerAlpha(None, al)
    r = skia.Rect.MakeLTRB(0, 0, wdt, hgt)
    c.drawRRect(skia.RRect.MakeRectXY(r.makeOffset(0, 5), 35, 35), R.fill('#000000', 50, blur=10))
    c.drawRRect(skia.RRect.MakeRectXY(r, 35, 35), R.fill('#ffffff', 250))
    c.drawCircle(38, 35, 11, R.fill(dot))
    c.drawString(text, 62, 48, f, R.fill('#1c1c1e'))
    c.restore()
    c.restore()


def flash(c, t):
    for n in names[1:]:
        dt = t - CUT[n]
        if 0 <= dt < 0.12:
            c.drawRect(skia.Rect.MakeWH(W, H), R.fill('#ffffff', int(150 * (1 - dt / 0.12))))


def draw_overlays(c, st, t):
    n = scene_at(t)
    # location first, then section tag
    R.draw_pin_pill(c, 'Мечеть шейха Зайда, Абу-Даби', 40, 128, t, 0.1, 3.2)
    tag_pill(c, 'Девушкам', '#e0559b', 40, 128, t, 3.45, CUT['S7'] - 0.05)
    tag_pill(c, 'Парням', '#2f6bd1', 40, 128, t, CUT['S7'] + 0.05, CTA_T - 0.1)
    # bottom caption
    for (sn, _f, cap, icon, sub) in SCENES:
        a, b = SC_RANGE[sn]
        t_in = TL[sn][0] + (0.55 if icon == 'x' else 0.05)
        t_out = (b - 0.10) if sn != 'S9' else CTA_T - 0.05
        R.draw_card(c, cap, icon, W / 2, 1548, t_in, t_out, t, size=58)
        if sub:
            R.draw_card(c, sub, None, W / 2, 1652, t_in + 0.35, t_out, t, size=38)
    flash(c, t)


def frame_reader(path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'],
                         stdout=subprocess.PIPE)
    n = W * H * 4
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 4)
    p.wait()


def punch(t):
    """tiny punch-in right after each cut (energy of an outfit-change edit)."""
    for n in names[1:]:
        dt = t - CUT[n]
        if 0 <= dt < 0.3:
            return 1.0 + 0.035 * (1 - R.e_out(dt / 0.3))
    return 1.0


def compose(st, base, out, stills=None, outdir='.'):
    surf = skia.Surface(W, H)
    sm = skia.SamplingOptions(skia.FilterMode.kLinear)
    enc = None
    if not stills:
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}',
                                '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast',
                                '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    want = set(int(round(s * FPS)) for s in (stills or []))
    for i, fr in enumerate(frame_reader(base)):
        t = i / FPS
        if stills and i not in want:
            continue
        c = surf.getCanvas()
        img = skia.Image.fromarray(np.ascontiguousarray(fr), colorType=skia.kRGBA_8888_ColorType)
        z = punch(t)
        c.save()
        c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
        c.drawImage(img, 0, 0, sm)
        c.restore()
        draw_overlays(c, st, t)
        if t >= CTA_T:
            snap = surf.makeImageSnapshot()
            u = R.seg(t, CTA_T, CTA_T + 0.45)
            c.clear(R.hexc('#000000'))
            p = skia.Paint(ImageFilter=skia.ImageFilters.Blur(18 * u + 0.01, 18 * u + 0.01))
            c.drawImage(snap, 0, 0, sm, p)
            c.drawRect(skia.Rect.MakeWH(W, H), R.fill('#0b1020', int(115 * u)))
            R.draw_cta(c, st, t)
        wa = 1.0 - R.seg(t, CTA_T, CTA_T + 0.35)
        if wa > 0:
            # soft dark halo so the white mark reads on bright marble/sky
            sh = skia.Paint(ImageFilter=skia.ImageFilters.DropShadowOnly(0, 2, 7, 7, skia.Color4f(0, 0, 0, 0.55 * wa).toColor()))
            c.drawImage(st.wm, 0, 0, sm, sh)
            p = skia.Paint(); p.setAlphaf(wa)
            c.drawImage(st.wm, 0, 0, sm, p)
        arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
        if stills:
            from PIL import Image
            Image.fromarray(arr).convert('RGB').save(os.path.join(outdir, f'real_{t:05.2f}.png'))
        else:
            enc.stdin.write(arr.tobytes())
    if enc:
        enc.stdin.close(); enc.wait()


# ------------------------------------------------------------------ sound
def sfx_events():
    ev = []
    for n in names[1:]:
        ev.append(('1490', CUT[n] - 0.06, -13))
    for (sn, _f, cap, icon, sub) in SCENES:
        t_in = TL[sn][0] + (0.55 if icon == 'x' else 0.05)
        if icon == 'x':
            ev.append(('2182', t_in + 0.12, -6))
            ev.append(('2149', t_in + 0.12, -12))
        else:
            ev.append(('2870', t_in + 0.1, -9))
    ev.append(('1490', CTA_T - 0.05, -15))
    ev.append(('2354', TL['S10'][0] + 0.15, -9))
    ev.append(('2354', TL['S10'][0] + 2.0, -10))
    return ev


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        print(p.stderr[-3000:]); raise SystemExit(1)
    return p


def mix(vo, sfx_dir, video, out, music=True):
    total = TOTAL
    inputs = ['-i', vo]
    fc, labels = [], []
    for i, (name, s, e) in enumerate(VO):
        ms = int(TL[name][0] * 1000)
        fc.append(f'[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,aresample=48000,atempo={TEMPO},'
                  f'afade=t=in:d=0.02,afade=t=out:st={(e - s) / TEMPO - 0.04:.3f}:d=0.04,adelay={ms}|{ms}[v{i}]')
        labels.append(f'[v{i}]')
    fc.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,highpass=f=80,'
              f'acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-2:LRA=7,'
              f'apad=whole_dur={total:.3f},atrim=0:{total:.3f},asplit=2[vo][vosc]')
    idx = 1
    sl = []
    for k, (fid, t, g) in enumerate(sfx_events()):
        inputs += ['-i', os.path.join(sfx_dir, f'sfx_{fid}.mp3')]
        ms = max(0, int(t * 1000))
        fc.append(f'[{idx}:a]aresample=48000,volume={g}dB,adelay={ms}|{ms}[s{k}]')
        sl.append(f'[s{k}]'); idx += 1
    fc.append(''.join(sl) + f'amix=inputs={len(sl)}:normalize=0,apad=whole_dur={total:.3f},atrim=0:{total:.3f}[sfx]')
    inputs += ['-i', os.path.join(sfx_dir, 'sfx_2472.mp3')]
    fc.append(f'[{idx}:a]atrim=20:{20 + total:.3f},asetpts=PTS-STARTPTS,aresample=48000,volume=-27dB,'
              f'afade=t=in:d=0.6,afade=t=out:st={total - 1.2:.3f}:d=1.2[amb]')
    idx += 1
    bed = ['[amb]']
    if music:
        inputs += ['-i', os.path.join(sfx_dir, 'music_1104.mp3')]
        fc.append(f'[{idx}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,aresample=48000,volume=-14dB,'
                  f'afade=t=in:d=0.3,afade=t=out:st={total - 1.3:.3f}:d=1.3[mus]')
        idx += 1
        bed.append('[mus]')
    fc.append(''.join(bed) + f'amix=inputs={len(bed)}:normalize=0[bed0]')
    fc.append('[bed0][vosc]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=350[bed]')
    fc.append('[vo][sfx][bed]amix=inputs=3:normalize=0,alimiter=limit=0.84:level=false[mix]')
    tmp = out + '.premix.wav'
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', '[mix]', '-ar', '48000', tmp])
    p = run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'])
    js = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', p.stderr, re.S).group(0))
    ln = (f"loudnorm=I=-15:TP=-1.5:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', tmp,
         '-filter_complex', f'[0:v]noise=alls=4:allf=t,format=yuv420p[v];[1:a]{ln},aresample=48000[a]',
         '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '16M',
         '-bufsize', '24M', '-profile:v', 'high', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
         '-shortest', out])
    os.remove(tmp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--clips'); ap.add_argument('--assets'); ap.add_argument('--vo'); ap.add_argument('--sfx')
    ap.add_argument('--out'); ap.add_argument('--work', default='.')
    ap.add_argument('--stills', default=''); ap.add_argument('--outdir', default='.')
    ap.add_argument('--no-music', action='store_true'); ap.add_argument('--timeline', action='store_true')
    ap.add_argument('--reuse', action='store_true', help='reuse composed video, only remix audio')
    a = ap.parse_args()
    if a.timeline:
        print(json.dumps({'total': TOTAL, 'cta': CTA_T, 'scenes': SC_RANGE, 'vo': TL}, indent=1)); return
    st = R.Stage(a.assets)
    base = os.path.join(a.work, 'base.mp4')
    comp = os.path.join(a.work, 'composed.mp4')
    if not a.reuse:
        build_base(a.clips, base)
    if a.stills:
        compose(st, base, None, [float(x) for x in a.stills.split(',')], a.outdir); return
    if not a.reuse:
        compose(st, base, comp)
    mix(a.vo, a.sfx, comp, a.out, music=not a.no_music)
    print('ok', a.out)


if __name__ == '__main__':
    main()
