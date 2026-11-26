"""2026-11-26 B-3 vertical slice storyboard: the chosen paper cutouts (b3_cutouts/cut*_s1) alpha-cut and composited into
the locked memory shot rendered from the Unity scene (b3_storyboard/shot_amber.png, camera (-0.55,1.55,-0.55) looking at
(1.7,1.0,0.25), fov 58, act-2 amber). Placement from WorldToScreenPoint: figures stand 0.5 m in front of the sink.
This is how the game itself can do it (a cutout quad per cut, a blurred and a sharp texture) - not an AI repaint.
Out: b3_storyboard/f<n>.png + _storyboard.jpg"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
from scipy import ndimage

H = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(H, "memory_ref_2026-11-26")
SB = os.path.join(D, "b3_storyboard")
plate = Image.open(os.path.join(SB, "shot_amber.png")).convert("RGB")
W, Hh = plate.size
FONT = "C:/Windows/Fonts/HANBatang.ttf"
rng = np.random.default_rng(3)


def cutout(n):
    g = np.asarray(Image.open(os.path.join(D, "b3_cutouts", f"cut{n}_s1.png")).convert("L")).astype(np.float32)
    m = g < 110
    lab, k = ndimage.label(~m)
    sizes = ndimage.sum(np.ones_like(g), lab, range(1, k + 1))
    for i, s in enumerate(sizes, 1):           # white strokes and small enclosed gaps inside the paper -> paper
        if s < 2500:
            m[lab == i] = True
    m = ndimage.binary_opening(m, iterations=1)
    ys, xs = np.where(m)
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = m.shape
    paper = (14 + rng.normal(0, 4, (h, w))).clip(0, 40)          # matte black paper with a little fibre
    rgb = np.stack([paper * 1.05, paper * 0.98, paper * 0.9], -1)
    edge = m & ~ndimage.binary_erosion(m, iterations=2)               # thin pale cut edge, brighter on the lit top
    lit = np.linspace(1.0, 0.35, h)[:, None] * np.ones((1, w))
    rgb[edge] = (np.array([150, 112, 62])[None, :] * lit[edge][:, None])
    a = (m * 255).astype(np.uint8)
    return Image.fromarray(np.dstack([rgb.clip(0, 255).astype(np.uint8), a]), "RGBA")


def place(img, cut, blur):
    # the group: feet on y=985 at the sink front, mother 680 px tall -> figure bbox height ~ 690
    target_h = 700
    s = target_h / cut.height
    c = cut.resize((int(cut.width * s), target_h), Image.LANCZOS)
    x0, y0 = 930 - c.width // 2, 990 - target_h
    out = img.copy()
    sh = Image.new("L", out.size, 0)                                  # soft contact shadow on the floor
    ImageDraw.Draw(sh).ellipse([x0 + 20, 970, x0 + c.width - 20, 1010], fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    out = Image.composite(Image.new("RGB", out.size, (0, 0, 0)), out, sh)
    if blur:   # out of focus like a soft print, but still solid paper - readability first (1st pass at 9 px vanished)
        c = c.filter(ImageFilter.GaussianBlur(4))
    out.paste(c, (x0, y0), c)
    return out


def dim(img, k):
    return ImageEnhance.Brightness(img).enhance(k)


def vignette(img, strength):
    v = Image.new("L", img.size, 0)
    ImageDraw.Draw(v).ellipse([-W * 0.15, -Hh * 0.2, W * 1.15, Hh * 1.2], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(220)).point(lambda p: int(255 - (255 - p) * strength))
    return Image.composite(img, Image.new("RGB", img.size, (0, 0, 0)), v)


def sub(img, who, line, sfx=None):
    out = img.copy()
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype(FONT, 42)
    fs = ImageFont.truetype(FONT, 28)
    y = Hh * 0.86
    if sfx:
        tw = d.textlength(sfx, font=fs)
        d.text(((W - tw) / 2 + 2, y - 52 + 2), sfx, font=fs, fill=(0, 0, 0))
        d.text(((W - tw) / 2, y - 52), sfx, font=fs, fill=(190, 180, 165))
    if line:
        txt = (who + "   " if who else "") + line
        tw = d.textlength(txt, font=f)
        d.text(((W - tw) / 2 + 2, y + 2), txt, font=f, fill=(0, 0, 0))
        d.text(((W - tw) / 2, y), txt, font=f, fill=(240, 228, 205) if who == "엄마" else (215, 215, 220))
    return out


def glow(img, cx, cy, r):
    g = Image.new("L", img.size, 0)
    ImageDraw.Draw(g).ellipse([cx - r, cy - r * 1.6, cx + r, cy + r * 1.6], fill=255)
    g = g.filter(ImageFilter.GaussianBlur(r * 0.7))
    warm = Image.new("RGB", img.size, (255, 214, 150))
    return Image.composite(warm, img, g.point(lambda p: int(p * 0.45)))


def backlight(img):
    # shadow-theatre rule: a black cutout reads only against light. In the memory a warm wash rises on the wall and
    # counter behind the figures (a spot light in the game) while the room's edges fall off.
    g = Image.new("L", img.size, 0)
    ImageDraw.Draw(g).ellipse([560, 260, 1320, 1080], fill=255)
    g = g.filter(ImageFilter.GaussianBlur(150))
    warm = Image.new("RGB", img.size, (236, 176, 104))
    return Image.composite(warm, img, g.point(lambda p: int(p * 0.62)))


mem = vignette(backlight(dim(plate, 0.8)), 0.8)                # memory: edges close in, light rises behind the people
cuts = [cutout(i) for i in range(1, 5)]
frames = [
    ("f0", sub(plate, None, None), "지금: 싱크대 앞으로 다가간다"),
    ("f1", sub(vignette(Image.blend(plate, Image.new("RGB", plate.size, (255, 190, 120)), 0.35), 0.5), None, None, "[안전등이 한 번 깜빡인다. 삐— 귀가 울린다]"), "시작 신호 (시점 고정)"),
    ("f2", sub(place(mem, cuts[0], True), "엄마", "현상액은.. 물이랑 반반..", "[찰칵]"), "컷 1 · 흐릿함"),
    ("f3", sub(place(mem, cuts[1], True), "엄마", "정지액은 아주 묽게.. 스무 칸에 한 칸..", "[찰칵]"), "컷 2 · 흐릿함"),
    ("f4", sub(place(mem, cuts[2], True), "엄마", "정착액은.. 다섯 칸에.. 한 칸..", "[찰칵]"), "컷 3 · 흐릿함"),
    ("f5", sub(place(mem, cuts[3], True), "엄마", "집게는 자기 트레이에만.. 섞이면 ……", "[찰칵]"), "컷 4 · 흐릿함 (뒷말이 묻힘)"),
    ("f6", sub(glow(plate, 893, 492, 46), None, "…반반. 스무 칸. 다섯 칸."), "끝: 그림자가 사라지고 실린더가 빛남. 혼잣말"),
    ("f7", sub(place(mem, cuts[3], False), "엄마", "..섞이면 사진 다 죽어. 잘했네, 다음엔 네가 해 봐.", "[찰칵 — 맑은 소리]"), "희석을 마치면: 끊겼던 컷 4가 선명하게, 뒷말까지"),
]
for name, im, _ in frames:
    im.save(os.path.join(SB, name + ".png"))
lf = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 24)
tw, th = 760, 428
sheet = Image.new("RGB", (2 * tw + 30, 4 * (th + 44) + 10), (16, 16, 16))
d = ImageDraw.Draw(sheet)
for i, (name, im, label) in enumerate(frames):
    x, y = 10 + (i % 2) * (tw + 10), 10 + (i // 2) * (th + 44)
    d.text((x, y), f"{i}. {label}", font=lf, fill=(255, 200, 110))
    sheet.paste(im.resize((tw, th)), (x, y + 36))
sheet.save(os.path.join(SB, "_storyboard.jpg"), quality=88)
print("ok")
