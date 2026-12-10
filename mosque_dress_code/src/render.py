#!/usr/bin/env python3
"""Mosque dress-code reel (AzizDubaiGuide): illustrated motion-graphics version.

Renders 1080x1920 @30fps frames with skia and pipes them to ffmpeg.
  python3 render.py --assets DIR --stills 1.0,5.2      -> PNG stills for review
  python3 render.py --assets DIR --out video.mp4 [--from F --to F]
  python3 render.py --timeline                          -> print timeline JSON
"""
import argparse, json, math, os, subprocess, sys
import numpy as np
import skia

W, H, FPS = 1080, 1920, 30
FONT_DIR = '/usr/share/fonts/opentype/inter'

# ----------------------------------------------------------------- timeline
TEMPO = 1.15
# raw voice-over cuts (seconds in vo_raw.wav)
SEGS = [('L1', 0.10, 4.10), ('L2', 4.88, 7.66), ('L3', 8.02, 10.54),
        ('L4', 10.98, 13.75), ('L5', 14.47, 16.20), ('L6', 18.38, 20.81),
        ('L7a', 21.64, 23.16), ('L7b', 23.82, 25.37), ('L8', 25.37, 31.12),
        ('L10', 34.13, 38.29)]
GAP_AFTER = {'L1': .42, 'L2': .42, 'L3': .42, 'L4': .42, 'L5': .45, 'L6': .42,
             'L7a': .62, 'L7b': .30, 'L8': .45, 'L10': .75}


def build_timeline():
    t = 0.25
    tl = {}
    for name, a, b in SEGS:
        d = (b - a) / TEMPO
        tl[name] = (t, t + d, a, b)
        t = t + d + GAP_AFTER[name]
    return tl, t


TL, TOTAL = build_timeline()
LS = lambda n: TL[n][0]
LE = lambda n: TL[n][1]
# scene boundaries: scene k is on screen from B[k-1] to B[k] (+ slide)
ORDER = ['L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7a', 'L8', 'L10']
BOUND = {}
for i in range(1, len(ORDER)):
    BOUND[ORDER[i]] = LS(ORDER[i]) - 0.24
SLIDE = 0.30
CTA_T = LS('L10') - 0.30


# ----------------------------------------------------------------- helpers
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def seg(t, a, b):
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)


def lerp(a, b, u):
    return a + (b - a) * u


def e_out(u):
    return 1 - (1 - u) ** 3


def e_in(u):
    return u ** 3


def e_io(u):
    return 3 * u * u - 2 * u * u * u


def e_back(u, s=1.7):
    u = u - 1
    return u * u * ((s + 1) * u + s) + 1


def spring(u, freq=3.2, damp=4.5):
    """0 -> 1 with overshoot oscillation."""
    if u <= 0:
        return 0.0
    return 1 - math.exp(-damp * u) * math.cos(freq * 2 * math.pi * u)


def hexc(h, a=255):
    h = h.lstrip('#')
    return skia.ColorSetARGB(int(a), int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mul(h, f):
    h = h.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f < 1:
        r, g, b = r * f, g * f, b * f
    else:
        k = f - 1
        r, g, b = r + (255 - r) * k, g + (255 - g) * k, b + (255 - b) * k
    return '#%02x%02x%02x' % (int(clamp(r, 0, 255)), int(clamp(g, 0, 255)), int(clamp(b, 0, 255)))


def fill(col, a=255, shader=None, blur=0):
    p = skia.Paint(AntiAlias=True, Color=hexc(col, a) if isinstance(col, str) else col)
    if shader is not None:
        p.setShader(shader)
        p.setAlphaf(a / 255)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def stroke(col, w, a=255, cap='round'):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                   Color=hexc(col, a) if isinstance(col, str) else col)
    p.setStrokeCap(skia.Paint.kRound_Cap if cap == 'round' else skia.Paint.kButt_Cap)
    p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def vgrad(y0, y1, c0, c1):
    return skia.GradientShader.MakeLinear([skia.Point(0, y0), skia.Point(0, y1)], [hexc(c0), hexc(c1)])


def hgrad(x0, x1, c0, c1):
    return skia.GradientShader.MakeLinear([skia.Point(x0, 0), skia.Point(x1, 0)], [hexc(c0), hexc(c1)])


def rgrad(cx, cy, r, cols, pos=None):
    return skia.GradientShader.MakeRadial(skia.Point(cx, cy), r, [c if not isinstance(c, str) else hexc(c) for c in cols], pos)


def line(c, p0, p1, paint):
    c.drawLine(p0[0], p0[1], p1[0], p1[1], paint)


def oval(cx, cy, rx, ry):
    return skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry)


_fonts = {}


def font(name, size):
    key = (name, size)
    if key not in _fonts:
        _fonts[key] = skia.Font(skia.Typeface.MakeFromFile(os.path.join(FONT_DIR, name)), size)
        _fonts[key].setEdging(skia.Font.Edging.kSubpixelAntiAlias)
        _fonts[key].setSubpixel(True)
    return _fonts[key]


def ik(A, T, l1, l2, pref):
    """Two-bone IK. Returns (mid, end). pref = preferred bend direction vector."""
    ax, ay = A
    dx, dy = T[0] - ax, T[1] - ay
    d0 = math.hypot(dx, dy) or 1e-3
    ux, uy = dx / d0, dy / d0
    d = clamp(d0, abs(l1 - l2) + 1, l1 + l2 - 0.5)
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(l1 * l1 - a * a, 0))
    px, py = -uy, ux
    sgn = 1 if px * pref[0] + py * pref[1] >= 0 else -1
    M = (ax + ux * a + px * h * sgn, ay + uy * a + py * h * sgn)
    E = (ax + ux * d, ay + uy * d)
    return M, E


def pt_on(p0, p1, u):
    return (lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u))


def y_on_leg(hip, knee, ank, y):
    """point on leg polyline at height y (clamped)."""
    if y <= knee[1]:
        u = seg(y, hip[1], knee[1])
        return pt_on(hip, knee, u)
    u = seg(y, knee[1], ank[1])
    return pt_on(knee, ank, u)


def leg_path(hip, knee, ank, y_top, y_bot):
    """polyline points of leg between heights y_top (higher) and y_bot."""
    pts = [y_on_leg(hip, knee, ank, y_top)]
    if y_top < knee[1] < y_bot:
        pts.append(knee)
    pts.append(y_on_leg(hip, knee, ank, y_bot))
    return pts


def poly_stroke(c, pts, paint):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    c.drawPath(p, paint)


# ----------------------------------------------------------------- character
SKIN = {'light': '#f2c8a8', 'tan': '#d9a07a', 'olive': '#c98e66', 'deep': '#9a6446'}
INK = '#2a2220'


