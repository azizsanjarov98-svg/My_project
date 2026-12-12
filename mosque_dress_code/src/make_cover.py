import sys, skia
src, out = sys.argv[1], sys.argv[2]
W, H = 1080, 1920
FD = '/usr/share/fonts/opentype/inter/'
img = skia.Image.open(src)
s = skia.Surface(W, H); c = s.getCanvas()
sc = H / img.height(); w = img.width() * sc
sm = skia.SamplingOptions(skia.CubicResampler.Mitchell())
c.drawImageRect(img, skia.Rect.MakeXYWH((W - w) / 2, 0, w, H), sm, skia.Paint())
# soft darkening so white text reads: overall + a gentle band behind the text
c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(10, 12, 24, 40)))
band = skia.GradientShader.MakeRadial((W / 2, H / 2), 760,
        [skia.Color(10, 12, 24, 125), skia.Color(10, 12, 24, 60), skia.Color(10, 12, 24, 0)], [0, 0.55, 1])
c.save(); c.scale(1, 0.62); c.translate(0, H / 2 / 0.62 - H / 2)
c.drawRect(skia.Rect.MakeXYWH(-200, -400, W + 400, H + 800), skia.Paint(Shader=band))
c.restore()

def tracked(text, font, cy, spacing, size):
    glyphs = font.textToGlyphs(text)
    widths = font.getWidths(glyphs)
    total = sum(widths) + spacing * (len(widths) - 1)
    x = (W - total) / 2
    blob_b = skia.TextBlobBuilder()
    pos = []
    for wd in widths:
        pos.append(skia.Point(x, cy)); x += wd + spacing
    blob_b.allocRunPos(font, glyphs, pos)
    blob = blob_b.make()
    sh = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 120),
                    MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, size * 0.09))
    c.drawTextBlob(blob, 0, size * 0.04, sh)
    c.drawTextBlob(blob, 0, 0, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
    return total

f1 = skia.Font(skia.Typeface.MakeFromFile(FD + 'InterDisplay-Black.otf'), 150)
f2 = skia.Font(skia.Typeface.MakeFromFile(FD + 'InterDisplay-SemiBold.otf'), 92)
for f in (f1, f2):
    f.setEdging(skia.Font.Edging.kAntiAlias); f.setSubpixel(True)
# fit line 1 into the safe width
size1 = 150
while True:
    f1.setSize(size1)
    gl = f1.textToGlyphs('ДРЕСС-КОД'); tw = sum(f1.getWidths(gl)) + 6 * 8
    if tw <= 900 or size1 < 90: break
    size1 -= 4
tracked('ДРЕСС-КОД', f1, H / 2 - 10, 6, size1)
tracked('В МЕЧЕТЬ', f2, H / 2 + 112, 22, 92)
s.makeImageSnapshot().save(out)
