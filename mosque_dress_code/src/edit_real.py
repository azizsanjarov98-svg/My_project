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
TEMPO = {'a': 1.12, 'b': 1.07}   # a = vo2_raw.wav (outfit lines), b = vo4_raw.wav (ripped jeans + ending)

# voice-over pieces: (name, source, in, out)
VO = [('S1', 'a', 0.05, 3.88), ('S2', 'a', 4.45, 7.56), ('S3', 'a', 8.05, 11.00), ('S4', 'a', 11.42, 13.60),
      ('S5', 'a', 14.15, 15.30), ('S6', 'a', 15.98, 16.80), ('S6b', 'a', 17.38, 19.50), ('S7', 'a', 19.98, 22.62),
      ('S8', 'a', 22.80, 24.62), ('S8b', 'b', 0.02, 3.86), ('S9', 'a', 24.62, 26.95),
      ('C1', 'b', 4.12, 8.96), ('C2', 'b', 9.06, 12.44), ('C3', 'b', 12.93, 14.85)]
GAP = {'S1': .22, 'S2': .22, 'S3': .22, 'S4': .22, 'S5': .22, 'S6': .22, 'S6b': .32, 'S7': .20,
       'S8': .18, 'S8b': .22, 'S9': .34, 'C1': .18, 'C2': .26, 'C3': 1.75}

SCENES = [  # scene, clip file, caption, icon, sub-caption, sub delay after line start
    ('S1', 'c1_skirt.mp4', 'Короткая юбка', 'x', None, 0),
    ('S2', 'c2_shortsleeve.mp4', 'Короткие рукава', 'x', None, 0),
    ('S3', 'c3_sheer.mp4', 'Прозрачная ткань', 'x', None, 0),
    ('S4', 'c4_tight.mp4', 'Обтягивающие брюки', 'x', None, 0),
    ('S5', 'c5_noscarf.mp4', 'Без платка', 'x', None, 0),
    ('S6', 'c6_ok.mp4', 'Так можно', 'v', 'Свободно, до щиколоток, руки закрыты, платок', 0.40),
    ('S7', 'c7_tank.mp4', 'Майка без рукавов', 'x', None, 0),
    ('S8', 'c8_shorts.mp4', 'Шорты выше колена', 'x', None, 0),
    ('S8b', 'c8b_ripped.mp4', 'Рваные и обтягивающие брюки', 'x', 'Девушкам — тоже нельзя', 2.62),
    ('S9', 'c9_ok.mp4', 'Так можно', 'v', 'Футболка и брюки до щиколоток', 0.40),
]


def build_timeline():
    t = 0.22
    tl = {}
    for name, src, a, b in VO:
        d = (b - a) / TEMPO[src]
        tl[name] = (t, t + d)
        t += d + GAP[name]
    return tl, t


def word_t(piece, raw_t):
    """screen time of a word that sits at raw_t inside the source file of a VO piece."""
    name, src, a, _b = next(v for v in VO if v[0] == piece)
    return TL[piece][0] + (raw_t - a) / TEMPO[src]


TL, TOTAL = build_timeline()
CUT = {}  # scene -> start on screen
names = [s[0] for s in SCENES]
for i, n in enumerate(names):
    st = 0.0 if i == 0 else TL[n][0] - 0.14
    CUT[n] = st
SC_RANGE = {}
for i, n in enumerate(names):
    end = CUT[names[i + 1]] if i + 1 < len(names) else TOTAL
    SC_RANGE[n] = (CUT[n], end)
CTA_T = TL['C1'][0] - 0.30

