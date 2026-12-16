# Disegna gli handout illustrati per i giocatori in build/handout/ (Pillow + font di Windows).
# uso: python build/handout.py
import math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

OUT = Path(__file__).parent / "handout"
FONTS = Path("C:/Windows/Fonts")
GREEN, DARK, GOLD = (31, 107, 79), (18, 60, 44), (201, 162, 74)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def parchment(w, h, seed):
    rnd = random.Random(seed)
    base = Image.new("RGB", (w, h), (238, 224, 188))
    noise = Image.effect_noise((w, h), 40).filter(ImageFilter.GaussianBlur(2)).convert("RGB")
    base = ImageChops.multiply(base, Image.blend(Image.new("RGB", (w, h), (255, 255, 255)), noise, 0.18))
    stains = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(stains)
    for _ in range(14):
        x, y, r = rnd.randrange(w), rnd.randrange(h), rnd.randrange(40, 160)
        d.ellipse((x - r, y - r, x + r, y + r), fill=rnd.randrange(20, 55))
    stains = stains.filter(ImageFilter.GaussianBlur(40))
    base = Image.composite(Image.new("RGB", (w, h), (196, 160, 104)), base, stains)
    vig = Image.new("L", (w, h), 0)
    ImageDraw.Draw(vig).rectangle((0, 0, w, h), outline=255, width=min(w, h) // 9)
    vig = vig.filter(ImageFilter.GaussianBlur(min(w, h) // 10))
    return Image.composite(Image.new("RGB", (w, h), (150, 110, 60)), base, vig)


def leaf(d, x, y, ang, ln, col):
    pts = [(t / 20 * ln, math.sin(math.pi * t / 20) * ln * 0.28) for t in range(21)]
    pts += [(px, -py) for px, py in reversed(pts)]
    c, s = math.cos(ang), math.sin(ang)
    d.polygon([(x + px * c - py * s, y + px * s + py * c) for px, py in pts], fill=col)


def vine(d, x0, y0, x1, y1, seed):
    """tralcio con foglie lungo un segmento"""
    rnd = random.Random(seed)
    n = max(2, int(math.dist((x0, y0), (x1, y1)) // 55))
    ang = math.atan2(y1 - y0, x1 - x0)
    d.line((x0, y0, x1, y1), fill=GREEN, width=4)
    for i in range(n):
        t = (i + 0.5) / n
        side = 1 if i % 2 else -1
        leaf(d, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, ang + side * (0.7 + rnd.random() * 0.3),
             34 + rnd.randrange(10), GREEN if i % 3 else DARK)


def centred(d, y, text, f, fill, w):
    d.text(((w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for word in text.split():
        t = f"{cur} {word}".strip()
        if d.textlength(t, font=f) > maxw and cur:
            lines.append(cur); cur = word
        else:
            cur = t
    return lines + [cur]


def seal(img, cx, cy, r, text):
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    pts = [(cx + (r + 10 * math.sin(a * 7)) * math.cos(a), cy + (r + 10 * math.sin(a * 7)) * math.sin(a))
           for a in [i * math.tau / 90 for i in range(90)]]
    d.polygon(pts, fill=(20, 110, 70, 255))
    d.ellipse((cx - r * .78, cy - r * .78, cx + r * .78, cy + r * .78), outline=(12, 70, 45, 255), width=6)
    f = font("OLDENGL.TTF", int(r * .62))
    d.text((cx - d.textlength(text, font=f) / 2, cy - r * .42), text, font=f, fill=(*GOLD, 255))
    shadow = s.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: v // 2)
    img.paste((70, 45, 20), (6, 8), shadow)
    img.paste(s, (0, 0), s)


def invito():
    w, h = 1200, 1600
    img = parchment(w, h, 1)
    d = ImageDraw.Draw(img)
    m = 60
    d.rectangle((m, m, w - m, h - m), outline=DARK, width=6)
    d.rectangle((m + 22, m + 22, w - m - 22, h - m - 22), outline=GOLD, width=2)
    L, R, T, B = m + 40, w - m - 40, m + 40, h - m - 40
    for i, seg in enumerate([(L, T, w // 2 - 60, T), (R, T, w // 2 + 60, T), (L, B, w // 2 - 60, B), (R, B, w // 2 + 60, B),
                             (L, T, L, h // 2 - 80), (R, T, R, h // 2 - 80), (L, B, L, h // 2 + 80), (R, B, R, h // 2 + 80)]):
        vine(d, *seg, i)
    ink = (52, 38, 24)
    centred(d, 150, "Siete invitati", font("VIVALDII.TTF", 130), DARK, w)
    body = font("MTCORSVA.TTF", 50)
    y = 330
    for line in ["Carissimi amici e vicini di Hopkirk,", "siete cordialmente invitati all'unione di"]:
        centred(d, y, line, body, ink, w); y += 64
    centred(d, y + 20, "Merrin & Drayna", font("VIVALDII.TTF", 120), GREEN, w)
    y += 200
    for line in wrap(d, "Venite a condividere canti, banchetti e allegria, perché la festa durerà finché ogni cuore "
                        "non sarà colmo, ogni voce roca e ogni anima traboccante di felicità.", body, w - 320):
        centred(d, y, line, body, ink, w); y += 64
    y += 40
    centred(d, y, "Che la loro gioia non abbia mai fine!", font("MTCORSVA.TTF", 60), DARK, w)
    d.line((w / 2 - 150, y + 110, w / 2 + 150, y + 110), fill=GOLD, width=3)
    leaf(d, w / 2 - 150, y + 110, math.pi, 60, GREEN); leaf(d, w / 2 + 150, y + 110, 0, 60, GREEN)
    seal(img, w // 2, h - 260, 110, "M·D")
    return img


def cartello():
    w, h = 1400, 1000
    rnd = random.Random(2)
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(0, h, 125):  # assi di legno
        tone = rnd.randrange(-14, 14)
        d.rectangle((0, y, w, y + 121), fill=(112 + tone, 74 + tone, 42 + tone))
        for _ in range(26):
            yy = y + rnd.randrange(8, 114)
            d.line((rnd.randrange(-200, w), yy, rnd.randrange(0, w + 200), yy + rnd.randrange(-3, 4)),
                   fill=(90 + tone, 58 + tone, 32 + tone), width=2)
        d.line((0, y + 122, w, y + 122), fill=(55, 35, 18), width=5)
    img = img.filter(ImageFilter.GaussianBlur(0.8))
    d = ImageDraw.Draw(img)
    # buca delle lettere smeraldo che apre la sua «bocca»
    bx0, by0, bx1, by1 = 400, 110, 1000, 640
    d.rounded_rectangle((bx0 + 12, by0 + 16, bx1 + 12, by1 + 16), 90, fill=(40, 25, 12))
    d.rounded_rectangle((bx0, by0, bx1, by1), 90, fill=(26, 140, 92), outline=GOLD, width=10)
    d.rounded_rectangle((bx0 + 40, by0 + 40, bx1 - 40, by0 + 140), 40, fill=(40, 170, 115))
    for ex in (560, 840):  # occhi
        d.ellipse((ex - 55, 250, ex + 55, 360), fill=(250, 246, 225), outline=DARK, width=5)
        d.ellipse((ex - 20, 290, ex + 24, 340), fill=(20, 20, 20))
        d.ellipse((ex - 6, 296, ex + 8, 310), fill=(255, 255, 255))
    d.rounded_rectangle((520, 430, 880, 540), 40, fill=(30, 12, 12), outline=DARK, width=6)
    for i in range(8):
        x = 540 + i * 40
        d.polygon([(x, 436), (x + 38, 436), (x + 19, 470)], fill=(250, 246, 225))
        d.polygon([(x, 534), (x + 38, 534), (x + 19, 502)], fill=(250, 246, 225))
    # targa
    d.rounded_rectangle((330, 700, 1070, 900), 30, fill=(205, 168, 82), outline=(120, 86, 30), width=8)
    centred(d, 718, "Solo invitati!", font("OLDENGL.TTF", 130), (50, 30, 12), w)
    for x, y in ((360, 730), (1040, 730), (360, 870), (1040, 870)):
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(110, 80, 30))
    return img


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, img in (("invito-di-nozze", invito()), ("cartello-ponte-levatoio", cartello())):
        img.save(OUT / f"{name}.webp", quality=88)
        print(name, img.size)
