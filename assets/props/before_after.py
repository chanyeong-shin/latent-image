"""Before/after sheet: failed audit capture | same spot after the fix (| optional target image).
usage: python assets/props/before_after.py out.jpg "label|before.png|after.png[|target.png]" ...
"""
import sys
from PIL import Image, ImageDraw, ImageFont
out, rows = sys.argv[1], [r.split("|") for r in sys.argv[2:]]
font = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 22)
W, H = 560, 270
cols = max(len(r) - 1 for r in rows)
im = Image.new("RGB", (10 + cols * (W + 10), len(rows) * (H + 34) + 40), (18, 18, 18))
d = ImageDraw.Draw(im)
for j, t in enumerate(["이전 (실패 캡처)", "수정 후 (같은 자리)", "목표 시안"][:cols]):
    d.text((10 + j * (W + 10), 8), t, fill=(255, 210, 120), font=font)
for i, r in enumerate(rows):
    y = 40 + i * (H + 34)
    d.text((10, y), r[0], fill=(230, 230, 230), font=font)
    for j, p in enumerate(r[1:]):
        try:
            im.paste(Image.open(p).convert("RGB").resize((W, H)), (10 + j * (W + 10), y + 28))
        except Exception as e:
            d.text((10 + j * (W + 10), y + 100), "없음", fill=(200, 80, 80), font=font)
im.save(out, quality=84)
print(out)
