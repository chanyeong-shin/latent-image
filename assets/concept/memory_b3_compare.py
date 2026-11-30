"""2026-11-28 B-3: the storyboard (left) and the game video (right) at the same moments, plus a strip of the moments
where lines could overlap (the ear ringing's line -> the first words, the end -> his line).
usage: python assets/concept/memory_b3_compare.py <video> <scratch dir>
Out: assets/concept/memory_ref_2026-11-26/b3_ingame/_compare.jpg, _subtitles.jpg"""
import os
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

video, tmp = sys.argv[1], sys.argv[2]
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "memory_ref_2026-11-26")
F = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 24)


def grab(t):
    p = os.path.join(tmp, f"v_{t}.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", video, "-frames:v", "1", p], check=True)
    return Image.open(p).convert("RGB")


W, H = 800, 450
pairs = [("f2.png", 4.6, "컷 1 흐림"), ("f3.png", 6.0, "컷 2 흐림"), ("f5.png", 9.5, "컷 4 흐림 (뒷말 묻힘)"),
         ("f6.png", 13.0, "끝: 실린더 · 혼잣말"), ("f7.png", 18.6, "선명 재생 컷 4")]
im = Image.new("RGB", (2 * W + 30, len(pairs) * (H + 40) + 50), (20, 20, 20))
dr = ImageDraw.Draw(im)
dr.text((10, 10), "왼쪽: 콘티(합성 레퍼런스)    오른쪽: 실제 게임 (같은 순간)", fill=(255, 220, 150), font=F)
for i, (a, t, lab) in enumerate(pairs):
    y = 50 + i * (H + 40)
    im.paste(Image.open(os.path.join(R, "b3_storyboard", a)).convert("RGB").resize((W, H)), (10, y + 30))
    im.paste(grab(t).resize((W, H)), (W + 20, y + 30))
    dr.text((10, y + 2), lab, fill=(230, 230, 230), font=F)
im.save(os.path.join(R, "b3_ingame", "_compare.jpg"), quality=85)

ts = [2.8, 3.25, 3.6, 12.2, 13.0, 14.5]
st = Image.new("RGB", (3 * W, 2 * (H + 34)), (20, 20, 20))
d2 = ImageDraw.Draw(st)
for i, t in enumerate(ts):
    x, y = (i % 3) * W, (i // 3) * (H + 34)
    st.paste(grab(t).resize((W, H)), (x, y + 34))
    d2.text((x + 8, y + 4), f"{t}s", fill=(255, 220, 150), font=F)
st.save(os.path.join(R, "b3_ingame", "_subtitles.jpg"), quality=85)
print("ok")
