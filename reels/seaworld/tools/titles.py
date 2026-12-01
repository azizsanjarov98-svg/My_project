"""Exact on-screen text as transparent PNGs (no AI lettering). Realism style: light, straight, centred."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920
FD = '/usr/share/fonts/opentype/inter/'
def card(path, lines, y0):
    """lines: [(text, font_file, size, rgba, gap_after)]"""
    img = Image.new('RGBA', (W, H)); sh = Image.new('RGBA', (W, H))
    d, sd = ImageDraw.Draw(img), ImageDraw.Draw(sh); y = y0
    for s, ff, sz, col, gap in lines:
        f = ImageFont.truetype(FD + ff, sz); w = d.textlength(s, font=f); x = (W - w) / 2
        sd.text((x, y + 5), s, font=f, fill=(0, 0, 0, 150)); d.text((x, y), s, font=f, fill=col); y += sz + gap
    Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), img).save(path)
G = (236, 236, 232, 255); WH = (255, 255, 255, 255)
card('clips/t1_heat.png', [('Эмираты, 14:00', 'InterDisplay-Medium.otf', 54, G, 22), ('+42°C', 'InterDisplay-SemiBold.otf', 190, WH, 0)], 760)
card('clips/t2_penguin.png', [('Даже пингвину жарко', 'InterDisplay-SemiBold.otf', 76, WH, 0)], 1560)
card('clips/t3_place.png', [('SeaWorld Абу-Даби', 'InterDisplay-Medium.otf', 58, G, 0)], 1600)
card('clips/t4_cta.png', [('Спасайтесь от жары', 'InterDisplay-SemiBold.otf', 80, WH, 18), ('в SeaWorld', 'InterDisplay-SemiBold.otf', 80, WH, 0)], 1440)
card('clips/t5_end.png', [('Свой человек', 'InterDisplay-ExtraBold.otf', 92, WH, 20), ('в Эмиратах', 'InterDisplay-ExtraBold.otf', 92, WH, 0)], 330)
print('ok')
