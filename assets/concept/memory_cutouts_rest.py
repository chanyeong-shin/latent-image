"""2026-11-28 the remaining shadow memories (흐름_재설계 5장, user: "전체 다 해봐"): B-4 the father at the steel door
(2024, no words), B-5 the mother splicing tape in the armchair with 15-year-old Doyun (2020.10), B-6 the father and
16-year-old Doyun pulling on a film strip at the workbench (2021, after the funeral). Same people wording as B-1/B-2/B-3.
usage: python assets/concept/memory_cutouts_rest.py <3d folder> [--seeds 3] [--only b5_cut1,...]
Out: assets/concept/memory_ref_2026-11-26/rest_cutouts/<scene>_cut<n>_s<seed>.png + _sheet.jpg
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seeds = int(args[args.index("--seeds") + 1]) if "--seeds" in args else 3
only = args[args.index("--only") + 1].split(",") if "--only" in args else None   # e.g. --only cut5b
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c  # noqa: E402

here = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(here, "memory_ref_2026-11-26", "rest_cutouts")
os.makedirs(OUT, exist_ok=True)

STYLE = ("A single flat cut-out made from matte black construction paper, photographed straight-on on a pure white "
         "background, like a shadow-puppet theatre piece. Pure solid black silhouette with no interior detail, no face, "
         "no features, no gradients; only the outline tells the pose. Edges cut with scissors: slightly irregular, a "
         "hair-thin pale paper edge visible along the cut. Full bodies from head to feet, feet on one ground line near "
         "the bottom, nothing cropped. No floor, no shadow, no props except those named, no text. ")
FATHER = ("THE FATHER: a heavy-set man about 52, broad shoulders, short cropped hair, an untucked loose shirt with "
          "sleeves pushed up, slacks. ")
FATHER49 = ("THE FATHER: a heavy-set man about 48, broad shoulders, short cropped hair, a dark funeral suit jacket open "
            "over a white shirt, no tie. ")
MOTHER = ("THE MOTHER: a slim woman about 43, shoulder-length straight hair, a knee-length work apron with a neck strap "
          "and waist tie over a blouse, sleeves rolled to the elbow. ")
SON15 = "THE SON: a lanky 15-year-old boy, short hair, a school uniform shirt and trousers. "
SON16 = "THE SON: a thin 16-year-old boy, short hair, a plain black mourning shirt and trousers. "
CUTS = {
    "b4_cut1": FATHER + "One figure, seen from the front, standing in a doorway: one hand gripping a door handle at his "
               "side, head bowed low, shoulders slumped, a glass bottle hanging from the other hand. Not entering.",
    "b5_cut1": "Two figures. " + MOTHER + SON15 + "The mother sits in a deep upholstered armchair in profile facing right, "
               "a cassette tape on her lap with a loop of loose tape between her fingers; the boy on the right leans on "
               "the armchair's arm, looking down at her hands.",
    "b5_cut2": "Two figures. " + MOTHER + SON15 + "The mother sits in a deep upholstered armchair in profile facing right, "
               "cutting a strand of tape at a slant with small scissors held up near her face; the boy on the right "
               "leans on the armchair's arm, watching.",
    "b5_cut3": "Two figures. " + MOTHER + SON15 + "The mother sits in a deep upholstered armchair in profile facing right, "
               "holding up the mended cassette tape toward the boy with a smile; the boy on the right reaches to take it.",
    "b6_cut1": "Two figures. " + FATHER49 + SON16 + "The boy on the right, in profile facing left, clutches a long strip of "
               "photographic film to his chest with both arms; the father on the left faces him, one hand reaching out "
               "toward the film.",
    "b6_cut2": "Two figures. " + FATHER49 + SON16 + "The father on the left and the boy on the right, both in profile, each "
               "grip one end of a long strip of photographic film stretched taut between them, leaning back, tense.",
    "b6_cut3": "Two figures. " + FATHER49 + SON16 + "The father on the left, in profile facing right, has let go: his "
               "empty hand drops, head turned away; the boy on the right holds the loose strip of photographic film "
               "against his chest, the film's end hanging down.",
}

made = []
for cut, pose in CUTS.items():
    if only and cut not in only:
        continue
    for sd in range(1, seeds + 1):
        g = c.h3_graph(STYLE + pose, seed=1600 + sd, width=1536, height=1024, prefix=f"memory_ref/rest_{cut}")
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
im.save(os.path.join(OUT, "_sheet.jpg" if not only else f"_sheet_{'_'.join(only)}.jpg"), quality=85)
