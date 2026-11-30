"""2026-11-28 B-1 (the father, the night of last year's anniversary 2025.5.7, 흐름_재설계 5장 1막): paper-cutout
silhouettes on plain white, one image per photo-cut, like B-3 (memory_cutouts_b3.py). The father: broad shoulders,
short hair, a bottle (기억 연출 규칙: 사람 구별). Doyun is 20. The blow itself is never shown: cut 2 stops at the
raised hand.
usage: python assets/concept/memory_cutouts_b1.py <3d folder> [--seeds 3]
Out: assets/concept/memory_ref_2026-11-26/b1_cutouts/cut<n>_s<seed>.png + _sheet.jpg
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
OUT = os.path.join(here, "memory_ref_2026-11-26", "b1_cutouts")
os.makedirs(OUT, exist_ok=True)

STYLE = ("A single flat cut-out made from matte black construction paper, photographed straight-on on a pure white "
         "background, like a shadow-puppet theatre piece. Pure solid black silhouette with no interior detail, no face, "
         "no features, no gradients; only the outline tells the pose. Edges cut with scissors: slightly irregular, a "
         "hair-thin pale paper edge visible along the cut. Full bodies from head to feet, feet on one ground line near "
         "the bottom, nothing cropped. No floor, no shadow, no props except those named, no text. ")
FATHER = ("THE FATHER: a heavy-set man about 52, broad shoulders, short cropped hair, an untucked loose shirt with "
          "sleeves pushed up, slacks; drunk, his posture slack and unsteady. ")
SON = ("THE SON: a slim young man about 20, short hair, a hooded sweatshirt and jeans, a head shorter than the father. ")
CUTS = {
    "cut1": FATHER + "One figure. He stands facing right in profile, swaying, slightly hunched, head lowered, one arm "
            "hanging with a glass bottle held loosely by the neck, the other hand braced out in front of him as if "
            "against a door frame.",
    "cut2": "Two figures side by side. " + FATHER + SON + "The father on the left facing right raises one open hand high "
            "above his shoulder as if about to strike; the son on the right faces him and flinches, turning his face "
            "away, one forearm half raised. Frozen just before anything happens.",
    "cut3": FATHER + "One figure. He stands facing right in profile, his arm swept out low and to the side after striking "
            "something; a small rectangular picture frame tumbles in the air just past his hand. A glass bottle in his "
            "other hand.",
    "cut4": FATHER + "One figure. He stands facing right in profile, both hands at chest height tearing a sheet off a "
            "small hanging wall calendar, the torn sheet in one hand, the rest of the calendar in the other.",
    "cut5": FATHER + "One figure. He is turning away, seen three-quarter from behind, head bowed, looking down at a small "
            "photograph held in one hand at his side; a glass bottle hangs from his other hand.",
    # 2026-11-28 user ("마지막 컷: 돌아서는 뒷모습"): the first cut5 drafts all came out in side view
    "cut5b": FATHER + "One figure, seen from directly behind: his back is to the viewer and his face cannot be seen. He is "
             "walking away from the viewer, mid-stride, shoulders slumped, head bowed. One arm hangs at his side with a "
             "small rectangular photograph pinched between his fingers, sticking out from his hand; the other hand hangs "
             "with a glass bottle held by the neck. Rear view, back of the head, back of the shirt.",
}

made = []
for cut, pose in CUTS.items():
    if only and cut not in only:
        continue
    for sd in range(1, seeds + 1):
        g = c.h3_graph(STYLE + pose, seed=1300 + sd, width=1536, height=1024, prefix=f"memory_ref/b1_{cut}")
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
