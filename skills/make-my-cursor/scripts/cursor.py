#!/usr/bin/env python3
"""나만의 맥 커서 만들기. 그림과 조리법(recipe.json)을 주면 MaCursor용 .cursor 파일을 만든다.

  python3 cursor.py doctor                       준비물 확인
  python3 cursor.py new <폴더> <그림> [그림 …]    조리법 초안 만들기
  python3 cursor.py build <recipe.json>          커서와 미리보기 만들기
  python3 cursor.py check <파일.cursor>          빈칸·잘림·멈춤 검사
  python3 cursor.py install <파일.cursor>        MaCursor에 넣기 (이미 있으면 멈춤, 바꾸려면 --replace)
"""
import collections, colorsys, io, json, math, os, plistlib, re, shutil, sys, time, uuid

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageSequence
except ImportError:
    sys.exit("Pillow가 없어요. 먼저 설치해 주세요: python3 -m pip install Pillow")

HOME = os.path.expanduser("~")
SUPPORT = os.path.join(HOME, "Library/Application Support/MaCursor")
BASE = os.path.join(SUPPORT, "SystemDefault.cursor")      # 맥 기본 커서. MaCursor를 한 번 켜면 생긴다
PT, PX, MAXF = 56, 112, 24                                # 커서 크기(포인트), 레티나 크기(점), 최대 장수
A, Z = "com.apple.coregraphics.", "com.apple.cursor."
CLEAR = (0, 0, 0, 0)

# 칸 이름 -> (사람 말, MaCursor 키, 작은 그림을 쓰는지)
SLOTS = {
    "arrow": ("평소", [A+"Arrow", A+"ArrowS", A+"ArrowCtx", Z+"24"], 0),
    "text": ("글자", [A+"IBeam", A+"IBeamS"], 1),
    "link": ("링크", [Z+"13"], 0),
    "wait": ("기다림", [A+"Wait"], 0),
    "busy": ("바쁨", [Z+"4"], 0),
    "open_hand": ("편 손", [Z+"12"], 1),
    "closed_hand": ("쥔 손", [Z+"11"], 1),
    "forbidden": ("안 됨", [Z+"3"], 0),
    "copy": ("복사", [A+"Copy", Z+"5"], 0),
    "alias": ("바로가기", [A+"Alias", Z+"2"], 0),
    "cross": ("십자", [Z+"7"], 1),
    "resize_h": ("좌우 조절", [Z+k for k in ("19", "17", "18", "27", "28", "38")], 1),
    "resize_v": ("위아래 조절", [Z+k for k in ("23", "21", "22", "31", "32", "36")], 1),
    "resize_d1": ("대각선 조절 1", [Z+k for k in ("30", "29", "37")], 1),
    "resize_d2": ("대각선 조절 2", [Z+k for k in ("34", "33", "35")], 1),
    "zoom_in": ("확대", [Z+"42"], 1),
    "zoom_out": ("축소", [Z+"43"], 1),
    "move": ("이동", [Z+"39", A+"Move"], 1),
    "help": ("물음표", [Z+"40"], 1),
    "camera": ("카메라", [Z+"9", Z+"10"], 1),
    "plus": ("더하기", [Z+k for k in ("20", "41", "14", "15", "16")], 1),
    "poof": ("지우기", [Z+"25"], 1),
    "text_v": ("세로 글자", [Z+"26"], 1),
}
DRAWN = ("arrow", "text", "link", "wait", "busy", "open_hand", "closed_hand", "forbidden", "copy", "alias", "cross")


# ── 그림 읽기 ──────────────────────────────────────────────
def hexrgb(s):
    if not re.fullmatch(r"#?[0-9a-fA-F]{6}", s): sys.exit(f"색은 #f2a0c0처럼 여섯 자리로 적어 주세요: {s}")
    s = s.lstrip("#"); return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))

def emoji(ch):
    im = Image.new("RGBA", (200, 200), CLEAR); f = ImageFont.truetype("/System/Library/Fonts/Apple Color Emoji.ttc", 160)
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True); return [im], 180

