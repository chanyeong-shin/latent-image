# Title font mockups (2026-11-30): the teammate's title reference (thick white letters, cracked and worn) over the
# game's own title view. Background: a title capture with the current words painted out. Output: mock_*.png
import math, os, random, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "../../../../fonts_download/title_2026-11-30")
BG = sys.argv[1]
SCALE = 2  # draw at twice the capture size, closer to a real screen

def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)

BLACK = "blackhansans_BlackHanSans-Regular.ttf"
DOHYEON = "dohyeon_DoHyeon-Regular.ttf"
GUGI = "gugi_Gugi-Regular.ttf"

def background():
    im = cv2.imdecode(np.fromfile(BG, np.uint8), cv2.IMREAD_COLOR)   # cv2.imread cannot open a Korean path
    h, w = im.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    # the current words: title 잠 상 and sub-title (capture 1206x582)
    cv2.rectangle(mask, (500, 118), (710, 196), 255, -1)
    cv2.rectangle(mask, (515, 208), (695, 244), 255, -1)
    out = cv2.inpaint(im, mask, 9, cv2.INPAINT_TELEA)
    out = cv2.resize(out, (w * SCALE, h * SCALE), interpolation=cv2.INTER_CUBIC)
    return Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)).convert("RGBA")

def cracked(mask, seed, amount=1.0):
    """mask: L image of the letters. Returns L alpha with cracks, chips and wear cut out of it."""
    rnd = random.Random(seed)
    w, h = mask.size
    cut = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(cut)
    box = mask.getbbox()
    if not box: return mask
    x0, y0, x1, y1 = box
    area = (x1 - x0) * (y1 - y0)
    k = max(0.5, (y1 - y0) / 300.0)          # marks grow with the letters
    # reference: many short thin scratches, mostly lying sideways, a few longer hairline cracks
    for _ in range(int(area / 380 * amount)):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        ang = rnd.gauss(0, 0.5) + (math.pi if rnd.random() < 0.5 else 0)
        if rnd.random() < 0.25: ang += math.pi / 2
        pts = [(x, y)]
        for _ in range(rnd.randint(1, 3)):
            ang += rnd.uniform(-0.5, 0.5); step = rnd.uniform(3, 11) * k
            x += math.cos(ang) * step; y += math.sin(ang) * step; pts.append((x, y))
        d.line(pts, fill=rnd.randint(170, 255), width=max(1, int(rnd.choice([1, 1, 1, 2]) * k)))
    for _ in range(int(area / 9000 * amount)):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1); ang = rnd.uniform(0, math.tau); pts = [(x, y)]
        for _ in range(rnd.randint(5, 12)):
            ang += rnd.uniform(-0.8, 0.8); x += math.cos(ang) * rnd.uniform(4, 10) * k; y += math.sin(ang) * rnd.uniform(4, 10) * k; pts.append((x, y))
        d.line(pts, fill=255, width=1)
    a = np.asarray(mask, np.float32)
    c = np.asarray(cut.filter(ImageFilter.GaussianBlur(0.5)), np.float32) / 255.0
    # irregular chips: fine noise, only its darkest grains cut through (not round holes)
    fine = np.asarray(Image.effect_noise((w, h), 90).filter(ImageFilter.GaussianBlur(1.1 * k)), np.float32)
    chips = np.clip((fine - (190 - 25 * amount)) / 14, 0, 1)
    # worn surface: broad patches where the white thins to grey
    broad = np.asarray(Image.effect_noise((w, h), 60).filter(ImageFilter.GaussianBlur(6 * k)), np.float32)
    wear = np.clip((broad - 132) / 20, 0, 1) * 0.35 * amount
    # rough rim: the edge is bitten where the fine noise is high
    rim = np.asarray(mask.filter(ImageFilter.MinFilter(3 if k < 1 else 5)), np.float32)
    edge = (a - rim) / 255.0
    bite = np.clip((fine - 150) / 30, 0, 1)
    a = a * (1 - np.clip(c, 0, 1)) * (1 - chips * min(1, amount)) * (1 - wear) * (1 - edge * bite)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def text_mask(size, lines, W):
    """lines: [(text, font, y, tracking)] centred. Returns L mask."""
    m = Image.new("L", size, 0); d = ImageDraw.Draw(m)
    for text, f, y, track in lines:
        widths = [d.textlength(ch, font=f) for ch in text]
        total = sum(widths) + track * (len(text) - 1)
        x = (W - total) / 2
        for ch, cw in zip(text, widths):
            d.text((x, y), ch, font=f, fill=255)
            x += cw + track
    return m