# hand the CTA timing to the shared drawing code
R.CTA_T = CTA_T
R.TOTAL = TOTAL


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
            # the rest: hold the LAST frame (the action plays right after the cut, never a frozen start)
        inputs += ['-i', src]
        fc.append(f'[{i}:v]scale=1086:1920:flags=lanczos,crop=1080:1920,setsar=1,'
                  f'setpts=PTS/{speed:.4f},fps={FPS},'
                  f'tpad=stop_duration={win + 1:.3f}:stop_mode=clone,'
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


def cap_size(text, size=58, maxw=1000):
    while size > 40 and R.font('InterDisplay-Bold.otf', size).measureText(text) + 72 + 72 > maxw:
        size -= 2
    return size


def draw_overlays(c, st, t):
    n = scene_at(t)
    # location first, then section tag
    R.draw_pin_pill(c, 'Мечеть шейха Зайда, Абу-Даби', 40, 128, t, 0.1, 3.2)
    tag_pill(c, 'Девушкам', '#e0559b', 40, 128, t, 3.45, CUT['S7'] - 0.05)
    tag_pill(c, 'Парням', '#2f6bd1', 40, 128, t, CUT['S7'] + 0.05, CTA_T - 0.1)
    # bottom caption
    for (sn, _f, cap, icon, sub, sub_d) in SCENES:
        a, b = SC_RANGE[sn]
        t_in = TL[sn][0] + (0.55 if icon == 'x' else 0.05)
        t_out = (b - 0.10) if sn != 'S9' else CTA_T - 0.05
        R.draw_card(c, cap, icon, W / 2, 1548, t_in, t_out, t, size=cap_size(cap))
        if sub:
            R.draw_card(c, sub, None, W / 2, 1652, TL[sn][0] + sub_d, t_out, t, size=40)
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


# ------------------------------------------------------------------ ending: excursions + tickets
EMOJI = skia.Typeface.MakeFromFile('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf')
_ef = {}


def emoji(c, ch, cx, cy, size, alpha=255):
    if size not in _ef:
        _ef[size] = skia.Font(EMOJI, size)
    f = _ef[size]
    w = f.measureText(ch)
    p = skia.Paint(); p.setAlpha(alpha)
    c.drawString(ch, cx - w / 2, cy + size * 0.36, f, p)


def pop(t, t_in, dur=0.38):
    u = R.seg(t, t_in, t_in + dur)
    return u, R.e_back(u, 2.0), R.clamp(u * 2.5)


# timing of the ending, tied to the words in vo4_raw.wav
def cta_times():
    return {
        'card': TL['C1'][0] - 0.05,
        'dubai': word_t('C1', 5.85),
        'abu': word_t('C1', 6.70),
        'group': word_t('C1', 7.30),
        'solo': word_t('C1', 8.10),
        'tickets': word_t('C2', 9.20),
        't1': word_t('C2', 9.80), 't2': word_t('C2', 10.50), 't3': word_t('C2', 11.10), 't4': word_t('C2', 11.70),
        'msg': TL['C3'][0] - 0.05,
        'end0': TOTAL - 0.85,
    }


TICKETS = [('🏙', 'Смотровые', 'площадки', '#6c8cff'), ('🌊', 'Аквапарки', '', '#21b5d6'),
           ('🎢', 'Парки', 'развлечений', '#ff7a59'), ('🐪', 'Сафари', 'в пустыне', '#2f6f73')]


def ticket_path(x, y, w, h, r=26, notch=17, stub=150):
    """rounded ticket with half-circle notches at the perforation."""
    p = skia.Path()
    p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r))
    cut = skia.Path()
    cut.addCircle(x + stub, y, notch)
    cut.addCircle(x + stub, y + h, notch)
    return skia.Op(p, cut, skia.PathOp.kDifference_PathOp)


def draw_ticket(c, i, x, y, w, h, t, t_in, fade):
    u, sc, al = pop(t, t_in)
    if u <= 0:
        return
    ico, l1, l2, col = TICKETS[i]
    stub = 150
    c.save()
    c.translate(x + w / 2, y + h / 2)
    c.rotate((1 - R.e_out(u)) * (-8 if i % 2 == 0 else 8))
    c.scale(sc, sc)
    c.translate(-(x + w / 2), -(y + h / 2) - (1 - R.e_out(u)) * 40)
    c.saveLayerAlpha(None, int(255 * al * fade))
    path = ticket_path(x, y, w, h, stub=stub)
    sh = skia.Path(path); sh.offset(0, 10)
    c.drawPath(sh, R.fill('#000000', 70, blur=18))
    c.drawPath(path, R.fill('#ffffff', 250))
    # coloured stub
    c.save(); c.clipPath(path, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeXYWH(x, y, stub, h), R.fill(col))
    c.drawRect(skia.Rect.MakeXYWH(x, y, stub, h), R.fill('#ffffff', 40))
    c.restore()
    # perforation
    dash = R.stroke('#c7c7cc', 4)
    yy = y + 22
    while yy < y + h - 22:
        c.drawLine(x + stub, yy, x + stub, yy + 10, dash); yy += 20
    emoji(c, ico, x + stub / 2, y + h / 2, 70)
    f1 = R.font('InterDisplay-Bold.otf', 44)
    f2 = R.font('Inter-Medium.otf', 32)
    fs = R.font('Inter-SemiBold.otf', 22)
    tx = x + stub + 30
    c.drawString('БИЛЕТ', tx, y + 48, fs, R.fill(col))
    if l2:
        c.drawString(l1, tx, y + 102, f1, R.fill('#1c1c1e'))
        c.drawString(l2, tx, y + 142, f2, R.fill('#6e6e73'))
    else:
        c.drawString(l1, tx, y + 118, f1, R.fill('#1c1c1e'))
    c.restore()
    c.restore()


