"""2026-11-28 B-3 in the game: the chosen paper cutouts (b3_cutouts/cut*_s1) made into the textures the MemoryScene
quad shows, with the same treatment as the approved storyboard (memory_b3_storyboard.py): solid black paper, a thin
pale cut edge brighter at the top, and for the blurred memory a soft (about 4 px at 1080p screen size) pre-blurred copy
that stays solid inside (the 1st storyboard pass at 9 px + translucent vanished).
Each canvas: 1024 px tall, the figure group 940 px tall, feet 16 px above the bottom edge (MemoryScene uses these).
Out: unity/Assets/Resources/Memory/B3/cut<n>_sharp.png, cut<n>_blur.png, floor_shadow.png
2026-11-28: also for the other memories: python assets/concept/memory_b3_textures.py B1 b1_cutouts 1:s1,2:s1,3:s2,4:s1,5:s2"""
import sys
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

H = os.path.dirname(os.path.abspath(__file__))
SCENE = sys.argv[1] if len(sys.argv) > 1 else "B3"
SRC = os.path.join(H, "memory_ref_2026-11-26", sys.argv[2] if len(sys.argv) > 2 else "b3_cutouts")
PICK = dict(p.split(":") for p in sys.argv[3].split(",")) if len(sys.argv) > 3 else {str(n): "s1" for n in range(1, 5)}
OUT = os.path.join(H, "..", "..", "unity", "Assets", "Resources", "Memory", SCENE)
FILL = int(os.environ.get("MEMORY_FILL", "2500"))   # enclosed white areas smaller than this become paper (B-6 white shirts: 60000)
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(3)
CANVAS_H, FIG_H, FOOT, SIDE = 1024, 940, 16, 40
BLUR = 5.5          # storyboard: 4 px on a 700 px figure; here the figure is 940 px


def src_of(v, n):
    # "s1" -> cut<n>_s1 in SRC; "b4_cut1_s1" / "cut5b_s1" -> that file in SRC; "b1_cutouts/cut5b_s1" -> another folder
    if "/" in v:
        return os.path.join(H, "memory_ref_2026-11-26", v + ".png")
    return os.path.join(SRC, (v if not v.startswith("s") else f"cut{n}_{v}") + ".png")


def mask(n):
    g = np.asarray(Image.open(src_of(PICK[str(n)], n)).convert("L")).astype(np.float32)
    m = g < 110
    lab, k = ndimage.label(~m)
    sizes = ndimage.sum(np.ones_like(g), lab, range(1, k + 1))
    for i, s in enumerate(sizes, 1):           # white strokes and small enclosed gaps inside the paper -> paper
        if s < FILL:
            m[lab == i] = True
    m = ndimage.binary_opening(m, iterations=1)
    ys, xs = np.where(m)
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def paper(m):
    h, w = m.shape
    p = (14 + rng.normal(0, 4, (h, w))).clip(0, 40)                   # matte black paper with a little fibre
    rgb = np.stack([p * 1.05, p * 0.98, p * 0.9], -1)
    edge = m & ~ndimage.binary_erosion(m, iterations=3)               # thin pale cut edge, brighter on the lit top
    lit = np.linspace(1.0, 0.35, h)[:, None] * np.ones((1, w))
    rgb[edge] = (np.array([150, 112, 62])[None, :] * lit[edge][:, None])
    return rgb.clip(0, 255).astype(np.uint8)


for n in sorted(int(k) for k in PICK):
    m = mask(n)
    s = FIG_H / m.shape[0]
    mi = Image.fromarray((m * 255).astype(np.uint8)).resize((int(m.shape[1] * s), FIG_H), Image.LANCZOS)
    m2 = np.asarray(mi) > 127
    rgb = paper(m2)
    w = m2.shape[1] + SIDE * 2
    canvas = Image.new("RGBA", (w, CANVAS_H), (14, 13, 12, 0))      # transparent pixels keep the paper colour (no dark fringe)
    top = CANVAS_H - FOOT - FIG_H
    canvas.paste(Image.fromarray(np.dstack([rgb, (m2 * 255).astype(np.uint8)])), (SIDE, top))
    # fill transparent RGB with the paper colour so bilinear filtering does not bleed white
    arr = np.asarray(canvas).copy()
    arr[arr[..., 3] == 0, :3] = (14, 13, 12)
    sharp = Image.fromarray(arr)
    sharp.save(os.path.join(OUT, f"cut{n}_sharp.png"))
    # blurred: colour and alpha blurred together, the inside stays solid paper
    r, g, b, a = sharp.split()
    a_b = a.filter(ImageFilter.GaussianBlur(BLUR))
    rgb_b = Image.merge("RGB", (r, g, b)).filter(ImageFilter.GaussianBlur(BLUR * 0.6))
    blur = Image.merge("RGBA", (*rgb_b.split(), a_b))
    blur.save(os.path.join(OUT, f"cut{n}_blur.png"))
    print(n, sharp.size)

# soft contact shadow on the floor under the feet
sh = Image.new("L", (256, 128), 0)
ImageDraw.Draw(sh).ellipse([24, 30, 232, 98], fill=200)
sh = sh.filter(ImageFilter.GaussianBlur(14))
Image.merge("RGBA", (Image.new("L", sh.size, 0),) * 3 + (sh,)).save(os.path.join(OUT, "floor_shadow.png"))
print("done")