def draw_char(c, sp, po):
    """Draw a character at local origin (feet centre = 0,0; up is -y)."""
    skin = sp.get('skin', SKIN['light'])
    skin_d = mul(skin, 0.86)
    fem = sp.get('fem', False)
    sw = 100 if fem else 116
    wx = 76 if fem else 92
    hx = 98 if fem else 92
    cr = po.get('crouch', 0) + po.get('bob', 0)
    hipY, waistY, shY = -470 + cr, -575 + cr, -792 + cr
    headY = -918 + cr + po.get('head_dy', 0)
    back = po.get('back', False)

    # legs (IK)
    legs = {}
    for side in (-1, 1):
        hip = (side * 46, hipY)
        ank = po.get('ankL' if side < 0 else 'ankR', (side * 50, -34))
        knee, ank = ik(hip, ank, 220, 220, (side, 0))
        legs[side] = (hip, knee, ank)
    # arms (IK)
    arms = {}
    for side in (-1, 1):
        S = (side * (sw - 16), shY + 16)
        Wt = po.get('wL' if side < 0 else 'wR', (side * (sw + 34), shY + 300))
        E, Wr = ik(S, Wt, 160, 152, (side, 0.25))
        arms[side] = (S, E, Wr)

    # ground shadow
    c.drawOval(oval(0, -4, 170, 26), fill('#5a4630', 70, blur=10))

    # -- hair behind head / scarf back
    hair = sp.get('hair')
    hcol = sp.get('hair_col', '#3a2a22')
    if hair == 'bob':
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-84, headY - 80, 84, headY + 52), 44, 44), fill(hcol))
    elif hair == 'long':
        p = skia.Path()
        p.moveTo(-80, headY - 40)
        p.cubicTo(-100, headY + 60, -112, headY + 150, -96, headY + 190)
        p.quadTo(0, headY + 214, 96, headY + 190)
        p.cubicTo(112, headY + 150, 100, headY + 60, 80, headY - 40)
        p.close()
        c.drawPath(p, fill(hcol))
    elif hair == 'curly':
        for i in range(16):
            a = i / 16 * 2 * math.pi
            r = 74 + 8 * math.sin(i * 2.3)
            yy = headY + 6 + math.sin(a) * r * 1.02
            if yy > headY + 70:
                yy = headY + 70
            c.drawCircle(math.cos(a) * r * 1.05, yy, 34, fill(hcol))
    if po.get('scarf', 0) > 0 and back:
        pass

    # -- legs skin
    lw_t, lw_s = (58, 46) if fem else (62, 50)
    leg_skin = skin
    if po.get('backlit'):
        leg_skin = mul(skin, 0.55)
    for side in (-1, 1):
        hip, knee, ank = legs[side]
        poly_stroke(c, [hip, knee], stroke(leg_skin, lw_t))
        poly_stroke(c, [knee, ank], stroke(leg_skin, lw_s))

    # -- socks
    if 'sock_top' in po:
        for side in (-1, 1):
            hip, knee, ank = legs[side]
            ytop = po['sock_top']
            pts = leg_path(hip, knee, ank, ytop, ank[1])
            poly_stroke(c, pts, stroke('#f7f7f4', lw_s + 8))
            # stripes near top
            for k, colr in ((14, '#d9443c'), (30, '#2f6bd1')):
                pa = y_on_leg(hip, knee, ank, ytop + k)
                c.drawRect(skia.Rect.MakeLTRB(pa[0] - (lw_s + 8) / 2, pa[1] - 4, pa[0] + (lw_s + 8) / 2, pa[1] + 4), fill(colr))

    # -- shoes
    shoe = sp.get('shoe', '#2b2b2b')
    for side in (-1, 1):
        ank = legs[side][2]
        c.save()
        c.translate(ank[0] + side * 8, ank[1] + 18)
        c.rotate(side * 8)
        c.drawOval(oval(0, 0, 44, 21), fill(shoe))
        c.drawOval(oval(-6 * side, -7, 26, 8), fill(mul(shoe, 1.35), 120))
        c.restore()

    # -- bottoms
    bot = sp.get('bottom')
    bcol = sp.get('bottom_col', '#2b3e66')
    pelvis = skia.Path()
    pelvis.moveTo(-wx - 2, waistY)
    pelvis.lineTo(-hx - 4, hipY + 10)
    pelvis.lineTo(-hx + 30, hipY + 70)
    pelvis.lineTo(0, hipY + 46)
    pelvis.lineTo(hx - 30, hipY + 70)
    pelvis.lineTo(hx + 4, hipY + 10)
    pelvis.lineTo(wx + 2, waistY)
    pelvis.close()
    if bot in ('pants', 'jeans_ripped', 'shorts', 'leggings'):
        extra_t, extra_s = {'pants': (20, 26), 'jeans_ripped': (16, 20), 'shorts': (30, 30), 'leggings': (4, 4)}[bot]
        ybot = {'pants': -40, 'jeans_ripped': -44, 'shorts': -300, 'leggings': -52}[bot]
        if bot == 'shorts':
            ybot = po.get('shorts_y', -300)
        for side in (-1, 1):
            hip, knee, ank = legs[side]
            hip2 = (hip[0] + side * (6 if bot != 'leggings' else 2), hip[1] - 10)
            pts = leg_path(hip2, knee, ank, hip2[1], ybot)
            if len(pts) == 3:
                poly_stroke(c, pts[:2], stroke(bcol, lw_t + extra_t))
                poly_stroke(c, pts[1:], stroke(bcol, lw_s + extra_s, cap='butt' if bot != 'leggings' else 'round'))
            else:
                poly_stroke(c, pts, stroke(bcol, lw_t + extra_t, cap='butt'))
            if bot == 'shorts':
                pa = pts[-1]
                c.drawOval(oval(pa[0], pa[1], (lw_t + extra_t) / 2, 7), fill(mul(bcol, 0.8)))
            if bot == 'leggings':
                # shine
                hl = [pt_on(hip2, knee, 0.15), knee, pt_on(knee, ank, 0.8)]
                hl = [(x - side * 12, y) for x, y in hl]
                poly_stroke(c, hl, stroke('#ffffff', 6, 40))
            if bot == 'jeans_ripped':
                for yy, rx in ((hipY + 70, 22), (knee[1] - 6, 26)):
                    pa = y_on_leg(hip2, knee, ank, yy)
                    c.drawOval(oval(pa[0], pa[1], rx, 15), fill(skin))
                    for k in (-8, 0, 8):
                        line(c, (pa[0] - rx - 2, pa[1] + k), (pa[0] + rx + 2, pa[1] + k * 0.6), stroke('#eef3f8', 3))
        c.drawPath(pelvis, fill(bcol))
        if bot in ('pants', 'jeans_ripped'):
            line(c, (0, waistY + 20), (0, hipY + 40), stroke(mul(bcol, 0.8), 3))
    elif bot == 'skirt':
        hemY = po.get('hem_y', -370)
        stretch = clamp((-370 - hemY) / 240 * -1, 0, 1) if hemY > -370 else 0
        hemW = hx + 34 - 26 * clamp((hemY + 370) / 220, 0, 1)
        p = skia.Path()
        p.moveTo(-wx - 4, waistY)
        p.lineTo(-hemW, hemY)
        p.quadTo(0, hemY + 14, hemW, hemY)
        p.lineTo(wx + 4, waistY)
        p.close()
        c.drawPath(p, fill(bcol, shader=vgrad(waistY, hemY, mul(bcol, 1.12), mul(bcol, 0.88))))
        # denim stitching + belt line
        line(c, (-wx - 4, waistY + 16), (wx + 4, waistY + 16), stroke('#d6b56a', 2.5, 200))
        line(c, (-hemW + 6, hemY - 10), (hemW - 6, hemY - 10), stroke('#d6b56a', 2.5, 160))
        # stretch lines when pulled
        k = clamp((hemY + 370) / 200, 0, 1)
        if k > 0.05:
            for xx in (-40, 0, 40):
                line(c, (xx * 0.8, waistY + 40), (xx, hemY - 30), stroke(mul(bcol, 0.8), 3, int(180 * k)))

    # -- torso skin
    torso = skia.Path()
    torso.moveTo(-sw + 12, shY - 8)
    torso.quadTo(-sw - 6, shY + 6, -sw + 2, shY + 60)
    torso.lineTo(-wx, waistY)
    torso.lineTo(-hx + 4, hipY)
    torso.lineTo(hx - 4, hipY)
    torso.lineTo(wx, waistY)
    torso.lineTo(sw - 2, shY + 60)
    torso.quadTo(sw + 6, shY + 6, sw - 12, shY - 8)
    torso.quadTo(0, shY - 26, -sw + 12, shY - 8)
    torso.close()
    if bot not in ('pants', 'jeans_ripped', 'shorts', 'leggings', 'skirt') or sp.get('top') in ('tank', 'crop'):
        c.drawPath(torso, fill(skin))

    # neck (behind collar)
    neck_top = headY + 60
    line(c, (0, neck_top), (0, shY + 6), stroke(skin_d, 46))

    # -- top garment
    top = sp.get('top')
    tcol = sp.get('top_col', '#2f6bd1')
    if top in ('tee', 'crop', 'shirt'):
        hemT = hipY + 12 if top != 'crop' else waistY + 30
        p = skia.Path()
        p.moveTo(-sw + 10, shY - 10)
        p.quadTo(-sw - 10, shY + 2, -sw - 2, shY + 60)
        p.lineTo(-wx - (10 if top != 'crop' else 2), hemT)
        p.quadTo(0, hemT + 8, wx + (10 if top != 'crop' else 2), hemT)
        p.lineTo(sw + 2, shY + 60)
        p.quadTo(sw + 10, shY + 2, sw - 10, shY - 10)
        p.quadTo(0, shY - 28, -sw + 10, shY - 10)
        p.close()
        c.drawPath(p, fill(tcol, shader=vgrad(shY, hemT, mul(tcol, 1.1), mul(tcol, 0.9))))
        # neckline
        c.drawOval(oval(0, shY - 10, 30, 22), fill(skin_d))
        c.drawArc(oval(0, shY - 10, 31, 23), 0, 180, False, stroke(mul(tcol, 0.8), 5))
        if top == 'shirt':
            line(c, (0, shY + 12), (0, hemT), stroke(mul(tcol, 0.85), 3))
            for k in range(4):
                c.drawCircle(0, shY + 50 + k * 60, 4, fill('#f4efe6'))
        if sp.get('print') == 'stripe':
            c.drawRect(skia.Rect.MakeLTRB(-wx - 4, shY + 120, wx + 4, shY + 140), fill('#ffffff', 90))
    elif top == 'tank':
        hemT = hipY + 12
        p = skia.Path()
        p.moveTo(-sw + 46, shY - 12)
        p.lineTo(-sw + 70, shY - 12)
        p.quadTo(0, shY + 70, sw - 70, shY - 12)
        p.lineTo(sw - 46, shY - 12)
        p.quadTo(sw - 34, shY + 90, wx + 6, shY + 150)
        p.lineTo(wx + 8, hemT)
        p.quadTo(0, hemT + 8, -wx - 8, hemT)
        p.lineTo(-wx - 6, shY + 150)
        p.quadTo(-sw + 34, shY + 90, -sw + 46, shY - 12)
        p.close()
        c.drawPath(p, fill(tcol, shader=vgrad(shY, hemT, mul(tcol, 1.1), mul(tcol, 0.88))))
        if sp.get('print') == 'beach':
            f = font('InterDisplay-Bold.otf', 34)
            pa = fill('#ffe27a')
            for k, s_ in enumerate(('BEACH', 'MODE')):
                wdt = f.measureText(s_)
                c.drawString(s_, -wdt / 2, shY + 150 + k * 38, f, pa)
            # little palm
            c.save(); c.translate(0, shY + 245)
            line(c, (0, 0), (6, -48), stroke('#ffe27a', 6))
            for ang in (-150, -110, -60, -20):
                r = math.radians(ang)
                p2 = skia.Path(); p2.moveTo(6, -48); p2.quadTo(6 + 22 * math.cos(r) - 6, -48 + 22 * math.sin(r) - 10, 6 + 34 * math.cos(r), -48 + 34 * math.sin(r) + 8)
                c.drawPath(p2, stroke('#ffe27a', 6))
            c.restore()

    # -- dress (long)
    dress = sp.get('dress')
    if dress:
        dcol = dress['col']
        alpha = po.get('dress_alpha', 1.0)
        loose = dress.get('loose', True)
        hemY = -40
        hemW = 175 if loose else 150
        midW = wx + (30 if loose else 8)
        p = skia.Path()
        p.moveTo(-sw + 8, shY - 10)
        p.quadTo(-sw - 12, shY + 4, -sw - 4, shY + 70)
        p.cubicTo(-midW - 4, waistY + 20, -hemW + 30, hemY - 260, -hemW, hemY)
        # hem wave
        n = 6
        for i in range(n):
            x0 = -hemW + (2 * hemW) * (i + 0.5) / n
            x1 = -hemW + (2 * hemW) * (i + 1) / n
            p.quadTo(x0, hemY + (12 if i % 2 == 0 else 2), x1, hemY)
        p.cubicTo(hemW - 30, hemY - 260, midW + 4, waistY + 20, sw + 4, shY + 70)
        p.quadTo(sw + 12, shY + 4, sw - 8, shY - 10)
        p.quadTo(0, shY - 28, -sw + 8, shY - 10)
        p.close()
        if alpha < 0.999:
            c.saveLayerAlpha(None, int(255 * alpha))
        c.drawPath(p, fill(dcol, shader=vgrad(shY, hemY, mul(dcol, 1.08), mul(dcol, 0.86))))
        # folds
        for xx in (-60, 0, 60):
            line(c, (xx * 0.5, waistY + 60), (xx * 1.2, hemY - 30), stroke(mul(dcol, 0.82), 4, 120))
        if dress.get('belt'):
            line(c, (-midW + 6, waistY + 10), (midW - 6, waistY + 10), stroke(mul(dcol, 0.7), 8))
        if alpha < 0.999:
            c.restore()
        if not po.get('scarf_on'):
            c.drawOval(oval(0, shY - 10, 30, 22), fill(skin_d))
            c.drawArc(oval(0, shY - 10, 31, 23), 0, 180, False, stroke(mul(dcol, 0.8), 5))

    # -- towel back part (behind neck) is drawn with front
    # -- arms
    sleeve = sp.get('sleeve', 'short')
    scol = dress['col'] if dress else tcol
    for side in (-1, 1):
        S, E, Wr = arms[side]
        if po.get('backlit') and dress:
            pass
        poly_stroke(c, [S, E], stroke(skin, 42))
        poly_stroke(c, [E, Wr], stroke(skin, 38))
        if sleeve == 'short':
            cut = pt_on(S, E, 0.58)
            poly_stroke(c, [S, cut], stroke(scol, 60, cap='butt'))
            c.drawCircle(S[0], S[1], 30, fill(scol))
        elif sleeve == 'long':
            sa = int(255 * po.get('dress_alpha', 1.0)) if dress else 255
            poly_stroke(c, [S, E], stroke(scol, 58, sa))
            cuff = pt_on(E, Wr, 0.96)
            poly_stroke(c, [E, cuff], stroke(scol, 54, sa))
            c.drawCircle(S[0], S[1], 30, fill(scol, sa))
        # hand
        dx, dy = Wr[0] - E[0], Wr[1] - E[1]
        dl = math.hypot(dx, dy) or 1
        hxp, hyp = Wr[0] + dx / dl * 14, Wr[1] + dy / dl * 14
        c.drawCircle(hxp, hyp, 23, fill(skin))
        c.drawCircle(hxp - side * 4, hyp - 4, 9, fill(mul(skin, 1.15), 120))

    # -- bag
    if sp.get('bag'):
        bx, by = sw + 30, hipY - 40
        line(c, (-sw + 26, shY + 4), (bx, by - 40), stroke('#6b4226', 9))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx - 50, by - 46, bx + 50, by + 46), 18, 18), fill('#8a5a34', shader=vgrad(by - 46, by + 46, '#9c6a40', '#6f4627')))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx - 50, by - 46, bx + 50, by - 8), 18, 18), fill('#7a4d2c'))
        c.drawCircle(bx, by - 8, 6, fill('#e8c26a'))

    # -- held item (scarf bundle)
    if po.get('held'):
        hxp, hyp, hcol2 = po['held']
        c.drawOval(oval(hxp, hyp - 8, 34, 26), fill(hcol2))
        c.drawOval(oval(hxp + 16, hyp + 18, 14, 26), fill(mul(hcol2, 0.85)))

    # -- head
    c.drawOval(oval(-62, headY + 6, 10, 15), fill(skin_d))
    c.drawOval(oval(62, headY + 6, 10, 15), fill(skin_d))
    c.drawOval(oval(0, headY, 60, 72), fill(skin, shader=rgrad(-14, headY - 20, 90, [mul(skin, 1.06), skin])))

    if back:
        # back of head: hair covers all
        if not po.get('scarf_on'):
            p = skia.Path()
            p.addOval(oval(0, headY - 6, 64, 70))
            c.drawPath(p, fill(hcol))
    else:
        draw_face(c, headY, po, hcol)

    # -- hair front
    if not back and not po.get('scarf_on'):
        if hair == 'short_m':
            p = skia.Path()
            p.moveTo(-62, headY - 4)
            p.cubicTo(-74, headY - 92, 66, headY - 108, 64, headY - 6)
            p.lineTo(58, headY - 22)
            p.quadTo(28, headY - 58, -18, headY - 48)
            p.quadTo(-48, headY - 40, -56, headY - 6)
            p.close()
            c.drawPath(p, fill(hcol))
        elif hair in ('bob', 'curly_front'):
            p = skia.Path()
            p.moveTo(-70, headY + 30)
            p.cubicTo(-80, headY - 100, 80, headY - 100, 70, headY + 30)
            p.lineTo(60, headY + 30)
            p.quadTo(58, headY - 20, 40, headY - 26)
            p.lineTo(-40, headY - 26)
            p.quadTo(-58, headY - 20, -60, headY + 30)
            p.close()
            c.drawPath(p, fill(hcol))
        elif hair == 'long':
            p = skia.Path()
            p.moveTo(-72, headY + 60)
            p.cubicTo(-84, headY - 100, 70, headY - 104, 72, headY + 40)
            p.lineTo(62, headY + 10)
            p.quadTo(40, headY - 46, -10, headY - 40)
            p.quadTo(-50, headY - 20, -60, headY + 60)
            p.close()
            c.drawPath(p, fill(hcol))
        elif hair == 'curly':
            for i in range(9):
                a = math.pi + i / 8 * math.pi
                c.drawCircle(math.cos(a) * 58, headY - 18 + math.sin(a) * 58, 26, fill(hcol))

    # -- scarf (hijab)
    sc = po.get('scarf', 0)
    if sc > 0:
        scol2 = sp.get('scarf_col', '#e9e2d3')
        k = e_back(clamp(sc)) if sc < 1 else 1.0
        c.save()
        c.translate(0, headY)
        c.scale(k, k)
        p = skia.Path()
        p.addOval(oval(0, -4, 80, 92))
        p2 = skia.Path()
        p2.moveTo(-78, 10)
        p2.cubicTo(-120, 80, -130, 150, -118, 196)
        p2.quadTo(0, 236, 118, 196)
        p2.cubicTo(130, 150, 120, 80, 78, 10)
        p2.close()
        c.drawPath(p2, fill(scol2, shader=vgrad(0, 230, mul(scol2, 1.05), mul(scol2, 0.86))))
        c.drawPath(p, fill(scol2, shader=rgrad(-20, -30, 120, [mul(scol2, 1.08), mul(scol2, 0.92)])))
        for xx in (-60, 60):
            line(c, (xx * 0.8, 60), (xx * 1.4, 190), stroke(mul(scol2, 0.8), 3, 150))
        if not back:
            c.drawOval(oval(0, 8, 49, 60), fill(skin, shader=rgrad(-10, -10, 70, [mul(skin, 1.06), skin])))
        c.restore()
        if not back:
            draw_face(c, headY + 8, po, hcol, small=True)

    # -- towel
    if 'towel' in po:
        ty = po['towel']
        c.save()
        c.translate(0, ty)
        cols = ['#26b5c4', '#ffffff', '#ff8a3d', '#ffffff']
        for side in (-1, 1):
            x0 = side * (sw - 30)
            for i in range(12):
                y0 = shY - 24 + i * 22
                col = cols[i % 4]
                c.drawRect(skia.Rect.MakeLTRB(x0 - 38 + side * 6 * (i / 12), y0, x0 + 38 + side * 6 * (i / 12), y0 + 23), fill(col))
            # fringe
            for k in range(7):
                xx = x0 - 34 + k * 11
                line(c, (xx, shY - 24 + 12 * 22 + 2), (xx, shY - 24 + 12 * 22 + 16), stroke('#26b5c4', 3))
        # over shoulders
        p = skia.Path()
        p.moveTo(-sw - 6, shY - 8)
        p.quadTo(0, shY - 42, sw + 6, shY - 8)
        p.lineTo(sw - 10, shY + 18)
        p.quadTo(0, shY - 10, -sw + 10, shY + 18)
        p.close()
        c.drawPath(p, fill('#26b5c4'))
        c.restore()


