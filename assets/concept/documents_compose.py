"""Compose the flat documents (D) of docs/기획/기획_마스터.md 5장 with readable Korean text (2026-11-22).
Pictures come from assets/documents/photos (documents_photos.py) and the team's assets/images/ (ID card, graduation photo).
Facts used: 기획_마스터 7장 추천안 (accident 2021.05.07, first counselling 2021.05.14, safe 0507), README (ID card).
Wording the master leaves open is marked "제안" in assets/documents/README.md.

usage: python documents_compose.py
Output: assets/documents/*.png
"""
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(here, "..")       # assets/ (documents sit next to concept)
PH = os.path.join(ROOT, "documents", "photos")
OUT = os.path.join(ROOT, "documents")
FONT = r"C:\Windows\Fonts\malgun.ttf"
FONTB = r"C:\Windows\Fonts\malgunbd.ttf"
SERIF = r"C:\Windows\Fonts\HANBatang.ttf"
SERIFB = r"C:\Windows\Fonts\HANBatangB.ttf"
HAND = r"C:\Windows\Fonts\malgunsl.ttf"
INK = (35, 32, 30)
rng = random.Random(7)


def f(path, size):
    return ImageFont.truetype(path, size)


def photo(name, size=None):
    im = Image.open(os.path.join(PH, name + ".png")).convert("RGB")
    return ImageOps.fit(im, size) if size else im


def paper(w, h, tone=(232, 226, 210)):
    base = photo("paper_aged").resize((w, h))
    tint = Image.new("RGB", (w, h), tone)
    return Image.blend(base, tint, 0.35)


def wrap(d, text, font, width):
    lines, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=font) > width:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    return lines + [cur]


def save(im, name):
    im.save(os.path.join(OUT, name + ".png"))
    print("saved", name)


FILLER = ("구도심 일대에서 발생한 이번 사고와 관련해 관할 경찰서는 당시 현장 목격자 진술과 주변 폐쇄회로 영상을 확보해 정확한 "
          "경위를 조사하고 있다. 사고 당시 현장에는 비가 내리고 있었으며, 인근 상인들은 해당 횡단보도가 평소에도 위험했다고 "
          "입을 모았다. 경찰은 운전자를 상대로 과속 여부와 신호 위반 여부를 확인하는 한편 유가족의 진술도 받을 예정이다. ")


def newspaper(name, date, head, sub, pic):
    W, H = 1400, 1900
    im = paper(W, H, (226, 222, 208))
    d = ImageDraw.Draw(im)
    d.text((70, 50), "○○일보", font=f(SERIFB, 110), fill=INK)
    d.text((W - 520, 95), date, font=f(FONT, 34), fill=INK)
    d.line((60, 190, W - 60, 190), fill=INK, width=5)
    d.line((60, 200, W - 60, 200), fill=INK, width=1)
    y = 230
    hs = 92
    while d.textlength(head, font=f(FONTB, hs)) > W - 140:
        hs -= 4
    d.text((70, y), head, font=f(FONTB, hs), fill=INK)
    y += hs + 24
    d.text((70, y + 10), sub, font=f(FONT, 42), fill=INK)
    y += 90
    p = ImageOps.grayscale(photo(pic, (W - 140, 640))).convert("RGB")
    im.paste(p, (70, y))
    y += 660
    col = (W - 140 - 40) // 3
    for c in range(3):
        yy = y
        for line in wrap(d, FILLER * 3, f(SERIF, 26), col)[: 26]:
            d.text((70 + c * (col + 20), yy), line, font=f(SERIF, 26), fill=(60, 56, 52))
            yy += 36
    return im.filter(ImageFilter.GaussianBlur(0.4))


BURN_BOXES = []


