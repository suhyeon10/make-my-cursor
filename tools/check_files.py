"""test_engine.mjs가 만든 파일을 뜯어 구조를 확인하고 그림으로 펼친다. 쓰기: python3 -I tools/check_files.py <폴더>"""
import glob, io, os, plistlib, struct, sys, zipfile
from PIL import Image
T = sys.argv[1]
def ani(b):
    assert b[:4] == b"RIFF" and b[8:12] == b"ACON" and struct.unpack("<I", b[4:8])[0] == len(b)-8; i = 12; fr = []
    while i < len(b):
        t, n = b[i:i+4], struct.unpack("<I", b[i+4:i+8])[0]
        if t == b"anih": h = struct.unpack("<9I", b[i+8:i+44])
        if t == b"LIST":
            j = i+12
            while j < i+8+n: m = struct.unpack("<I", b[j+4:j+8])[0]; fr.append(b[j+8:j+8+m]); j += 8+m+(m & 1)
        i += 8+n+(n & 1)
    assert h[1] == h[2] == len(fr) and h[8] == 1; return h, fr
def one(c, s):
    """네 크기 가운데 하나만 꺼낸다."""
    for i in range(4):
        e = c[6+16*i:22+16*i]; n, at = struct.unpack("<II", e[8:])
        if e[0] == s: return Image.open(io.BytesIO(c[:4]+b"\x01\x00"+e[:12]+struct.pack("<I", 22)+c[at:at+n])).convert("RGBA")
Z = sorted(glob.glob(T+"/*.zip")); W = "arrow help busy wait cross text pen no size_ns size_we size_nwse size_nesw size_all up hand".split(); o = Image.new("RGB", (15*100, len(Z)*134), (240, 240, 240))
for r, z in enumerate(Z):
    z = zipfile.ZipFile(z); assert z.testzip() is None; t = z.read("install.inf").decode("utf-16"); assert all(f"{n}.ani=1" in t for n in W)
    for x, n in enumerate(W):
        h, fr = ani(z.read(n+".ani")); c = fr[len(fr)//3]; assert struct.unpack("<HHH", c[:6]) == (0, 2, 4)
        for y, s in ((0, 96), (98, 32)): q = one(c, s); o.paste(q, (x*100+2, r*134+y), q)
        if r == 0 and x == 5: print(n, "장수", h[1], "속도", h[7], "눌리는 점", [struct.unpack("<BBxxHH", c[6+16*i:14+16*i]) for i in range(4)])
o.save(T+"/win.png"); print("윈도우", len(Z), "개 구조 정상"); print(t)
F = sorted(glob.glob(T+"/*.cursor")); A, N = "com.apple.coregraphics.", "com.apple.cursor."; K = [A+"Arrow", A+"IBeam", N+"13", A+"Wait", N+"4", N+"12", N+"3", A+"Copy", A+"Alias", N+"7", N+"19", N+"23", N+"30", N+"34", N+"42", N+"39", N+"40", N+"9", N+"41", N+"25", N+"26", N+"11"]
o = Image.new("RGB", (11*114, len(F)*228), (238, 242, 246))
for r, f in enumerate(F):
    c = plistlib.load(open(f, "rb"))["Cursors"]
    for x, k in enumerate(K): i = Image.open(io.BytesIO(c[k]["Representations"][1])).convert("RGBA"); q = c[k]["FrameCount"]//3; i = i.crop((0, q*112, 112, q*112+112)); o.paste(i, (x % 11*114, (r*2+x//11)*114), i)
o.save(T+"/mac.png")
