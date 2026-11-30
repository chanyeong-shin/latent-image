# -*- coding: utf-8 -*-
"""잠상 3판: 종이·사진 그림(T01~T13, N10·N14·N16)을 PIL로 만든다.
글은 전부 unity/Assets/Resources/Story/steps3.json 에서 key로 읽어 온다(직접 적지 않는다).
실행: python make_paper_textures.py   (레포 어디서든)
"""
import json, sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageChops

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = REPO / "unity/Assets/Resources/Story/Tex"
SRC = HERE / "src_엄마그림"
STEPS = REPO / "unity/Assets/Resources/Story/steps3.json"
PEN = str(REPO / "docs/design_review/v5/fx/pen.ttf")
GOTHB = r"C:\Windows\Fonts\malgunbd.ttf"
GOTH = r"C:\Windows\Fonts\malgun.ttf"
SERIFB = r"C:\Windows\Fonts\HANBatangB.ttf"
SERIF = r"C:\Windows\Fonts\HANBatang.ttf"
OUT.mkdir(parents=True, exist_ok=True)

PENCIL = (44, 42, 50)
REDPEN = (150, 22, 28)       # 빨간 불 아래에서도 종이와 구분되게 어두운 빨강
PRINTK = (30, 28, 26)

# ---------------------------------------------------------------- 게임 글
KEYS = {}
def _walk(o):
    if isinstance(o, dict):
        if "key" in o and "t" in o:
            if o["key"] in KEYS and KEYS[o["key"]] != o["t"]:
                print("!! 같은 key에 다른 글:", o["key"])
            KEYS[o["key"]] = o["t"]
        for v in o.values(): _walk(v)
    elif isinstance(o, list):
        for v in o: _walk(v)
_walk(json.load(open(STEPS, encoding="utf-8")))
def G(key): return KEYS[key]

MANIFEST = []   # dict(id,file,size,cm,where,texts=[(key,text,px)],note)
PROBLEMS = []