def burn(im, keep_boxes):
    """Burn the record from the edges; the given boxes stay readable."""
    w, h = im.size
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    for _ in range(26):
        cx, cy = rng.choice([(rng.randint(0, w), 0), (rng.randint(0, w), h), (0, rng.randint(0, h)), (w, rng.randint(0, h))])
        r = rng.randint(120, 330)
        md.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    for _ in range(10):
        cx, cy, r = rng.randint(0, w), rng.randint(0, h), rng.randint(60, 160)
        md.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    for b in keep_boxes:
        md.rectangle(b, fill=0)
    for b in BURN_BOXES:  # forced burns over text that must not survive
        md.rectangle(b, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(18))
    char = Image.new("RGB", (w, h), (20, 14, 10))
    scorch = Image.new("RGB", (w, h), (120, 70, 30))
    edge = mask.point(lambda v: 255 if 40 < v < 200 else 0).filter(ImageFilter.GaussianBlur(10))
    out = Image.composite(scorch, im, edge)
    out = Image.composite(char, out, mask.point(lambda v: 255 if v > 150 else 0))
    alpha = mask.point(lambda v: 0 if v > 235 else 255)
    out.putalpha(alpha)
    return out


def hide_face(im, box, mode):
    """The protagonist's face never reads clearly (same rule as the scratched mirror): 'scratch' wears the ID photo
    with scuffs and a glare, 'leak' burns the face area out with a light leak and fading."""
    import math
    w, h = im.size
    x0, y0, x1, y1 = [int(v) for v in (box[0] * w, box[1] * h, box[2] * w, box[3] * h)]
    face = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(9))
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).ellipse((0, 0, x1 - x0, y1 - y0), fill=255)
    im.paste(face, (x0, y0), m.filter(ImageFilter.GaussianBlur(25)))
    d = ImageDraw.Draw(im)
    if mode == "scratch":
        for _ in range(70):
            cx, cy = rng.randint(x0, x1), rng.randint(y0, y1)
            a, L = rng.uniform(-0.6, 0.6), rng.randint(30, 160)
            d.line((cx, cy, cx + L * math.cos(a), cy + L * math.sin(a)), fill=(235, 235, 228), width=rng.randint(1, 3))
        glare = Image.new("L", (w, h), 0)
        ImageDraw.Draw(glare).ellipse((x0 - 40, y0 + (y1 - y0) // 5, x1 + 60, y0 + (y1 - y0) * 3 // 4), fill=170)
        im.paste(Image.new("RGB", (w, h), (250, 250, 245)), (0, 0), glare.filter(ImageFilter.GaussianBlur(40)))
    else:
        leak = Image.new("L", (w, h), 0)
        ImageDraw.Draw(leak).ellipse((x0 - 120, y0 - 160, x1 + 160, y1 + 40), fill=235)
        im.paste(Image.new("RGB", (w, h), (255, 214, 160)), (0, 0), leak.filter(ImageFilter.GaussianBlur(70)))
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    # D-01, D-02: photoreal versions with the same text and layout as the team's illustrations (assets/images/doyun-*.png)
    W, H = 1460, 920
    idc = paper(W, H, (214, 224, 214))
    d = ImageDraw.Draw(idc)
    for k in range(6):  # faint security waves
        d.arc((-400 + k * 120, 300 - k * 40, 1300 + k * 120, 1400 - k * 40), 200, 330, fill=(190, 206, 196), width=18)
    d.text((110, 70), "신분증", font=f(FONTB, 120), fill=INK)
    d.text((110, 230), "서도윤", font=f(FONTB, 88), fill=INK)
    d.text((110, 350), "05xxxx-3xxxxxx", font=f(FONTB, 72), fill=INK)
    d.text((110, 460), "○○시 ○○구 ○○로 ○○", font=f(FONTB, 52), fill=INK)
    d.line((110, 560, 900, 560), fill=INK, width=4)
    d.text((470, 610), "20xx.05.07", font=f(FONTB, 64), fill=INK)
    d.text((300, 710), "○○시 ○○구청장", font=f(FONTB, 66), fill=INK)
    d.rectangle((1000, 680, 1110, 790), outline=(170, 40, 40), width=5)
    d.text((1012, 700), "○○", font=f(SERIFB, 40), fill=(170, 40, 40))
    d.text((1012, 742), "구청", font=f(SERIFB, 40), fill=(170, 40, 40))
    idc.paste(hide_face(photo("id_portrait", (380, 490)), (0.15, 0.08, 0.85, 0.72), "scratch"), (990, 80))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W - 1, H - 1), radius=60, fill=255)
    idc.putalpha(mask)
    save(idc, "D-01_id_card")
    W, H = 1000, 1180
    gp = paper(W, H, (236, 226, 200))
    gp.paste(hide_face(photo("graduation", (880, 900)), (0.25, 0.0, 0.72, 0.5), "leak"), (60, 60))
    ImageDraw.Draw(gp).text((210, 1010), "사랑하는 도윤이", font=f(HAND, 96), fill=(45, 40, 38))
    save(gp, "D-02_graduation_photo")

    # D-03 newspapers
    save(newspaper("D-03a", "2021년 5월 8일 토요일", "빗길 횡단보도서 40대 여성 숨져",
                   "구도심 사진관 운영… 경찰 \"운전자 과속 여부 조사 중\"", "news_crosswalk"), "D-03a_newspaper_mother")
    save(newspaper("D-03b", "2026년 ○월 ○일", "자택에서 50대 숨진 채 발견",
                   "용의자 도주… 경찰 \"가족 관계 등 수사\"", "news_house"), "D-03b_newspaper_endingA")

    # D-04 counselling record, burnt: only PTSD, 불면, 7 readable
    W, H = 1240, 1754
    rec = paper(W, H, (238, 236, 226))
    d = ImageDraw.Draw(rec)
    d.text((80, 70), "○○마음의원  상담 기록지", font=f(FONTB, 60), fill=INK)
    d.line((80, 160, W - 80, 160), fill=INK, width=3)
    rows = [("성명", "서○○ (남, 16세)"), ("내원일", "2021 . 05 . 1"), ("주호소", "불면, 악몽, 사고 장면 회상"),
            ("진단", "외상 후 스트레스 장애 (PTSD)"), ("처방", "수면 유도제, 항불안제 14일분"), ("소견", "사고 당시 장면을 촬영했다고 진술함. 사진 이야기를 피함.")]
    y = 220
    boxes = []
    for k, v in rows:
        d.text((90, y), k, font=f(FONTB, 44), fill=INK)
        d.text((330, y), v, font=f(FONT, 44), fill=INK)
        if k in ("성명", "처방", "소견"):  # master: only PTSD, insomnia and the 7 stay readable
            BURN_BOXES.append((300, y - 15, W - 60, y + 70))
        if k in ("진단", "주호소"):
            boxes.append((320, y - 10, 320 + int(d.textlength(v, font=f(FONT, 44))) + 20, y + 60))
        if k == "내원일":
            x7 = 330 + int(d.textlength("2021 . 05 . 1", font=f(FONT, 44)))
            d.text((x7, y), "7", font=f(FONT, 44), fill=INK)
            boxes.append((x7 - 10, y - 10, x7 + 40, y + 60))
            BURN_BOXES.append((300, y - 20, x7 - 2, y + 70))  # master: of the date only the 7 survives
        y += 120
        d.line((80, y - 30, W - 80, y - 30), fill=(150, 145, 135), width=1)
    y0_body = y
    for line in wrap(d, "환자는 상담 내내 손을 무릎 위에 올려 둔 채 거의 움직이지 않았다. 어머니에 대해 묻자 대답 대신 카메라 이야기를 했다. " * 3, f(FONT, 34), W - 180):
        d.text((90, y), line, font=f(FONT, 34), fill=(70, 66, 60))
        y += 52
    BURN_BOXES.append((60, y0_body - 10, W - 60, H))  # the body text burns away
    save(burn(rec, boxes), "D-04_burnt_record")

    # D-05 mirror rim memo (pencil)
    m = Image.new("RGB", (1200, 260), (196, 170, 130))
    d = ImageDraw.Draw(m)
    d.text((30, 40), "보지 않으려면 가려라.", font=f(HAND, 64), fill=(70, 62, 55))
    d.text((30, 140), "숫자는 그날에 있다 — 05 · 07", font=f(HAND, 58), fill=(70, 62, 55))
    save(m, "D-05_mirror_memo")

    # D-07 surveillance prints (with date stamps), the cropped print and the original
    for k, n in enumerate(["surv_1_busstop", "surv_2_crosswalk", "surv_3_gate", "surv_4_store", "surv_5_office", "surv_6_stairs"]):
        p = ImageOps.grayscale(photo(n)).convert("RGB")
        d = ImageDraw.Draw(p)
        d.text((p.width - 360, p.height - 70), f"'26 {rng.randint(1, 10):02d} {rng.randint(1, 28):02d}", font=f(FONT, 44), fill=(235, 140, 40))
        save(p, f"D-07_surv_{k + 1}")
    orig = ImageOps.grayscale(photo("orig_memorial")).convert("RGB")
    save(orig, "D-07_original_uncropped")
    W0, H0 = orig.size
    save(orig.crop((int(W0 * 0.1), int(H0 * 0.15), int(W0 * 0.55), int(H0 * 0.75))), "D-07_cropped")

    # D-08 cassette labels
    for k in range(1, 6):
        lab = Image.new("RGB", (900, 300), (236, 228, 205))
        d = ImageDraw.Draw(lab)
        d.rectangle((10, 10, 890, 290), outline=(150, 40, 40), width=6)
        d.text((40, 60), f"기록 {k}", font=f(HAND, 120), fill=INK)
        d.text((620, 200), "A", font=f(FONTB, 60), fill=(150, 40, 40))
        save(lab, f"D-08_cassette_label_{k}")

    # D-09 bottle labels (hand-written, repeated numbers)
    for k, (nm, mix) in enumerate([("현상", "1 : 1"), ("정지", "1 : 19"), ("정착", "1 : 4"), ("세척", "물")], 1):
        lab = Image.new("RGB", (600, 800), (240, 236, 222))
        d = ImageDraw.Draw(lab)
        d.text((60, 80), f"{k}.", font=f(HAND, 120), fill=INK)
        d.text((60, 260), nm, font=f(HAND, 140), fill=INK)
        d.text((60, 470), mix, font=f(HAND, 90), fill=INK)
        d.text((60, 640), "05 / 07", font=f(HAND, 70), fill=(150, 40, 40))
        save(lab, f"D-09_bottle_label_{k}")

    # D-10 mother photo + test strips
    save(photo("mother"), "D-10_mother_photo")
    mo = photo("mother", (1024, 1536))
    strips = Image.new("RGB", (5 * 200, 1536), (240, 238, 230))
    for k in range(5):
        s = mo.crop((300 + k * 60, 0, 500 + k * 60, 1536)).point(lambda v, e=k: min(255, int(v * (0.45 + e * 0.28))))
        strips.paste(s, (k * 200, 0))
        ImageDraw.Draw(strips).text((k * 200 + 20, 1460), f"{4 + k * 2}s", font=f(HAND, 50), fill=(150, 40, 40))
    save(strips, "D-10_test_strips")

    # D-11 process chart
    W, H = 1600, 1100
    ch = paper(W, H, (240, 238, 228))
    d = ImageDraw.Draw(ch)
    d.text((80, 60), "작업 순서 — 손 대지 말 것", font=f(FONTB, 70), fill=INK)
    steps = [("① 현상", "1분 30초", "빨강 집게", (190, 40, 40)), ("② 정지", "30초", "노랑 집게", (210, 170, 20)),
             ("③ 정착", "5분", "파랑 집게", (40, 80, 170)), ("④ 수세", "10분", "맨손 금지", (90, 90, 90))]
    for i, (s, t, tong, col) in enumerate(steps):
        y = 220 + i * 200
        d.rectangle((80, y, 140, y + 140), fill=col)
        d.text((180, y + 20), s, font=f(FONTB, 80), fill=INK)
        d.text((620, y + 30), t, font=f(FONT, 66), fill=INK)
        d.text((1050, y + 30), tong, font=f(FONT, 60), fill=col)
        if i < 3:
            d.text((100, y + 140), "↓", font=f(FONT, 60), fill=INK)
    save(ch, "D-11_process_chart")

    # D-12 hung prints are the D-07 / family / mother prints (no separate file)

    # D-13 timetable + street map
    W, H = 1240, 1754
    tt = paper(W, H)
    d = ImageDraw.Draw(tt)
    d.text((80, 70), "출퇴근 — 평일", font=f(HAND, 80), fill=INK)
    for i, (t, e) in enumerate([("07:40", "집 출발 (2층 계단)"), ("07:52", "정류장 버스"), ("08:30", "회사 도착"), ("12:10", "건물 앞 담배"),
                                ("18:40", "퇴근"), ("19:30", "편의점 — 술"), ("20:10", "귀가"), ("23:00 ~", "2층 불 꺼짐")]):
        d.text((100, 230 + i * 150), t, font=f(HAND, 66), fill=INK)
        d.text((420, 230 + i * 150), e, font=f(HAND, 62), fill=INK)
    save(tt, "D-13_timetable")
    mp = paper(1754, 1240, (236, 232, 218))
    d = ImageDraw.Draw(mp)
    for _ in range(18):
        x1, y1 = rng.randint(0, 1754), rng.randint(0, 1240)
        d.line((x1, y1, x1 + rng.randint(-900, 900), y1 + rng.randint(-600, 600)), fill=(150, 145, 135), width=rng.randint(6, 18))
    pts = [(300, 900), (520, 760), (840, 700), (1180, 520), (1450, 380)]
    d.line(pts, fill=(30, 30, 140), width=8)
    for (x, y), lb in zip(pts, ["집", "정류장", "", "회사", ""]):
        d.ellipse((x - 18, y - 18, x + 18, y + 18), outline=(30, 30, 140), width=6)
        if lb:
            d.text((x + 26, y - 40), lb, font=f(HAND, 56), fill=(30, 30, 140))
    save(mp, "D-13_street_map")

    # D-14 contact sheet with red ink circles (only readable under amber in the game)
    W, H = 1600, 1250
    cs = Image.new("RGB", (W, H), (18, 18, 18))
    names = ["surv_1_busstop", "surv_2_crosswalk", "surv_3_gate", "surv_4_store", "surv_5_office", "surv_6_stairs"] * 3
    for i, n in enumerate(names):
        r, c = divmod(i, 6)
        tile = ImageOps.grayscale(photo(n, (240, 180))).convert("RGB")
        cs.paste(tile, (40 + c * 256, 60 + r * 260))
        ImageDraw.Draw(cs).text((40 + c * 256, 60 + r * 260 + 186), f"{i + 1}", font=f(FONT, 30), fill=(210, 160, 60))
    d = ImageDraw.Draw(cs)
    for (r, c) in [(0, 2), (1, 4), (2, 0)]:
        x, y = 40 + c * 256, 60 + r * 260
        d.ellipse((x - 14, y - 14, x + 254, y + 194), outline=(200, 20, 20), width=8)
    d.text((60, 1150), "7 — 같은 시간", font=f(HAND, 60), fill=(200, 20, 20))
    save(cs, "D-14_contact_sheet")

    # D-15 third-person note
    nt = paper(1000, 1300, (242, 238, 226))
    d = ImageDraw.Draw(nt)
    y = 140
    for line in ["그는 멈춰 있는 것들만 찍었다.", "", "움직이지 않는 것은", "먼저 떠나지 않기 때문이다."]:
        d.text((90, y), line, font=f(HAND, 66), fill=INK)
        y += 120
    save(nt, "D-15_third_person_note")

    # D-16 studio plumbing/electric drawing with blackout + timer-lock memo
    W, H = 1754, 1240
    dr = Image.new("RGB", (W, H), (210, 222, 232))
    d = ImageDraw.Draw(dr)
    for x in range(0, W, 60):
        d.line((x, 0, x, H), fill=(190, 205, 220), width=1)
    for y in range(0, H, 60):
        d.line((0, y, W, y), fill=(190, 205, 220), width=1)
    d.rectangle((200, 200, 1100, 1000), outline=(40, 60, 120), width=8)
    d.rectangle((1100, 200, 1550, 1000), outline=(40, 60, 120), width=8)
    d.text((220, 140), "암실", font=f(FONTB, 50), fill=(40, 60, 120))
    d.text((1120, 140), "매장", font=f(FONTB, 50), fill=(40, 60, 120))
    d.line((900, 1000, 900, 1100), fill=(40, 60, 120), width=8)
    d.text((230, 1050), "○○사진관  1층  배관 · 전기", font=f(FONT, 40), fill=(40, 60, 120))
    d.text((260, 420), "암막 이중으로", font=f(HAND, 70), fill=(170, 30, 30))
    d.text((260, 560), "타이머 잠금 — 안쪽에서만", font=f(HAND, 70), fill=(170, 30, 30))
    d.line((640, 640, 1050, 960), fill=(170, 30, 30), width=6)
    save(dr, "D-16_studio_drawing")

    # D-17 torn shop calendar, May 2021, torn after the 7th
    W, H = 1240, 1500
    cal = Image.new("RGB", (W, H), (244, 242, 236))
    d = ImageDraw.Draw(cal)
    d.text((80, 50), "○○사진관", font=f(SERIFB, 60), fill=(150, 40, 40))
    d.text((80, 140), "2021   5월", font=f(FONTB, 110), fill=INK)
    days = "일월화수목금토"
    for i, ch_ in enumerate(days):
        d.text((90 + i * 160, 320), ch_, font=f(FONTB, 50), fill=(150, 40, 40) if i == 0 else INK)
    for day in range(1, 32):
        idx = day + 5  # 2021-05-01 is a Saturday
        r, c = divmod(idx, 7)
        d.text((90 + c * 160, 420 + r * 170), str(day), font=f(FONT, 64), fill=(150, 40, 40) if c == 0 else INK)
    x7, y7 = 90 + (12 % 7) * 160, 420 + (12 // 7) * 170
    d.ellipse((x7 - 30, y7 - 20, x7 + 110, y7 + 100), outline=(30, 30, 30), width=5)
    mask = Image.new("L", (W, H), 255)
    md = ImageDraw.Draw(mask)
    tear = [(0, 980)] + [(x, 980 + rng.randint(-80, 80)) for x in range(0, W + 1, 80)] + [(W, H), (0, H)]
    md.polygon(tear, fill=0)
    cal.putalpha(mask)
    save(cal, "D-17_torn_calendar")

    # R-10 today's plan sheet (deliberately vague)
    pl = paper(1240, 1754, (240, 236, 222))
    d = ImageDraw.Draw(pl)
    d.text((80, 80), "오늘", font=f(HAND, 120), fill=(170, 30, 30))
    for i, line in enumerate(["18:40  퇴근 확인", "19:30  편의점", "20:10  귀가 — 계단 불", "22:00  2층", "", "카메라 두고 갈 것", "돌아오지 말 것"]):
        d.text((100, 320 + i * 150), line, font=f(HAND, 72), fill=INK)
    save(pl, "R-10_plan_today")


if __name__ == "__main__":
    main()
