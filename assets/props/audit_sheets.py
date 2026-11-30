"""Contact sheets of a PlaythroughAudit run: every capture with its albedo composition guide next to it.

usage: python assets/props/audit_sheets.py unity/Assets/Screenshots/audit/C out_dir [per_sheet]
Writes out_dir/sheet_NN.jpg (rows: capture | guide, label = file name) for reading the whole flow quickly.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont


def main(src, out, per=8, only=None):
    os.makedirs(out, exist_ok=True)
    files = sorted(f for f in os.listdir(src) if f.endswith(".png") and (not only or any(k in f for k in only)))
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
    W, H = 640, 308
    for s in range(0, len(files), per):
        chunk = files[s:s + per]
        sheet = Image.new("RGB", (W * 2 + 30, (H + 34) * len(chunk)), (20, 20, 20))
        d = ImageDraw.Draw(sheet)
        for i, f in enumerate(chunk):
            y = i * (H + 34)
            d.text((8, y + 4), f, fill=(255, 220, 120), font=font)
            for j, p in enumerate([os.path.join(src, f), os.path.join(src, "guide", f)]):
                if os.path.exists(p):
                    im = Image.open(p).convert("RGB").resize((W, H))
                    sheet.paste(im, (10 + j * (W + 10), y + 30))
        sheet.save(os.path.join(out, f"sheet_{s // per:02d}.jpg"), quality=82)
    print(len(files), "captures ->", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 8, sys.argv[4].split(",") if len(sys.argv) > 4 else None)
