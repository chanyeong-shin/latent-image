"""Contact sheets of an audit route: python sheet.py <route dir> [per sheet]"""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

d = sys.argv[1]
per = int(sys.argv[2]) if len(sys.argv) > 2 else 20
fs = sorted(glob.glob(os.path.join(d, "[0-9]*.png")))
f = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", 16)
W, H, cols = 480, 232, 4
for part in range(0, len(fs), per):
    chunk = fs[part:part + per]
    rows = (len(chunk) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (W + 8) + 8, rows * (H + 26) + 8), (18, 18, 18))
    dr = ImageDraw.Draw(sheet)
    for k, fn in enumerate(chunk):
        x, y = 8 + (k % cols) * (W + 8), 8 + (k // cols) * (H + 26)
        sheet.paste(Image.open(fn).convert("RGB").resize((W, H)), (x, y + 22))
        dr.text((x, y + 1), os.path.basename(fn)[:-4], font=f, fill=(255, 230, 80))
    sheet.save(os.path.join(d, f"_sheet_{part // per}.jpg"), quality=82)
print(len(fs))
