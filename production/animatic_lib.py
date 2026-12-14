"""Общий сборщик аниматика: карточки кадров 1080x1920 + черновая озвучка по таймкодам.

LINES: {ключ: (файл в audio/, начало, конец, темп)}
SHOTS: [(номер, источник, место, что видим, текст на экране, [(ключ реплики, сдвиг)], длительность)]
"""
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-{}.otf"
BLUE = (30, 98, 196)
SAND = (214, 170, 96)


def f(weight, size):
    return ImageFont.truetype(FONT.format(weight), size)


def wrap(draw, text, font, width):
    out = []
    for para in text.split("\n"):
        words, line = para.split(), ""
        for w_ in words:
            test = (line + " " + w_).strip()
            if draw.textlength(test, font=font) <= width:
                line = test
            else:
                out.append(line)
                line = w_
        out.append(line)
    return out


def card(shot, start, header, tmp):
    n, src, place, what, onscreen, _, dur = shot
    img = Image.new("RGB", (W, H), (18, 20, 26))
    d = ImageDraw.Draw(img)
    d.text((80, 120), header, font=f("Medium", 34), fill=(150, 150, 160))
    d.text((80, 220), f"Кадр {n}", font=f("Bold", 120), fill="white")
    tag_col = BLUE if "РЕАЛ" in src else SAND
    tf = f("Bold", 44)
    tw = d.textlength(src, font=tf)
    d.rounded_rectangle((80, 390, 80 + tw + 60, 470), radius=20, fill=tag_col)
    d.text((110, 402), src, font=tf, fill="white")
    d.text((80, 520), place, font=f("SemiBold", 56), fill=SAND)
    y = 640
    for line in wrap(d, what, f("Medium", 54), W - 160):
        d.text((80, y), line, font=f("Medium", 54), fill="white")
        y += 72
    if onscreen:
        y += 60
        d.text((80, y), "Текст на экране:", font=f("Medium", 36), fill=(150, 150, 160))
        y += 60
        for line in wrap(d, onscreen, f("Bold", 56), W - 200):
            bw = d.textlength(line, font=f("Bold", 56))
            if line:
                d.rounded_rectangle((80, y - 6, 80 + bw + 40, y + 70), radius=14, fill="white")
                d.text((100, y), line, font=f("Bold", 56), fill=(20, 20, 20))
            y += 84
    d.text((80, H - 160), f"{start:0.1f}–{start + dur:0.1f} с", font=f("SemiBold", 48), fill=(150, 150, 160))
    p = tmp / f"card_{n:02d}.png"
    img.save(p)
    return p


def overlay(shot, tmp):
    """Прозрачный слой поверх реальных кадров: место, текст на экране, что добавит AI."""
    n, src, place, what, onscreen, _, dur = shot
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tf = f("Bold", 34)
    tag = "РЕАЛЬНЫЕ КАДРЫ"
    tw = d.textlength(tag, font=tf)
    d.rounded_rectangle((60, 120, 60 + tw + 40, 180), radius=16, fill=BLUE + (235,))
    d.text((80, 128), tag, font=tf, fill="white")
    d.text((60, 200), place, font=f("SemiBold", 44), fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 200))
    if onscreen:
        y = 760
        for line in wrap(d, onscreen, f("Bold", 92), W - 160):
            bw = d.textlength(line, font=f("Bold", 92))
            if line:
                d.rounded_rectangle(((W - bw) / 2 - 30, y - 10, (W + bw) / 2 + 30, y + 112), radius=22, fill=(255, 255, 255, 240))
                d.text(((W - bw) / 2, y), line, font=f("Bold", 92), fill=(20, 20, 20, 255))
            y += 132
    lines = wrap(d, "AI-вставка: " + what, f("Medium", 38), W - 200)
    y0 = H - 380 - 52 * len(lines)
    d.rounded_rectangle((60, y0 - 24, W - 60, y0 + 52 * len(lines) + 16), radius=20, fill=(0, 0, 0, 150))
    for i, line in enumerate(lines):
        d.text((90, y0 + 52 * i), line, font=f("Medium", 38), fill=SAND + (255,))
    p = tmp / f"ov_{n:02d}.png"
    img.save(p)
    return p


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def build(root, header, LINES, SHOTS, name, clips=None):
    root = Path(root)
    AUD = root / "audio"
    TMP = root / "build"
    TMP.mkdir(exist_ok=True)
    ROOT = root
    # 1. Подготовить реплики: обрезка, темп, моно 48 кГц
    for key, (fn, a, b, tempo) in LINES.items():
        af = f"atrim={a}:{b},asetpts=PTS-STARTPTS"
        if tempo != 1.0:
            af += f",atempo={tempo}"
        run(["ffmpeg", "-y", "-i", str(AUD / fn), "-af", af + ",aresample=48000", "-ac", "1", str(TMP / f"{key}.wav")])

    # 2. Кадры: реальные клипы с подписью или карточка-заглушка
    clips = clips or {}
    t, segs, cues = 0.0, [], []
    for shot in SHOTS:
        n, dur = shot[0], shot[6]
        seg = TMP / f"seg_{n:02d}.mp4"
        if n in clips:
            files = [root / "clips" / f"{c}.mp4" for c in clips[n]]
            ov = overlay(shot, TMP)
            ins = sum((["-i", str(x)] for x in files), [])
            k = len(files)
            fc = "".join(f"[{i}:v]" for i in range(k)) + f"concat=n={k}:v=1:a=0[v];[v][{k}:v]overlay=0:0,fps=30,format=yuv420p[o]"
            run(["ffmpeg", "-y", *ins, "-i", str(ov), "-filter_complex", fc, "-map", "[o]", "-t", f"{dur}",
                 "-c:v", "libx264", "-crf", "20", "-r", "30", str(seg)])
        else:
            p = card(shot, t, header, TMP)
            run(["ffmpeg", "-y", "-loop", "1", "-t", f"{dur}", "-i", str(p), "-vf", "fps=30,format=yuv420p",
                 "-c:v", "libx264", "-crf", "20", "-r", "30", str(seg)])
        segs.append(seg)
        for key, off in shot[5]:
            cues.append((key, t + off))
        t += dur
    total = t

    concat = TMP / "segs.txt"
    concat.write_text("".join(f"file '{p}'\n" for p in segs))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(TMP / "video.mp4")])

    # 3. Сведение озвучки по таймкодам + громкость -16 LUFS
    inputs, filt = [], []
    for i, (key, at) in enumerate(cues):
        inputs += ["-i", str(TMP / f"{key}.wav")]
        ms = int(at * 1000)
        filt.append(f"[{i}]adelay={ms}|{ms}[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(len(cues)))
    filt.append(f"{mix}amix=inputs={len(cues)}:normalize=0,apad,atrim=0:{total},loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]", "-ar", "48000",
         "-c:a", "aac", "-b:a", "192k", str(ROOT / f"{name}_voice_draft.m4a")])

    run(["ffmpeg", "-y", "-i", str(TMP / "video.mp4"), "-i", str(ROOT / f"{name}_voice_draft.m4a"),
         "-c:v", "copy", "-c:a", "copy", "-shortest", str(ROOT / f"{name}_animatic.mp4")])
    (TMP / "timeline.json").write_text(json.dumps({"total": total, "cues": cues}, ensure_ascii=False, indent=1))
    print(f"total {total:.1f}s, cues: {cues}")