def chip(c, text, cx, cy, t, t_in, fade, ico=None, dark=False, size=40):
    u, sc, al = pop(t, t_in)
    if u <= 0:
        return
    f = R.font('Inter-SemiBold.otf', size)
    tw = f.measureText(text) + (size * 1.35 if ico else 0)
    w, h = tw + 64, size * 2.0
    c.save(); c.translate(cx, cy); c.scale(sc, sc)
    c.saveLayerAlpha(None, int(255 * al * fade))
    r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
    if dark:
        c.drawRRect(skia.RRect.MakeRectXY(r, h / 2, h / 2), R.fill('#1c1c1e'))
        col = '#ffffff'
    else:
        c.drawRRect(skia.RRect.MakeRectXY(r, h / 2, h / 2), R.fill('#f2f2f7'))
        col = '#1c1c1e'
    x = -w / 2 + 32
    if ico:
        emoji(c, ico, x + size * 0.55, 0, int(size * 0.95)); x += size * 1.35
    c.drawString(text, x, size * 0.36, f, R.fill(col))
    c.restore(); c.restore()


def draw_excursions(c, t, T, fade):
    x, y, w, h = 70, 520, W - 140, 400
    u, sc, al = pop(t, T['card'], 0.45)
    if u <= 0:
        return
    c.save()
    c.translate(W / 2, y + h / 2); c.scale(sc, sc); c.translate(-W / 2, -(y + h / 2) + (1 - R.e_out(u)) * 60)
    c.saveLayerAlpha(None, int(255 * al * fade))
    r = skia.Rect.MakeXYWH(x, y, w, h)
    c.drawRRect(skia.RRect.MakeRectXY(r.makeOffset(0, 12), 44, 44), R.fill('#000000', 80, blur=24))
    c.drawRRect(skia.RRect.MakeRectXY(r, 44, 44), R.fill('#ffffff', 250))
    # title
    emoji(c, '🚐', x + 78, y + 78, 64)
    c.drawString('Экскурсии', x + 132, y + 100, R.font('InterDisplay-Bold.otf', 66), R.fill('#1c1c1e'))
    # route  Дубай ····🚐···· Абу-Даби
    ry = y + 205
    lx0, lx1 = x + 205, x + w - 250
    k = R.seg(t, T['dubai'] + 0.1, T['abu'] + 0.25)
    if k > 0:
        dash = R.stroke('#c7a25a', 6)
        xx = lx0
        xe = R.lerp(lx0, lx1, R.e_io(k))
        while xx < xe:
            c.drawLine(xx, ry, min(xx + 14, xe), ry, dash); xx += 28
    c.restore(); c.restore()
    chip(c, 'Дубай', x + 130, ry, t, T['dubai'], fade, dark=True, size=38)
    chip(c, 'Абу-Даби', x + w - 145, ry, t, T['abu'], fade, dark=True, size=38)
    chip(c, 'В группе', x + w * 0.27, y + 320, t, T['group'], fade, ico='👥', size=38)
    chip(c, 'Индивидуально', x + w * 0.70, y + 320, t, T['solo'], fade, ico='✨', size=38)