def draw_face(c, hy, po, hcol, small=False):
    ex = po.get('expr', 'smile')
    blink = po.get('blink', 0)
    k = 0.92 if small else 1.0
    ink = fill(INK)
    # cheeks
    c.drawOval(oval(-34 * k, hy + 24 * k, 12, 7), fill('#ff8f8f', 70))
    c.drawOval(oval(34 * k, hy + 24 * k, 12, 7), fill('#ff8f8f', 70))
    ey = hy + 2
    if ex == 'proud' or blink > 0.5:
        for s in (-1, 1):
            c.drawArc(oval(s * 22 * k, ey + 2, 9, 7), 200, 140, False, stroke(INK, 4.5))
    else:
        ry = 9 if ex != 'shock' else 11
        for s in (-1, 1):
            c.drawOval(oval(s * 22 * k, ey, 7, ry), ink)
            c.drawCircle(s * 22 * k + 2, ey - 3, 2.4, fill('#ffffff'))
    # brows
    bu = {'oops': -9, 'shock': -12, 'proud': -3, 'effort': 4}.get(ex, 0)
    for s in (-1, 1):
        tilt = 6 if ex == 'effort' else (-4 if ex == 'oops' else 0)
        line(c, (s * 12 * k, hy - 20 * k + bu + (tilt if ex == 'effort' else 0)),
             (s * 33 * k, hy - 24 * k + bu - (tilt if ex != 'effort' else -tilt * 0)), stroke(hcol if hcol else INK, 5))
    # nose
    c.drawArc(oval(0, hy + 14 * k, 6, 5), 20, 140, False, stroke(mul('#c98e66', 0.8), 3, 150))
    my = hy + 34 * k
    if ex in ('smile', 'proud'):
        c.drawArc(oval(0, my - 6, 16, 10), 20, 140, False, stroke('#8a2f2a', 4.5))
    elif ex in ('grin', 'happy'):
        p = skia.Path(); p.moveTo(-18, my - 6); p.quadTo(0, my - 2, 18, my - 6); p.quadTo(14, my + 16, 0, my + 16); p.quadTo(-14, my + 16, -18, my - 6); p.close()
        c.drawPath(p, fill('#7a2320'))
        c.drawRect(skia.Rect.MakeLTRB(-13, my - 5, 13, my + 1), fill('#ffffff'))
    elif ex in ('oops', 'shock'):
        c.drawOval(oval(0, my + 2, 7, 9 if ex == 'shock' else 6), fill('#7a2320'))
    elif ex == 'effort':
        line(c, (-14, my), (14, my - 2), stroke('#8a2f2a', 4.5))
        c.drawRect(skia.Rect.MakeLTRB(-12, my - 4, 12, my + 3), fill('#ffffff'))
    else:
        line(c, (-12, my), (12, my), stroke('#8a2f2a', 4.5))


