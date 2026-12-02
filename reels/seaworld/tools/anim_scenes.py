"""Code-made animatic scenes for «Пингвин идёт на работу» (no AI generation): the penguin cut-outs from the character sheet
composited into photos. Usage: anim_scenes.py <scene> <out.mp4>   scenes: mirror, entrance, wave"""
import sys, math, subprocess, numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageEnhance, ImageChops
W, H, FPS = 1080, 1920, 30
A = 'anim/'
ease = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x)
prog = lambda t, a, b: max(0., min(1., (t - a) / (b - a)))
def cover(im, w=W, h=H):
    r = max(w / im.width, h / im.height); im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    return im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width - w) // 2 + w, (im.height - h) // 2 + h))
def push(im, z, cx=.5, cy=.5):
    """static-quality zoom: crop a float box from a 2x upscaled image (sub-pixel via affine) → no jitter"""
    w, h = im.size; cw, ch = w / z, h / z; x0 = cx * w - cw / 2; y0 = cy * h - ch / 2
    return im.transform((W, H), Image.AFFINE, (cw / W, 0, x0, 0, ch / H, y0), resample=Image.BICUBIC)
def tint(im, r, g, b, bright=1.):
    a = np.asarray(im).astype(float); a[..., 0] *= r * bright; a[..., 1] *= g * bright; a[..., 2] *= b * bright
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA')
def shadow(size, w, h, alpha=110, blur=18):
    s = Image.new('RGBA', size); ImageDraw.Draw(s).ellipse((0, 0, w, h), fill=(0, 0, 0, alpha)); return s.filter(ImageFilter.GaussianBlur(blur))
def rgba(im): return im if im.mode == 'RGBA' else im.convert('RGBA')

def mirror(t):
    # warm morning bathroom: tiled wall, round-corner mirror, the penguin's reflection; tiny head tilt and a glint on the lenses
    bg = BG_M.copy()
    f = Image.new('RGBA', (W, H)); m = (110, 250, 970, 1500)
    ref = BG_M.filter(ImageFilter.GaussianBlur(10)).crop(m).convert('RGBA'); ref = tint(ref, 1.0, 1.0, 1.02, .92)
    ang = 2.5 * math.sin(t * 1.9) * (1 - ease(prog(t, 2.2, 2.7))) + 5 * ease(prog(t, 1.1, 1.6)) * (1 - ease(prog(t, 2.2, 2.7)))
    P = FRONT.rotate(ang, resample=Image.BICUBIC, center=(FRONT.width / 2, FRONT.height * .55))
    gx = (m[2] - m[0]) // 2 - P.width // 2; gy = 130 - int(14 * ease(prog(t, 2.25, 2.55)) * math.sin(math.pi * prog(t, 2.25, 2.75)))
    ref.alpha_composite(P, (gx, gy))
    # glint across the lenses
    g = prog(t, 1.55, 2.0)
    if 0 < g < 1:
        gl = Image.new('L', P.size); d = ImageDraw.Draw(gl); s = FS
        for (x0, x1) in ((170, 255), (285, 375)): d.rectangle((x0 * s, 65 * s, x1 * s, 125 * s), fill=255)
        band = Image.new('L', P.size); bd = ImageDraw.Draw(band); bx = (150 + 260 * g) * s
        bd.polygon([(bx, 40 * s), (bx + 40 * s, 40 * s), (bx - 20 * s, 150 * s), (bx - 60 * s, 150 * s)], fill=255)
        band = ImageChops.multiply(band.filter(ImageFilter.GaussianBlur(22)), gl.filter(ImageFilter.GaussianBlur(4))).point(lambda v: v * .6).rotate(ang, center=(FRONT.width / 2, FRONT.height * .55))
        ref.alpha_composite(Image.merge('RGBA', [Image.new('L', P.size, 255)] * 3 + [band]), (gx, gy))
    mk = Image.new('L', ref.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, ref.width - 1, ref.height - 1), 46, fill=255)
    frame = Image.new('RGBA', (W, H)); fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle((m[0] - 16, m[1] - 16, m[2] + 16, m[3] + 16), 60, fill=(196, 198, 200, 255))
    frame = Image.alpha_composite(shadow((W, H), 0, 0, 0), frame)
    bg = rgba(bg); sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rounded_rectangle((m[0] - 6, m[1] + 10, m[2] + 26, m[3] + 40), 60, fill=(0, 0, 0, 90))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22))); bg.alpha_composite(frame)
    bg.paste(ref, m[:2], mk)
    # soft reflection sheen + counter
    sheen = Image.new('RGBA', (W, H)); ImageDraw.Draw(sheen).polygon([(m[0], m[1] + 200), (m[0] + 260, m[1]), (m[0] + 420, m[1]), (m[0], m[1] + 360)], fill=(255, 255, 255, 26))
    bg.alpha_composite(sheen.filter(ImageFilter.GaussianBlur(30)))
    cd = ImageDraw.Draw(bg); cd.rectangle((0, 1560, W, H), fill=(236, 233, 228, 255)); cd.rectangle((0, 1560, W, 1574), fill=(250, 249, 246, 255))
    bg.alpha_composite(shadow((W, H), 0, 0, 0))
    out = push(bg.convert('RGB'), 1 + .05 * ease(t / 3.0), .5, .5)
    return grade(out, 1.05, 1.0, .93)

