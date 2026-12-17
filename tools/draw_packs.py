"""사이트에서 나눠 주는 커서의 도트 그림을 코드로 그려 docs/js/packs.js로 내보낸다. 모두 이 프로젝트를 위해 새로 만든 캐릭터다.
쓰기: python3 tools/draw_packs.py [확인용.png]"""
import importlib.util, json, os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
def C(h, a=255): return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))+(a,)
W, NO = C("ffffff"), (0, 0, 0, 0)
def new(w=40, h=40): im = Image.new("RGBA", (w, h), NO); return im, ImageDraw.Draw(im)
def edge(im, ink):
    s = im.copy(); p = s.load(); q = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            if not q[x, y][3] and any(0 <= x+a < w and 0 <= y+b < h and q[x+a, y+b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): p[x, y] = ink
    return s
def mirror(d, f, x0, *a, **k):
    """x0을 가운데로 좌우 같은 모양."""
    f(a[0], **k); f([(2*x0-x, y) for x, y in a[0]] if isinstance(a[0][0], tuple) else (2*x0-a[0][2], a[0][1], 2*x0-a[0][0], a[0][3]), **k)

KIND = {  # 몸, 그늘, 선, 볼, 배·주둥이
 "cat": ("ffb45e", "f0913c", "6b3a2a", "ff8f8f", "fff3dd"), "bunny": ("fff7f5", "f3d6dc", "7a4a5e", "ffa3b8", "ffffff"), "frog": ("8ed66b", "62b650", "2f5a3c", "ffa58f", "effad2"),
 "penguin": ("5b7fc7", "4262a8", "26335e", "ffa0b0", "ffffff"), "bear": ("c98d5e", "a96d43", "553324", "f58f7c", "ffe6c4"), "devil": ("ff8ec2", "ec5fa3", "54285c", "ff5f8f", "ffd3e6"),
 "sprout": ("f6ecc9", "e0cf9c", "5c5032", "ffab8a", "fffbe8")}

def chibi(kind, eyes="open", arms=0, bob=0, step=0, mouth="smile", tear=-1, low=0):
    """머리 큰 두 등신. arms: 팔 올린 정도, bob: 몸이 내려온 정도, low: 눕듯 납작해진 정도."""
    body, shade, ink, blush, pale = map(C, KIND[kind]); im, d = new(); y = bob+low; B = 37
    # 뒤쪽: 꼬리·날개
    if kind == "cat": t = (step % 2); d.line((28, 33, 33, 32, 35, 28-t, 34, 25-t), fill=body, width=3)
    if kind == "bear": d.ellipse((26, 31, 30, 35), fill=shade)
    if kind == "devil":
        k = (step % 2)*2
        for s in (1, -1): X = lambda v: 20+s*v-(s < 0); d.polygon([(X(7), 27+y//2), (X(17), 19+k), (X(16), 24+k), (X(18), 28+k), (X(13), 28+k), (X(8), 32)], fill=C("8a4a9e"))
        d.line((12, 35, 7, 35, 5, 32), fill=ink, width=1); d.polygon([(3, 32), (7, 32), (5, 29)], fill=C("8a4a9e"))
    # 발과 몸
    if low < 8:
        foot = C("ffae42") if kind == "penguin" else body; s = step % 2
        d.ellipse((12, 34-s, 18, B), fill=foot); d.ellipse((21, 34-(1-s), 27, B), fill=foot); d.ellipse((11, 22+y, 28, 36), fill=body); d.ellipse((15, 26+y, 24, 35), fill=pale)
    else: d.ellipse((8, 27, 34, 37), fill=body); d.ellipse((28, 32, 34, 37), fill=shade)
    # 귀
    if kind == "cat": mirror(d, d.polygon, 19.5, [(7, 15+y), (8, 3+y), (17, 9+y)], fill=body); mirror(d, d.polygon, 19.5, [(9, 11+y), (10, 6+y), (14, 9+y)], fill=blush)
    if kind == "bunny":
        t = step % 2; d.ellipse((10, 0+y, 16, 16+y), fill=body); d.ellipse((23, 0+y+t, 29, 16+y), fill=body); d.ellipse((12, 3+y, 14, 13+y), fill=blush); d.ellipse((25, 3+y+t, 27, 13+y), fill=blush)
    if kind == "bear": mirror(d, d.ellipse, 19.5, (6, 4+y, 14, 12+y), fill=body); mirror(d, d.ellipse, 19.5, (8, 6+y, 12, 10+y), fill=pale)
    if kind == "frog": mirror(d, d.ellipse, 19.5, (8, 4+y, 17, 14+y), fill=body)
    if kind == "devil": mirror(d, d.polygon, 19.5, [(9, 12+y), (7, 3+y), (15, 8+y)], fill=C("8a4a9e"))
    if kind == "sprout": t = step % 2; d.line((19, 9+y, 19, 5+y), fill=C("5f9e4a"), width=2); d.ellipse((10, 1+y+t, 18, 6+y+t), fill=C("8fd16a")); d.ellipse((20, 1+y, 29, 6+y), fill=C("7cc45a"))
    # 머리
    d.ellipse((6, 8+y, 33, 29+y), fill=body); d.arc((6, 8+y, 33, 29+y), 20, 110, fill=shade, width=2)
    if kind == "penguin": d.ellipse((9, 13+y, 20, 27+y), fill=pale); d.ellipse((19, 13+y, 30, 27+y), fill=pale); d.rectangle((13, 19+y, 26, 27+y), fill=pale)
    if kind == "bear": d.ellipse((14, 19+y, 25, 27+y), fill=pale)
    if kind == "cat":
        for x in (17, 19, 22): d.line((x, 9+y, x, 11+y), fill=shade)
        d.ellipse((14, 20+y, 25, 27+y), fill=pale)
    # 팔
    for s in (0, 1):
        up = arms; x = 8 if s == 0 else 27
        if up > 5: x = 2 if s == 0 else 32
        if low < 8: d.ellipse((x, 26+y-up, x+5-(up <= 5), 31+y-up), fill=body if kind != "penguin" else shade)
    # 얼굴
    ey = (6 if kind == "frog" else 16)+y; gap = (11, 25) if kind != "frog" else (11, 25)
    for x in gap:
        if kind == "frog": d.ellipse((x-2, ey-1, x+5, ey+6), fill=W); ey_ = ey
        else: ey_ = ey
        if eyes == "open": d.rectangle((x, ey_, x+3, ey_+4), fill=ink); d.rectangle((x, ey_+5, x+3, ey_+5), fill=ink) if kind != "frog" else None; d.rectangle((x+1, ey_+1, x+1, ey_+2), fill=W)
        elif eyes == "shut": d.line((x, ey_+3, x+3, ey_+3), fill=ink)
        elif eyes == "happy": d.line((x, ey_+3, x+1, ey_+2), fill=ink); d.line((x+2, ey_+2, x+3, ey_+3), fill=ink)
        elif eyes == "sad": d.rectangle((x, ey_+1, x+3, ey_+5), fill=ink); d.rectangle((x+1, ey_+2, x+2, ey_+3), fill=W); d.line((x, ey_-2, x+3, ey_-2), fill=ink)
    my = 22+y; mirror(d, d.rectangle, 19.5, (8, my, 10, my+1), fill=blush)
    if kind == "penguin": d.polygon([(17, my-1), (22, my-1), (20, my+2), (19, my+2)], fill=C("ffae42")); d.rectangle((18, my+3, 21, my+3), fill=ink) if mouth == "open" else None
    elif kind == "frog":
        if mouth == "open": d.chord((14, my-5, 25, my+4), 0, 180, fill=C("d9606b"))
        elif mouth == "sad": d.arc((15, my, 24, my+5), 180, 360, fill=ink)
        else: d.arc((13, my-6, 26, my+1), 20, 160, fill=ink)
    else:
        if kind in ("cat", "bear"): d.rectangle((19, my-1, 20, my-1), fill=ink)
        if kind == "bunny": d.rectangle((19, my-1, 20, my-1), fill=blush)
        if mouth == "open": d.rectangle((18, my+1, 21, my+2), fill=C("d9506b")); d.rectangle((19, my+3, 20, my+3), fill=C("d9506b"))
        elif mouth == "sad": d.point([(18, my+2), (21, my+2)], fill=ink); d.line((19, my+1, 20, my+1), fill=ink)
        elif mouth == "smile": d.point([(17, my+1), (22, my+1)], fill=ink); d.line((18, my+2, 18, my+2), fill=ink); d.line((21, my+2, 21, my+2), fill=ink); d.line((19, my+1, 20, my+1), fill=ink)
        if kind == "devil" and mouth != "sad": d.point((22, my+2), fill=W)
    if tear >= 0:
        for x in (12, 26): d.rectangle((x, ey+6+tear, x+1, ey+7+tear), fill=C("7cc8ff"))
    return edge(im, ink)

def zed(im, k, ink):
    d = ImageDraw.Draw(im)
    for i, (x, y, s) in enumerate(((31, 10, 3), (35, 4, 4))):
        if k >= i+1: d.line((x, y, x+s-1, y), fill=ink); d.line((x+s-1, y, x, y+s-1), fill=ink); d.line((x, y+s-1, x+s-1, y+s-1), fill=ink)
    return im
def poses(kind):
    ink = C(KIND[kind][2]); return {
        "idle": ([chibi(kind, step=0), chibi(kind, bob=1, step=0), chibi(kind, step=1), chibi(kind, "shut", bob=1, step=1)], 230, "float"),
        "happy": ([chibi(kind, "happy", a, step=i, mouth="open") for i, a in enumerate((6, 9, 10, 9))], 150, "hop"),
        "walk": ([chibi(kind, "open", (i % 2)*3, bob=i % 2, step=i) for i in range(4)], 150, "float"),
        "sad": ([chibi(kind, "sad", 0, bob=i in (1, 2), mouth="sad", tear=i) for i in range(4)], 220, "float"),
        "sleep": ([zed(chibi(kind, "shut", low=9+(i in (1, 2)), mouth="none"), i, ink) for i in range(4)], 300, "float")}

# ── 날개 달린 알 ──
def egg(eyes="open", flap=0, open_=0, tilt=0, mouth="smile", tear=-1, low=0):
    """얼굴이 있는 분홍 알. flap: 날개 높이, open_: 뚜껑이 들린 정도."""
    ink, body, top, spot, wing, shade = map(C, ("6a2f66", "ffd9ea", "ffa9cf", "ff6fa8", "8f6ad8", "f2b3d2")); im, d = new()
    if low < 5:
        for s in (1, -1): X = lambda v: 20+s*v-(s < 0); f = flap*2; d.polygon([(X(8), 24), (X(18), 14+f), (X(17), 19+f), (X(19), 23+f), (X(15), 24+f), (X(15), 28+f), (X(9), 29)], fill=wing)
    b, e = new(); e.ellipse((9, 5+low, 30, 38), fill=body); e.ellipse((8, 13+low, 31, 38), fill=body); e.arc((8, 13+low, 31, 38), 330, 80, fill=shade, width=2)
    zig = [(x, 17+low+(2 if x // 3 % 2 else 0)) for x in range(0, 42, 3)]; cap, c = new(); c.ellipse((9, 5+low, 30, 38), fill=top); c.polygon(zig+[(41, 40), (0, 40)], fill=NO)
    for x, y in ((14, 11), (23, 9)): c.rectangle((x, y+low, x+1, y+low), fill=spot); c.rectangle((x+3, y+low, x+4, y+low), fill=spot); c.rectangle((x, y+1+low, x+4, y+2+low), fill=spot); c.rectangle((x+1, y+3+low, x+3, y+3+low), fill=spot); c.point((x+2, y+4+low), fill=spot)
    e.polygon(zig+[(41, 0), (0, 0)], fill=NO); im.alpha_composite(b)
    if open_: g = ImageDraw.Draw(im); g.ellipse((12, 16+low, 27, 21+low), fill=C("fff2a8")); im.alpha_composite(b.crop((0, 20+low, 40, 40)), (0, 20+low)); im.alpha_composite(cap.crop((0, open_, 40, 40)), (0, 0))
    else: im.alpha_composite(cap); z, zd = new(); zd.line(zig, fill=spot); full = Image.alpha_composite(b, cap); keep = new()[0]; keep.paste(z, (0, 0), full.getchannel("A")); im.alpha_composite(keep)
    d = ImageDraw.Draw(im); y = 24+low//2
    for x in (13, 23):
        if eyes == "open": d.rectangle((x, y, x+3, y+4), fill=ink); d.rectangle((x+1, y+1, x+1, y+2), fill=W)
        elif eyes == "shut": d.line((x, y+3, x+3, y+3), fill=ink)
        elif eyes == "happy": d.line((x, y+3, x+1, y+2), fill=ink); d.line((x+2, y+2, x+3, y+3), fill=ink)
        else: d.rectangle((x, y+1, x+3, y+4), fill=ink); d.rectangle((x+1, y+2, x+2, y+3), fill=W); d.line((x, y-1, x+3, y-1), fill=ink)
    d.rectangle((11, y+6, 12, y+7), fill=spot); d.rectangle((27, y+6, 28, y+7), fill=spot)
    if mouth == "open": d.rectangle((18, y+6, 21, y+8), fill=C("d9407c"))
    elif mouth == "sad": d.line((19, y+6, 20, y+6), fill=ink); d.point([(18, y+7), (21, y+7)], fill=ink)
    else: d.line((19, y+7, 20, y+7), fill=ink); d.point([(18, y+6), (21, y+6)], fill=ink)
    if tear >= 0: [d.rectangle((x, y+6+tear, x+1, y+7+tear), fill=C("7cc8ff")) for x in (14, 24)]
    if tilt: im = im.rotate(tilt, Image.NEAREST, center=(20, 37))
    return edge(im, ink)
egg_poses = {"idle": ([egg(flap=0), egg(flap=1), egg(flap=2), egg("shut", flap=1)], 220, "float"), "happy": ([egg("happy", f, o, mouth="open") for f, o in ((1, 0), (0, 2), (1, 4), (2, 2))], 170, "hop"),
             "walk": ([egg(flap=i % 3, tilt=a) for i, a in enumerate((0, 8, 0, -8))], 180, "float"), "sad": ([egg("sad", 2, mouth="sad", tear=i) for i in range(4)], 220, "float"), "sleep": ([zed(egg("shut", low=8), i, C("6a2f66")) for i in range(4)], 300, "float")}

# ── 소품 ──
def item(f, w=32, h=32):
    im, d = new(w, h); ink = f(im, d); return edge(im, C(ink))
def fish(im, d): d.ellipse((4, 9, 22, 22), fill=C("7cc4e8")); d.polygon([(20, 15), (28, 8), (28, 23)], fill=C("5aa6d6")); d.chord((4, 9, 22, 22), 30, 150, fill=C("d9f1fb")); d.rectangle((8, 13, 9, 15), fill=C("2b4a66")); d.arc((10, 9, 16, 22), 280, 80, fill=C("5aa6d6")); return "2b4a66"
def yarn(im, d):
    d.ellipse((5, 4, 26, 25), fill=C("ff8f9e"))
    ball = im.copy(); e = ImageDraw.Draw(ball)
    for b in ((8, -4, 30, 18), (2, 8, 22, 32), (12, 4, 36, 26)): e.arc(b, 90, 230, fill=C("e0607a"))
    im.paste(ball, (0, 0), im.copy())
    d.line((20, 25, 26, 27, 29, 25), fill=C("ff8f9e"), width=2); return "7a2f45"
def carrot(im, d): d.polygon([(9, 10), (21, 10), (23, 13), (16, 29), (14, 29), (7, 13)], fill=C("ff9a3d")); [d.line(l, fill=C("e07722")) for l in ((8, 15, 12, 15), (17, 18, 20, 18), (12, 22, 15, 22))]; d.ellipse((8, 2, 14, 10), fill=C("7ccf5f")); d.ellipse((16, 2, 22, 10), fill=C("7ccf5f")); d.ellipse((12, 1, 18, 10), fill=C("5fb548")); return "6b3a1e"
def berry(im, d): d.polygon([(5, 11), (9, 7), (21, 7), (25, 11), (24, 18), (16, 28), (14, 28), (6, 18)], fill=C("ff5a6e")); [d.rectangle((x, y, x, y+1), fill=C("ffe08a")) for x, y in ((9, 13), (15, 12), (21, 13), (12, 18), (18, 18), (15, 23))]; d.polygon([(7, 8), (12, 4), (15, 7), (18, 4), (23, 8), (18, 10), (15, 9), (12, 10)], fill=C("62b84e")); d.line((15, 2, 15, 5), fill=C("62b84e"), width=2); return "701f35"
def lotus(im, d): d.ellipse((2, 20, 29, 29), fill=C("6cc06a")); d.line((15, 25, 27, 21), fill=C("4c9e52")); [d.ellipse(b, fill=C(c)) for b, c in (((5, 11, 14, 22), "ff9fc4"), ((17, 11, 26, 22), "ff9fc4"), ((8, 6, 17, 22), "ffb9d5"), ((14, 6, 23, 22), "ffb9d5"), ((11, 4, 20, 22), "ffd6e7"))]; d.rectangle((14, 17, 17, 19), fill=C("ffd45c")); return "3c5b45"
def umbrella(im, d): d.pieslice((3, 3, 28, 28), 180, 360, fill=C("ffd23f")); d.pieslice((10, 3, 21, 28), 180, 360, fill=C("ffe68a")); d.line((15, 15, 15, 26), fill=C("a5673f"), width=2); d.arc((15, 23, 21, 29), 0, 180, fill=C("a5673f"), width=2); return "6b4a1e"
def popsicle(im, d): d.rounded_rectangle((8, 2, 23, 22), 7, fill=C("8fdcf5")); d.rectangle((8, 13, 23, 22), fill=C("ff9dbb")); d.rectangle((11, 6, 12, 11), fill=W); d.rectangle((14, 23, 17, 29), fill=C("e8c48f")); return "3a4f7a"
def flake(im, d):
    c = C("9fd8ff")
    for a in ((15, 3, 15, 28), (3, 15, 28, 15), (6, 6, 25, 25), (25, 6, 6, 25)): d.line(a, fill=c, width=3)
    for a in ((11, 5, 15, 9), (20, 5, 16, 9), (11, 26, 15, 22), (20, 26, 16, 22), (5, 11, 9, 15), (5, 20, 9, 16), (26, 11, 22, 15), (26, 20, 22, 16)): d.line(a, fill=c, width=2)
    d.rectangle((13, 13, 18, 18), fill=W); return "36609e"
def honey(im, d): d.rounded_rectangle((5, 9, 26, 28), 6, fill=C("ffc03d")); d.rectangle((5, 18, 26, 24), fill=C("ffe9b8")); d.rounded_rectangle((7, 4, 24, 10), 3, fill=C("e88f2a")); d.ellipse((9, 9, 13, 16), fill=C("e88f2a")); d.rectangle((13, 20, 18, 22), fill=C("e88f2a")); d.rectangle((8, 12, 8, 15), fill=C("ffe9b8")); return "6e3b16"
def bread(im, d): d.rounded_rectangle((4, 5, 27, 17), 6, fill=C("d98d4a")); d.rectangle((6, 12, 25, 27), fill=C("d98d4a")); d.rounded_rectangle((6, 7, 25, 16), 5, fill=C("ffe2b0")); d.rectangle((8, 12, 23, 25), fill=C("ffe2b0")); d.rectangle((11, 16, 12, 18), fill=C("6b3a20")); d.rectangle((19, 16, 20, 18), fill=C("6b3a20")); d.line((14, 20, 17, 20), fill=C("6b3a20")); d.rectangle((9, 19, 10, 20), fill=C("ff9d8a")); d.rectangle((21, 19, 22, 20), fill=C("ff9d8a")); return "6b3a20"
def heart(im, d): d.ellipse((4, 5, 16, 17), fill=C("ff4f93")); d.ellipse((14, 5, 26, 17), fill=C("ff4f93")); d.polygon([(4, 13), (26, 13), (16, 27), (14, 27)], fill=C("ff4f93")); d.rectangle((8, 8, 10, 10), fill=C("ffd0e2")); d.rectangle((8, 11, 8, 12), fill=C("ffd0e2")); d.line((24, 12, 24, 15, 20, 20), fill=C("d92f75"), width=2); return "54285c"
def key(im, d): d.ellipse((8, 2, 22, 15), fill=C("ff8ec2")); d.ellipse((12, 6, 18, 11), fill=NO); d.rectangle((14, 15, 16, 29), fill=C("ff8ec2")); d.rectangle((17, 22, 20, 24), fill=C("ff8ec2")); d.rectangle((17, 27, 19, 29), fill=C("ff8ec2")); d.rectangle((10, 5, 11, 7), fill=W); d.polygon([(7, 6), (2, 3), (3, 9), (7, 11)], fill=C("8a4a9e")); d.polygon([(23, 6), (28, 3), (27, 9), (23, 11)], fill=C("8a4a9e")); return "54285c"
def can(im, d): d.rectangle((9, 11, 22, 26), fill=C("6fb7d9")); d.rectangle((9, 11, 22, 13), fill=C("4f97bd")); d.line((8, 21, 3, 11), fill=C("6fb7d9"), width=3); d.rectangle((1, 8, 6, 11), fill=C("4f97bd")); d.arc((18, 10, 29, 23), 270, 90, fill=C("4f97bd"), width=2); d.rectangle((11, 16, 12, 22), fill=C("c8ebf8")); return "28506b"
def flower(im, d): d.line((15, 16, 15, 29), fill=C("62b04e"), width=2); d.ellipse((16, 21, 23, 26), fill=C("84cf68")); [d.ellipse((x-4, y-4, x+4, y+4), fill=C("ff9f6e")) for x, y in ((15, 5), (21, 9), (19, 15), (11, 15), (9, 9))]; d.ellipse((11, 7, 19, 14), fill=C("ffe07a")); return "5c4326"

def lock(im, d): d.arc((8, 2, 21, 20), 180, 360, fill=C("b89af0"), width=3); d.rectangle((8, 10, 10, 14), fill=C("b89af0")); d.rectangle((19, 10, 21, 14), fill=C("b89af0")); d.rounded_rectangle((4, 13, 25, 28), 4, fill=C("ffb3d3")); d.rectangle((6, 15, 7, 18), fill=W); d.ellipse((11, 17, 14, 20), fill=C("ff4f93")); d.ellipse((15, 17, 18, 20), fill=C("ff4f93")); d.polygon([(11, 19), (18, 19), (15, 24), (14, 24)], fill=C("ff4f93")); return "6a2f66"
def wand(im, d): d.line((6, 28, 17, 14), fill=C("b89af0"), width=3); d.polygon([(19, 1), (21, 7), (28, 8), (23, 12), (25, 19), (19, 15), (13, 19), (15, 12), (10, 8), (17, 7)], fill=C("ffd75e")); d.rectangle((18, 7, 19, 9), fill=W); d.ellipse((4, 26, 8, 30), fill=C("ff8ec2")); return "6a2f66"

S = importlib.util.spec_from_file_location("ghost", f"{ROOT}/examples/꼬마유령/draw.py"); G = importlib.util.module_from_spec(S); S.loader.exec_module(G)
ghost = {"idle": ([G.ghost(wave=0), G.ghost(wave=1), G.ghost(wave=2), G.ghost("shut", wave=3)], 220, "float"), "happy": ([G.ghost("happy", a, i, "open") for i, a in enumerate((6, 8, 9, 8))], 170, "hop"), "walk": ([G.ghost("happy", a, i) for i, a in enumerate((0, 4, 5, 4))], 180, "float"),
         "sad": ([G.ghost("wide", 0, i, "open", True) for i in range(4)], 220, "float"), "sleep": ([G.sleepy(k) for k in range(4)], 260, "float")}
PACKS = [  # 아이디, 이름, 화살표 색, 그림, 글자 소품, 링크 소품
 ("ghost", "꼬마유령", "9b86e0", ghost, G.moon(), G.star()), ("cat", "치즈냥", "ff9838", poses("cat"), item(fish), item(yarn)), ("bunny", "찹쌀토끼", "ff8fab", poses("bunny"), item(carrot), item(berry)),
 ("devil", "분홍악마", "ff5fa8", poses("devil"), item(key), item(heart)), ("egg", "날개알", "f56fa8", egg_poses, item(lock), item(wand)), ("frog", "연못개굴", "62bb4c", poses("frog"), item(umbrella), item(lotus)), ("penguin", "얼음펭귄", "4f86e0", poses("penguin"), item(popsicle), item(flake)),
 ("bear", "식빵곰", "c9803f", poses("bear"), item(bread), item(honey)), ("sprout", "새싹이", "7ab84c", poses("sprout"), item(can), item(flower))]

def pack_frames(fr, ms, move, k=2):
    """색마다 글자 하나를 주고 글자로 적는다."""
    bs = [f.getbbox() for f in fr]; u = (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)); fr = [f.crop(u) for f in fr]; L = ".abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"; pal = {}; out = []
    for f in fr: out.append("".join("." if not p[3] else pal.setdefault(p[:3], L[len(pal)+1]) for p in f.get_flattened_data()))
    return {"k": k or max(2, 84//max(fr[0].size)), "w": fr[0].width, "h": fr[0].height, "ms": ms, "move": move, "pal": {v: "%02x%02x%02x" % k for k, v in pal.items()}, "px": out}
if __name__ == "__main__":
    data = [{"id": i, "name": n, "color": c, "art": {**{k: pack_frames(*v) for k, v in p.items()}, "text": pack_frames([t], 180, "sway", 0), "link": pack_frames([l], 120, "sparkle", 0)}} for i, n, c, p, t, l in PACKS]
    open(f"{ROOT}/docs/js/packs.js", "w").write("// tools/draw_packs.py가 만든 파일. 손으로 고치지 않는다.\nexport const PACKS = "+json.dumps(data, ensure_ascii=False, separators=(",", ":"))+";\n")
    if len(sys.argv) > 1:
        o = Image.new("RGB", (8*164, len(PACKS)*164), (236, 240, 244))
        for r, (_, _, _, p, t, l) in enumerate(PACKS):
            for x, f in enumerate([p["idle"][0][0], p["idle"][0][3], p["happy"][0][2], p["walk"][0][1], p["sad"][0][2], p["sleep"][0][3], t, l]): f = f.resize((f.width*4, f.height*4), 0); o.paste(f, (x*164+2, r*164+2), f)
        o.save(sys.argv[1])
