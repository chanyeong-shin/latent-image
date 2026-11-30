# make_polish_sheets.py : 다듬기 전·후 묶음 그림 (보통 파이썬 + PIL).  python make_polish_sheets.py
# 줄마다 소품 하나: [전·큰 불] [후·큰 불] [전·붉은 안전등] [후·붉은 안전등].  렌더는 polish_look.py 가 만든 out\PB_*, PA_*
import os
from PIL import Image, ImageDraw, ImageFont

OUT = r"C:\Users\scysc\AppData\Local\Temp\claude\roomwork\out"
DST = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "docs", "design_review", "research", "방_3판"))
FONT = r"C:\Windows\Fonts\malgunbd.ttf"
ROWS = [
    ("bott", "P08 약병 다섯"), ("bott2", "P08 세정액·현상액 병 (가까이)"), ("stor", "P11 실린더 · N15 보관 병"), ("grad", "P11 실린더 · N15 (가까이)"),
    ("cab", "F10 서랍장"), ("cab2", "F10 서랍장 (위에서)"), ("wing", "F03 싱크대 날개판 (남)"), ("wing2", "F03 날개판 (북, 옆에서)"),
    ("drawer", "F02 책상 서랍 속"), ("brk", "N04 차단기함 (문 엶, 가운데 '환' 내림)"), ("brk2", "N04 차단기 레버 (정면)"), ("cam", "P18 카메라 (앞)"),
    ("cam2", "P18 카메라 (위)"), ("cam3", "P18 카메라 (뒤)"), ("enl", "F05 확대기 부품 (끼우개·손잡이·필터 서랍)"), ("fan", "N01·N02 환풍기"),
    ("fan2", "N01 환풍기 · N02 덮개 뗌"), ("sw", "N03 환풍기 스위치"), ("bolt", "N05 문 빗장"), ("easel", "P15 이젤"),
    ("tray", "P07 트레이 · P10 집게"), ("tank", "P12 현상 탱크 (뚜껑 엶)"),
]
CELL, LAB, PER = 480, 40, 4
font = ImageFont.truetype(FONT, 21)
tfont = ImageFont.truetype(FONT, 28)
os.makedirs(DST, exist_ok=True)
for s in range(0, len(ROWS), PER):
    rows = ROWS[s:s + PER]
    top = 56
    S = Image.new("RGB", (CELL * 4, top + len(rows) * (CELL + LAB)), (245, 243, 238))
    d = ImageDraw.Draw(S)
    d.text((14, 10), "다듬기 전 · 후  (왼쪽 둘 = 큰 불, 오른쪽 둘 = 붉은 안전등 / 각각 전 → 후)", font=tfont, fill=(20, 20, 20))
    for i, (v, title) in enumerate(rows):
        y = top + i * (CELL + LAB)
        d.rectangle([0, y, CELL * 4, y + LAB - 1], fill=(40, 40, 44))
        for k, (p, t, lab) in enumerate((("PB", "w", "전"), ("PA", "w", "후"), ("PB", "r", "전 · 안전등"), ("PA", "r", "후 · 안전등"))):
            im = Image.open(os.path.join(OUT, "%s_%s_%s.jpg" % (p, v, t))).convert("RGB").resize((CELL, CELL), Image.LANCZOS)
            S.paste(im, (k * CELL, y + LAB))
            d.text((k * CELL + 10, y + 7), (title + " · " if k == 0 else "") + lab, font=font, fill=(255, 255, 255))
    out = os.path.join(DST, "다듬기_전후_%02d.jpg" % (s // PER + 1))
    S.save(out, quality=88)
    print("sheet", out, S.size)
# 방 전체 (v2): 큰 불 두 구석, 붉은 안전등, 싱크대 앞
names = [("R2_se", "남동 구석에서 (큰 불)"), ("R2_nw", "북서 구석에서 (큰 불)"), ("R2red_se", "남동 구석에서 (붉은 안전등)"), ("R2_sink", "싱크대 앞 (큰 불)"),
         ("R2_cab_p", "서랍장"), ("R2red_sink", "싱크대 앞 (붉은 안전등)")]
C = 800
S = Image.new("RGB", (C * 3, (C + LAB) * 2), (245, 243, 238))
d = ImageDraw.Draw(S)
for i, (n, lab) in enumerate(names):
    x, y = (i % 3) * C, (i // 3) * (C + LAB)
    S.paste(Image.open(os.path.join(OUT, n + ".jpg")).convert("RGB").resize((C, C), Image.LANCZOS), (x, y + LAB))
    d.rectangle([x, y, x + C - 1, y + LAB - 1], fill=(40, 40, 44))
    d.text((x + 10, y + 7), "방 v2 · " + lab, font=font, fill=(255, 255, 255))
S.save(os.path.join(DST, "방_전체_v2.jpg"), quality=88)
print("room sheet", S.size)