def entrance(t, D=3.0):
    # he waddles into the dark cave toward the glowing aquarium window; cold mist drifts out
    bg = push(BG_E, 1 + .06 * ease(t / D), .4, .48).convert('RGBA')
    p = ease(prog(t, 0, D)); h = 1150 - 560 * p; cx = 560 - 110 * p; fy = 2060 - 520 * p
    ph = 2 * math.pi * 2.1 * t; rot = 5 * math.sin(ph); bob = abs(math.sin(ph)) * 14 * (h / 1150)
    P = BACK.resize((round(BACK.width * h / BACK.height), round(h)), Image.LANCZOS).rotate(rot, resample=Image.BICUBIC, center=(BACK.width * h / BACK.height / 2, h))
    P = tint(P, .62, .72, .9, .62)
    rim = P.getchannel('A').filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(3))
    bg.alpha_composite(shadow((W, H), 0, 0, 0))
    bg.alpha_composite(P, (round(cx - P.width / 2), round(fy - h - bob)))
    bg.alpha_composite(Image.merge('RGBA', [Image.new('L', P.size, 120), Image.new('L', P.size, 220), Image.new('L', P.size, 255), rim.point(lambda v: v * .5)]), (round(cx - P.width / 2), round(fy - h - bob)))
    fog = Image.new('RGBA', (W, H)); fd = ImageDraw.Draw(fog)
    for i, (x0, y0, sp, r) in enumerate(MIST):
        q = (t * sp + i * .137) % 1.0; x = x0 + (x0 - 470) * q * 1.6; y = y0 + 900 * q; rr = r * (1 + 2.2 * q)
        fd.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(200, 235, 255, int(34 * math.sin(math.pi * q))))
    bg.alpha_composite(fog.filter(ImageFilter.GaussianBlur(26)))
    return bg.convert('RGB')