def cutout(fr):
    """배경이 안 뚫린 그림이면 가장자리에서 이어진 비슷한 색을 지운다."""
    if any(f.getchannel("A").getextrema()[0] < 200 for f in fr): return fr
    out = []
    for f in fr:
        w, h = f.size; px = f.load(); rim = [(x, y) for x in range(w) for y in (0, h-1)]+[(x, y) for y in range(h) for x in (0, w-1)]
        bg = collections.Counter(tuple(v//8 for v in px[p][:3]) for p in rim).most_common(1)[0][0]; bg = tuple(v*8+4 for v in bg)
        near = lambda p: sum((a-b)**2 for a, b in zip(px[p][:3], bg)) < 1400
        seen = {p for p in rim if near(p)}; todo = list(seen)
        while todo:
            x, y = todo.pop()
            for q in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if 0 <= q[0] < w and 0 <= q[1] < h and q not in seen and near(q): seen.add(q); todo.append(q)
        if len(seen) < w*h*.05: print("  주의: 배경을 못 지웠어요. 배경이 투명한 그림을 쓰는 게 좋아요.")
        for p in seen: px[p] = CLEAR
        out.append(f)
    return out

def trim(fr):
    bs = [b for b in (f.getchannel("A").point(lambda v: 255*(v > 40)).getbbox() for f in fr) if b]
    if not bs: sys.exit("그림이 비어 있어요. 시트라면 줄 번호(row)와 칸 수(sheet)를 확인해 주세요.")
    u = (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)); return [f.crop(u) for f in fr]

def load(spec, root):
    src = spec["src"]
    if src.startswith("emoji:"): fr, ms = emoji(src[6:])
    else:
        im = Image.open(os.path.join(root, os.path.expanduser(src)))
        if "sheet" in spec:                                        # 여러 포즈가 격자로 놓인 그림: [가로 칸, 세로 칸]
            c, r = spec["sheet"]; w, h = im.width//c, im.height//r; y = spec.get("row", 0)*h; s = im.convert("RGBA")
            fr = [f for f in (s.crop((i*w, y, i*w+w, y+h)) for i in range(c)) if f.getbbox()]; ms = 150
        else:                                                      # 움직이는 그림이면 모든 장면
            fr, ds = [], []
            for f in ImageSequence.Iterator(im): fr.append(f.convert("RGBA")); ds.append(f.info.get("duration", 0) or 150)
            ms = sum(ds)/len(ds)
    if "frames" in spec: fr = [fr[i] for i in spec["frames"]]
    if len(fr) > 12: k = len(fr); ms = ms*k/12; fr = [fr[i*k//12] for i in range(12)]
    fr = trim(cutout(fr))
    if max(fr[0].size) > 420 and spec.get("dot") != "pixel":         # 큰 사진은 먼저 줄여 속도를 낸다
        k = 420/max(fr[0].size); fr = [f.resize((max(1, round(f.width*k)), max(1, round(f.height*k))), Image.BOX) for f in fr]
    if spec.get("flip"): fr = [f.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for f in fr]
    return fr, max(60, spec.get("ms", ms))


# ── 도트로 찍기 ────────────────────────────────────────────
lum = lambda p: .3*p[0]+.59*p[1]+.11*p[2]

def outline(g, ink):
    m = g.getchannel("A"); e = m.copy()
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)): e = ImageChops.lighter(e, ImageChops.offset(m, *d))
    r = Image.new("RGBA", g.size, ink+(255,)); r.putalpha(e); r.alpha_composite(g); return r

def pad(f, n): c = Image.new("RGBA", (f.width+2*n, f.height+2*n), CLEAR); c.paste(f, (n, n)); return c

def dots(fr, box, colors, ink, keep, line):
    """칸마다 원본에서 가장 많이 나온 대표색을 골라 찍는다. 색을 섞지 않아 흐려지지 않는다."""
    px = [p[:3] for f in fr for p in f.get_flattened_data() if p[3] > 200]; px = px[::max(1, len(px)//60000)]
    im = Image.new("RGB", (len(px), 1)); im.putdata(px); q = im.quantize(colors, method=Image.Quantize.MEDIANCUT, kmeans=3); pp = q.getpalette()
    pal = [tuple(pp[i*3:i*3+3]) for _, i in q.getcolors()]; ink = ink or min(pal, key=lum)
    if lum(ink) > 95: ink = tuple(v*2//5 for v in ink)               # 밝은 그림이면 가장 어두운 색을 더 눌러 테두리로
    pal = [(c, 1.0) for c in pal if all(sum((a-b)**2 for a, b in zip(c, k)) > 900 for k in keep)]+[(k, 1.4) for k in keep]
    show = {c: ink if lum(c) < 62 else c for c, _ in pal}; memo = {}
    k = max(fr[0].width, fr[0].height)/(box-2*line); W, H = max(1, round(fr[0].width/k)), max(1, round(fr[0].height/k)); out, prev = [], {}
    for f in fr:
        src = f.load(); g = Image.new("RGBA", (W, H), CLEAR); put = g.load(); now = {}
        for Y in range(H):
            for X in range(W):
                v, n, solid = {}, 0, 0
                for y in range(int(Y*k), max(int(Y*k)+1, min(f.height, int((Y+1)*k)))):
                    for x in range(int(X*k), max(int(X*k)+1, min(f.width, int((X+1)*k)))):
                        p = src[min(x, f.width-1), min(y, f.height-1)]; n += 1
                        if p[3] > 110:
                            solid += 1; c = p[:3]
                            if c not in memo: memo[c] = min(pal, key=lambda t: sum((a-b)**2 for a, b in zip(c, t[0])))
                            c, w = memo[c]; v[show[c]] = v.get(show[c], 0)+w
                if solid/n < .45: continue
                b = max(v, key=v.get); old = prev.get((X, Y)); b = old if old in v and v[old] > .72*v[b] else b      # 장면이 바뀌어도 색이 깜빡이지 않게
                now[X, Y] = b; put[X, Y] = b+(255,)
        prev = now; g = pad(g, line)
        for _ in range(line): g = outline(g, ink)
        out.append(g)
    return out

def drawn(spec, root, size):
    """(그림들, 점 하나의 크기, 장당 ms)"""
    fr, ms = load(spec, root); kind = spec.get("dot", "fine"); ink = hexrgb(spec["ink"]) if "ink" in spec else None; keep = [hexrgb(c) for c in spec.get("keep", [])]
    if kind == "pixel":                                             # 이미 도트인 그림: 정수배로만 키운다
        g = max(1, round(size/max(fr[0].size))); return fr, g, ms
    if kind == "none":
        k = size/max(fr[0].size); return [f.resize((max(1, round(f.width*k)), max(1, round(f.height*k))), Image.LANCZOS) for f in fr], 1, ms
    if kind not in ("fine", "chunky"): sys.exit(f"dot은 fine, chunky, pixel, none 가운데 하나예요: {kind}")
    g = 2 if kind == "chunky" else 1
    return dots(fr, size//g, spec.get("colors", 12), ink, keep, 1 if g == 2 else 2), g, ms


# ── 움직임 ────────────────────────────────────────────────
def stage(fr, ups, squash=None, turn=None, spark=False, g=1):
    """장면마다 올리고(ups), 누르고(squash), 기울인다(turn). 발은 늘 바닥에 맞춘다."""
    out = []; n = len(ups); W0, H0 = max(f.width for f in fr), max(f.height for f in fr); side = (10//g if spark else 0)
    parts = []
    for i in range(n):
        f = fr[i*len(fr)//n]
        if squash and squash[i]: s = squash[i]; f = f.resize((max(1, f.width+s), max(1, f.height-s)), Image.NEAREST)
        if turn and turn[i]: f = f.rotate(turn[i], Image.NEAREST, expand=True); f = f.crop(f.getbbox())
        parts.append(f)
    W, H = max(f.width for f in parts)+2*side, max(f.height+u for f, u in zip(parts, ups))+side
    for i, (f, u) in enumerate(zip(parts, ups)):
        c = Image.new("RGBA", (W, H), CLEAR)
        if spark:
            d = ImageDraw.Draw(c)
            for k in range(5):
                t = i/n; a = -math.pi*(k+.5)/5; r = .42+.1*math.sin(2*math.pi*(t+k/5)); x, y = W/2+math.cos(a)*W*r, H*.6+math.sin(a)*H*(r+.08); s = max(1, round((3+2*math.sin(2*math.pi*(t*2+k/3)))/g))
                d.polygon([(x, y-s), (x+s*.35, y-s*.35), (x+s, y), (x+s*.35, y+s*.35), (x, y+s), (x-s*.35, y+s*.35), (x-s, y), (x-s*.35, y-s*.35)], fill=(255, 206, 60, 255))
        c.alpha_composite(f, ((W-f.width)//2, H-f.height-u)); out.append(c)
    return out

SWING = [0, 4, 8, 11, 8, 4, 0, -4, -8, -11, -8, -4]
def animate(fr, g, ms, move):
    u = lambda *v: [round(x/g) for x in v]
    if move == "none": return fr, ms
    if move == "float": return stage(fr, u(0, 2, 4, 6, 8, 8, 6, 4, 2, 0), g=g), 180
    if move == "sway": return stage(fr, u(0, 0, 2, 4, 2, 0, 0, 0, 2, 4, 2, 0), turn=SWING, g=g), 180
    if move in ("hop", "sparkle"): return stage(fr, u(0, 0, 6, 12, 14, 12, 6, 0, 0, 0), squash=u(0, 4, 0, -2, 0, 0, 0, 4, 2, 0), spark=move == "sparkle", g=g), 120
    sys.exit(f"move는 auto, none, float, sway, hop, sparkle 가운데 하나예요: {move}")

def motion(fr, ms):
    """1초에 바뀌는 면적(%). 80보다 작으면 멈춰 보이고, 190보다 크면 정신없다."""
    if len(fr) < 2: return 0
    W, H = max(f.width for f in fr), max(f.height for f in fr); g = []
    for f in fr: c = Image.new("RGBA", (W, H), CLEAR); c.paste(f, (W-f.width, H-f.height)); g.append(c)
    area = sum(sum(f.getchannel("A").histogram()[200:]) for f in g)/len(g) or 1; d = 0
    for a, b in zip(g, g[1:]+g[:1]): m = ImageChops.difference(a, b).split(); m = ImageChops.lighter(ImageChops.lighter(m[0], m[1]), ImageChops.lighter(m[2], m[3])); d += sum(m.histogram()[41:])
    return 100*d/area/(len(g)*ms/1000)

def art(spec, root, size):
    """조리법의 그림 하나를 레티나 크기의 움직이는 도트로."""
    for _ in range(4):
        fr, g, ms = drawn(spec, root, size); move = spec.get("move", "auto")
        if move == "auto":
            o, t = animate(fr, g, ms, "none")
            if motion(o, t) < 80: o, t = animate(fr, g, ms, "float")
        else: o, t = animate(fr, g, ms, move)
        o = [f.resize((f.width*g, f.height*g), Image.NEAREST) for f in o]; big = max(max(f.size) for f in o)
        if big <= PX-2: break
        size = int(size*(PX-4)/big)                                  # 움직이다 잘리지 않게 줄여서 다시
    else: sys.exit(f"그림이 커서보다 커요. size를 줄여 주세요: {spec['src']}")
    v = motion(o, t)
    if v > 190: t = min(280, t*v/190)
    return o, round(t)


# ── 표시 모양(화살표, 글자 막대 등) ─────────────────────────────
def tone(rgb, l, k=1.0):
    h, _, s = colorsys.rgb_to_hls(*[v/255 for v in rgb]); return tuple(round(v*255) for v in colorsys.hls_to_rgb(h, l, min(1, s*k)))+(255,)

def shape(draw):
    S = 8; im = Image.new("RGBA", (PT*S, PT*S), CLEAR); d = ImageDraw.Draw(im); draw(d, lambda *v: [x*S for x in v], S); return im.resize((PX, PX), Image.LANCZOS)

def arrow(col):
    def f(d, p, S):
        q = [(x*S, y*S) for x, y in ((1.2, 1.2), (1.2, 15.5), (4.9, 12.2), (7.4, 17.6), (9.8, 16.6), (7.4, 11.3), (12.2, 11.3))]
        d.polygon(q, fill=tone(col, .86, 1.1)); d.line(q+q[:1], fill=tone(col, .16, 1.2), width=9, joint="curve")
    return shape(f)

def badge(kind):
    W = (255, 255, 255, 255)
    def f(d, p, S):
        x, y, r = 19, 6, 5.2; w = 12
        if kind == "forbidden":
            R = (220, 50, 60, 255); d.ellipse(p(x-r, y-r, x+r, y+r), fill=W, outline=R, width=13); d.line(p(x-3.2, y+3.2, x+3.2, y-3.2), fill=R, width=13); return
        d.ellipse(p(x-r, y-r, x+r, y+r), fill=(52, 180, 100, 255) if kind == "copy" else (60, 130, 240, 255), outline=W, width=8)
        if kind == "copy": d.line(p(x-2.8, y, x+2.8, y), fill=W, width=w); d.line(p(x, y-2.8, x, y+2.8), fill=W, width=w)
        else: d.arc(p(x-3.2, y-1, x+2.4, y+5.6), 180, 270, fill=W, width=w); d.line(p(x-.4, y-1, x+2.6, y-1), fill=W, width=w); d.polygon([(a*S, b*S) for a, b in ((x+3.4, y-1), (x+1.2, y-3.4), (x+1.2, y+1.4))], fill=W)
    return shape(f)

def bars(kind, col):
    def f(d, p, S):
        for c, w in (((255, 255, 255, 255), 2.5), (tone(col, .25, 1.2), 1.1)):
            w = round(w*S)
            if kind == "text":
                d.line(p(6, 3, 6, 25), fill=c, width=w)
                for y in (3, 25): d.line(p(3.4, y, 8.6, y), fill=c, width=w)
            else:
                for a, b in ((2, 9.8), (14.2, 22)): d.line(p(a, 12, b, 12), fill=c, width=w); d.line(p(12, a, 12, b), fill=c, width=w)
    return shape(f)

def glyph(c, col):
    """맥 기본 표시 모양을 빌려 검은색만 테마 색으로 바꾼다. (그림, 왼쪽 위에서 떨어진 거리)"""
    im = Image.open(io.BytesIO(c["Representations"][-1])).convert("RGBA"); im = im.crop((0, 0, im.width, im.height//c["FrameCount"])); w = round(c["PointsWide"]*2); im = im.resize((w, round(im.height*w/im.width)), Image.LANCZOS); p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]
            if a: t = (r+g+b)/765; p[x, y] = tuple(round(col[i]*(1-t)+255*t) for i in range(3))+(a,)
    b = im.getchannel("A").point(lambda v: 255*(v > 90)).getbbox(); return im, (2-b[0], 2-b[1])


# ── 칸 조립 ────────────────────────────────────────────────
def entry(frames, ms, hot):
    reps = []
    for s in (1, 2):
        n = PT*s; strip = Image.new("RGBA", (n, n*len(frames)), CLEAR)
        for i, f in enumerate(frames): strip.paste(f if s == 2 else f.resize((n, n), Image.BOX), (0, i*n))
        b = io.BytesIO(); strip.save(b, "PNG"); reps.append(b.getvalue())
    return {"FrameCount": len(frames), "FrameDuration": ms/1000 if len(frames) > 1 else 0.0, "HotSpotX": float(hot[0]), "HotSpotY": float(hot[1]), "PointsWide": float(PT), "PointsHigh": float(PT), "Representations": reps}

def mark(slot, base, col):
    """칸에 얹을 표시 그림과 실제로 눌리는 점."""
    if slot in ("arrow", "link", "busy"): return arrow(col), (1.2, 1.2)
    if slot in ("forbidden", "copy", "alias"): m = arrow(col); m.alpha_composite(badge(slot)); return m, (1.2, 1.2)
    if slot == "text": return bars("text", col), (6, 14)
    if slot == "cross": return bars("cross", col), (12, 12)
    if slot in ("wait", "open_hand", "closed_hand"): return None, (PT/2, PT/2)
    im, (x, y) = glyph(base, tone(col, .25, .9)); m = Image.new("RGBA", (PX, PX), CLEAR); m.paste(im, (x, y)); return m, (base["HotSpotX"]+x/2, base["HotSpotY"]+y/2)

def compose(slot, base, fr, ms, col):
    m, hot = mark(slot, base, col); out = []
    for f in fr:
        c = Image.new("RGBA", (PX, PX), CLEAR); at = (PX-f.width, PX-f.height) if m else ((PX-f.width)//2, (PX-f.height)//2); t = c.copy(); t.paste(f, at); c.alpha_composite(t)
        if m: c.alpha_composite(m)                                   # 표시는 늘 그림 위에
        out.append(c)
    return entry(out, ms, hot)

def fill_slots(slots, arts):
    """비워 둔 칸을 주인공과 소품으로 채운다. 자주 보는 칸은 서로 다른 그림이 되게."""
    names = list(arts); hero = slots.get("arrow", names[0]); rest = [n for n in names if n != hero] or [hero]; out = {}
    want = {"arrow": hero, "text": rest[0], "link": rest[1 % len(rest)], "cross": hero, "wait": hero, "busy": rest[-1], "zoom_in": hero, "zoom_out": rest[-1]}
    spin = [hero]+rest
    for i, s in enumerate(SLOTS): out[s] = slots.get(s) or want.get(s) or spin[i % len(spin)]
    return out

def main_color(fr):
    px = [p[:3] for p in fr[0].get_flattened_data() if p[3] > 200]; im = Image.new("RGB", (len(px), 1)); im.putdata(px); q = im.quantize(8); pp = q.getpalette(); best = []
    for n, i in q.getcolors(): c = tuple(pp[i*3:i*3+3]); h, l, s = colorsys.rgb_to_hls(*[v/255 for v in c]); best.append((s > .2 and .2 < l < .92, n, c))
    return max(best)[2]

def base_cursor():
    if not os.path.exists(BASE): sys.exit("맥 기본 커서 파일이 없어요. MaCursor를 설치하고 한 번 켠 뒤 다시 해 주세요.\nhttps://github.com/writronic/MaCursor/releases/latest")
    return plistlib.load(open(BASE, "rb"))

def build(path):
    R = json.load(open(path, encoding="utf-8")); root = os.path.dirname(os.path.abspath(path)); name = R.get("name", "").strip(); arts = R.get("art") or {}; slots = R.get("slots", {})
    if not name or re.search(r"[/:\\]|^\.", name): sys.exit("name에 커서 이름을 적어 주세요. / : \\ 는 못 써요.")
    if not arts: sys.exit("art에 그림을 하나 이상 적어 주세요.")
    bad = [s for s in slots if s not in SLOTS]+[n for n in slots.values() if n not in arts]
    if bad: sys.exit(f"slots에 모르는 이름이 있어요: {', '.join(bad)}\n쓸 수 있는 칸: {', '.join(SLOTS)}")
    d = base_cursor(); cur = d["Cursors"]; plan = fill_slots(slots, arts); made = {}
    for s, n in plan.items():
        small = SLOTS[s][2]; key = (n, small)
        if key not in made: size = min(100, arts[n].get("size", 86)); made[key] = art(arts[n], root, round(size*(.82 if small else 1)))
    col = hexrgb(R["color"]) if "color" in R else main_color(made[plan["arrow"], 0][0])
    for s, (_, keys, small) in SLOTS.items():
        fr, ms = made[plan[s], small]; shared = compose(s, cur[keys[0]], fr, ms, col) if s in DRAWN else None
        new = {k: shared or compose(s, cur[k], fr, ms, col) for k in keys if k in cur}; cur.update(new)
    out = os.path.join(root, "out"); os.makedirs(out, exist_ok=True); f = os.path.join(out, name+".cursor"); ident = R.get("id") or "my-cursor-"+uuid.uuid5(uuid.NAMESPACE_URL, name).hex[:8]
    d.update(ThemeName=name, Identifier=ident, UUID=str(uuid.uuid5(uuid.NAMESPACE_URL, ident)).upper(), Creator=R.get("creator", "make-my-cursor")); plistlib.dump(d, open(f, "wb"), fmt=plistlib.FMT_XML)
    print("커서  ", f); preview(f, out); return check(f)


# ── 확인 ──────────────────────────────────────────────────
def frames(c):
    im = Image.open(io.BytesIO(c["Representations"][1])).convert("RGBA"); n = c["FrameCount"]; h = im.height//n; return [im.crop((0, i*h, im.width, i*h+h)) for i in range(n)]

def preview(path, out):
    """모든 칸을 이름과 함께 펼친 그림(preview.png)과 움직이는 그림(preview.gif)."""
    cur = plistlib.load(open(path, "rb"))["Cursors"]; font = ImageFont.truetype("/System/Library/Fonts/AppleSDGothicNeo.ttc", 15, index=2); cells = [(t, frames(cur[ks[0]]), cur[ks[0]]["FrameDuration"] or 1) for t, ks, _ in SLOTS.values()]; C, w, h = 6, 136, 148; seq = []
    for t in range(40):
        o = Image.new("RGB", (C*w+8, -(-len(cells)//C)*h+8), (243, 244, 247)); d = ImageDraw.Draw(o)
        for i, (nm, fr, du) in enumerate(cells): x, y = i % C*w+8, i//C*h+8; d.rounded_rectangle((x, y, x+w-8, y+h-8), 12, fill=(255, 255, 255)); f = fr[int(t*.12/du+1e-6) % len(fr)]; o.paste(f, (x+8, y+4), f); d.text((x+(w-8)/2, y+h-20), nm, font=font, fill=(90, 92, 104), anchor="mm")
        seq.append(o)
    seq[0].save(os.path.join(out, "preview.png")); m = Image.new("RGB", (seq[0].width, seq[0].height*3)); [m.paste(seq[i*11], (0, i*seq[0].height)) for i in range(3)]; p = m.quantize(250, dither=Image.Dither.NONE); q = [s.quantize(palette=p, dither=Image.Dither.NONE) for s in seq]
    q[0].save(os.path.join(out, "preview.gif"), save_all=True, append_images=q[1:], duration=120, loop=0); print("미리보기", os.path.join(out, "preview.png")+", preview.gif")

def check(path):
    cur = plistlib.load(open(path, "rb"))["Cursors"]; base = base_cursor()["Cursors"]; bad = []
    left = [k for k in base if k not in cur or cur[k]["Representations"] == base[k]["Representations"]]
    if left: bad.append(f"아직 맥 기본 그림인 칸: {', '.join(left)}")
    for s, (t, ks, _) in SLOTS.items():
        c = cur[ks[0]]; fr = frames(c); v = motion(fr, c["FrameDuration"]*1000 or 1)
        if len(fr) > MAXF: bad.append(f"{t}: 장면이 {len(fr)}장이라 너무 많아요 (최대 {MAXF})")
        if v < 40: bad.append(f"{t}: 거의 안 움직여요 ({v:.0f})")
        if v > 230: bad.append(f"{t}: 너무 바빠요 ({v:.0f})")
        for side, box in (("위", (40, 0, PX, 1)), ("왼쪽", (0, 60, 1, PX))):
            if max(sum(f.getchannel("A").crop(box).histogram()[90:]) for f in fr) > 14: bad.append(f"{t}: {side}가 잘린 것 같아요")
    print(f"검사    {len(base)-len(left)}/{len(base)}칸을 채웠어요. " + ("문제 없음" if not bad else f"살펴볼 것 {len(bad)}개")); [print("  -", b) for b in bad]; return bad

def install(path, replace):
    check(path); d = os.path.join(SUPPORT, "cursors"); os.makedirs(d, exist_ok=True); to = os.path.join(d, os.path.basename(path))
    if os.path.exists(to):
        if not replace: sys.exit(f"같은 이름의 커서가 이미 있어요: {to}\n바꾸려면 --replace를 붙여 주세요. 예전 것은 따로 보관해요.")
        b = os.path.join(SUPPORT, "cursors-backup", time.strftime("%Y%m%d-%H%M%S")); os.makedirs(b); shutil.copy2(to, b); print("예전 커서 보관", b)
    shutil.copy2(path, to); print("넣었어요", to); print("MaCursor를 끄고 다시 켠 뒤, 목록에서 고르고 Apply를 눌러 주세요.")

def new(folder, pics):
    os.makedirs(folder, exist_ok=True); f = os.path.join(folder, "recipe.json")
    if os.path.exists(f): sys.exit(f"조리법이 이미 있어요: {f}")
    arts = {}
    for i, p in enumerate(pics):
        src = p
        if not p.startswith("emoji:"):
            src = os.path.basename(p); to = os.path.join(folder, src)
            if not os.path.exists(to): shutil.copy2(p, to)
        arts["hero" if i == 0 else f"item{i}"] = {"src": src, "dot": "fine", **({"move": "sway"} if i == 1 else {"move": "sparkle"} if i == 2 else {})}
    json.dump({"name": os.path.basename(os.path.abspath(folder)), "art": arts, "slots": {"arrow": "hero"}}, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=2); print("조리법", f)

def doctor():
    ok = sys.platform == "darwin"; print("맥     ", "좋아요" if ok else "맥에서만 쓸 수 있어요"); print("파이썬 ", sys.version.split()[0]); app = os.path.exists("/Applications/MaCursor.app"); b = os.path.exists(BASE)
    print("MaCursor", "좋아요" if app else "없어요: https://github.com/writronic/MaCursor/releases/latest"); print("기본 커서", "좋아요" if b else "없어요: MaCursor를 한 번 켜 주세요"); sys.exit(0 if ok and b else 1)

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--replace"]; cmd = a[0] if a else ""
    if cmd == "doctor": doctor()
    elif cmd == "new" and len(a) > 2: new(a[1], a[2:])
    elif cmd == "build" and len(a) == 2: build(a[1])
    elif cmd == "check" and len(a) == 2: sys.exit(1 if check(a[1]) else 0)
    elif cmd == "install" and len(a) == 2: install(a[1], "--replace" in sys.argv)
    else: sys.exit(__doc__)
