"""2026-11-28 (user: "사진 인물들의 일관성이 있을까? 중요하잖아"). One mother and one father in every photograph.
The references are the photos used most: the mother of D-10 (assets/documents/photos/mother.png: shoulder-length hair, navy
apron, camera on a strap, her studio's glass door) and the father of the six surveillance prints (surv_4_store: a
heavy-set man in his fifties, short greying hair). The photos that showed someone else are made again from them:
  photo_mother  the print that comes in under the door (black-and-white, the mother at her studio)
  family        the old family snapshot (act 3 projection): mother, the father ten years younger, Doyun about eight
  crossing      frame 1 of 2021.05.07: the mother waving on the crosswalk in the rain
  memorial      the uncropped surveillance print: the father from behind at the memorial table, HER portrait framed
usage: python assets/concept/people_consistency.py <3d folder> [--seeds 3] [--only a,b]
Out: assets/concept/people_2026-11-28/<name>_s<n>.png + _sheet.jpg"""
import os
import sys
from PIL import Image, ImageDraw

base = sys.argv[1]
args = sys.argv[2:]
seeds = int(args[args.index("--seeds") + 1]) if "--seeds" in args else 3
only = args[args.index("--only") + 1].split(",") if "--only" in args else None
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c  # noqa: E402

H = os.path.dirname(os.path.abspath(__file__))
PH = os.path.join(H, "..", "documents", "photos")
OUT = os.path.join(H, "people_2026-11-28")
os.makedirs(OUT, exist_ok=True)
MOM = c.upload(os.path.join(PH, "mother.png"))
DAD = c.upload(os.path.join(PH, "surv_4_store.png"))
MEM = c.upload(os.path.join(PH, "orig_memorial.png"))
BW = ("A real black-and-white 35mm film photograph printed on glossy fibre paper, visible film grain, slightly uneven "
      "darkroom print, no text, no watermark. ")
SAME_MOM = ("The woman is exactly the woman of image 1: the same face, the same shoulder-length straight black hair, the "
            "same age and figure. ")
JOBS = {
    "photo_mother": ([MOM], (1536, 1024), "A scanned old black-and-white photographic print with a thin white border, "
                     "slightly creased. " + SAME_MOM + "She stands smiling in front of the glass door of her small "
                     "neighbourhood photo studio, wearing the same navy work apron (grey in black-and-white), a camera on a "
                     "strap around her neck, framed portraits behind the glass. Waist-up, three-quarter view. No text."),
    "family": ([MOM, DAD], (1536, 1024), "A faded colour family snapshot from around 2012. " + SAME_MOM +
               "The man is the man of image 2 but about ten years younger: the same heavy-set build, broad face, short "
               "black hair just starting to grey, in a dark suit. Between them a small Korean boy of about eight with "
               "messy black hair. The three stand slightly stiff and smiling in front of the mother's small neighbourhood "
               "photo studio shop window; she wears her navy apron. No readable text."),
    "crossing": ([MOM], (1536, 1024), BW + SAME_MOM + "On a grey rainy afternoon she walks across a city zebra crosswalk "
                 "toward the camera, smiling and waving one hand, holding an open umbrella in the other, wearing a dark "
                 "coat over her navy apron. Seen from the far kerb, full figure, a little small in the frame."),
    "memorial": ([MEM, MOM], (1536, 1024), "Edit image 1 and keep everything in it the same: the dim room at night, the "
                 "heavy-set man seen from behind sitting on the floor, his hand on the soju bottle, the memorial table, the "
                 "bottles, the black-and-white film look. Only the framed portrait on the memorial table changes: it is "
                 "now a portrait photograph of the woman of image 2, the same face and shoulder-length hair, smiling, "
                 "with a black ribbon across the frame's corner."),
}
made = []
for name, (refs, (w, h), prompt) in JOBS.items():
    if only and name not in only:
        continue
    for sd in range(1, seeds + 1):
        g = c.h3_graph(prompt, seed=1700 + sd, width=w, height=h, ref_images=refs, prefix=f"people/{name}")
        files, sec = c.run(g, OUT, f"{name}_s{sd}")
        made += files
        print(name, sd, f"{sec}s", flush=True)
c.free()
W, Hh = 480, 320
im = Image.new("RGB", (seeds * (W + 10) + 10, ((len(made) + seeds - 1) // seeds) * (Hh + 30) + 10), (40, 40, 40))
d = ImageDraw.Draw(im)
for i, f in enumerate(made):
    x, y = 10 + (i % seeds) * (W + 10), 10 + (i // seeds) * (Hh + 30)
    t = Image.open(f).convert("RGB"); t.thumbnail((W, Hh))
    im.paste(t, (x, y + 24)); d.text((x, y + 4), os.path.basename(f), fill=(255, 210, 120))
im.save(os.path.join(OUT, "_sheet.jpg" if not only else "_sheet_" + "_".join(only) + ".jpg"), quality=85)