def draw_cta2(c, st, t):
    T = cta_times()
    t0 = CTA_T
    sm = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    fin = R.e_io(R.seg(t, T['end0'], T['end0'] + 0.55))
    fade = 1 - R.e_io(R.seg(t, T['end0'] - 0.3, T['end0'] - 0.02))
    # emblem (brand: ~540 at the top, grows to ~706 for the final beat)
    ua = R.seg(t, t0 + 0.1, t0 + 0.55)
    ew = R.lerp(540, 706, fin)
    eh = ew * st.emblem.height() / st.emblem.width()
    ey = R.lerp(110, 140, fin)
    p = skia.Paint(); p.setAlphaf(ua)
    c.drawImageRect(st.emblem, skia.Rect.MakeXYWH((W - ew) / 2, ey, ew, eh), sm, p)
    # avatar
    ub = R.seg(t, t0 + 0.25, t0 + 0.65)
    if ub > 0 and fade > 0:
        r = 112 * R.e_back(ub)
        cx, cy = W / 2, 372
        c.saveLayerAlpha(None, int(255 * R.clamp(ub * 2) * fade))
        c.drawCircle(cx, cy + 8, r + 8, R.fill('#000000', 90, blur=14))
        c.drawCircle(cx, cy, r + 8, R.fill('#ffffff'))
        c.drawImageRect(st.avatar, skia.Rect.MakeXYWH(cx - r, cy - r, 2 * r, 2 * r), sm, skia.Paint(AntiAlias=True))
        c.restore()
    draw_excursions(c, t, T, fade)
    # tickets: section label + 2x2 grid
    u, sc, al = pop(t, T['tickets'])
    if u > 0:
        c.saveLayerAlpha(None, int(255 * al * fade))
        emoji(c, '🎟', 100, 1000, 46)
        c.drawString('Билеты', 140, 1016, R.font('InterDisplay-Bold.otf', 50), R.fill('#ffffff'))
        c.restore()
    tw, th, gx, gy = 455, 178, 30, 26
    for i in range(4):
        col, row = i % 2, i // 2
        draw_ticket(c, i, 70 + col * (tw + gx), 1050 + row * (th + gy), tw, th, t, T[f't{i + 1}'], fade)
    # message
    if fade > 0:
        R.draw_bubble(c, 'Пишите — подберу и пришлю цены', 90, 1478, t, T['msg'], maxw=900, alpha_mul=fade)
        ui = R.seg(t, T['msg'] + 0.25, T['msg'] + 0.6) * fade
        if ui > 0:
            c.saveLayerAlpha(None, int(255 * ui))
            rr = skia.Rect.MakeLTRB(70, 1612, W - 70, 1702)
            c.drawRRect(skia.RRect.MakeRectXY(rr, 45, 45), R.fill('#ffffff', 240))
            c.drawString('Сообщение', 120, 1670, R.font('Inter-Medium.otf', 38), R.fill('#8e8e93'))
            pulse = 1 + 0.10 * max(0.0, math.sin((t - T['msg']) * 7.0)) * R.seg(t, T['msg'] + 0.6, T['msg'] + 0.8)
            c.save(); c.translate(W - 118, 1657); c.scale(pulse, pulse)
            c.drawCircle(0, 0, 34, R.fill('#25d366'))
            pth = skia.Path(); pth.moveTo(-12, -18); pth.lineTo(18, 0); pth.lineTo(-12, 18); pth.close()
            c.drawPath(pth, R.fill('#ffffff'))
            c.restore()
            c.restore()


def cta_sfx():
    T = cta_times()
    ev = [('2870', T['card'] + 0.05, -12)]
    for k in ('dubai', 'abu', 'group', 'solo'):
        ev.append(('2354', T[k] + 0.03, -17))
    for k in ('t1', 't2', 't3', 't4'):
        ev.append(('2354', T[k] + 0.03, -14))
    ev.append(('2354', T['msg'] + 0.05, -10))
    return ev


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
            draw_cta2(c, st, t)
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
    for (sn, _f, cap, icon, sub, sub_d) in SCENES:
        t_in = TL[sn][0] + (0.55 if icon == 'x' else 0.05)
        if icon == 'x':
            ev.append(('2182', t_in + 0.12, -6))
            ev.append(('2149', t_in + 0.12, -12))
        else:
            ev.append(('2870', t_in + 0.1, -9))
    ev.append(('1490', CTA_T - 0.05, -15))
    ev += cta_sfx()
    return ev


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        print(p.stderr[-3000:]); raise SystemExit(1)
    return p


def mix(vo, sfx_dir, video, out, music=True):
    total = TOTAL
    srcs = {'a': vo, 'b': os.path.join(os.path.dirname(vo), 'vo4_raw.wav')}
    inputs = ['-i', srcs['a'], '-i', srcs['b']]
    sidx = {'a': 0, 'b': 1}
    fc, labels = [], []
    for k in ('a', 'b'):   # split each source into as many copies as it has pieces
        n = sum(1 for v in VO if v[1] == k)
        fc.append(f'[{sidx[k]}:a]asplit={n}' + ''.join(f'[{k}{j}]' for j in range(n)))
    used = {'a': 0, 'b': 0}
    for i, (name, src, s, e) in enumerate(VO):
        ms = int(TL[name][0] * 1000)
        tp = TEMPO[src]
        lab = f'{src}{used[src]}'; used[src] += 1
        fc.append(f'[{lab}]atrim={s}:{e},asetpts=PTS-STARTPTS,aresample=48000,atempo={tp},'
                  f'afade=t=in:d=0.02,afade=t=out:st={(e - s) / tp - 0.04:.3f}:d=0.04,adelay={ms}|{ms}[v{i}]')
        labels.append(f'[v{i}]')
    fc.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,highpass=f=80,'
              f'acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-2:LRA=7,'
              f'apad=whole_dur={total:.3f},atrim=0:{total:.3f},asplit=2[vo][vosc]')
    idx = 2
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