def compose(bg, lines, seed, crack=1.0, ink=(236, 232, 224), shadow=0.75, glow=None, rules=None, keep_layer=None):
    W, H = bg.size
    m = Image.new("L", bg.size, 0); a = Image.new("L", bg.size, 0)
    for i, ln in enumerate(lines):
        mi = text_mask(bg.size, [ln[:4]], W)
        amt = crack * (ln[4] if len(ln) > 4 else 1.0)
        ai = cracked(mi, seed + i, amt) if amt > 0 else mi
        m = Image.fromarray(np.maximum(np.asarray(m), np.asarray(mi))); a = Image.fromarray(np.maximum(np.asarray(a), np.asarray(ai)))
    if rules:   # thin rules either side of a line, like the reference's "── 기억 ──"
        d1 = ImageDraw.Draw(m); d2 = ImageDraw.Draw(a)
        for (xa, xb, y, t) in rules:
            for dd in (d1, d2): dd.rectangle((xa, y, xb, y + t), fill=230)
    out = bg.copy()
    sh = m.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * shadow))
    out.alpha_composite(Image.merge("RGBA", (*[Image.new("L", bg.size, 0)] * 3, sh)))
    if glow:
        g = m.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * glow[3]))
        out.alpha_composite(Image.merge("RGBA", (Image.new("L", bg.size, glow[0]), Image.new("L", bg.size, glow[1]), Image.new("L", bg.size, glow[2]), g)))
    col = Image.new("RGBA", bg.size, ink + (255,)); col.putalpha(a)
    out.alpha_composite(col)
    if keep_layer is not None:   # the words and their shadow alone, for the game (drawn over the live title view)
        layer = Image.new("RGBA", bg.size, (0, 0, 0, 0))
        layer.alpha_composite(Image.merge("RGBA", (*[Image.new("L", bg.size, 0)] * 3, sh)))
        layer.alpha_composite(col)
        keep_layer.append(layer)
    return out.convert("RGB")

def main():
    bg = background()
    W, H = bg.size
    bg.convert("RGB").save(os.path.join(HERE, "bg_clean.png"))
    S = SCALE
    variants = {
        # 1: 검은고딕, 잠상 크게 + 부제 같은 글꼴, 금 간 질감 (지금 자리)
        "1_blackhan_jamsang": [("잠상", font(BLACK, 150 * S), 70 * S, 10 * S), ("닫힌 방의 기억", font(BLACK, 34 * S), 250 * S, 6 * S, 0.35)],
        # 2: 참고 그림 배치: 부제를 크게 두 줄, 잠상은 위에 작게
        "2_blackhan_ref_layout": [("잠상", font(BLACK, 30 * S), 28 * S, 18 * S, 0.3), ("닫힌 방의", font(BLACK, 100 * S), 66 * S, 4 * S), ("기억", font(BLACK, 128 * S), 166 * S, 8 * S)],
        # 3: 도현
        "3_dohyeon": [("잠상", font(DOHYEON, 160 * S), 66 * S, 12 * S), ("닫힌 방의 기억", font(DOHYEON, 38 * S), 252 * S, 6 * S, 0.35)],
        # 4: 구기
        "4_gugi": [("잠상", font(GUGI, 142 * S), 72 * S, 12 * S), ("닫힌 방의 기억", font(GUGI, 32 * S), 252 * S, 6 * S, 0.35)],
    }
    rules2 = [(395 * S, 500 * S, 236 * S, 2 * S), (706 * S, 811 * S, 236 * S, 2 * S)]
    for i, (name, lines) in enumerate(variants.items()):
        compose(bg, lines, seed=11 + i, rules=rules2 if name.startswith("2_") else None).save(os.path.join(HERE, "mock_" + name + ".png"))
    # 5: 검은고딕, 금 없이 깨끗하게 (질감만 비교)
    compose(bg, variants["1_blackhan_jamsang"], seed=1, crack=0).save(os.path.join(HERE, "mock_5_blackhan_clean.png"))
    # 6: 검은고딕 + 금 + 붉은 안전등 번짐
    compose(bg, variants["1_blackhan_jamsang"], seed=17, glow=(190, 30, 20, 0.55)).save(os.path.join(HERE, "mock_6_blackhan_redglow.png"))
    print("ok", W, H)

def round2(bg_path_out):
    """2026-11-30 user picked 2 (참고 그림 배치): '기억 옆 줄 이상함, 글자 전체 보기 좋게 내려 봐(지금 너무 위)'.
    No rules; the block sits in the middle of the dark room above the menu (menu starts at 57 % of the height)."""
    bg = background(); W, H = bg.size; S = SCALE
    dy = 40
    lines = [("잠상", font(BLACK, 28 * S), (34 + dy) * S, 18 * S, 0.3),
             ("닫힌 방의", font(BLACK, 92 * S), (70 + dy) * S, 4 * S),
             ("기억", font(BLACK, 118 * S), (162 + dy) * S, 8 * S)]
    keep = []
    compose(bg, lines, seed=12, keep_layer=keep).save(os.path.join(HERE, bg_path_out))
    layer = keep[0]; box = layer.getbbox()
    pad = 24; box = (max(0, box[0] - pad), max(0, box[1] - pad), min(W, box[2] + pad), min(H, box[3] + pad))
    block = layer.crop(box)
    out = os.path.join(HERE, "..", "..", "..", "unity", "Assets", "Resources", "UI", "title_block.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    block.save(out)
    # where it sits on the screen, as fractions of the screen (the game places it the same way at any size)
    print("block", box, "cx %.4f top %.4f h %.4f" % ((box[0] + box[2]) / 2 / W, box[1] / H, (box[3] - box[1]) / H))

if len(sys.argv) > 3 and sys.argv[3] == "round2":
    round2("mock_2b_blackhan_lower.png")
else:
    main()
