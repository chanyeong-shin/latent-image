import sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r"C:/Users/scysc/Desktop/게임개발실습기말과제/game-dev-practice-final/props")
import ast, re
src = open(r"C:/Users/scysc/Desktop/게임개발실습기말과제/game-dev-practice-final/props/navigation.py", encoding="utf-8").read()
st = ast.literal_eval(re.search(r"STATIONS = (\{.*?\n\})", src, re.S).group(1))
f = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", 26)
fs = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 22)
m = Image.open("nav_map.png").convert("RGB"); d = ImageDraw.Draw(m)
W, H = m.size; s = H / 7.2   # ortho 7.2 spans the longer (vertical) side
for sid, (lab, (x, y), *_r) in st.items():
    px, py = W / 2 + x * s, H / 2 - y * s
    d.ellipse((px-9, py-9, px+9, py+9), fill=(255, 200, 0))
    tx = px - 12 - d.textlength(sid[:3] + " " + lab, font=f) if sid.startswith("S08") else px + 12
    d.text((tx, py - 16), sid[:3] + " " + lab, font=f, fill=(255, 230, 80), stroke_width=3, stroke_fill=(0, 0, 0))
d.text((20, 20), "이동 지도: 노란 점=정거장, 선=이동 경로, 분홍=조사 지점", font=fs, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
m.save("nav_map_labeled.png")
rows = []
for sid, (lab, *_r) in st.items():
    ims = [Image.open(f"view_{sid}_{t}.png").convert("RGB").resize((480, 270)) for t in "LCR"]
    r = Image.new("RGB", (1500, 300), (20, 20, 20)); dr = ImageDraw.Draw(r)
    dr.text((10, 2), f"{sid}  {lab}   (왼쪽 끝 / 정면 / 오른쪽 끝)", font=fs, fill=(255, 230, 80))
    for k, im in enumerate(ims):
        r.paste(im, (10 + k * 495, 28))
    rows.append(r)
sheet = Image.new("RGB", (1500, 300 * len(rows)))
for k, r in enumerate(rows):
    sheet.paste(r, (0, k * 300))
sheet.save("nav_views.jpg", quality=85)
print("ok", len(rows))
