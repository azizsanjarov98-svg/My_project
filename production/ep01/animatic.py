"""Аниматик серии 1 «Бабушка в Дубае»: карточки кадров 1080x1920 + черновая озвучка.

Запуск: python3 animatic.py  (из папки production/ep01)
Результат: ep01_animatic.mp4, ep01_voice_draft.m4a
"""
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
AUD = ROOT / "audio"
TMP = ROOT / "build"
TMP.mkdir(exist_ok=True)
W, H = 1080, 1920
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-{}.otf"
BLUE = (30, 98, 196)
SAND = (214, 170, 96)


def f(weight, size):
    return ImageFont.truetype(FONT.format(weight), size)


# Реплика: (файл, начало, конец, темп). Конец None = до конца файла.
LINES = {
    "c1": ("c1_sorok.wav", 0.12, 6.3, 1.12),
    "d1": ("d1_dasha.wav", 0.0, 3.6, 1.0),
    "b1": ("b1_mozhno.wav", 0.0, 2.35, 1.0),
    "b2": ("b2_kolokolnya.wav", 0.0, 4.2, 1.0),
    "b3": ("b3_synok.wav", 0.0, 2.55, 1.0),
    "a1": ("a1_aziz_placeholder.wav", 0.0, 3.34, 1.0),
    "b4": ("b4_eshche.wav", 0.9, 4.6, 1.0),
    "c2": ("c2_kapusta.wav", 0.0, 4.1, 1.0),
    "b5": ("b5_ostayus.wav", 0.0, 4.27, 1.0),
}

# Кадр: номер, источник, место, что видим, текст на экране, озвучка [(реплика, сдвиг от начала кадра)], длительность
SHOTS = [
    (1, "AI", "Пустыня, закат", "Бабушка в цветастом платке на верблюде. Верблюд медленно поворачивает голову прямо в камеру.",
     "Бабушка в Дубае · Серия 1", [("c1", 0.2)], 5.6),
    (2, "AI", "Саратов, кухня, 3 дня назад", "Ковёр на стене. Внуки вручают конверт. Бабушка месит тесто и не поднимает глаз.",
     "3 дня назад", [("d1", 0.2), ("b1", 3.9)], 6.4),
    (3, "AI", "Аэропорт Дубая", "Огромная сумка, перевязанная верёвкой, банка огурцов. Бабушка щурится на Бурдж в окне.",
     "", [("b2", 0.3)], 4.6),
    (4, "AI", "Такси", "Таксист вежливо спрашивает по-английски. Бабушка достаёт из кошелька синий билет AzizDubaiGuide.",
     "", [("b3", 0.4)], 3.2),
    (5, "РЕАЛЬНЫЙ", "Азиз, iPhone", "Азиз отвечает на звонок и улыбается. [Голос — черновой, в финале твой]",
     "", [("a1", 0.2)], 3.8),
    (6, "РЕАЛЬНЫЙ + AI", "Пустыня, дроп", "Реальный джип перелетает гребень бархана → AI: бабушка в салоне хохочет, держит платок.",
     "", [("b4", 0.3)], 4.4),
    (7, "AI", "Пустыня, верблюд", "Бабушка кормит Гошу пирожком из пакета. Морда верблюда смягчается.",
     "", [("c2", 0.6)], 5.0),
    (8, "AI", "Лагерь, костёр", "Закат, костёр. Бабушка по видеосвязи с внуками, хитро улыбается.",
     "", [("b5", 0.5)], 5.0),
    (9, "РЕАЛЬНЫЙ + анимация", "Клиффхэнгер", "Азизу приходит сообщение. Он смотрит в камеру и поднимает бровь.",
     "«Азиз, а завтра можно на эту колокольню? Только чтобы с закатом»\n\nСерия 2: Бабушка и Бурдж-Халифа", [], 3.8),
    (10, "Анимация", "Финал", "Эмблема AzizDubaiGuide + аватарка.",
     "Хотите, как бабушка?\nНапишите БИЛЕТ в WhatsApp", [], 3.0),
]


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


def card(shot, start):
    n, src, place, what, onscreen, _, dur = shot
    img = Image.new("RGB", (W, H), (18, 20, 26))
    d = ImageDraw.Draw(img)
    d.text((80, 120), "БАБУШКА В ДУБАЕ · СЕРИЯ 1 · АНИМАТИК", font=f("Medium", 34), fill=(150, 150, 160))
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
    p = TMP / f"card_{n:02d}.png"
    img.save(p)
    return p


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    # 1. Подготовить реплики: обрезка, темп, моно 48 кГц
    for key, (fn, a, b, tempo) in LINES.items():
        af = f"atrim={a}:{b},asetpts=PTS-STARTPTS"
        if tempo != 1.0:
            af += f",atempo={tempo}"
        run(["ffmpeg", "-y", "-i", str(AUD / fn), "-af", af + ",aresample=48000", "-ac", "1", str(TMP / f"{key}.wav")])

    # 2. Карточки и таймлайн
    t, segs, cues = 0.0, [], []
    for shot in SHOTS:
        p = card(shot, t)
        segs.append((p, shot[6]))
        for key, off in shot[5]:
            cues.append((key, t + off))
        t += shot[6]
    total = t

    concat = TMP / "cards.txt"
    concat.write_text("".join(f"file '{p}'\nduration {d}\n" for p, d in segs) + f"file '{segs[-1][0]}'\n")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-vf", "fps=30,format=yuv420p",
         "-c:v", "libx264", "-crf", "20", "-t", f"{total}", str(TMP / "video.mp4")])

    # 3. Сведение озвучки по таймкодам + громкость -16 LUFS
    inputs, filt = [], []
    for i, (key, at) in enumerate(cues):
        inputs += ["-i", str(TMP / f"{key}.wav")]
        ms = int(at * 1000)
        filt.append(f"[{i}]adelay={ms}|{ms}[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(len(cues)))
    filt.append(f"{mix}amix=inputs={len(cues)}:normalize=0,apad,atrim=0:{total},loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]", "-ar", "48000",
         "-c:a", "aac", "-b:a", "192k", str(ROOT / "ep01_voice_draft.m4a")])

    run(["ffmpeg", "-y", "-i", str(TMP / "video.mp4"), "-i", str(ROOT / "ep01_voice_draft.m4a"),
         "-c:v", "copy", "-c:a", "copy", "-shortest", str(ROOT / "ep01_animatic.mp4")])
    (TMP / "timeline.json").write_text(json.dumps({"total": total, "cues": cues}, ensure_ascii=False, indent=1))
    print(f"total {total:.1f}s, cues: {cues}")


if __name__ == "__main__":
    main()