# ----------------------------------------------------------------- UI elements
RED, GREEN = '#e5383b', '#22b04b'


def draw_badge(c, kind, cx, cy, r, alpha=255, rot=0.0, morph=0.0):
    """Round stamp like the poster icons. morph 0=x, 1=check (for kind 'x')."""
    c.save()
    c.translate(cx, cy)
    c.rotate(rot)
    c.drawCircle(4, 10, r + 4, fill('#000000', int(alpha * 0.35), blur=r * 0.18))
    col = RED if kind == 'x' else GREEN
    if kind == 'x' and morph > 0:
        a1 = int(alpha * (1 - morph))
        a2 = int(alpha * morph)
    else:
        a1, a2 = alpha, 0
    for kk, aa in (('x', a1), ('v', a2)):
        if aa <= 0:
            continue
        colk = RED if (kk == 'x' and kind == 'x') else GREEN
        if kind == 'v':
            colk = GREEN
        c.drawCircle(0, 0, r, fill('#ffffff', aa))
        c.drawCircle(0, 0, r * 0.86, fill(colk, aa))
        w = r * 0.2
        if (kk == 'x' and kind == 'x'):
            d = r * 0.36
            line(c, (-d, -d), (d, d), stroke('#ffffff', w, aa))
            line(c, (-d, d), (d, -d), stroke('#ffffff', w, aa))
        else:
            p = skia.Path(); p.moveTo(-r * 0.38, r * 0.02); p.lineTo(-r * 0.1, r * 0.3); p.lineTo(r * 0.42, -r * 0.28)
            c.drawPath(p, stroke('#ffffff', w, aa))
    c.restore()


def stamp_anim(t, ts, dur=0.2):
    """returns (scale, alpha, shake) for a stamp landing at ts."""
    if t < ts:
        return None
    u = seg(t, ts, ts + dur)
    sc = lerp(2.3, 1.0, e_in(u)) if u < 1 else 1.0 + 0.06 * math.exp(-(t - ts - dur) * 10) * math.sin((t - ts - dur) * 40)
    al = int(255 * clamp(u * 2.5))
    return sc, al


def shake_at(t, times, amp=10):
    sx = sy = 0.0
    for ts in times:
        dt = t - ts - 0.18
        if 0 <= dt < 0.25:
            k = amp * (1 - dt / 0.25)
            sx += k * math.sin(dt * 90)
            sy += k * math.cos(dt * 77)
    return sx, sy


def draw_card(c, text, icon, cx, cy, t_in, t_out, t, size=56, sub=None):
    if t < t_in or t > t_out + 0.2:
        return
    u = seg(t, t_in, t_in + 0.35)
    v = seg(t, t_out, t_out + 0.18)
    sc = e_back(u) * (1 - 0.15 * v)
    al = int(255 * clamp(u * 3) * (1 - v))
    if al <= 0:
        return
    f = font('InterDisplay-Bold.otf', size)
    tw = f.measureText(text)
    icon_w = 72 if icon else 0
    pad = 36
    wdt = tw + icon_w + pad * 2
    hgt = size * 1.75
    c.save()
    c.translate(cx, cy)
    c.scale(sc, sc)
    c.saveLayerAlpha(None, al)
    r = skia.Rect.MakeLTRB(-wdt / 2, -hgt / 2, wdt / 2, hgt / 2)
    c.drawRRect(skia.RRect.MakeRectXY(r.makeOffset(0, 8), hgt / 2, hgt / 2), fill('#000000', 60, blur=16))
    c.drawRRect(skia.RRect.MakeRectXY(r, hgt / 2, hgt / 2), fill('#ffffff', 246))
    x = -wdt / 2 + pad
    if icon:
        draw_badge(c, icon, x + 26, 0, 27)
        x += icon_w
    c.drawString(text, x, size * 0.36, f, fill('#1c1c1e'))
    c.restore()
    c.restore()


