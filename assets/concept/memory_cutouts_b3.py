"""2026-11-26 vertical slice B-3 (mother & 12-year-old son at the developing trays): the paper-cutout silhouettes on
plain white, one image per photo-cut, to be alpha-cut and stood in the room as quads. Same character wording every cut
so the people stay the same people (the first drafts drifted in the child's age).
usage: python assets/concept/memory_cutouts_b3.py <3d folder> [--seeds 3]
Out: assets/concept/memory_ref_2026-11-26/b3_cutouts/cut<n>_s<seed>.png + _sheet.jpg
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seeds = int(args[args.index("--seeds") + 1]) if "--seeds" in args else 3
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c  # noqa: E402

here = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(here, "memory_ref_2026-11-26", "b3_cutouts")
os.makedirs(OUT, exist_ok=True)

STYLE = ("A single flat cut-out made from matte black construction paper, photographed straight-on on a pure white "
         "background, like a shadow-puppet theatre piece. Pure solid black silhouette with no interior detail, no face, "
         "no features, no gradients; only the outline tells the pose. Edges cut with scissors: slightly irregular, a "
         "hair-thin pale paper edge visible along the cut. Full bodies from head to feet, feet on one ground line near "
         "the bottom, nothing cropped. No floor, no shadow, no props except those named, no text. ")
PEOPLE = ("Two figures side by side, in profile or three-quarter: THE MOTHER, a slim woman about 40, shoulder-length "
          "straight hair, a knee-length work apron with a neck strap and waist tie, sleeves rolled to the elbow; "
          "THE SON, a thin 12-year-old boy, short hair, T-shirt and shorts, his head reaching her shoulder. ")
CUTS = {
    "cut1": "The mother stands on the left facing right, holding a tall slim measuring cylinder up at her eye level with "
            "one hand, as if showing it; the son stands on the right facing her, up on tiptoe, leaning in to look at "
            "the cylinder.",
    "cut2": "The mother on the left facing right tilts a medicine-style bottle with one hand and pours into the measuring "
            "cylinder held in her other hand at chest height; the son on the right faces her, hands on the edge of an "
            "invisible counter, watching closely.",
    "cut3": "The mother on the left facing right holds up one hand with fingers spread wide open toward the son, "
            "counting; the son on the right faces her and copies the gesture, his hand raised with fingers spread.",
    "cut4": "The mother on the left facing right leans slightly forward and lays a pair of small print tongs down with one "
            "hand at waist height; the son on the right faces her, smiling posture, one hand reaching to take the next "
            "pair of tongs from her other hand.",
}

made = []
for cut, pose in CUTS.items():
    for sd in range(1, seeds + 1):
        g = c.h3_graph(STYLE + PEOPLE + pose, seed=1200 + sd, width=1536, height=1024, prefix=f"memory_ref/b3_{cut}")
        files, sec = c.run(g, OUT, f"{cut}_s{sd}")
        made += files
        print(cut, sd, f"{sec}s", flush=True)
c.free()

font = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 22)
W, H = 480, 320
cols = seeds
im = Image.new("RGB", (cols * (W + 10) + 10, len(CUTS) * (H + 36) + 10), (40, 40, 40))
dr = ImageDraw.Draw(im)
for i, f in enumerate(made):
    x, y = 10 + (i % cols) * (W + 10), 10 + (i // cols) * (H + 36)
    im.paste(Image.open(f).convert("RGB").resize((W, H)), (x, y + 30))
    dr.text((x, y + 2), os.path.basename(f), fill=(255, 210, 120), font=font)
im.save(os.path.join(OUT, "_sheet.jpg"), quality=85)
