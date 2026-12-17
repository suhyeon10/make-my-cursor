"""보기용 예시: .cursor에서 마당에 필요한 움직임만 그림 한 장으로 옮긴다. 커서 파일은 올리지 않는다.
쓰기: node tools/slots.mjs | python3 tools/make_examples.py <.cursor 폴더>
"""
import sys, os, glob, io, json, plistlib, unicodedata
from PIL import Image
SLOTS = json.load(sys.stdin); HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{HERE}/../docs/examples"; COLS = 12
INFO = {"뮤 앉기": ("mew", "포켓몬스터"), "수호알": ("egg", "수호캐릭터!"), "시나모롤": ("cinnamoroll", "산리오"), "에몽가": ("emolga", "포켓몬스터"), "잠옷 짱구": ("shinchan-pajama", "짱구는 못말려"), "치라치노": ("cinccino", "포켓몬스터"), "케로체리": ("kero", "카드캡터 체리"), "토게피": ("togepi", "포켓몬스터"), "흰둥이 짱구": ("shinchan-shiro", "짱구는 못말려")}
demos = []
for p in sorted(glob.glob(sys.argv[1]+"/*.cursor")):
    name = unicodedata.normalize("NFC", os.path.basename(p)[:-7]); cid, origin = INFO[name]; cur = plistlib.load(open(p, "rb"))["Cursors"]; frames, seen, cells = [], {}, {}
    for slot, keys in SLOTS.items():
        c = next(cur[k] for k in keys if k in cur); im = Image.open(io.BytesIO(c["Representations"][1])).convert("RGBA"); n = c["FrameCount"]; h = im.height//n; at = []
        for i in range(n):
            f = Image.new("RGBA", (112, 112)); f.paste(im.crop((0, i*h, im.width, i*h+h)), (0, 0)); b = f.tobytes()
            if b not in seen: seen[b] = len(frames); frames.append(f)
            at.append(seen[b])
        cells[slot] = [at, round(c["FrameDuration"]*1000), [c["HotSpotX"], c["HotSpotY"]]]
    sheet = Image.new("RGBA", (COLS*112, -(-len(frames)//COLS)*112))
    for i, f in enumerate(frames): sheet.paste(f, (i % COLS*112, i//COLS*112))
    sheet.save(f"{OUT}/{cid}-try.webp", lossless=True); demos.append({"id": cid, "name": name, "origin": origin, "cells": cells}); print(name, len(frames), os.path.getsize(f"{OUT}/{cid}-try.webp")//1024, "KB", sheet.size)
open(f"{HERE}/../docs/js/demos.js", "w").write("// tools/make_examples.py가 만든 파일. 보기용 예시라서 받기는 없다.\nexport const DEMOS = "+json.dumps(demos, ensure_ascii=False, separators=(",", ":"))+";\n")