def draw_pin_pill(c, text, x, y, t, t_in, t_out):
    if t < t_in or t > t_out + 0.25:
        return
    u = seg(t, t_in, t_in + 0.35)
    v = seg(t, t_out, t_out + 0.25)
    al = int(255 * clamp(u * 2) * (1 - v))
    f = font('Inter-SemiBold.otf', 36)
    tw = f.measureText(text)
    hgt = 70
    wdt = tw + 96
    c.save()
    c.translate(x + (1 - e_out(u)) * -40, y)
    c.saveLayerAlpha(None, al)
    r = skia.Rect.MakeLTRB(0, 0, wdt, hgt)
    c.drawRRect(skia.RRect.MakeRectXY(r.makeOffset(0, 5), 35, 35), fill('#000000', 50, blur=10))
    c.drawRRect(skia.RRect.MakeRectXY(r, 35, 35), fill('#ffffff', 250))
    # pin
    px, py = 42, 33
    p = skia.Path()
    p.moveTo(px, py + 20)
    p.cubicTo(px - 6, py + 10, px - 16, py + 2, px - 16, py - 6)
    p.cubicTo(px - 16, py - 16, px - 8, py - 22, px, py - 22)
    p.cubicTo(px + 8, py - 22, px + 16, py - 16, px + 16, py - 6)
    p.cubicTo(px + 16, py + 2, px + 6, py + 10, px, py + 20)
    p.close()
    c.drawPath(p, fill('#ff3b30'))
    c.drawCircle(px, py - 6, 6, fill('#ffffff'))
    c.drawString(text, 72, 47, f, fill('#1c1c1e'))
    c.restore()
    c.restore()


def wrap(text, f, maxw):
    words, lines, cur = text.split(' '), [], ''
    for w_ in words:
        cand = (cur + ' ' + w_).strip()
        if f.measureText(cand) <= maxw:
            cur = cand
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def draw_bubble(c, text, x, y, t, t_in, maxw=760, outgoing=False, alpha_mul=1.0):
    if t < t_in:
        return 0
    u = seg(t, t_in, t_in + 0.3)
    al = int(255 * clamp(u * 2) * alpha_mul)
    if al <= 0:
        return 0
    f = font('Inter-Medium.otf', 40)
    lines = wrap(text, f, maxw - 64)
    lh = 52
    wdt = max(f.measureText(l) for l in lines) + 64
    hgt = lh * len(lines) + 40
    sc = e_back(u, 2.2)
    bx = x if not outgoing else x - wdt
    c.save()
    ox = bx if not outgoing else bx + wdt
    c.translate(ox, y + hgt)
    c.scale(sc, sc)
    c.translate(-ox, -(y + hgt))
    c.saveLayerAlpha(None, al)
    r = skia.Rect.MakeLTRB(bx, y, bx + wdt, y + hgt)
    c.drawRRect(skia.RRect.MakeRectXY(r.makeOffset(0, 6), 30, 30), fill('#000000', 60, blur=12))
    col = '#ffffff' if not outgoing else '#dcf8c6'
    c.drawRRect(skia.RRect.MakeRectXY(r, 30, 30), fill(col))
    # tail
    p = skia.Path()
    if not outgoing:
        p.moveTo(bx + 6, y + hgt - 30); p.lineTo(bx - 12, y + hgt + 2); p.lineTo(bx + 34, y + hgt - 4); p.close()
    else:
        p.moveTo(bx + wdt - 6, y + hgt - 30); p.lineTo(bx + wdt + 12, y + hgt + 2); p.lineTo(bx + wdt - 34, y + hgt - 4); p.close()
    c.drawPath(p, fill(col))
    for i, l in enumerate(lines):
        c.drawString(l, bx + 32, y + 20 + lh * (i + 1) - 14, f, fill('#1c1c1e'))
    c.restore()
    c.restore()
    return hgt


# ----------------------------------------------------------------- background
def draw_flower(c, cx, cy, size, squash=0.33, a=110):
    c.save()
    c.translate(cx, cy)
    c.scale(1, squash)
    for i in range(10):
        ang = i * 36
        c.save()
        c.rotate(ang)
        p = skia.Path()
        p.moveTo(0, -size * 0.18)
        p.cubicTo(size * 0.22, -size * 0.45, size * 0.12, -size * 0.85, 0, -size)
        p.cubicTo(-size * 0.12, -size * 0.85, -size * 0.22, -size * 0.45, 0, -size * 0.18)
        c.drawPath(p, fill('#c9a24f' if i % 2 == 0 else '#7fa36b', a))
        c.restore()
    for i in range(5):
        c.save(); c.rotate(i * 72 + 18)
        c.drawOval(oval(0, -size * 0.42, size * 0.1, size * 0.22), fill('#b8534a', a))
        c.restore()
    c.drawCircle(0, 0, size * 0.16, fill('#d9b45e', a + 30))
    c.restore()


def build_mosque_layer():
    s = skia.Surface(W + 200, H)
    c = s.getCanvas()
    c.clear(skia.ColorTRANSPARENT)
    c.translate(100, 0)
    white0, white1 = '#fbf7f1', '#e4d8c8'
    gold = '#d4a94c'
    G = 1185  # ground line

    def dome(cx, base, wdt, hgt, fin=True):
        p = skia.Path()
        p.moveTo(cx - wdt / 2, base)
        p.cubicTo(cx - wdt * 0.56, base - hgt * 0.55, cx - wdt * 0.32, base - hgt * 0.9, cx, base - hgt)
        p.cubicTo(cx + wdt * 0.32, base - hgt * 0.9, cx + wdt * 0.56, base - hgt * 0.55, cx + wdt / 2, base)
        p.close()
        c.drawPath(p, fill(white0, shader=hgrad(cx - wdt / 2, cx + wdt / 2, '#fffdf9', '#dccdb8')))
        c.drawRect(skia.Rect.MakeLTRB(cx - wdt / 2 - 4, base - 4, cx + wdt / 2 + 4, base + 6), fill(gold, 200))
        if fin:
            fh = hgt * 0.42
            line(c, (cx, base - hgt), (cx, base - hgt - fh), stroke(gold, max(3, wdt * 0.018)))
            c.drawCircle(cx, base - hgt - fh * 0.35, max(4, wdt * 0.03), fill(gold))
            c.drawCircle(cx, base - hgt - fh * 0.62, max(3, wdt * 0.022), fill(gold))
            # crescent
            r = max(6, wdt * 0.05)
            pc = skia.Path(); pc.addCircle(cx, base - hgt - fh - r * 0.4, r)
            pc2 = skia.Path(); pc2.addCircle(cx + r * 0.45, base - hgt - fh - r * 0.75, r * 0.85)
            cres = skia.Op(pc, pc2, skia.PathOp.kDifference_PathOp)
            c.drawPath(cres, fill(gold))

    def arch_row(x0, x1, ytop, ybot, aw, gap, col0='#e7c98f', col1='#b99566'):
        x = x0
        while x + aw <= x1:
            p = skia.Path()
            p.moveTo(x, ybot)
            p.lineTo(x, ytop + aw * 0.75)
            p.quadTo(x, ytop + aw * 0.2, x + aw / 2, ytop)
            p.quadTo(x + aw, ytop + aw * 0.2, x + aw, ytop + aw * 0.75)
            p.lineTo(x + aw, ybot)
            p.close()
            c.drawPath(p, fill(col0, shader=vgrad(ytop, ybot, col0, col1)))
            x += aw + gap

    def minaret(cx, top, w):
        c.drawRect(skia.Rect.MakeLTRB(cx - w / 2, top + 70, cx + w / 2, G), fill(white0, shader=hgrad(cx - w / 2, cx + w / 2, '#fffdf8', '#d9cab5')))
        for by in (top + 330, top + 200, top + 90):
            c.drawRect(skia.Rect.MakeLTRB(cx - w * 0.85, by, cx + w * 0.85, by + 16), fill('#f3ece1'))
            c.drawRect(skia.Rect.MakeLTRB(cx - w * 0.85, by + 16, cx + w * 0.85, by + 20), fill(gold))
        for by in range(int(top + 380), G - 40, 120):
            c.drawRect(skia.Rect.MakeLTRB(cx - w / 2, by, cx + w / 2, by + 4), fill(gold, 150))
        dome(cx, top + 70, w * 1.05, 62)

    # minarets (edges)
    minaret(40, 470, 46)
    minaret(1040, 470, 46)
    # prayer hall block
    c.drawRect(skia.Rect.MakeLTRB(170, 905, 910, 1060), fill(white0, shader=vgrad(905, 1060, '#fbf6ee', '#e6dacb')))
    arch_row(196, 900, 958, 1050, 54, 22)
    # side + corner domes
    dome(140, 1000, 120, 78)
    dome(940, 1000, 120, 78)
    dome(300, 915, 175, 112)
    dome(780, 915, 175, 112)
    # main drum + dome
    c.drawRect(skia.Rect.MakeLTRB(395, 840, 685, 915), fill(white0, shader=hgrad(395, 685, '#fffcf6', '#ddd0bd')))
    arch_row(412, 680, 858, 905, 26, 14, '#d8b77a', '#a88655')
    dome(540, 845, 330, 250)
    # arcade wall front
    c.drawRect(skia.Rect.MakeLTRB(-100, 1050, W + 100, G), fill(white0, shader=vgrad(1050, G, '#fbf7f0', '#e9dece')))
    c.drawRect(skia.Rect.MakeLTRB(-100, 1046, W + 100, 1054), fill(gold, 210))
    arch_row(-90, W + 100, 1078, G, 62, 20)
    # small domes on arcade
    for x in range(-40, W + 100, 164):
        dome(x + 40, 1048, 58, 40, fin=True)
    # columns highlights
    return s.makeImageSnapshot()


