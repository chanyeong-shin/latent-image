"""2026-11-28 polish (사용자 플레이 피드백 2026-11-26, user: "전체 다 해봐"):
1) ceiling: "벽과 천장이 서로 따로 노는 느낌". The walls are plaster with water stains running down from the top; the
   ceiling was flat grey with one round blot. A new ceiling skin from the same plaster, the stains spreading in from
   all four edges where the walls' stains begin, and a soft darkening into the corners.
2) papers: "호박색 등 바로 아래에서 글씨가 잘 안 보임" + "종이에는 글씨체 폰트". The hand-written papers again in
   Nanum Pen Script (OFL, fonts_download/), darker and thicker ink; the chart's yellow and pale blue/red words were lost
   under the amber safelight.
Out: unity/Assets/Resources/Polish/ceiling_skin.png, Resources/Polish/docs/<name>.png"""
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(H, "..", "..")    # repo root (2026-11-30: concept moved under assets/)
OUT = os.path.join(ROOT, "unity", "Assets", "Resources", "Polish")
os.makedirs(os.path.join(OUT, "docs"), exist_ok=True)
PEN = os.path.join(ROOT, "..", "fonts_download", "NanumPenScript-Regular.ttf")
rng = random.Random(11)

# ------------------------------------------------------------------ ceiling (4.5 m x 6 m)
wall = Image.open(os.path.join(ROOT, "unity", "Assets", "Room", "Textures", "wall_paint.png")).convert("RGB")
W, Hh = 1024, 1366
# clean plaster: the wall's lowest band (no drips), mirrored into a seamless tile, plus a faint mottle
plaster = wall.crop((0, 780, 1024, 1024))
tile = Image.new("RGB", (1024, 488)); tile.paste(plaster, (0, 0)); tile.paste(ImageOps.flip(plaster), (0, 244))
base = Image.new("RGB", (W, Hh))
for y in range(0, Hh, 488):
    base.paste(tile, (0, y))
