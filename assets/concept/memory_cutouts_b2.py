"""2026-11-28 B-2 (the mother and 10-year-old Doyun at the desk, rewinding a film, 시나리오_새흐름 1-2): paper-cutout
silhouettes on plain white, one image per photo-cut, as B-3 (memory_cutouts_b3.py; the same mother) and B-1.
The scenario seats her; she stands here, because the room's own folding chair stands where she would sit.
usage: python assets/concept/memory_cutouts_b2.py <3d folder> [--seeds 3] [--only cut1,cut2]
Out: assets/concept/memory_ref_2026-11-26/b2_cutouts/cut<n>_s<seed>.png + _sheet.jpg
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
OUT = os.path.join(here, "memory_ref_2026-11-26", "b2_cutouts")
os.makedirs(OUT, exist_ok=True)

STYLE = ("A single flat cut-out made from matte black construction paper, photographed straight-on on a pure white "
         "background, like a shadow-puppet theatre piece. Pure solid black silhouette with no interior detail, no face, "
         "no features, no gradients; only the outline tells the pose. Edges cut with scissors: slightly irregular, a "
         "hair-thin pale paper edge visible along the cut. Full bodies from head to feet, feet on one ground line near "
         "the bottom, nothing cropped. No floor, no shadow, no props except those named, no text. ")
PEOPLE = ("Two figures side by side, in profile: THE MOTHER, a slim woman about 38, shoulder-length straight hair, a "
          "knee-length work apron with a neck strap and waist tie, sleeves rolled to the elbow; THE SON, a small "
          "10-year-old boy, short hair, T-shirt and shorts, his head reaching her chest. ")
CUTS = {
    "cut1": PEOPLE + "The mother on the left facing right holds a small 35mm film camera upside down in both hands at chest "
            "height, looking at its underside; the boy on the right leans in on tiptoe to look, hands behind his back.",
    "cut2": PEOPLE + "The mother on the left facing right holds a small 35mm film camera raised to eye level, upside down, "
            "and presses a small button on its underside with her thumb; the boy on the right points at the camera.",
    "cut3": PEOPLE + "The mother on the left facing right holds a small 35mm film camera level at chest height and turns the "
            "little rewind crank on its top with two fingers; the boy on the right reaches one hand out toward the "
            "camera, eager to try.",
}

made = []
for cut, pose in CUTS.items():
    if only and cut not in only:
        continue
    for sd in range(1, seeds + 1):
        g = c.h3_graph(STYLE + pose, seed=1400 + sd, width=1536, height=1024, prefix=f"memory_ref/b2_{cut}")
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