def build_floor_layer():
    s = skia.Surface(W + 200, H)
    c = s.getCanvas()
    c.clear(skia.ColorTRANSPARENT)
    c.translate(100, 0)
    G = 1185
    c.drawRect(skia.Rect.MakeLTRB(-100, G, W + 100, H), fill('#efe7da', shader=vgrad(G, H, '#f4ede2', '#ddd0bc')))
    # reflection of arcade glow
    c.drawRect(skia.Rect.MakeLTRB(-100, G, W + 100, G + 60), fill('#e3c79a', 70, blur=14))
    # perspective joints
    vx, vy = 540, 980
    for k in range(-14, 15):
        x_b = 540 + k * 170
        line(c, (lerp(vx, x_b, (G - vy) / (H - vy)), G), (x_b, H), stroke('#cdbfa9', 2, 110))
    y = G
    step = 18
    while y < H:
        line(c, (-100, y), (W + 100, y), stroke('#cdbfa9', 2, 90))
        step *= 1.32
        y += step
    draw_flower(c, 150, 1300, 120, 0.3)
    draw_flower(c, 930, 1270, 95, 0.3)
    draw_flower(c, 540, 1420, 170, 0.3, 90)
    draw_flower(c, 60, 1660, 230, 0.32, 80)
    draw_flower(c, 1030, 1640, 230, 0.32, 80)
    return s.makeImageSnapshot()


class Stage:
    def __init__(self, assets):
        self.mosque = build_mosque_layer()
        self.floor = build_floor_layer()
        self.assets = assets
        self.wm = skia.Image.open(os.path.join(assets, '5136af09-a19e-4405-baeb-fffbe425d233.png'))
        self.emblem = skia.Image.open(os.path.join(assets, 'f641d275-0483-467c-869e-2c0a60115afc.png'))
        self.avatar = self._avatar(os.path.join(assets, 'd3e3fbb4-441b-43f8-b546-91833903c452.jpg'))

    def _avatar(self, path):
        from PIL import Image, ImageDraw
        im = Image.open(path).convert('RGB')
        cx, cy, r = 214, 196, 176
        im = im.crop((cx - r, cy - r, cx + r, cy + r)).resize((512, 512), Image.LANCZOS)
        mask = Image.new('L', (512 * 4, 512 * 4), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 512 * 4 - 1, 512 * 4 - 1), fill=255)
        mask = mask.resize((512, 512), Image.LANCZOS)
        im = im.convert('RGBA')
        im.putalpha(mask)
        arr = np.array(im)
        return skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType)


def sun_state(t):
    """sun position: normally right of the dome; slides behind the chiffon girl in scene 4."""
    base = (820, 1010)
    behind = (560, 1180)
    a, b = LS('L4') - 0.1, LS('L4') + 0.9
    e1, e2 = BOUND['L5'], BOUND['L5'] + 0.6
    if t < a or t > e2:
        return base, 0.0
    u = e_io(seg(t, a, b)) * (1 - e_io(seg(t, e1, e2)))
    return (lerp(base[0], behind[0], u), lerp(base[1], behind[1], u)), u


def draw_background(c, st, t):
    # sky
    c.drawRect(skia.Rect.MakeLTRB(-100, 0, W + 100, 1200), fill('#9fbad6', shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, 0), skia.Point(0, 1200)], [hexc('#8fb0d4'), hexc('#c9c6cf'), hexc('#f3d2a6'), hexc('#f8dfb8')], [0, 0.45, 0.8, 1.0])))
    (sx, sy), k = sun_state(t)
    c.drawCircle(sx, sy, 520, fill('#ffe2a8', shader=rgrad(sx, sy, 520, [skia.ColorSetARGB(200, 255, 231, 170), skia.ColorSetARGB(0, 255, 220, 160)])))
    if k < 0.5:
        c.drawCircle(sx, sy, 70, fill('#fff4d6', int(255 * (1 - k * 2))))
    sm = skia.SamplingOptions(skia.FilterMode.kLinear)
    c.drawImage(st.mosque, -100, 0, sm)
    c.drawImage(st.floor, -100, 0, sm)


def draw_sun_flare(c, t):
    (sx, sy), k = sun_state(t)
    if k <= 0.01:
        return
    a = k
    c.drawCircle(sx, sy - 120, 430, fill('#ffffff', shader=rgrad(sx, sy - 120, 430, [skia.ColorSetARGB(int(150 * a), 255, 240, 200), skia.ColorSetARGB(int(60 * a), 255, 220, 160), skia.ColorSetARGB(0, 255, 210, 150)], [0, 0.45, 1])))


# ----------------------------------------------------------------- characters
CH = {
    'skirt': dict(fem=True, skin=SKIN['light'], hair='bob', hair_col='#4a2c1d', top='tee', top_col='#1f6b4a', sleeve='short',
                  bottom='skirt', bottom_col='#3f6fa6', shoe='#1e1e1e'),
    'socks': dict(skin=SKIN['tan'], hair='short_m', hair_col='#2a1d16', top='tee', top_col='#2f6bd1', print='stripe', sleeve='short',
                  bottom='shorts', bottom_col='#6b4a35', shoe='#5c4a6e'),
    'tank': dict(skin=SKIN['olive'], hair='short_m', hair_col='#1f1712', top='tank', top_col='#2f8a3f', print='beach', sleeve='none',
                 bottom='pants', bottom_col='#22365e', shoe='#3a6a72'),
    'chiffon': dict(fem=True, skin=SKIN['light'], hair='long', hair_col='#b9874f', sleeve='long',
                    dress=dict(col='#e7b9c9', loose=True), shoe='#c99a6a'),
    'leggings': dict(fem=True, skin=SKIN['deep'], hair='curly', hair_col='#1d1410', top='crop', top_col='#c2338f', sleeve='short',
                     bottom='leggings', bottom_col='#1f1f24', shoe='#f2f2f2'),
    'ripped': dict(skin=SKIN['light'], hair='short_m', hair_col='#6a4a2a', top='tee', top_col='#8d939b', sleeve='short',
                   bottom='jeans_ripped', bottom_col='#7ea6cf', shoe='#7a3e2a'),
    'scarf': dict(fem=True, skin=SKIN['tan'], hair='long', hair_col='#2b1a12', sleeve='long', scarf_col='#8e3b7e',
                  dress=dict(col='#1f5d63', loose=True, belt=False), bag=True, shoe='#2a2a2a'),
    'okW': dict(fem=True, skin=SKIN['light'], hair='long', hair_col='#3a2a22', sleeve='long', scarf_col='#f2efe8',
                dress=dict(col='#a7784f', loose=True, belt=True), shoe='#3b2a20'),
    'okM': dict(skin=SKIN['olive'], hair='short_m', hair_col='#1d1510', top='tee', top_col='#c0623d', sleeve='short',
                bottom='pants', bottom_col='#d7c6a3', shoe='#5a3a26'),
}

FEET_Y = 1795
CX = 540


def slide_x(t, name):
    """horizontal offset for scene `name` given slide-in / slide-out at boundaries."""
    i = ORDER.index(name)
    x = 0.0
    if i > 0:
        b = BOUND[name]
        u = seg(t, b, b + SLIDE + 0.08)
        x += (1 - e_out(u)) * 1250
    if i + 1 < len(ORDER) and ORDER[i + 1] != 'L10':
        b = BOUND[ORDER[i + 1]]
        u = seg(t, b, b + SLIDE)
        x -= e_in(u) * 1250
    return x


def walk_bob(t, a, b):
    if t < a or t > b:
        return 0
    return -abs(math.sin((t - a) * 9)) * 14


def blink_at(t, seed):
    ph = (t * 0.9 + seed) % 3.1
    return 1.0 if ph < 0.12 else 0.0