mottle = Image.effect_noise((W // 16, Hh // 16), 40).resize((W, Hh), Image.BICUBIC).convert("RGB")
base = Image.blend(base, Image.composite(base, Image.new("RGB", (W, Hh), (120, 114, 100)), mottle.convert("L")), 0.25)
base = base.filter(ImageFilter.GaussianBlur(0.6))
arr = np.asarray(base).astype(np.float32) * 0.86            # a ceiling gets less light than the walls' middle
band = wall.crop((0, 0, 1024, 300))                          # the walls' stains begin at their top edge
band_a = np.asarray(band).astype(np.float32)
clean = np.asarray(wall.crop((0, 600, 1024, 900))).astype(np.float32).mean(axis=(0, 1))
stain = np.clip((clean.mean() - band_a.mean(axis=2)) / 90.0, 0, 1)   # how much darker/yellower than clean plaster


def put_edge(edge):
    global arr
    if edge in ("top", "bottom"):
        s = np.asarray(Image.fromarray((stain * 255).astype(np.uint8)).resize((W, 300)), np.float32) / 255
        c = np.asarray(band.resize((W, 300)), np.float32)
        if edge == "bottom":
            s, c = s[::-1], c[::-1]
        y0 = 0 if edge == "top" else Hh - 300
        sl = (slice(y0, y0 + 300), slice(0, W))
    else:
        s = np.asarray(Image.fromarray((stain * 255).astype(np.uint8)).resize((Hh, 300)), np.float32).T / 255
        c = np.transpose(np.asarray(band.resize((Hh, 300)), np.float32), (1, 0, 2))
        if edge == "right":
            s, c = s[:, ::-1], c[:, ::-1]
        x0 = 0 if edge == "left" else W - 300
        sl = (slice(0, Hh), slice(x0, x0 + 300))
    # fade the stain to nothing toward the middle of the ceiling (the 1st try left hard rectangular edges)
    ramp = np.linspace(1.0, 0.0, 300) ** 1.4
    if edge == "top": s = s * ramp[:, None]
    elif edge == "bottom": s = s * ramp[::-1][:, None]
    elif edge == "left": s = s * ramp[None, :]
    else: s = s * ramp[::-1][None, :]
    s = s[..., None] * 0.85
    arr[sl] = arr[sl] * (1 - s) + c * 0.82 * s


for e in ("top", "bottom", "left", "right"):
    put_edge(e)
yy, xx = np.mgrid[0:Hh, 0:W]
d = np.minimum.reduce([xx, W - 1 - xx, yy, Hh - 1 - yy]).astype(np.float32)
ao = 0.62 + 0.38 * np.clip(d / 140.0, 0, 1) ** 0.6          # into the corners
arr *= ao[..., None]
Image.fromarray(arr.clip(0, 255).astype(np.uint8)).save(os.path.join(OUT, "ceiling_skin.png"))
print("ceiling_skin")

# ------------------------------------------------------------------ papers
INK = (22, 18, 16)
RED = (140, 22, 22)


def pen(size):
    return ImageFont.truetype(PEN, size)


def paper(w, h, tone=(236, 230, 214)):
    ph = os.path.join(ROOT, "assets", "documents", "photos", "paper_aged.png")
    b = Image.open(ph).convert("RGB").resize((w, h))
    return Image.blend(b, Image.new("RGB", (w, h), tone), 0.45)


def text(d, xy, s, size, fill=INK, bold=1):
    # a pen line is a little thicker than the font's stroke: draw it with a hair of offset
    x, y = xy
    for dx, dy in [(0, 0), (1, 0), (0, 1)][:1 + bold * 2]:
        d.text((x + dx, y + dy), s, font=pen(size), fill=fill)


def save(im, name):
    im.save(os.path.join(OUT, "docs", name + ".png"))
    print(name)


# D-11 process chart: the mother's hand. Tong colours as deep inks with the colour swatch beside (readable in amber)
ch = paper(1600, 1100, (240, 236, 224))
d = ImageDraw.Draw(ch)
text(d, (80, 40), "작업 순서 - 손 대지 말 것", 104)
steps = [("1. 현상", "1분 30초", "빨강 집게", (190, 40, 40), (120, 16, 16)), ("2. 정지", "30초", "노랑 집게", (225, 180, 20), (110, 78, 0)),
         ("3. 정착", "5분", "파랑 집게", (40, 80, 170), (20, 40, 120)), ("4. 수세", "10분", "물만 붓고, 집게 금지", (90, 90, 90), (40, 40, 40))]
for i, (s, t, tong, col, ink) in enumerate(steps):
    y = 210 + i * 210
    d.rectangle((80, y + 10, 140, y + 150), fill=col)
    d.rectangle((80, y + 10, 140, y + 150), outline=(40, 34, 30), width=3)
    text(d, (180, y + 10), s, 118)
    text(d, (620, y + 25), t, 104)
    text(d, (1000, y + 25), tong, 100 if len(tong) < 8 else 70, ink)
    if i < 3:
        d.line((110, y + 158, 110, y + 205), fill=INK, width=5); d.polygon([(98, y + 195), (122, y + 195), (110, y + 212)], fill=INK)
save(ch, "D-11_process_chart")

# R-10 today's plan (Doyun's hand)
pl = paper(1240, 1754, (240, 236, 222))
d = ImageDraw.Draw(pl)
text(d, (80, 60), "오늘", 170, RED)
for i, line in enumerate(["18:40  퇴근 확인", "19:30  편의점", "20:10  귀가 - 계단 불", "22:00  2층", "", "카메라 두고 갈 것", "돌아오지 말 것"]):
    text(d, (100, 330 + i * 160), line, 112)
save(pl, "R-10_plan_today")

# D-13 timetable
tt = paper(1240, 1754)
d = ImageDraw.Draw(tt)
text(d, (80, 60), "출퇴근 - 평일", 124)
for i, (t, e) in enumerate([("07:40", "집 출발 (2층 계단)"), ("07:52", "정류장 버스"), ("08:30", "회사 도착"), ("12:10", "건물 앞 담배"),
                            ("18:40", "퇴근"), ("19:30", "편의점 - 술"), ("20:10", "귀가"), ("23:00 ~", "2층 불 꺼짐")]):
    text(d, (100, 240 + i * 160), t, 100)
    text(d, (400, 240 + i * 160), e, 96)
save(tt, "D-13_timetable")

# D-05 mirror rim memo (pencil)
m = Image.new("RGB", (1200, 260), (200, 176, 136))
d = ImageDraw.Draw(m)
text(d, (30, 20), "보지 않으려면 가려라.", 104, (40, 34, 28))
text(d, (30, 130), "숫자는 그날에 있다 - 05 . 07", 96, (40, 34, 28))
save(m, "D-05_mirror_memo")

# D-15 third-person note
nt = paper(1000, 1300, (242, 238, 226))
d = ImageDraw.Draw(nt)
y = 140
for line in ["그는 멈춰 있는 것들만 찍었다.", "", "움직이지 않는 것은", "먼저 떠나지 않기 때문이다."]:
    text(d, (80, y), line, 96)
    y += 140
save(nt, "D-15_third_person_note")
