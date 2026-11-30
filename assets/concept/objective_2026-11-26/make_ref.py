# Reference for the top-left objective (user 2026-11-26: "왼쪽위에 목표를 표기하자").
# Drawn over real audit captures so the size and contrast are judged on the game itself.
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

A = "C:/Users/scysc/Desktop/게임개발실습기말과제/game-dev-practice-final/unity/Assets/Screenshots/audit/A/"
OUT = "C:/Users/scysc/Desktop/게임개발실습기말과제/game-dev-practice-final/concept/objective_2026-11-26/"
FONT = "C:/Windows/Fonts/malgun.ttf"

shots = [
    ("07_aim_F15_in_use_lamp.png", "문 위 '사용 중' 등 켜기"),
    (sys.argv[1] if len(sys.argv) > 1 else "", "약품을 희석해 트레이 채우기"),
]

def draw(img, text):
    W, H = img.size
    fs = int(H / 36)
    f = ImageFont.truetype(FONT, fs)
    x0, y0 = int(H * 0.04), int(H * 0.045)
    tw = f.getbbox(text)[2]
    # soft dark plate (like the caption plates), fading out to the right
    sh = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(sh)
    d.rounded_rectangle([x0 - fs * 0.4, y0 - fs * 0.35, x0 + fs * 0.9 + tw + fs * 0.8, y0 + fs * 1.55], radius=fs * 0.6, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(fs * 0.45))
    dark = Image.new("RGB", img.size, (0, 0, 0))
    img = Image.composite(dark, img, sh)
    d = ImageDraw.Draw(img)
    # amber edge mark, the same amber as the usable focus frame
    d.rectangle([x0, y0 + fs * 0.15, x0 + max(2, int(H * 0.0035)), y0 + fs * 1.15], fill=(255, 184, 77))
    d.text((x0 + fs * 0.65 + 1, y0 + 2), text, font=f, fill=(0, 0, 0))
    d.text((x0 + fs * 0.65, y0), text, font=f, fill=(245, 240, 230))
    return img

for i, (name, text) in enumerate(shots):
    if not name:
        continue
    img = Image.open(A + name).convert("RGB")
    draw(img, text).save(OUT + f"ref_{i}.png")
print("ok")