def place(c, x, scale=1.0, y=FEET_Y):
    c.translate(CX + x, y)
    c.scale(scale, scale)


def scene_skirt(c, t, x):
    sp = CH['skirt']
    s0, e0 = LS('L1'), LE('L1')
    # pulling cycles
    snap_t = e0 - 0.55
    if t < snap_t:
        u1 = seg(t, 0.0, 0.9)
        u2 = seg(t, 1.25, snap_t - 0.1)
        pull = 0.55 * e_io(u1) - 0.15 * e_io(seg(t, 0.9, 1.25)) + 0.6 * e_io(u2)
        pull = clamp(pull, 0, 1)
        shake = math.sin(t * 50) * 3 * (pull > 0.5)
    else:
        pull = 1 - spring(seg(t, snap_t, snap_t + 0.7) * 0.7, 2.4, 5)
        shake = 0
    hem = lerp(-372, -105, pull)
    crouch = 30 * pull
    po = dict(hem_y=hem, crouch=crouch, expr='effort' if pull > 0.3 and t < snap_t else ('oops' if t >= snap_t else 'smile'),
              wL=(-62 + shake, hem + 4), wR=(62 - shake, hem + 4), blink=blink_at(t, 0.3))
    if t >= snap_t:
        po['wL'] = (-150, -470)
        po['wR'] = (150, -470)
        po['expr'] = 'oops'
    c.save(); place(c, x); draw_char(c, sp, po); c.restore()
    return [(t_stamp('L1'), x + 230, 1080)]


def t_stamp(n):
    return LE(n) - 0.12


def scene_socks(c, t, x):
    sp = CH['socks']
    s0 = LS('L2')
    u = e_out(seg(t, s0 + 0.15, s0 + 0.95))
    sock = lerp(-70, -330, u)
    po = dict(sock_top=sock, shorts_y=-300, expr='proud' if u > 0.95 else 'smile', blink=blink_at(t, 1.1))
    # hands: on hips -> ta-da
    tada = e_back(seg(t, s0 + 1.0, s0 + 1.35))
    po['wL'] = (lerp(-150, -300, tada), lerp(-520, -640, tada))
    po['wR'] = (lerp(150, 300, tada), lerp(-520, -640, tada))
    c.save(); place(c, x); draw_char(c, sp, po); c.restore()
    return [(t_stamp('L2'), x + 240, 1060)]


def scene_tank(c, t, x):
    sp = CH['tank']
    s0 = LS('L3')
    u = seg(t, s0 - 0.05, s0 + 0.45)
    drop = -900 * (1 - e_in(u)) if u < 1 else -18 * math.exp(-(t - s0 - 0.45) * 8) * math.sin((t - s0 - 0.45) * 30)
    tada = e_back(seg(t, s0 + 0.55, s0 + 0.9))
    po = dict(towel=drop, expr='grin' if tada > 0.5 else 'smile', blink=blink_at(t, 2.0))
    po['wL'] = (lerp(-146, -330, tada), lerp(-492, -800, tada))
    po['wR'] = (lerp(146, 330, tada), lerp(-492, -800, tada))
    c.save(); place(c, x); draw_char(c, sp, po); c.restore()
    return [(t_stamp('L3'), x + 250, 1110)]


def scene_chiffon(c, t, x):
    sp = CH['chiffon']
    (_, _), k = sun_state(t)
    po = dict(dress_alpha=lerp(1.0, 0.42, k), backlit=k > 0.25, expr='smile', blink=blink_at(t, 0.7))
    sway = math.sin(t * 2.2) * 8
    po['wL'] = (-128 + sway, -500)
    po['wR'] = (128 + sway, -500)
    c.save(); place(c, x); draw_char(c, sp, po); c.restore()
    draw_sun_flare(c, t)
    return [(t_stamp('L4'), x + 240, 1100)]


def scene_leggings(c, t, x):
    sp = CH['leggings']
    s0 = LS('L5')
    sway = math.sin((t - s0) * 5) * 10
    pose = e_back(seg(t, s0 - 0.1, s0 + 0.3))
    po = dict(expr='proud', blink=0, bob=0)
    po['wL'] = (lerp(-140, -100, pose), lerp(-490, -540, pose))  # hand on hip
    po['wR'] = (lerp(140, 70, pose), lerp(-490, -1000, pose))    # hand behind head
    po['ankL'] = (-60 + sway * 0.3, -34)
    po['ankR'] = (70, -34)
    c.save(); place(c, x + sway); draw_char(c, sp, po); c.restore()
    return [(t_stamp('L5'), x + 240, 1090)]


def scene_ripped(c, t, x):
    sp = CH['ripped']
    s0 = LS('L6')
    cov = e_out(seg(t, s0 + 0.2, s0 + 0.6))
    po = dict(crouch=40 * cov, expr='oops' if cov > 0.5 else 'smile', blink=blink_at(t, 0.2))
    po['wL'] = (lerp(-150, -62, cov), lerp(-490, -390, cov))
    po['wR'] = (lerp(150, 62, cov), lerp(-490, -390, cov))
    c.save(); place(c, x); draw_char(c, sp, po); c.restore()
    return [(t_stamp('L6'), x + 240, 1080)]


def scene_scarf(c, t, x):
    sp = CH['scarf']
    sa, ea = LS('L7a'), LE('L7a')
    sb = LS('L7b')
    tx = t_stamp('L7a')
    reach = e_io(seg(t, ea + 0.0, ea + 0.25))
    lift = e_io(seg(t, ea + 0.25, sb + 0.05))
    on = seg(t, sb - 0.02, sb + 0.25)
    po = dict(expr='oops' if tx <= t < sb else ('happy' if t >= sb else 'smile'), blink=blink_at(t, 1.7))
    bag = (CH and (100 + 30, -510))
    po['wL'] = (-128, -495)
    wr = (128, -495)
    if reach > 0:
        wr = (lerp(128, 150, reach), lerp(-495, -540, reach))
    if lift > 0:
        wr = (lerp(150, 70, lift), lerp(-540, -960, lift))
    if on > 0:
        wr = (lerp(70, 128, e_out(on)), lerp(-960, -495, e_out(on)))
    po['wR'] = wr
    if reach > 0.6 and on <= 0:
        po['held'] = (wr[0] + 10, wr[1] - 10, sp['scarf_col'])
    if on > 0:
        po['scarf'] = on
        po['scarf_on'] = on > 0.3
    c.save(); place(c, x); draw_char(c, sp, po); c.restore()
    if 0 < on < 1:
        sparkle(c, CX + x, FEET_Y - 930, on)
    return [(tx, x + 245, 1090, 'x', sb + 0.05)]


def sparkle(c, cx, cy, u):
    for i in range(9):
        a = i / 9 * 2 * math.pi + 0.3
        r = 80 + 120 * e_out(u)
        al = int(255 * (1 - u))
        px, py = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.9
        s = 14 * (1 - u) + 4
        p = skia.Path()
        p.moveTo(px, py - s); p.quadTo(px, py, px + s, py); p.quadTo(px, py, px, py + s); p.quadTo(px, py, px - s, py); p.quadTo(px, py, px, py - s)
        c.drawPath(p, fill('#ffe58a', al))


def scene_ok(c, t, x):
    s0, e0 = LS('L8'), LE('L8')
    walk0 = e0 + 0.05
    u = e_io(seg(t, walk0, walk0 + 1.5))
    back = t >= walk0 + 0.05
    sc = lerp(0.9, 0.42, u)
    yy = lerp(FEET_Y, 1330, u)
    bob = walk_bob(t, walk0, walk0 + 1.5)
    for who, dx in (('okW', -215), ('okM', 215)):
        sp = CH[who]
        po = dict(expr='smile', blink=blink_at(t, 0.5 if who == 'okW' else 1.9), back=back, bob=bob)
        if who == 'okW':
            po['scarf'] = 1
            po['scarf_on'] = True
        if back:
            sw_ = math.sin((t - walk0) * 9) * 30
            po['wL'] = (-140, -495 + sw_)
            po['wR'] = (140, -495 - sw_)
            po['ankL'] = (-50, -34 - max(0, sw_))
            po['ankR'] = (50, -34 - max(0, -sw_))
        c.save(); place(c, x + dx * lerp(1, 0.55, u), sc, yy); draw_char(c, sp, po); c.restore()
    return [(s0 + 0.35, x - 215 + 150, 1180, 'v_small'), (s0 + 0.75, x + 215 + 150, 1170, 'v_small')]


SCENES = [('L1', scene_skirt), ('L2', scene_socks), ('L3', scene_tank), ('L4', scene_chiffon), ('L5', scene_leggings),
          ('L6', scene_ripped), ('L7a', scene_scarf), ('L8', scene_ok)]

