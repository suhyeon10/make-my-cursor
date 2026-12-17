"""예시용 도트 그림을 코드로 그린다. 이 레포를 위해 새로 그린 그림이라 마음대로 써도 된다."""
import os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
INK, BODY, SHADE, PINK, WHITE = (74, 62, 110, 255), (246, 242, 255, 255), (208, 196, 242, 255), (255, 168, 196, 255), (255, 255, 255, 255)
GOLD, AMBER, MINT = (255, 214, 92, 255), (240, 164, 60, 255), (150, 226, 206, 255)

def edge(im, ink=INK):
    s = im.copy(); p = s.load(); q = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            if not q[x, y][3] and any(0 <= x+a < w and 0 <= y+b < h and q[x+a, y+b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): p[x, y] = ink
    return s

def ghost(eyes="open", arms=0, wave=0, mouth="smile", tear=False):
    im = Image.new("RGBA", (40, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((7, 3, 32, 28), fill=BODY); d.rectangle((7, 16, 32, 31), fill=BODY)
    for i in range(4): x = 7+i*7-(wave % 2)*2; d.ellipse((x, 28, x+6, 35), fill=BODY)          # 치맛자락이 물결친다
    d.rectangle((0, 28, 6, 39), fill=(0, 0, 0, 0)); d.rectangle((33, 28, 39, 39), fill=(0, 0, 0, 0))
    for y in range(40):                                                                        # 오른쪽 아래 그늘
        for x in range(27, 33):
            if im.getpixel((x, y))[3] and x > 31-(y-8)//7: im.putpixel((x, y), SHADE)
    for x, s in ((2, -1), (33, 1)): up = arms if s == 1 or arms > 5 else 0; d.ellipse((x, 18-up, x+5, 23-up), fill=BODY)
    for x in (12, 23):
        if eyes == "open": d.rectangle((x, 13, x+3, 18), fill=INK); d.rectangle((x+1, 14, x+1, 15), fill=WHITE)
        elif eyes == "shut": d.line((x, 16, x+3, 16), fill=INK)
        elif eyes == "happy": d.line((x, 16, x+1, 15), fill=INK); d.line((x+2, 15, x+3, 16), fill=INK)
        elif eyes == "wide": d.ellipse((x-1, 12, x+4, 18), fill=INK); d.rectangle((x, 13, x+1, 14), fill=WHITE)
    d.rectangle((9, 19, 11, 20), fill=PINK); d.rectangle((27, 19, 29, 20), fill=PINK)
    if mouth == "smile": d.line((18, 19, 18, 19), fill=INK); d.line((19, 20, 20, 20), fill=INK); d.line((21, 19, 21, 19), fill=INK)
    else: d.ellipse((18, 19, 21, 22), fill=INK)
    if tear: d.rectangle((13, 19+wave, 14, 20+wave), fill=(120, 190, 255, 255))
    return edge(im)

def sleepy(k):
    g = ghost("shut", 0, 0); im = Image.new("RGBA", (40, 40), (0, 0, 0, 0)); im.paste(g.crop((0, 0, 40, 30)), (0, 10+(k in (2, 3)))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 31, 37, 38), 3, fill=MINT); d.line((5, 33, 35, 33), fill=WHITE); return edge(im)

def moon():
    im = Image.new("RGBA", (30, 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((3, 2, 26, 26), fill=GOLD); d.ellipse((10, 0, 28, 19), fill=(0, 0, 0, 0))
    d.point([(6, 18), (9, 21), (13, 23)], fill=AMBER); d.rectangle((8, 16, 9, 16), fill=INK); d.rectangle((13, 20, 14, 20), fill=INK); d.point([(10, 19), (11, 20)], fill=PINK); return edge(im)

def star():
    rows = ["......gg......", "......gg......", ".....gggg.....", ".....gwgg.....", "gggggwgggggggg", ".ggggggggggga.", "..ggkggggkga..", "...gkggggka...", "...gggkkgga...", "..gggggggggа..".replace("а", "a"), "..ggggaaggga..", ".gggga..aggga.", ".gga......aga."]
    im = Image.new("RGBA", (18, 17), (0, 0, 0, 0)); C = {"g": GOLD, "w": WHITE, "k": INK, "a": AMBER}
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in C: im.putpixel((x+2, y+2), C[c])
    return edge(im)

def save(name, fr, ms):
    fr[0].save(f"{HERE}/{name}.webp", save_all=True, append_images=fr[1:], duration=ms, loop=0, lossless=True, exact=True) if len(fr) > 1 else fr[0].save(f"{HERE}/{name}.png")
save("유령-평소", [ghost(wave=0), ghost(wave=1), ghost(wave=2), ghost("shut", wave=3)], 220)
save("유령-인사", [ghost("happy", a, i) for i, a in enumerate((0, 4, 5, 4))], 180)
save("유령-만세", [ghost("happy", a, i, "open") for i, a in enumerate((6, 8, 9, 8))], 170)
save("유령-놀람", [ghost("wide", 0, i, "open", True) for i in range(4)], 220)
save("유령-잠", [sleepy(k) for k in range(4)], 260)
save("달", [moon()], 0); save("별", [star()], 0)
