"""2026-11-28 father event rework (흐름_재설계 6장): the photo that comes in under the door - the mother's photo the
father took out of the frame on the B-1 night: the mother in front of her photo studio. A small black-and-white print
with a white border, handled and slightly creased. No text anywhere (no readable sign).
usage: python assets/concept/photo_mother_studio.py <3d folder> [--seeds 4]
Out: assets/concept/photo_mother_2026-11-28/photo_s<n>.png + _sheet.jpg"""
import os
import sys
from PIL import Image

base = sys.argv[1]
args = sys.argv[2:]
seeds = int(args[args.index("--seeds") + 1]) if "--seeds" in args else 4
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c  # noqa: E402

here = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(here, "photo_mother_2026-11-28")
os.makedirs(OUT, exist_ok=True)
P = ("A scanned old black-and-white photographic print, 3:2 landscape, with a thin white paper border, slightly "
     "creased and worn at the corners. In the photo: a slim Korean woman about 38 with shoulder-length straight hair, "
     "wearing a plain work apron over a blouse, sleeves rolled up, stands smiling warmly in front of the glass shop "
     "front of her small neighbourhood photo studio; old film cameras and framed portraits visible behind the glass. "
     "Daylight, soft film grain, candid family snapshot from the 2010s. No text, no letters, no signage writing, "
     "no watermark.")
files = []
for sd in range(1, seeds + 1):
    g = c.h3_graph(P, seed=1500 + sd, width=1536, height=1024, prefix="memory_ref/photo_mother")
    f, sec = c.run(g, OUT, f"photo_s{sd}")
    files += f
    print(sd, f"{sec}s", flush=True)
c.free()
W, H = 640, 427
im = Image.new("RGB", (2 * W + 30, ((len(files) + 1) // 2) * (H + 10) + 10), (40, 40, 40))
for i, f in enumerate(files):
    im.paste(Image.open(f).convert("RGB").resize((W, H)), (10 + (i % 2) * (W + 10), 10 + (i // 2) * (H + 10)))
im.save(os.path.join(OUT, "_sheet.jpg"), quality=85)