CARDS = [  # text, icon, line-name
    ('Юбка — до щиколотки', 'x', 'L1'),
    ('Шорты — нельзя', 'x', 'L2'),
    ('Без рукавов — нельзя', 'x', 'L3'),
    ('Длинное, но прозрачное', 'x', 'L4'),
    ('Обтягивающее — нельзя', 'x', 'L5'),
    ('Рваное — нельзя', 'x', 'L6'),
    ('Платок — на голове', 'v', 'L7a'),
]


def scene_window(name):
    i = ORDER.index(name)
    a = BOUND[name] if i > 0 else -1
    nxt = ORDER[i + 1] if i + 1 < len(ORDER) else None
    b = (BOUND[nxt] + SLIDE + 0.05) if nxt and nxt != 'L10' else TOTAL + 1
    return a, b


# ----------------------------------------------------------------- frame
def render_world(c, st, t):
    """background + characters + stamps (camera applied)."""
    stamps_all = []
    for name, fn in SCENES:
        a, b = scene_window(name)
        if a <= t <= b:
            x = slide_x(t, name)
            stamps = fn(c, t, x)
            stamps_all.append((name, x, stamps))
    return stamps_all


def draw_stamps(c, t, stamps_all):
    for name, x, stamps in stamps_all:
        for s in stamps:
            ts, sx, sy = s[0], s[1], s[2]
            kind = s[3] if len(s) > 3 else 'x'
            r = st_r = 118
            if kind == 'v_small':
                r = 78
                kind = 'v'
            an = stamp_anim(t, ts)
            if not an:
                continue
            sc, al = an
            morph = 0.0
            if len(s) > 4:
                morph = e_io(seg(t, s[4], s[4] + 0.2))
            draw_badge(c, kind, CX + sx, sy, r * sc, al, rot=-12, morph=morph)


def stamp_times():
    out = []
    for n in ('L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7a'):
        out.append(t_stamp(n))
    return out


def card_window(n):
    t_in = LS(n) - 0.05
    i = ORDER.index(n)
    nxt = ORDER[i + 1]
    t_out = BOUND[nxt] - 0.02
    return t_in, t_out


def render_frame(st, t, surf):
    c = surf.getCanvas()
    c.clear(hexc('#f4e6cf'))
    # camera: slow push-in + stamp shake
    zoom = 1.0 + 0.045 * clamp(t / TOTAL)
    shx, shy = shake_at(t, stamp_times(), 9)
    c.save()
    c.translate(W / 2 + shx, 1150 + shy)
    c.scale(zoom, zoom)
    c.translate(-W / 2, -1150)
    draw_background(c, st, t)
    stamps_all = render_world(c, st, t)
    draw_stamps(c, t, stamps_all)
    c.restore()

    # warm grade + vignette
    c.drawRect(skia.Rect.MakeWH(W, H), fill('#000000', shader=rgrad(W / 2, H * 0.48, 1250, [skia.ColorSetARGB(0, 0, 0, 0), skia.ColorSetARGB(0, 0, 0, 0), skia.ColorSetARGB(70, 30, 15, 0)], [0, 0.55, 1])))

    # UI: location pill + cards
    draw_pin_pill(c, 'Мечеть шейха Зайда, Абу-Даби', 40, 128, t, 0.15, LE('L1') - 0.2)
    for text, icon, n in CARDS:
        a, b = card_window(n)
        if n == 'L7a':
            b = BOUND['L8'] - 0.02
            icon = 'x' if t < LS('L7b') else 'v'
        draw_card(c, text, icon, W / 2, 330 if n != 'L1' else 330, a, b, t)
    # final rules (two cards)
    s8 = LS('L8')
    draw_card(c, 'Свободно и до щиколоток', 'v', W / 2, 330, s8 - 0.05, CTA_T, t, size=52)
    draw_card(c, 'Руки закрыты до кистей', 'v', W / 2, 455, s8 + 1.6, CTA_T, t, size=52)
    draw_card(c, 'Мужчинам: брюки + футболка', 'v', W / 2, 580, s8 + 3.15, CTA_T, t, size=52)

    # CTA
    if t >= CTA_T:
        img = surf.makeImageSnapshot()
        u = seg(t, CTA_T, CTA_T + 0.45)
        c.clear(hexc('#000000'))
        p = skia.Paint(ImageFilter=skia.ImageFilters.Blur(18 * u + 0.01, 18 * u + 0.01))
        c.drawImage(img, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear), p)
        c.drawRect(skia.Rect.MakeWH(W, H), fill('#0b1020', int(115 * u)))
        draw_cta(c, st, t)

    # watermark (fades out under the big emblem)
    wa = 1.0 - seg(t, CTA_T, CTA_T + 0.35)
    if wa > 0:
        p = skia.Paint()
        p.setAlphaf(wa)
        c.drawImage(st.wm, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear), p)


def draw_cta(c, st, t):
    t0 = CTA_T
    sm = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    end0 = TOTAL - 1.05
    fin = e_io(seg(t, end0, end0 + 0.55))
    fade_ui = 1 - e_io(seg(t, end0 - 0.4, end0 - 0.05))
    # emblem
    ua = seg(t, t0 + 0.1, t0 + 0.55)
    ew = lerp(540, 706, fin)
    eh = ew * st.emblem.height() / st.emblem.width()
    ey = lerp(120, 140, fin)
    p = skia.Paint(); p.setAlphaf(ua)
    c.drawImageRect(st.emblem, skia.Rect.MakeXYWH((W - ew) / 2, ey, ew, eh), sm, p)
    # avatar
    ub = seg(t, t0 + 0.25, t0 + 0.65)
    fade = fade_ui
    if ub > 0 and fade > 0:
        r = 134 * e_back(ub)
        cx, cy = W / 2, 120 + 132 + 40 + 134
        c.saveLayerAlpha(None, int(255 * clamp(ub * 2) * fade))
        c.drawCircle(cx, cy + 8, r + 8, fill('#000000', 90, blur=14))
        c.drawCircle(cx, cy, r + 8, fill('#ffffff'))
        c.drawImageRect(st.avatar, skia.Rect.MakeXYWH(cx - r, cy - r, 2 * r, 2 * r), sm, skia.Paint(AntiAlias=True))
        c.restore()
    # bubbles
    s10 = LS('L10')
    yb = 760
    h1 = draw_bubble(c, 'Кстати, билеты на смотровые площадки, в аквапарки, на сафари и экскурсии — тоже у меня', 90, yb, t, s10 + 0.15, alpha_mul=fade)
    if h1:
        draw_bubble(c, 'Пишите — подберу и пришлю цены', 90, yb + h1 + 26, t, s10 + 2.0, alpha_mul=fade)
    # input pill
    ui = seg(t, t0 + 0.3, t0 + 0.7) * fade
    if ui > 0:
        c.saveLayerAlpha(None, int(255 * ui))
        r = skia.Rect.MakeLTRB(70, 1420, W - 70, 1510)
        c.drawRRect(skia.RRect.MakeRectXY(r, 45, 45), fill('#ffffff', 240))
        c.drawString('Сообщение', 120, 1478, font('Inter-Medium.otf', 38), fill('#8e8e93'))
        c.drawCircle(W - 118, 1465, 34, fill('#25d366'))
        pth = skia.Path(); pth.moveTo(W - 130, 1447); pth.lineTo(W - 100, 1465); pth.lineTo(W - 130, 1483); pth.close()
        c.drawPath(pth, fill('#ffffff'))
        c.restore()


# ----------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--assets', default='')
    ap.add_argument('--stills', default='')
    ap.add_argument('--outdir', default='.')
    ap.add_argument('--out', default='')
    ap.add_argument('--from', dest='f0', type=int, default=0)
    ap.add_argument('--to', dest='f1', type=int, default=-1)
    ap.add_argument('--timeline', action='store_true')
    a = ap.parse_args()
    if a.timeline:
        print(json.dumps({'total': TOTAL, 'lines': TL, 'bound': BOUND, 'cta': CTA_T,
                          'stamps': {n: t_stamp(n) for n in ('L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7a')}}, indent=1))
        return
    st = Stage(a.assets)
    surf = skia.Surface(W, H)
    if a.stills:
        for ts in a.stills.split(','):
            t = float(ts)
            render_frame(st, t, surf)
            arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
            from PIL import Image
            Image.fromarray(arr).convert('RGB').save(os.path.join(a.outdir, f'still_{t:05.2f}.png'))
        return
    nfr = int(math.ceil(TOTAL * FPS))
    f1 = nfr if a.f1 < 0 else min(a.f1, nfr)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', a.out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(a.f0, f1):
        render_frame(st, i / FPS, surf)
        arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
        pr.stdin.write(arr.tobytes())
    pr.stdin.close()
    pr.wait()


if __name__ == '__main__':
    main()