# ---------------------------------------------------------------- 바탕
def paper_tex(w, h, base, grain=5.0, age=0.6, seed=0):
    r = np.random.default_rng(seed)
    n = r.normal(0, grain, (h, w, 1))
    low = Image.fromarray((r.random((h // 48 + 2, w // 48 + 2)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)
    low = (np.asarray(low, float) / 255 - 0.5)[..., None] * 20 * age
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(float)
    edge = np.clip(1 - d / (0.10 * min(w, h)), 0, 1)[..., None] ** 2 * 26 * age
    arr = np.array(base, float)[None, None, :] + n + low - edge * np.array([1.0, 1.2, 1.6])
    # 섬유 같은 잔 점
    k = int(w * h / 9000 * age)
    for _ in range(k):
        x, y = r.integers(0, w), r.integers(0, h)
        arr[y:y + 2, x:x + r.integers(1, 4)] -= r.uniform(8, 22)
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))

class Sheet:
    def __init__(s, w, h, transparent=True):
        s.w, s.h = w, h
        s.rgb = Image.new("RGB", (w, h), (0, 0, 0))
        s.a = Image.new("L", (w, h), 0 if transparent else 255)
        s.ink = Image.new("L", (w, h), 0)     # 글자가 찍힌 자리
        s.zone = Image.new("L", (w, h), 0)    # 글자가 있어도 되는 자리(종이 안쪽)
        s.texts = []
    def paper(s, box, base, seed=0, grain=5.0, age=0.6, poly=None, inset=10):
        x0, y0, x1, y1 = box
        tex = paper_tex(x1 - x0, y1 - y0, base, grain, age, seed)
        m = Image.new("L", (s.w, s.h), 0)
        if poly: ImageDraw.Draw(m).polygon(poly, fill=255)
        else: ImageDraw.Draw(m).rectangle([x0, y0, x1 - 1, y1 - 1], fill=255)
        full = Image.new("RGB", (s.w, s.h)); full.paste(tex, (x0, y0))
        s.rgb.paste(full, (0, 0), m)
        s.a = ImageChops.lighter(s.a, m)
        z = m.filter(ImageFilter.MinFilter(inset * 2 + 1))
        s.zone = ImageChops.lighter(s.zone, z)
        return m
    def blend(s, color, mask):
        s.rgb.paste(Image.new("RGB", (s.w, s.h), color), (0, 0), mask)
    def text(s, key_or_text, box, font, size, color, hand=True, align="left", valign="top",
             gap=1.12, min_size=28, seed=0, nowrap=False, alpha=255, key=None, underline=False, bold=0):
        text = G(key_or_text) if key_or_text in KEYS else key_or_text
        key = key or (key_or_text if key_or_text in KEYS else "-")
        x0, y0, x1, y1 = box
        while True:
            f = ImageFont.truetype(font, size)
            lines = [text] if nowrap else wrap(text, f, x1 - x0)
            lh = int(size * gap)
            if max(f.getlength(l) for l in lines) <= x1 - x0 and lh * len(lines) <= y1 - y0: break
            size -= 2
            if size < min_size:
                PROBLEMS.append(f"글자가 상자에 안 들어감: {text!r} ({key})"); break
        if "".join(lines).replace(" ", "") != text.replace(" ", "").replace("\n", ""):
            PROBLEMS.append(f"줄바꿈 뒤 글이 달라짐: {text!r}")
        r = np.random.default_rng(seed + 7)
        y = y0 + (0 if valign == "top" else ((y1 - y0) - lh * len(lines)) // (2 if valign == "middle" else 1))
        for l in lines:
            lw = int(f.getlength(l)) + 24
            layer = Image.new("L", (lw, int(size * 1.6)), 0)
            d = ImageDraw.Draw(layer)
            d.text((12, int(size * 0.2)), l, font=f, fill=255, stroke_width=bold, stroke_fill=255)
            if underline:
                yy = int(size * 1.28)
                pts = [(12 + i, yy + int(2 * math.sin(i / 37.0 + seed))) for i in range(0, lw - 24, 6)]
                d.line(pts, fill=255, width=max(3, size // 16))
            if hand:
                layer = layer.rotate(float(r.uniform(-0.9, 0.9)), resample=Image.BICUBIC)
                nz = Image.fromarray((r.uniform(0.70, 1.0, (layer.height // 2 + 1, layer.width // 2 + 1)) * 255).astype("uint8")).resize(layer.size, Image.BILINEAR)
                layer = ImageChops.multiply(layer, nz).filter(ImageFilter.GaussianBlur(0.45))
            if alpha < 255: layer = layer.point(lambda v: v * alpha // 255)
            slack = (x1 - x0) - (lw - 24)
            px = x0 - 12 + (0 if align == "left" else slack // 2 if align == "center" else slack)
            if hand and align == "left": px += int(r.integers(0, max(1, min(10, slack))))
            py = y - int(size * 0.2) + (int(r.integers(-2, 3)) if hand else 0)
            full = Image.new("L", (s.w, s.h), 0); full.paste(layer, (px, py))
            s.blend(color, full)
            s.ink = ImageChops.lighter(s.ink, full)
            y += lh
        s.texts.append((key, text, size))
        return y, size
    def tape(s, box, color=(214, 196, 150), a=235, seed=0, ang=0.0, writable=False):
        """종이테이프(마스킹테이프). 양 끝은 손으로 뜯은 톱니."""
        x0, y0, x1, y1 = box
        r = np.random.default_rng(seed + 31)
        w, h = x1 - x0, y1 - y0
        m = Image.new("L", (w + 40, h + 40), 0)
        pts = [(20, 20)]
        pts += [(20 + w, 20)]
        n = max(4, h // 9)
        pts += [(20 + w + int(r.integers(-6, 5)), 20 + h * i // n) for i in range(1, n)]
        pts += [(20 + w, 20 + h), (20, 20 + h)]
        pts += [(20 + int(r.integers(-5, 6)), 20 + h - h * i // n) for i in range(1, n)]
        ImageDraw.Draw(m).polygon(pts, fill=255)
        tex = paper_tex(w + 40, h + 40, color, grain=4, age=0.25, seed=seed)
        arr = np.asarray(tex, float)
        stripe = (np.sin(np.arange(w + 40) / 2.3 + seed) * 3 + r.normal(0, 2, w + 40))[None, :, None]
        tex = Image.fromarray(np.clip(arr + stripe, 0, 255).astype("uint8"))
        if ang:
            m = m.rotate(ang, resample=Image.BICUBIC, expand=True)
            tex = tex.rotate(ang, resample=Image.BICUBIC, expand=True)
        ox, oy = x0 - 20 - (m.width - w - 40) // 2, y0 - 20 - (m.height - h - 40) // 2
        full = Image.new("L", (s.w, s.h), 0); full.paste(m, (ox, oy))
        ft = Image.new("RGB", (s.w, s.h)); ft.paste(tex, (ox, oy))
        # 테이프 아래 종이가 살짝 비친다
        under = s.rgb.copy()
        mixed = Image.blend(under, ft, a / 255.0)
        had = s.a.copy()
        s.rgb.paste(ft, (0, 0), ImageChops.multiply(full, ImageChops.invert(had)))
        s.rgb.paste(mixed, (0, 0), ImageChops.multiply(full, had))
        s.a = ImageChops.lighter(s.a, full)
        if writable: s.zone = ImageChops.lighter(s.zone, full.filter(ImageFilter.MinFilter(13)))
        return full
    def pin(s, cx, cy, color=(170, 30, 34), rad=17):
        sh = Image.new("L", (s.w, s.h), 0)
        ImageDraw.Draw(sh).ellipse([cx - rad + 5, cy - rad + 7, cx + rad + 5, cy + rad + 7], fill=110)
        sh = sh.filter(ImageFilter.GaussianBlur(4))
        s.rgb.paste(Image.new("RGB", (s.w, s.h), (20, 16, 12)), (0, 0), ImageChops.multiply(sh, s.a))
        d = ImageDraw.Draw(s.rgb)
        d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=color, outline=tuple(int(c * 0.6) for c in color), width=2)
        d.ellipse([cx - rad * 0.5, cy - rad * 0.6, cx - rad * 0.05, cy - rad * 0.15], fill=tuple(min(255, c + 110) for c in color))
        ImageDraw.Draw(s.a).ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=255)
    def rotate(s, ang):
        s.rgb = s.rgb.rotate(ang, resample=Image.BICUBIC)
        s.a = s.a.rotate(ang, resample=Image.BICUBIC)
        s.ink = s.ink.rotate(ang, resample=Image.BICUBIC)
        s.zone = s.zone.rotate(ang, resample=Image.BICUBIC)
    def save(s, name, id_, cm, where, note="", opaque=False):
        ink = np.asarray(s.ink) > 90
        bad = int((ink & (np.asarray(s.zone) < 128)).sum())
        if bad > 0: PROBLEMS.append(f"{name}: 글자가 종이 밖/가장자리에 {bad}px")
        if opaque: im = s.rgb
        else:
            im = s.rgb.convert("RGBA"); im.putalpha(s.a)
            im = bleed(im)
        im.save(OUT / name)
        MANIFEST.append(dict(id=id_, file=name, size=im.size, cm=cm, where=where, texts=list(s.texts), note=note))
        return im

def bleed(im):
    """투명한 곳의 색을 가장자리 색으로 채운다(유니티에서 검은 테두리가 번지지 않게)."""
    a = im.getchannel("A")
    rgb = im.convert("RGB")
    cur = rgb.copy(); m = a.point(lambda v: 255 if v > 8 else 0)
    for _ in range(6):
        big = cur.filter(ImageFilter.MaxFilter(5))
        cur = Image.composite(cur, big, m)
        m = m.filter(ImageFilter.MaxFilter(5))
    out = Image.composite(rgb, cur, a.point(lambda v: 255 if v > 8 else 0)).convert("RGBA")
    out.putalpha(a)
    return out

def wrap(text, f, maxw):
    out = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split(" "):
            t = (cur + " " + w) if cur else w
            if f.getlength(t) <= maxw or not cur: cur = t
            else: out.append(cur); cur = w
        out.append(cur)
    return out

def reg(id_, name, im, cm, where, texts=(), note=""):
    MANIFEST.append(dict(id=id_, file=name, size=im.size, cm=cm, where=where, texts=list(texts), note=note))

def jag(p0, p1, n, amp, r):
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    pts, off = [], 0.0
    for i in range(n + 1):
        t = i / n
        off = off * 0.7 + r.normal(0, amp)
        pts.append((x0 + (x1 - x0) * t + nx * off, y0 + (y1 - y0) * t + ny * off))
    return pts

# ---------------------------------------------------------------- 사진
PW, PH, PB = 1024, 684, 30          # 인화지 한 장(3:2), 흰 테두리 30px
IW, IH = PW - 2 * PB, PH - 2 * PB

def load_gray(name, size=(IW, IH)):
    g = Image.open(SRC / name).convert("L")
    g = ImageOps.fit(g, size, Image.LANCZOS)
    return g.filter(ImageFilter.UnsharpMask(1.6, 60, 2))

def tone(g, seed=0, grain=3.0):
    a = np.asarray(g, float) / 255
    r = np.random.default_rng(seed)
    a = a + r.normal(0, grain / 255, a.shape)
    lo, hi = np.array([24, 22, 22.0]), np.array([238, 235, 226.0])
    return Image.fromarray(np.clip(lo + (hi - lo) * np.clip(a, 0, 1)[..., None], 0, 255).astype("uint8"))

def blank_print(seed=3):
    return paper_tex(PW, PH, (244, 242, 236), grain=2.2, age=0.12, seed=seed)

def make_print(inner_rgb, seed=3):
    p = blank_print(seed); p.paste(inner_rgb, (PB, PB)); return p

def photos():
    srcs = dict(T01_frame1=("frame1_smile.png", "T01", "① 우산 들고 웃는 엄마(흰 입). a-04 잔상, 인화 결과, 건조줄, 액자"),
                T02_frame2=("frame2_nomark.png", "T02", "② 달려오는 엄마(표정 없음). 맑은 길에서 뽑는 둘째 장"),
                T03_frame3=("frame3_nomark.png", "T03", "③ 길 위의 엄마(표정 없음). 맑은 길에서 뽑는 셋째 장"),
                T02_frame2_eyes=("frame2_eyes.png", "T02", "② 눈이 보이는 판(희망 엔딩 j-02에서 내려다볼 때)"),
                T03_frame3_smile=("frame3_smile.png", "T03", "③ 웃는 판(희망 엔딩 j-02 끝에 1.5초에 걸쳐 나타남)"))
    for i, (nm, (f, id_, where)) in enumerate(srcs.items()):
        im = make_print(tone(load_gray(f), seed=i))
        im.save(OUT / f"{nm}.png")
        reg(id_, f"{nm}.png", im, "15 × 10", where, note=f"원본 {f} (708×472를 키움)")

def dev_stages():
    g = load_gray("frame1_smile.png")
    a = np.asarray(g, float) / 255
    from scipy import ndimage
    lab, n = ndimage.label(a < 0.10)                       # 큰 검은 덩어리(엄마·우산·손)만 남긴다
    sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    keep = np.isin(lab, [i + 1 for i, sz in enumerate(sizes) if sz > 2500])
    m = Image.fromarray((keep * 255).astype("uint8"))
    m = m.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.MinFilter(15))
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(5)), float) / 255
    r = np.random.default_rng(12)
    blot = Image.fromarray((r.random((IH // 40 + 2, IW // 40 + 2)) * 255).astype("uint8")).resize((IW, IH), Image.BICUBIC).filter(ImageFilter.GaussianBlur(12))
    blot = (np.asarray(blot, float) / 255 - 0.5) * 0.5
    bg = [0.0, 0.30, 0.58, 0.82, 1.0, 1.0]
    si = [0.0, 0.0, 0.05, 0.22, 0.60, 1.0]
    t = 1 - a
    full = np.asarray(tone(g, seed=0), float)
    white = np.asarray(blank_print().crop((PB, PB, PB + IW, PB + IH)), float)
    b = blank_print(); b.save(OUT / "T12_print_blank.png")
    reg("T12", "T12_print_blank.png", b, "15 × 10", "빛을 쬐기 전·현상 전 인화지(이젤 위, 트레이에 넣는 순간)")
    for k in range(6):
        amt = bg[k] * (1 - m) + si[k] * m
        if 0 < k < 5: amt = np.clip(amt * (1 + blot * (1 - amt)), 0, 1)
        d = np.clip(amt * 1.6 - (1 - t) * 0.6, 0, 1)
        d = np.where(amt >= 0.999, 1.0, d)[..., None]
        img = white + (full - white) * d
        im = make_print(Image.fromarray(np.clip(img, 0, 255).astype("uint8")))
        im.save(OUT / f"T12_dev_{k}.png")
        reg("T12", f"T12_dev_{k}.png", im, "15 × 10", f"현상 트레이 속 ①번 사진, 흔든 만큼 {k}/5 (거리가 먼저, 엄마 윤곽이 마지막)", note="0은 빈 종이와 같고 5는 T01과 같다")

def frame_photo():
    W, H = 1024, 768
    mat = paper_tex(W, H, (236, 231, 218), grain=3, age=0.3, seed=40)
    wx, wy, ww, wh = 137, 134, 750, 500
    inner = tone(load_gray("frame1_smile.png", (ww, wh)), seed=0)
    d = ImageDraw.Draw(mat)
    d.rectangle([wx - 10, wy - 10, wx + ww + 9, wy + wh + 9], fill=(250, 247, 238))
    d.line([(wx - 10, wy + wh + 9), (wx + ww + 9, wy + wh + 9), (wx + ww + 9, wy - 10)], fill=(255, 254, 250), width=3)
    d.line([(wx - 10, wy + wh + 9), (wx - 10, wy - 10), (wx + ww + 9, wy - 10)], fill=(186, 178, 160), width=3)
    mat.paste(inner, (wx, wy))
    sh = Image.new("L", (W, H), 0); ds = ImageDraw.Draw(sh)
    ds.rectangle([wx, wy, wx + ww, wy + 14], fill=90); ds.rectangle([wx, wy, wx + 12, wy + wh], fill=70)
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    box = Image.new("L", (W, H), 0); ImageDraw.Draw(box).rectangle([wx, wy, wx + ww - 1, wy + wh - 1], fill=255)
    mat.paste(Image.new("RGB", (W, H), (10, 8, 8)), (0, 0), ImageChops.multiply(sh, box))
    mat.save(OUT / "N16_frame_photo.png")
    reg("N16", "N16_frame_photo.png", mat, "20 × 15 (창 14.6 × 9.8)", "문 옆 벽 액자 P06_photo_frame 안(희망 엔딩 j-02, 타이틀 j-05)", note="종이 받침(매트)까지. 나무 틀은 모델")

# ---------------------------------------------------------------- 필름
PPM = 512 / 35.0   # 35mm 필름 높이를 512px로

def render_strip(frames, length_mm, first_mm, lit, seed=0, numbers=("22", "23", "24")):
    W, H = int(round(length_mm * PPM)), 512
    r = np.random.default_rng(seed)
    T = np.full((H, W), 0.90)                    # 빛이 지나가는 정도(1 = 맑은 필름)
    fw, fh = int(36 * PPM), int(24 * PPM)
    fy = (H - fh) // 2
    for i, g in enumerate(frames):
        fx = int((first_mm + i * 38) * PPM)
        gi = np.asarray(g.resize((fw, fh), Image.LANCZOS), float) / 255
        gi = gi[:, max(0, -fx):]; fx2 = max(fx, 0)
        gi = gi[:, :max(0, W - fx2)]
        T[fy:fy + fh, fx2:fx2 + gi.shape[1]] = 0.06 + 0.84 * (1 - gi) ** 0.9
    marks = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(marks)
    f = ImageFont.truetype(GOTHB, 22)
    for i, nstr in enumerate(numbers[:len(frames)]):
        fx = int((first_mm + i * 38) * PPM)
        dm.text((fx + fw // 2 - 12, H - 30), nstr, font=f, fill=200)
        dm.polygon([(fx + 40, H - 26), (fx + 40, H - 8), (fx + 56, H - 17)], fill=200)
    T = T * (1 - np.asarray(marks, float) / 255 * 0.8)
    T = np.clip(T + r.normal(0, 0.018, T.shape), 0, 1)[..., None]
    if lit: dense, clear = np.array([16, 14, 16.0]), np.array([232, 226, 228.0])
    else:   dense, clear = np.array([14, 12, 13.0]), np.array([128, 112, 102.0])
    rgb = dense + (clear - dense) * T
    if not lit:   # 불 꺼진 곳: 번들거리는 띠
        yy = np.linspace(0, 1, H)[:, None, None]
        rgb = rgb * (0.82 + 0.3 * np.exp(-((yy - 0.3) / 0.12) ** 2))
    im = Image.fromarray(np.clip(rgb, 0, 255).astype("uint8"))
    a = Image.new("L", (W, H), 255); da = ImageDraw.Draw(a)
    hw, hh, pitch = 2.8 * PPM, 2.0 * PPM, 4.75 * PPM
    x = (first_mm * PPM) % pitch - pitch + 6
    while x < W:
        for cy in (3.0 * PPM, H - 3.0 * PPM):
            da.rounded_rectangle([x, cy - hh / 2, x + hw, cy + hh / 2], radius=7, fill=0)
        x += pitch
    im = im.convert("RGBA"); im.putalpha(a)
    return im

def film():
    gs = [load_gray(n, (527, 351)) for n in ("frame1_smile.png", "frame2_nomark.png", "frame3_nomark.png")]
    for lit, nm, where in ((False, "N10_film_strip.png", "필름 띠(불빛 없이 볼 때: 손에 든 것, 확대기에 끼운 것, 건조줄). 음화"),
                           (True, "N10_film_strip_pos.png", "라이트박스 위에 올렸을 때(f-01). 여전히 음화지만 뒤에서 빛이 비친다")):
        st = render_strip(gs, 140, 14, lit, seed=5)
        W, H = st.size
        a = st.getchannel("A"); cut = Image.new("L", (W, H), 0)
        ImageDraw.Draw(cut).polygon([(22, 0), (W - 30, 0), (W - 18, H), (14, H)], fill=255)
        st.putalpha(ImageChops.multiply(a, cut))
        st = bleed(st); st.save(OUT / nm)
        reg("N10", nm, st, "14 × 3.5 (컷 3.6 × 2.4)", where, note="①만 표정(흰 입 → 음화에서는 검은 점). ②·③은 표정 없음. 구멍과 띠 밖은 투명")
    r = np.random.default_rng(77)
    for nm, g, num, lab in (("N14_torn_film_a.png", gs[1], "23", "②"), ("N14_torn_film_b.png", gs[2], "24", "③")):
        st = render_strip([g], 44, 4, False, seed=9, numbers=(num,))
        W, H = st.size
        m = Image.new("L", (W, H), 0)
        left = jag((r.uniform(14, 40), 0), (r.uniform(10, 50), H), 26, 5, r)
        right = jag((W - r.uniform(10, 46), H), (W - r.uniform(12, 50), 0), 26, 5, r)
        ImageDraw.Draw(m).polygon(left + right, fill=255)
        edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(7)))
        colm = Image.new("L", (W, H), 0); ImageDraw.Draw(colm).rectangle([70, 0, W - 70, H], fill=255)
        edge = ImageChops.multiply(edge, ImageChops.invert(colm))
        rgb = st.convert("RGB"); rgb.paste(Image.new("RGB", (W, H), (150, 140, 134)), (0, 0), edge.point(lambda v: v * 150 // 255))
        a = ImageChops.multiply(st.getchannel("A"), m)
        cv = Image.new("RGBA", (1024, 512), (0, 0, 0, 0))
        piece = rgb.convert("RGBA"); piece.putalpha(a)
        piece = piece.rotate(r.uniform(-4, 4), resample=Image.BICUBIC, expand=True)
        cv.alpha_composite(piece, ((1024 - piece.width) // 2, (512 - piece.height) // 2))
        cv = bleed(cv); cv.save(OUT / nm)
        reg("N14", nm, cv, "4.4 × 3.5 (그림판 7 × 3.5)", f"찢긴 필름 한 칸 {lab} (h-02 취한 길의 바닥, j-03 끝 화면, j-05 타이틀 바닥)", note="음화, 양 끝이 뜯긴 자리")

def torn_print():
    base = make_print(tone(load_gray("frame1_smile.png"), seed=0))
    r = np.random.default_rng(21)
    path = jag((PW * 0.60, -4), (PW * 0.47, PH + 4), 70, 6, r)
    for nm, side in (("N14_torn_print_a.png", 0), ("N14_torn_print_b.png", 1)):
        m = Image.new("L", (PW, PH), 0)
        poly = ([(0, 0)] + path + [(0, PH)]) if side == 0 else ([(PW, 0)] + path + [(PW, PH)])
        ImageDraw.Draw(m).polygon(poly, fill=255)
        wid = 15 if side == 0 else 7
        band = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(wid)))
        nz = Image.fromarray((r.random((PH // 3, PW // 3)) * 255).astype("uint8")).resize((PW, PH), Image.BICUBIC)
        band = ImageChops.multiply(band, nz.point(lambda v: 255 if v > 70 else 120))
        inner = Image.new("L", (PW, PH), 0); ImageDraw.Draw(inner).rectangle([PB, PB, PW - PB, PH - PB], fill=255)
        band = ImageChops.multiply(band, inner)
        rgb = base.copy(); rgb.paste(Image.new("RGB", (PW, PH), (247, 245, 240)), (0, 0), band)
        im = rgb.convert("RGBA"); im.putalpha(m.filter(ImageFilter.GaussianBlur(0.7)))
        im = bleed(im); im.save(OUT / nm)
        reg("N14", nm, im, "15 × 10 (두 쪽을 겹치면 한 장)", f"찢어진 웃는 사진 {'왼쪽' if side == 0 else '오른쪽'} (j-01 갈라짐, j-03 끝 화면, j-05 타이틀 바닥)", note="두 쪽은 같은 그림판 크기라 같은 자리에 두면 맞물린다. 찢긴 자리에 흰 종이 결")

def flaws():
    r = np.random.default_rng(55)
    # 필름 금: 인화지에 밝은 금으로 찍힌다
    cv = Image.new("L", (PW, PH), 0); d = ImageDraw.Draw(cv)
    pts = jag((PW * 0.52, PB), (PW * 0.43, PH - PB), 46, 3.2, r)
    d.line(pts, fill=255, width=4)
    d.line(jag(pts[18], (pts[18][0] + 90, pts[18][1] + 60), 10, 2, r), fill=200, width=2)
    d.line(jag(pts[30], (pts[30][0] - 70, pts[30][1] + 44), 9, 2, r), fill=180, width=2)
    a = ImageChops.lighter(cv.filter(ImageFilter.GaussianBlur(1.0)), cv.filter(ImageFilter.GaussianBlur(5)).point(lambda v: v // 3))
    im = Image.new("RGBA", (PW, PH), (246, 244, 238, 0)); im.putalpha(a); im.save(OUT / "T13_film_crack.png")
    reg("T13", "T13_film_crack.png", im, "15 × 10 (사진 위에 겹침)", "되감다 필름이 꺾였을 때(filmCracked) 사진 위에 겹치는 흰 금 (c-03 → h-02, i-01)", note="투명 덧그림. T01·T12와 같은 크기")
    # 덜 나온 가장자리 + 얼룩
    xx = np.linspace(0, 1, PW)[None, :]; yy = np.linspace(0, 1, PH)[:, None]
    wob = np.asarray(Image.fromarray((r.random((8, 8)) * 255).astype("uint8")).resize((PW, PH), Image.BICUBIC), float) / 255
    fade = np.clip((xx - 0.70 - (wob - 0.5) * 0.22) / 0.26, 0, 1) ** 1.3 * 0.86
    sp = np.zeros((PH, PW))
    for _ in range(9):
        cx, cy, rad = r.uniform(0.1, 0.75) * PW, r.uniform(0.1, 0.9) * PH, r.uniform(8, 30)
        X, Y = np.meshgrid(np.arange(PW), np.arange(PH))
        sp = np.maximum(sp, np.clip(1 - np.hypot(X - cx, Y - cy) / rad, 0, 1) ** 0.6 * r.uniform(0.25, 0.55))
    al = np.maximum(fade, sp)
    inner = np.zeros((PH, PW)); inner[PB:PH - PB, PB:PW - PB] = 1
    im = Image.new("RGBA", (PW, PH), (242, 240, 233, 0)); im.putalpha(Image.fromarray((al * inner * 255).astype("uint8")))
    im.save(OUT / "T13_stain_edge.png")
    reg("T13", "T13_stain_edge.png", im, "15 × 10 (사진 위에 겹침)", "'조금 흐리고 한쪽이 덜 나왔어'(h-02): 오른쪽이 덜 나오고 얼룩이 진 덧그림", note="투명 덧그림")

# ---------------------------------------------------------------- 종이
def order_sheet():
    W, H = 1024, 1448
    s = Sheet(W, H, transparent=False)
    s.paper((0, 0, W, H), (236, 226, 198), seed=1, age=0.8, inset=34)
    d = ImageDraw.Draw(s.rgb)
    for yy in (H // 3 + 6, 2 * H // 3 - 4):                       # 접혔던 자국
        d.line([(0, yy), (W, yy)], fill=(214, 203, 174), width=2); d.line([(0, yy + 2), (W, yy + 2)], fill=(244, 236, 212), width=1)
    s.tape((W // 2 - 110, -18, W // 2 + 110, 52), seed=4)
    X0, X1 = 70, W - 60
    y, _ = s.text("d-04-r2-t", (X0, 84, X1, 236), PEN, 128, PENCIL, align="center", seed=1, nowrap=True, underline=True)
    y += 34
    for k in ("d-04-r2-d", "d-04-r2-s", "d-04-r2-f"):
        y, _ = s.text(k, (X0 + 10, y, X1, y + 104), PEN, 88, PENCIL, seed=sum(map(ord, k)) % 99, nowrap=True); y += 2
    y += 14
    for k in ("d-04-r2-r1", "d-04-r2-r2"):
        y, _ = s.text(k, (X0 + 10, y, X1, y + 92), PEN, 78, REDPEN, seed=sum(map(ord, k)) % 99, nowrap=True, bold=1)
    y += 22
    d = ImageDraw.Draw(s.rgb); d.line([(X0, y), (X1 - 40, y + 3)], fill=(120, 112, 104), width=2); y += 22
    for k in ("d-04-r2-of", "d-04-r2-o"):
        y, _ = s.text(k, (X0 + 10, y, X1, y + 190), PEN, 78, PENCIL, seed=sum(map(ord, k)) % 99, gap=1.1); y += 16
    y += 8
    for k in ("d-04-r2-r3", "d-04-r2-r4"):
        y, _ = s.text(k, (X0 + 10, y, X1, y + 96), PEN, 80, REDPEN, seed=sum(map(ord, k)) % 99, nowrap=True, bold=1)
    if y > H - 40: PROBLEMS.append(f"T04: 아래로 넘침 y={y}")
    s.save("T04_order_sheet.png", "T04", "21 × 29.7 (A4)", "싱크대 위 벽, 실린더 옆 순서표 판 D11_process_chart (d-02, d-04). 이름표 '엄마의 순서표'", opaque=True)
    return y

def warning_print():
    W, H = 1024, 724
    s = Sheet(W, H, transparent=False)
    s.paper((0, 0, W, H), (228, 216, 178), seed=2, age=1.0, grain=4, inset=30)
    d = ImageDraw.Draw(s.rgb)
    d.rectangle([34, 34, W - 35, H - 35], outline=PRINTK, width=7)
    d.rectangle([48, 48, W - 49, H - 49], outline=PRINTK, width=2)
    s.text("d-04-r2-vh", (80, 66, W - 80, 250), GOTHB, 130, PRINTK, hand=False, align="center", nowrap=True)
    d = ImageDraw.Draw(s.rgb); d.rectangle([80, 262, W - 80, 268], fill=PRINTK)
    y = 304
    for k in ("d-04-r2-vp1", "d-04-r2-vp2", "d-04-r2-vp3"):
        d = ImageDraw.Draw(s.rgb); d.rectangle([92, y + 26, 110, y + 44], fill=PRINTK)
        y, _ = s.text(k, (132, y, W - 84, y + 100), GOTHB, 54, PRINTK, hand=False, nowrap=True); y += 36
    d = ImageDraw.Draw(s.rgb)
    for i, wd in enumerate((210, 150, 260)):                        # 읽히지 않는 잔글씨
        d.rectangle([92 + sum((210, 150, 260)[:i]) + i * 22, H - 92, 92 + sum((210, 150, 260)[:i]) + i * 22 + wd, H - 84], fill=(96, 88, 74))
    # 인쇄가 닳은 느낌
    r = np.random.default_rng(8)
    nz = Image.fromarray(((r.random((H // 2, W // 2)) > 0.93) * 70).astype("uint8")).resize((W, H), Image.BILINEAR)
    s.rgb.paste(Image.new("RGB", (W, H), (228, 216, 178)), (0, 0), nz)
    s.save("T05_warning_print.png", "T05", "21 × 14.8 (A5 가로)", "환풍기 스위치 옆 벽, 인쇄 경고문 (b-04, d-04). 이름표 '환풍기와 스위치'", opaque=True)

def fan_note():
    W, H = 1024, 768
    s = Sheet(W, H)
    poly = [(40, 74), (W - 44, 66), (W - 36, H - 40), (46, H - 34)]
    s.paper((30, 60, W - 30, H - 28), (238, 230, 196), seed=6, age=0.7, poly=poly, inset=22)
    d = ImageDraw.Draw(s.rgb)
    for yy in range(176, H - 60, 91): d.line([(48, yy), (W - 42, yy - 4)], fill=(196, 204, 208), width=2)
    s.tape((W // 2 - 120, 30, W // 2 + 120, 104), seed=9, ang=-2)
    y, _ = s.text("d-04-r2-k3", (84, 118, W - 80, 250), PEN, 104, REDPEN, seed=3, nowrap=True, underline=True, bold=1, align="center")
    y += 30
    y, _ = s.text("d-04-r2-k5", (84, y, W - 80, y + 300), PEN, 78, REDPEN, seed=4, gap=1.08); y += 22
    y, _ = s.text("d-04-r2-k4", (84, y, W - 80, H - 62), PEN, 78, REDPEN, seed=5, gap=1.08)
    s.rotate(-1.2)
    s.save("T06_fan_note.png", "T06", "16 × 12", "환풍기 스위치 아래, 경고문 옆 엄마 쪽지 (b-04, d-04, k-05). 환풍기 고치는 법이 적힌 유일한 종이")

NOTE_STYLES = [  # 종이색, 꾸밈, 붙인 방법, 기울기
    ((240, 228, 150), "plain", "tape", 2.0), ((238, 232, 214), "ruled", "pin_r", -1.5), ((232, 216, 180), "plain", "tape2", 1.0),
    ((243, 240, 228), "grid", "tape", -2.4), ((236, 204, 196), "plain", "pin_b", 1.6), ((206, 184, 140), "kraft", "tape", -1.0),
    ((240, 236, 222), "card", "tape2", 2.6), ((208, 226, 198), "plain", "pin_r", -2.0), ((226, 224, 216), "ruled", "tape", 0.8),
    ((236, 220, 160), "plain", "tape2", -1.8)]

def notes():
    W, H = 512, 384
    for i in range(10):
        col, deco, fix, rot = NOTE_STYLES[i]
        s = Sheet(W, H)
        r = np.random.default_rng(100 + i)
        j = lambda: int(r.integers(-6, 7))
        x0, y0, x1, y1 = 40, 58, W - 40, H - 34
        poly = [(x0 + j(), y0 + j()), (x1 + j(), y0 + j()), (x1 + j(), y1 + j()), (x0 + j(), y1 + j())]
        if deco == "kraft":   # 뜯어 낸 봉투 조각: 아래가 들쭉날쭉
            poly = poly[:2] + [(x, y1 + int(r.integers(-9, 8))) for x in range(x1, x0, -22)] + [(x0, y1)]
        s.paper((x0 - 8, y0 - 8, x1 + 8, y1 + 10), col, seed=200 + i, age=0.7, poly=poly, inset=16)
        d = ImageDraw.Draw(s.rgb); pm = s.a.copy()
        lay = Image.new("L", (W, H), 0); dl = ImageDraw.Draw(lay)
        if deco == "ruled":
            for yy in range(y0 + 52, y1 - 6, 46): dl.line([(x0, yy), (x1, yy)], fill=150, width=2)
            s.blend((150, 170, 196), ImageChops.multiply(lay, pm))
        elif deco == "grid":
            for yy in range(y0 + 12, y1, 26): dl.line([(x0, yy), (x1, yy)], fill=110, width=1)
            for xx in range(x0 + 12, x1, 26): dl.line([(xx, y0), (xx, y1)], fill=110, width=1)
            s.blend((150, 176, 190), ImageChops.multiply(lay, pm))
        elif deco == "card":
            dl.line([(x0, y0 + 44), (x1, y0 + 44)], fill=200, width=3)
            s.blend((184, 70, 70), ImageChops.multiply(lay, pm))
        if fix == "tape": s.tape((W // 2 - 62, 26, W // 2 + 62, 80), seed=300 + i, ang=float(r.uniform(-5, 5)))
        elif fix == "tape2":
            s.tape((x0 - 22, y0 - 18, x0 + 70, y0 + 24), seed=300 + i, ang=38, a=215)
            s.tape((x1 - 70, y0 - 18, x1 + 22, y0 + 24), seed=320 + i, ang=-38, a=215)
        elif fix == "pin_r": s.pin(W // 2 + j(), y0 + 22, (170, 30, 34))
        elif fix == "pin_b": s.pin(W // 2 + j(), y0 + 22, (40, 70, 150))
        top = y0 + (50 if deco == "card" else 40)
        s.text(f"d-03-r5-n{i + 1}", (x0 + 34, top, x1 - 30, y1 - 18), PEN, 84, PENCIL, seed=i, align="center", valign="middle", gap=1.05, min_size=44)
        s.rotate(rot)
        s.save(f"T07_note_{i + 1:02d}.png", "T07", "9 × 6.75", f"싱크대 위 벽 엄마 잔소리 쪽지 {i + 1}/10 (d-03). 열 장이 같은 무게로 보인다")

def tape_label(name, id_, lines, size, cm, where, fade=255, color=(216, 200, 156), seed=0, note=""):
    """lines: [(key, 글자 크기, 색)] — 엄마 종이테이프 딱지"""
    W, H = size
    s = Sheet(W, H)
    s.tape((22, 20, W - 22, H - 20), color=color, a=255, seed=seed, writable=True)
    tot = sum(sz for _, sz, _ in lines)
    y = 20 + 8
    avail = H - 40 - 16
    for k, sz, colr in lines:
        hbox = int(avail * sz / tot)
        s.text(k, (52, y, W - 52, y + hbox), PEN, sz, colr, seed=seed + len(k), align="center", valign="middle", gap=1.02, alpha=fade, min_size=30)
        y += hbox
    s.save(name, id_, cm, where, note=note)

def factory_label(name, key, cm, where, seed=0):
    W, H = 512, 512
    s = Sheet(W, H, transparent=False)
    s.paper((0, 0, W, H), (226, 220, 200), seed=seed, age=0.9, grain=4, inset=20)
    d = ImageDraw.Draw(s.rgb)
    d.rectangle([22, 22, W - 23, H - 23], outline=(40, 38, 36), width=4)
    d.rectangle([22, 22, W - 23, 120], fill=(46, 44, 42))
    r = np.random.default_rng(seed)
    for xx, wd in ((50, 200), (270, 130)): d.rectangle([xx, 62, xx + wd, 82], fill=(206, 200, 182))   # 읽히지 않는 상표 자리
    y = 150
    for row in range(4):
        x = 48
        while x < W - 90:
            wd = int(r.integers(30, 90)); d.rectangle([x, y, min(x + wd, W - 50), y + 9], fill=(120, 114, 100)); x += wd + 14
        y += 26
    # 경고 띠
    d.rectangle([22, 286, W - 23, 404], fill=(214, 190, 96))
    d.line([(40, 376), (72, 316), (104, 376), (40, 376)], fill=(30, 28, 26), width=5)
    d.rectangle([69, 338, 75, 358], fill=(30, 28, 26)); d.ellipse([68, 362, 76, 370], fill=(30, 28, 26))
    s.text(key, (120, 300, W - 34, 392), GOTHB, 38, PRINTK, hand=False, valign="middle", nowrap=True, min_size=30)
    d = ImageDraw.Draw(s.rgb); y = 430
    for row in range(2):
        x = 48
        while x < W - 90:
            wd = int(r.integers(30, 90)); d.rectangle([x, y, min(x + wd, W - 50), y + 9], fill=(120, 114, 100)); x += wd + 14
        y += 26
    s.save(name, "T08", cm, where, opaque=True, note="공장 인쇄 라벨. 상표·잔글씨는 읽히지 않는 막대")

def labels():
    P, R = PENCIL, REDPEN
    tape_label("T08_label_dev.png", "T08", [("d-02-r2-lb0", 120, P)], (512, 256), "8 × 4", "현상액 원액 병, 인쇄 라벨 위에 덧붙인 엄마 종이테이프 (d-02)", seed=1)
    tape_label("T08_label_stop.png", "T08", [("d-02-r2-lb1", 104, P), ("d-04-r2-a2", 62, P), ("d-04-r2-a3", 56, R)], (512, 384), "8 × 6", "정지액 원액 병 엄마 종이테이프 (d-02, d-04)", seed=2)
    tape_label("T08_label_fix.png", "T08", [("d-02-r2-lb2", 120, P)], (512, 256), "8 × 4", "정착액 원액 병 엄마 종이테이프 (d-02)", seed=3)
    tape_label("T08_label_toner.png", "T08", [("d-02-r2-lb3", 96, P), ("d-04-r2-b2", 60, P), ("d-04-r2-b3", 104, R)], (512, 512), "8 × 8", "조색액 병(넷째 병) 엄마 종이테이프. 이름이 바래서 가까이 봐야 읽힌다 (d-02 틀린 병)", fade=205, color=(206, 192, 156), seed=4, note="바랜 글씨(연하게)")
    tape_label("T08_label_cleaner.png", "T08", [("d-02-r2-lb4", 96, P), ("d-04-r2-c1", 58, P), ("d-04-r2-c2", 58, P), ("d-04-r2-c3", 100, R)], (512, 512), "8 × 8", "세정액 병(다섯째 병) 엄마 종이테이프. 바랜 글씨 (d-02 틀린 병)", fade=205, color=(206, 192, 156), seed=5, note="바랜 글씨(연하게)")
    factory_label("T08_label_factory.png", "d-02-r2-lw1", "7 × 7", "정지액 병의 공장 인쇄 라벨(엄마 테이프 아래). d-04에서 가리키는 그 라벨", seed=11)
    for nm, k, who, sd in (("dev", "d-02-r2-lw0", "현상액", 12), ("fix", "d-02-r2-lw2", "정착액", 13), ("toner", "d-02-r2-lw3", "조색액", 14), ("cleaner", "d-02-r2-lw4", "세정액", 15)):
        factory_label(f"T08_label_factory_{nm}.png", k, "7 × 7", f"{who} 병의 공장 인쇄 라벨 (d-02)", seed=sd)

def camera_sticker():
    tape_label("T09_camera_sticker.png", "T09", [("c-02-r1-tape1", 92, PENCIL), ("c-02-r1-tape2", 54, PENCIL)], (512, 256), "5 × 2.5", "카메라 뒤 뚜껑의 종이테이프 딱지 (c-02)", fade=215, color=(210, 196, 158), seed=7, note="둘째 줄은 작게")

def breaker():
    W, H = 768, 256
    s = Sheet(W, H)
    for i, ch in enumerate("등환콘"):
        x = i * 256
        s.tape((x + 44, 44, x + 212, 212), color=(226, 218, 190), a=255, seed=60 + i, writable=True)
        s.text(ch, (x + 60, 50, x + 196, 206), PEN, 150, PENCIL, seed=i, align="center", valign="middle", nowrap=True, key="(차단기 이름)" if ch != "환" else "d-04-r2-k5 속 '환'")
    s.save("T10_breaker_labels.png", "T10", "6 × 2 (칸마다 2 × 2)", "철문 오른쪽 차단기함 N04, 레버 셋 아래 딱지. 가운데가 '환' (k-05)", note="세 칸이 같은 크기(256px씩). '등'·'콘'은 게임 글에 없는 이름(전등·콘센트, 이번 지시로 정함)")

def greek(d, box, r, lh=22, bar=9, col=(128, 122, 108)):
    x0, y0, x1, y1 = box; y = y0
    while y + bar <= y1:
        x = x0; last = r.random() < 0.12
        while x < (x1 - 40 if not last else x0 + (x1 - x0) * 0.5):
            wd = int(r.integers(16, 60)); d.rectangle([x, y, min(x + wd, x1), y + bar], fill=col); x += wd + 9
        y += lh

def newspaper():
    W, H = 1024, 1024
    s = Sheet(W, H)
    poly = [(30, 46), (W - 52, 26), (W - 28, H - 58), (48, H - 30)]
    s.paper((20, 20, W - 20, H - 20), (212, 202, 174), seed=13, age=1.0, grain=6, poly=poly, inset=26)
    pm = s.a.copy()
    lay = Image.new("RGB", (W, H), (0, 0, 0)); msk = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(msk); r = np.random.default_rng(14)
    INK = 255
    d.rectangle([70, 150, W - 80, 156], fill=INK); d.rectangle([70, 160, W - 80, 162], fill=INK)
    greek(d, (560, 108, W - 90, 130), r, col=150)                         # 날짜 줄 오른쪽: 읽히지 않는 호수
    # 잘린 윗기사
    greek(d, (70, 60, 520, 92), r, lh=20, col=120)
    # 본문 아래 단들
    cols = [(70, 372), (392, 694), (714, W - 84)]
    for (cx0, cx1) in cols: greek(d, (cx0, 640, cx1, H - 70), r, col=140)
    for cx in (382, 704): d.line([(cx, 640), (cx, H - 60)], fill=110, width=2)
    d.rectangle([70, 616, W - 84, 618], fill=170)
    # 오른쪽 옆 단(다른 기사)
    d.line([(768, 186), (768, 600)], fill=110, width=2)
    d.rectangle([784, 196, W - 90, 222], fill=170); d.rectangle([784, 232, W - 130, 258], fill=170)
    greek(d, (784, 280, W - 88, 600), r, col=140)
    s.blend((52, 48, 44), ImageChops.multiply(msk, pm))
    s.text("j-03-r3-n0", (72, 98, 520, 146), SERIFB, 36, (40, 38, 36), hand=False, nowrap=True)
    y, _ = s.text("j-03-r3-n1", (72, 186, 750, 400), SERIFB, 84, (26, 24, 22), hand=False, gap=1.16)
    y += 26
    y, _ = s.text("j-03-r3-n2", (74, y, 756, y + 130), SERIF, 32, (36, 34, 32), hand=False, gap=1.4, bold=0); y += 8
    y, _ = s.text("j-03-r3-n3", (74, y, 756, 606), SERIF, 32, (36, 34, 32), hand=False, gap=1.4)
    # 잉크 닳음
    nz = Image.fromarray(((r.random((H // 2, W // 2)) > 0.90) * 60).astype("uint8")).resize((W, H), Image.BILINEAR)
    s.rgb.paste(Image.new("RGB", (W, H), (212, 202, 174)), (0, 0), ImageChops.multiply(nz, pm))
    s.rotate(0.8)
    s.save("T11_newspaper.png", "T11", "14 × 14", "살해 엔딩 끝 화면의 신문 오린 조각 (j-03). 게임은 같은 글을 한 줄씩 띄운다", note="둘레 단은 읽히지 않는 회색 막대. 사람 사진 없음")
    return y

# ---------------------------------------------------------------- 모아 보기·목록
def contact():
    f = ImageFont.truetype(GOTHB, 20); f2 = ImageFont.truetype(GOTH, 15)
    cw, ch, cols = 400, 340, 6
    rows = math.ceil(len(MANIFEST) / cols)
    sh = Image.new("RGB", (cw * cols, ch * rows + 60), (58, 56, 60))
    d = ImageDraw.Draw(sh)
    d.text((16, 14), f"잠상 3판 종이·사진 그림 모음 ({len(MANIFEST)}장) — unity/Assets/Resources/Story/Tex", font=ImageFont.truetype(GOTHB, 26), fill=(240, 236, 226))
    for i, m in enumerate(MANIFEST):
        x, y = (i % cols) * cw, 60 + (i // cols) * ch
        for cy in range(0, 280, 20):
            for cx in range(0, cw - 16, 20):
                d.rectangle([x + 8 + cx, y + 4 + cy, x + 8 + cx + 19, y + 4 + cy + 19], fill=(96, 94, 98) if (cx // 20 + cy // 20) % 2 else (78, 76, 80))
        im = Image.open(OUT / m["file"]).convert("RGBA")
        im.thumbnail((cw - 16, 280), Image.LANCZOS)
        sh.paste(im, (x + 8 + (cw - 16 - im.width) // 2, y + 4 + (280 - im.height) // 2), im)
        d.text((x + 10, y + 288), m["file"].replace(".png", ""), font=f, fill=(244, 240, 230))
        d.text((x + 10, y + 314), f"{m['size'][0]}×{m['size'][1]}px · {m['cm']} cm", font=f2, fill=(190, 186, 178))
    sh.save(HERE / "종이그림_모음.jpg", quality=88)

def listing(verify_lines):
    L = ["# 종이·사진 그림 목록 (3판)", "",
         "만든 것: `docs/design_review/research/방_3판/make_paper_textures.py` (PIL). 글은 전부 `steps3.json`에서 key로 읽어 그린다.",
         "엄마 그림은 새로 그리지 않고 고른 시안(`docs/design_review/research/방_3판/src_엄마그림/`, 708×472)을 키워 썼다.",
         "색 공간 sRGB. 투명한 그림은 알파 포함 PNG(가장자리 색을 바깥으로 번지게 해 둠). 가로는 2의 거듭제곱이지만 세로가 아닌 것이 있으니 유니티 가져오기에서 `Non-Power of 2 = None`으로 둔다.",
         "", "| id | 파일 | 픽셀 | 실제 크기(cm) | 어디에 | 글(줄 key) | 메모 |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for m in MANIFEST:
        tx = "<br>".join(f"`{k}` {t.replace(chr(10), ' / ')} ({px}px)" for k, t, px in m["texts"]) or "글 없음"
        L.append(f"| {m['id']} | `{m['file']}` | {m['size'][0]}×{m['size'][1]} | {m['cm']} | {m['where']} | {tx} | {m['note']} |")
    L += ["", "## 계획표(적용_계획 5장)와 다른 점",
          "- 계획의 T12(그림자 컷 추가)는 기억 장면 그림이라 여기서 만들지 않았다. 이 폴더의 `T12_*`는 인화지(빈 종이 + 현상 단계 6장)다.",
          "- 계획의 T13(사진의 흠)은 덧그림 두 장으로 만들었다: `T13_film_crack.png`, `T13_stain_edge.png`.",
          "- 병의 공장 라벨은 약마다 경고가 달라(`lw0~lw4`) 다섯 장을 만들었다. `T08_label_factory.png`가 정지액('쓰고 바로 닫을 것').",
          "", "## 글 대조 결과", ""] + verify_lines
    (OUT / "목록.md").write_text("\n".join(L) + "\n", encoding="utf-8")

def verify():
    out = []
    decided = {"d-04-r2-k5": "먼지 끼면 덜덜거리다 차단기가 떨어져. 먼지망 털고 두꺼비집 '환'을 올려.",
               "d-04-r2-k4": "머리 아프면 환풍기부터 봐. 사진보다 네가 먼저야.",
               "d-04-r2-vp2": "환풍기가 멈추면 작업을 멈출 것",
               "c-02-r1-tape1": "필름 다 감고 열 것", "j-03-r3-n1": "자택에서 부자 숨진 채 발견", "d-04-r2-t": "도윤이랑 약 타는 법"}
    bad = 0; n = 0
    for m in MANIFEST:
        for k, t, px in m["texts"]:
            n += 1
            if k in KEYS:
                if KEYS[k] != t: bad += 1; out.append(f"- 다름: `{m['file']}` `{k}` 그림 {t!r} / 게임 {KEYS[k]!r}")
                if k in decided and decided[k] != t: bad += 1; out.append(f"- 정한 글과 다름: `{k}` {t!r}")
            else:
                out.append(f"- 게임 글에 key 없음: `{m['file']}` {t!r} ({k})")
    for k, v in decided.items():
        if KEYS.get(k) != v: bad += 1; out.append(f"- steps3.json이 정한 글과 다름: `{k}` {KEYS.get(k)!r}")
    used = {k for m in MANIFEST for k, _, _ in m["texts"]}
    papers = json.load(open(STEPS, encoding="utf-8"))["papers"]
    miss = [(l["key"], l["t"]) for p in papers for l in p.get("lines", []) if l["key"] not in used]
    # 순서표는 d-02 쪽 key로도 같은 글이어야 한다
    head = [f"- 그림에 넣은 글 {n}줄을 `steps3.json`의 같은 key 글과 글자 단위로 대조: 다른 것 {bad}건.",
            f"- `papers`에 있는데 그림에 없는 줄: {len(miss)}건" + ("" if not miss else " → " + ", ".join(f"`{k}` {t}" for k, t in miss)),
            f"- 줄바꿈·넘침 자동 검사(글자가 종이 안쪽 구역을 벗어난 픽셀, 상자에 안 들어간 글): {len(PROBLEMS)}건" + ("" if not PROBLEMS else " → " + " / ".join(PROBLEMS))]
    return head + out

if __name__ == "__main__":
    photos(); film(); torn_print()
    y4 = order_sheet(); warning_print(); fan_note(); notes(); labels(); camera_sticker(); breaker()
    y11 = newspaper()
    dev_stages(); frame_photo(); flaws()
    v = verify()
    listing(v); contact()
    print("\n".join(v)); print("T04 끝 y =", y4, "/ 1448, T11 본문 끝 y =", y11)
    print(len(MANIFEST), "장")
    for m in MANIFEST:
        for k, t, px in m["texts"]: print(f"  {m['file']:28s} {px:4d}px {k:16s} {t!r}")
