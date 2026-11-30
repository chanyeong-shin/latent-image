# 2026-11-25 reference re-compare (assets/concept/wall_2026-11-24/wall/read_s1): the in-game wall stains were a faint brown haze
# on grey. This lifts the plaster toward the draft's off-white and turns the existing stain band into ochre water
# marks with irregular, darker rims. Horizontally tileable (the walls repeat the texture every 2.7 m).
# usage: python wall_stain_boost.py <in.png> <out.png>
import sys
import numpy as np
from PIL import Image, ImageFilter

src = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32) / 255.0
H, W, _ = src.shape
rng = np.random.default_rng(7)

def tile_noise(cells, seed, rows=None):
    g = np.random.default_rng(seed).random((rows or cells, cells)).astype(np.float32)
    wide = np.concatenate([g, g, g], axis=1)                     # wrap horizontally
    im = Image.fromarray((wide * 255).astype(np.uint8)).resize((W * 3, H), Image.BICUBIC)
    return np.asarray(im).astype(np.float32)[:, W:2 * W] / 255.0

noise = 0.5 * tile_noise(6, 1) + 0.3 * tile_noise(14, 2) + 0.2 * tile_noise(40, 3)
mott = 0.6 * tile_noise(30, 4) + 0.4 * tile_noise(90, 5)
streak = 0.6 * tile_noise(70, 6, rows=5) + 0.4 * tile_noise(160, 8, rows=9)     # runs down the wall

lum = src.mean(axis=2)
base = np.median(src[int(H * 0.6):].reshape(-1, 3), axis=0)
base_lum = base.mean()
# where the old texture had its stain: darker / browner than the plaster
brown = np.clip((src[..., 0] - src[..., 2]) - (base[0] - base[2]), 0, None)
s = np.clip((base_lum - lum) / 0.10, 0, 1) * 0.6 + np.clip(brown / 0.06, 0, 1) * 0.6
s = np.asarray(Image.fromarray((np.clip(s, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255.0
v = np.linspace(0, 1, H)[:, None]                                   # 0 = top row of the image
s = s * np.clip(1.2 - v * 1.6, 0, 1)                                # marks come down from the ceiling only
mask = np.clip((s * 0.9 + (noise - 0.5) * 0.45 + (streak - 0.5) * 0.35 - 0.2) / 0.22, 0, 1)   # irregular, soft edges
mask = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255.0
soft = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(np.float32) / 255.0
rim = np.clip(mask - soft, 0, 1) * 2.2 + np.clip(soft - mask, 0, 1) * 0.6   # tide line on the inside and a faint halo

plaster = src * 0.4 + np.array([0.84, 0.82, 0.77]) * 0.6
plaster = plaster * (0.94 + 0.08 * mott[..., None])
ochre = np.array([0.76, 0.68, 0.46]) * (0.88 + 0.24 * streak[..., None])
out = plaster * (1 - mask[..., None] * 0.75) + ochre * (mask[..., None] * 0.75)
out = out * (1 - 0.28 * np.clip(rim, 0, 1)[..., None])               # darker tide lines
grime = np.clip((mott - 0.45) / 0.3, 0, 1) * np.clip((streak - 0.4) / 0.4, 0, 1)
out = out * (1 - 0.30 * (mask * grime)[..., None])                   # soft grey-black grime inside the marks
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(sys.argv[2])
print('ok', base, float(mask.mean()))
