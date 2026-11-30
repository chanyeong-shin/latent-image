import json, sys
from PIL import Image, ImageDraw, ImageFont
d = json.load(open("nav_data.json", encoding="utf-8"))
f = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", 18)
hs = d["hotspots"]; cols = 6; W, H = 320, 180
sheet = Image.new("RGB", (cols * W, ((len(hs) + cols - 1) // cols) * (H + 26)), (20, 20, 20))
dr = ImageDraw.Draw(sheet)
for k, h in enumerate(hs):
    x, y = (k % cols) * W, (k // cols) * (H + 26)
    sheet.paste(Image.open(f"inspect/{h['id']}.png").convert("RGB").resize((W - 6, H)), (x + 3, y + 24))
    dr.text((x + 4, y + 1), f"{k+1}. {h['label']}", font=f, fill=(255, 230, 80))
sheet.save(sys.argv[1] if len(sys.argv) > 1 else "inspect_views.jpg", quality=85)
