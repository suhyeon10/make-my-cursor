"""사이트 아이콘(icon.png)과 공유용 그림(og.png)을 만든다. Galmuri11 글꼴 파일 경로를 주면 제목에 쓴다."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
import draw_packs as D
OUT = os.path.join(D.ROOT, "docs"); P = {i: p for i, _, _, p, _, _ in D.PACKS}
c = P["cat"]["idle"][0][0]; c = c.crop(c.getbbox()); k = 4; i = Image.new("RGBA", (160, 160), D.NO); c = c.resize((c.width*k, c.height*k), 0); i.paste(c, ((160-c.width)//2, (160-c.height)//2), c); i.save(OUT+"/icon.png")
o = Image.new("RGB", (1200, 630), (255, 216, 170)); d = ImageDraw.Draw(o); INK = (70, 40, 32); f = lambda s: ImageFont.truetype(sys.argv[1], s)
d.text((600, 150), "나만의 커서를 만들자", font=f(96), fill=INK, anchor="mm"); d.text((600, 258), "무료 도트 커서, 맥과 윈도우 모두", font=f(48), fill=INK, anchor="mm")
for n, (a, pose) in enumerate((("ghost", "happy"), ("cat", "idle"), ("bunny", "happy"), ("devil", "idle"), ("frog", "happy"), ("penguin", "idle"))): s = P[a][pose][0][1]; s = s.resize((200, 200), 0); o.paste(s, (n*192+24, 376), s)
o.save(OUT+"/og.png")