def wave(t, D=4.5):
    # final: our penguin (no clothes now — he is at work) on the ice of the real Antarctica zone, waves a flipper to you
    bg = push(BG_W, 2.2 + .06 * ease(t / D), .24, .53).convert('RGBA')
    up = ease(prog(t, .5, 1.0)) * (1 - ease(prog(t, 2.5, 3.0)))
    osc = math.sin(2 * math.pi * 2.0 * (t - 1.0)) * ease(prog(t, 1.0, 1.2)) * (1 - ease(prog(t, 2.3, 2.5)))
    a = 105 * up + 22 * osc * up
    s = 640 / NAT.height; PD = 200
    fl = Image.new('RGBA', (NAT.width + 2 * PD, NAT.height + 2 * PD)); fl.alpha_composite(NAT_FLIP, (PD, PD))
    fl = fl.rotate(a, resample=Image.BICUBIC, center=(281 + PD, 222 + PD))
    P = Image.new('RGBA', fl.size); P.alpha_composite(NAT_BODY, (PD, PD)); P.alpha_composite(fl)
    lean = 2.5 * up
    big = P.rotate(lean, resample=Image.BICUBIC, center=(PD + NAT.width / 2, PD + NAT.height))
    big = big.resize((round(big.width * s), round(big.height * s)), Image.LANCZOS)
    big = tint(big, 1.0, .95, 1.04, .9)
    fx, fy = 360, 1150
    bg.alpha_composite(shadow((W, H), 0, 0, 0))
    sh = shadow((260, 70), 230, 44, 120, 12); bg.alpha_composite(sh, (fx - 120, fy - 30))
    bg.alpha_composite(big, (round(fx - (PD + NAT.width / 2) * s), round(fy - (PD + NAT.height) * s)))
    return bg.convert('RGB')

def grade(im, r, g, b):
    a = np.asarray(im).astype(float); a[..., 0] *= r; a[..., 1] *= g; a[..., 2] *= b
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))

scene, out = sys.argv[1], sys.argv[2]
FS = 1.6
if scene == 'mirror':
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    base = 218 + 26 * np.exp(-((xx + 200) ** 2 + (yy - 500) ** 2) / (2 * 900 ** 2)) - 18 * (yy / H)
    grout = ((xx % 180) < 3) | ((yy % 360) < 3)
    a = np.stack([base * 1.03, base * .99, base * .93], -1); a[grout] *= .93
    BG_M = Image.fromarray(np.clip(a, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(2.2))
    beam = Image.new('L', (W, H)); ImageDraw.Draw(beam).polygon([(0, 0), (520, 0), (1080, 1300), (1080, 1900)], fill=60)
    BG_M = Image.composite(Image.new('RGB', (W, H), (255, 236, 200)), BG_M, beam.filter(ImageFilter.GaussianBlur(90)))
    FRONT = Image.open(A + 'front.png'); FRONT = FRONT.resize((round(FRONT.width * FS), round(FRONT.height * FS)), Image.LANCZOS)
    fn, D = mirror, 3.0
elif scene == 'entrance':
    BG_E = Image.open(A + 'cave_win.png').convert('RGB').resize((2160, 3840), Image.LANCZOS)
    BACK = Image.open(A + 'back.png'); rng = np.random.default_rng(3)
    MIST = [(rng.uniform(300, 650), rng.uniform(500, 1000), rng.uniform(.25, .45), rng.uniform(50, 110)) for _ in range(40)]
    fn, D = entrance, 3.0
else:
    BG_W = Image.open(A + 'ice.png').convert('RGB').resize((2160, 3840), Image.LANCZOS)
    NAT = Image.open(A + 'natural.png')
    poly = [(268, 200), (296, 228), (326, 300), (349, 400), (352, 525), (328, 518), (305, 440), (289, 360), (281, 300), (272, 250)]
    mk = Image.new('L', NAT.size); ImageDraw.Draw(mk).polygon(poly, fill=255); mk = mk.filter(ImageFilter.GaussianBlur(1.2))
    NAT_FLIP = Image.new('RGBA', NAT.size); NAT_FLIP.paste(NAT, (0, 0), ImageChops.multiply(mk, NAT.getchannel('A')))
    NAT_BODY = NAT.copy(); NAT_BODY.putalpha(ImageChops.multiply(NAT.getchannel('A'), ImageChops.invert(mk)))
    fn, D = wave, 4.5
n = round(D * FPS)
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for i in range(n): ff.stdin.write(fn(i / FPS).tobytes())
ff.stdin.close(); ff.wait(); print(scene, n)
