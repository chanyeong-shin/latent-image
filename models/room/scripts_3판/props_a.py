# props_a.py : 손으로 만드는 소품 1 (카메라·천·필름 통, 현상 탱크·릴, 이젤, 계량 실린더, 약병, 트레이·집게, 필터, 전구 줄)
# 모든 소품: 치수 cm, 원점 = 바닥 가운데, 앞 = 로컬 -Y, 위 = +Z. 움직이는 부품은 따로 된 자식(<id>__<부품>)이고 원점이 축이다.
import bpy, bmesh, math, random
from mathutils import Vector
from lib3 import *


# ---------------------------------------------------------------- P18 필름 카메라 (35mm SLR, 폭 14.2cm, 50mm 렌즈)
def camera(parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    M = std_mats()
    b = MB()
    W_, Z0, Z1, Z2 = 14.2, 1.0, 5.9, 7.3          # 밑판 윗면, 윗판 아랫면, 윗판 윗면
    zc = (Z0 + Z1) / 2
    b.box((0, 0, 0.55), (W_, 3.6, 0.9), M["chrome"], bevel=0.25)                 # 밑판
    b.box((0, 0, (Z1 + Z2) / 2), (W_, 3.6, Z2 - Z1), M["chrome"], bevel=0.3)     # 윗판
    b.box((0, -1.45, zc), (W_ - 0.2, 0.7, Z1 - Z0), M["leatherette"])            # 앞벽
    for sx in (-1, 1):
        b.box((sx * 6.6, 0, zc), (1.0, 3.6, Z1 - Z0), M["leatherette"], bevel=0.3)   # 양 끝 (필름 칸 벽)
    b.box((0, -1.07, zc), (3.9, 0.08, 2.7), M["steel_dark"])                     # 필름 문(셔터 막)
    for sz in (-1, 1):
        b.box((0, -1.04, zc + sz * 1.6), (9.5, 0.12, 0.25), M["chrome"])         # 필름 레일
    b.cyl((-4.7, 0.3, zc), 0.7, 4.5, M["black_plastic"], segs=20)                # 감는 축
    # 프리즘 집
    b.box((0, -0.1, 8.2), (4.8, 3.3, 1.9), M["chrome"], bevel=0.55)
    b.box((0, -1.72, 7.75), (3.4, 0.2, 1.0), M["black_plastic"])                 # 이름판
    b.box((0, 1.75, 8.0), (2.0, 0.5, 1.4), M["black_plastic"], bevel=0.15)       # 접안 창
    b.box((0, 2.02, 8.0), (1.2, 0.06, 0.8), M["lens_glass"])
    b.box((0, 0.2, 9.22), (1.9, 1.9, 0.22), M["steel"])                          # 핫슈
    # 렌즈 (50mm 표준: 지름 6cm, 몸통 앞으로 4cm)
    ZL = 3.7
    b.cyl((0, -2.15, ZL), 3.05, 0.7, M["chrome"], axis="y")                      # 마운트 고리
    b.cyl((0, -3.3, ZL), 2.85, 1.7, M["black_plastic"], axis="y")                # 경통 (조리개 고리)
    b.cyl((0, -3.95, ZL), 2.95, 0.25, M["chrome"], axis="y")
    b.cyl((0, -4.65, ZL), 3.05, 1.2, M["rubber"], axis="y")                      # 초점 고리
    for k in range(28):
        a = 2 * math.pi * k / 28
        b.box((3.07 * math.cos(a), -4.65, ZL + 3.07 * math.sin(a)), (0.22, 1.0, 0.22), M["black_plastic"], rot=(0, -math.degrees(a), 0))
    b.tube((0, -5.5, ZL), 2.8, 2.2, 0.6, M["black_plastic"], axis="y")           # 앞 고리
    b.cyl((0, -5.35, ZL), 2.2, 0.1, M["lens_glass"], axis="y")                   # 앞 유리
    b.cyl((0, -5.2, ZL), 1.3, 0.1, mat("g3_lens_coat", (0.12, 0.05, 0.2), 0.3, 0.05), axis="y")
    # 위쪽 조작부 (쥔 사람의 오른손 쪽 = -X)
    b.cyl((-3.3, 0.1, Z2 + 0.3), 1.1, 0.6, M["chrome"], segs=24)                 # 셔터 속도 다이얼
    b.cyl((-3.3, 0.1, Z2 + 0.65), 0.7, 0.12, M["black_plastic"], segs=24)
    b.cyl((-4.85, -0.75, Z2 + 0.25), 0.4, 0.5, M["chrome"], segs=16)             # 셔터 단추
    b.cyl((-5.75, 0.45, Z2 + 0.18), 0.85, 0.36, M["chrome"], segs=20)            # 감기 레버 축
    b.box((-5.0, 1.25, Z2 + 0.42), (2.9, 0.55, 0.22), M["chrome"], rot=(0, 0, -25))
    b.box((-3.85, 1.78, Z2 + 0.42), (0.9, 0.6, 0.3), M["black_plastic"], rot=(0, 0, -25))
    b.cyl((-1.6, -0.9, Z2 + 0.08), 0.5, 0.16, M["black_plastic"], segs=16)       # 필름 수 창
    b.cyl((5.6, -1.9, 4.6), 0.35, 0.3, M["chrome"], axis="y", segs=12)           # 앞 단추
    b.box((-5.4, -1.95, 3.2), (0.5, 0.35, 1.8), M["chrome"], bevel=0.1)          # 셀프타이머 레버
    # 바닥: 삼각대 구멍, 되감기 단추 자리
    b.tube((0, 0, 0.06), 0.55, 0.3, 0.12, M["steel"], segs=16)
    b.tube((-3.6, 0.3, 0.06), 0.55, 0.36, 0.12, M["steel_dark"], segs=16)
    b.cyl((4.75, 0.35, Z2 + 0.05), 0.75, 0.1, M["steel_dark"], segs=20)          # 되감기 손잡이 받침
    root = b.obj("P18_film_camera", parent, loc, rot)

    # 되감기 손잡이 (위 왼쪽): Z 축으로 돈다
    b = MB()
    b.cyl((0, 0, 0.35), 1.05, 0.7, M["chrome"], segs=28)
    for k in range(20):
        a = 2 * math.pi * k / 20
        b.box((1.05 * math.cos(a), 1.05 * math.sin(a), 0.35), (0.14, 0.14, 0.6), M["steel"], rot=(0, 0, math.degrees(a)))
    b.cyl((0, 0, 0.72), 0.85, 0.05, M["steel"], segs=24)
    crank = b.obj("P18_film_camera__rewind_crank", root, (4.75, 0.35, Z2))
    crank["motion"] = "rotate about local Z (되감기: 시계 방향 여러 바퀴)"
    # 접힌 손잡이 팔: 경첩(로컬 Y 축)에서 180도 젖히면 밖으로 펴진다
    b = MB()
    b.box((-0.72, 0, 0.1), (1.5, 0.42, 0.18), M["chrome"], bevel=0.05)
    b.cyl((0, 0, 0.1), 0.14, 0.5, M["steel"], axis="y", segs=10)
    b.cyl((-1.3, 0, -0.18), 0.2, 0.45, M["black_plastic"], segs=12)              # 손끝 꼭지 (접혀 있을 때는 아래를 향해 숨는다)
    arm = b.obj("P18_film_camera__rewind_crank__arm", crank, (0.75, 0, 0.72))
    arm["motion"] = "fold out: rotate about local Y 0 -> 180 deg"
    # 밑 되감기 단추
    b = MB()
    b.cyl((0, 0, 0.0), 0.33, 0.2, M["chrome"], segs=16)
    btn = b.obj("P18_film_camera__rewind_button", root, (-3.6, 0.3, 0.1))
    btn["motion"] = "press: slide local +Z 0.08 cm"
    # 뒤 뚜껑: 쥔 사람 오른쪽(-X) 끝의 경첩에서 Z 축으로 열린다
    b = MB()
    b.box((6.45, 0.2, 0), (12.9, 0.4, Z1 - Z0 - 0.1), M["leatherette"], bevel=0.12)
    b.box((6.6, -0.08, 0), (3.6, 0.16, 2.5), M["steel"])                         # 압착판
    b.box((12.7, 0.25, 0), (0.5, 0.5, 2.0), M["chrome"], bevel=0.1)              # 걸쇠
    b.cyl((0, 0.2, 0), 0.22, Z1 - Z0 - 0.3, M["chrome"], segs=10)                 # 경첩
    door = b.obj("P18_film_camera__back_door", root, (-6.6, 1.8, zc))
    door["motion"] = "open: rotate about local Z 0 -> +110 deg"
    quad_obj("T09_camera_sticker", 5.2, 1.8, "T09_camera_sticker", door, (6.45, 0.425, 0.4), normal="+y", color=(0.83, 0.78, 0.6))
    # 필름 통 (왼쪽 칸) + 필름 끝
    can = film_canister(root, (4.75, 0.35, Z0 + 0.02))
    b = MB()
    b.box((0, 0, 0), (8.6, 0.03, 3.5), mat("N09_film_base", (0.1, 0.06, 0.04), 0, 0.3))
    lead = b.obj("N09_film_canister__leader", can, (-4.9, -1.33, 2.4))
    lead["note"] = "카메라 안에 걸려 있는 필름. 다 감으면 끈다"
    return root


def film_canister(parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """35mm 필름 통 (지름 2.5, 높이 4.75). 원점 = 바닥."""
    M = std_mats()
    b = MB()
    b.cyl((0, 0, 0.18), 0.45, 0.36, M["black_plastic"], segs=14)
    b.cyl((0, 0, 0.48), 1.25, 0.25, M["steel"], segs=24)
    b.cyl((0, 0, 2.35), 1.2, 3.5, mat("N09_canister_label", (0.62, 0.5, 0.12), 0.2, 0.5), segs=24)
    b.cyl((0, 0, 4.22), 1.25, 0.25, M["steel"], segs=24)
    b.cyl((0, 0, 4.55), 0.45, 0.4, M["black_plastic"], segs=14)
    b.box((-1.05, -0.75, 2.35), (0.5, 0.9, 3.6), M["black_matte"], rot=(0, 0, 35))   # 필름이 나오는 입
    o = b.obj("N09_film_canister", parent, loc, rot)
    return o


# ---------------------------------------------------------------- N07 카메라를 싼 천 / N06 바닥 천
def cloth(name, w, d, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), lump=None, color="cloth_grey", seed=1, n=28):
    """구겨진 천 한 장. lump=(x0,x1,y0,y1,높이) 를 주면 그 상자를 덮어 싼 모양."""
    M = std_mats()
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    b = MB()
    i = b.mi(M[color])
    vs = {}
    for a in range(n + 1):
        for c in range(n + 1):
            u, v = a / n - 0.5, c / n - 0.5
            edge = max(abs(u), abs(v)) * 2
            x = u * w * (1 + 0.04 * math.sin(v * 9 + ph[0])) + 0.5 * math.sin(v * 13 + ph[1])
            y = v * d * (1 + 0.04 * math.sin(u * 8 + ph[2])) + 0.5 * math.sin(u * 11 + ph[3])
            z = 0.22 + 0.22 * (math.sin(u * 23 + v * 7 + ph[4]) * 0.5 + 0.5) + 0.25 * (math.sin(v * 19 - u * 5 + ph[5]) * 0.5 + 0.5)
            if lump:
                x0, x1, y0, y1, H = lump
                dx = max(x0 - x, 0, x - x1)
                dy = max(y0 - y, 0, y - y1)
                dist = math.hypot(dx, dy)
                fall = 3.2
                t = max(0.0, 1 - dist / fall)
                z += H * (t * t * (3 - 2 * t))
                if dist == 0:
                    z += 0.5 * math.sin(x * 0.9 + ph[0]) * math.sin(y * 1.1 + ph[1])
                else:
                    z += 0.35 * math.sin(math.atan2(y, x) * 9 + ph[2]) * t
            vs[a, c] = b.bm.verts.new((x, y, z))
    for a in range(n):
        for c in range(n):
            f = b.bm.faces.new((vs[a, c], vs[a + 1, c], vs[a + 1, c + 1], vs[a, c + 1]))
            f.material_index = i
            f.smooth = True
    return b.obj(name, parent, loc, rot, recalc=False)


# ---------------------------------------------------------------- P12 현상 탱크 (지름 10, 높이 약 11.5) + 릴
def tank(loc=(0, 0, 0), rot=(0, 0, 0)):
    M = std_mats()
    b = MB()
    b.tube((0, 0, 4.3), 5.0, 4.7, 8.6, M["black_plastic"], bottom=0.4, segs=40)
    b.cyl((0, 0, 0.3), 5.2, 0.6, M["black_plastic"], segs=40)
    b.torus((0, 0, 7.2), 5.0, 0.15, M["black_plastic"], segs=40, ring=6)
    root = b.obj("P12_dev_tank", None, loc, rot)
    # 릴: 가운데 축 + 위아래 판(동심 고리 = 나선 홈)
    white = M["white_plastic"]
    b = MB()
    b.tube((0, 0, 2.4), 1.2, 0.9, 4.8, white, segs=20)
    for zf in (0.45, 4.3):
        for r in (1.7, 2.3, 2.9, 3.5, 4.05, 4.5):
            b.tube((0, 0, zf), r + 0.12, r - 0.12, 0.3, white, segs=40)
        for k in range(6):
            a = math.degrees(2 * math.pi * k / 6)
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            b.box((2.85 * ca, 2.85 * sa, zf), (3.5, 0.5, 0.22), white, rot=(0, 0, a))
    reel = b.obj("P12_dev_tank__reel", root, (0, 0, 0.42))
    reel["motion"] = "꺼낼 때: slide local +Z 12 cm 이상. 필름을 감을 때 Z 축으로 돈다"
    # 뚜껑: 돌려서 풀고 위로 든다
    b = MB()
    b.tube((0, 0, -0.35), 5.3, 5.02, 1.7, M["black_plastic"], segs=40)
    b.cyl((0, 0, 0.75), 5.3, 0.5, M["black_plastic"], segs=40)
    for k in range(20):
        a = 2 * math.pi * k / 20
        b.box((5.32 * math.cos(a), 5.32 * math.sin(a), -0.2), (0.25, 0.5, 1.6), M["black_matte"], rot=(0, 0, math.degrees(a)))
    b.cyl((0, 0, 1.55), 3.2, 1.1, M["black_plastic"], r2=2.1, segs=32)           # 깔때기
    b.cyl((0, 0, 2.5), 2.25, 0.9, M["steel_dark"], segs=32)                       # 마개
    b.cyl((0, 0, 3.0), 1.9, 0.12, M["black_plastic"], segs=32)
    lid = b.obj("P12_dev_tank__lid", root, (0, 0, 8.6))
    lid["motion"] = "unlock: rotate about local Z -30 deg, then lift local +Z 6 cm 이상"
    return root


# ---------------------------------------------------------------- P15 이젤 (받침판 26x31 + 경첩 달린 틀)
def easel(loc=(0, 0, 0), rot=(0, 0, 0)):
    M = std_mats()
    yel = mat("P15_easel_base", (0.78, 0.66, 0.2), 0.0, 0.55)
    b = MB()
    b.box((0, 0, 0.9), (26, 31, 1.4), yel, bevel=0.25)
    b.box((0, 0, 0.15), (25, 30, 0.3), M["rubber"])
    for sx in (-1, 1):                                                           # 눈금 자 (가장자리)
        b.box((sx * 12.3, 0, 1.62), (0.9, 29, 0.05), M["white_enamel"])
    b.box((0, 14.6, 1.9), (22, 1.2, 0.9), M["steel_dark"], bevel=0.2)            # 경첩 받침
    root = b.obj("P15_easel", None, loc, rot)
    b = MB()
    blk = M["black_matte"]
    T = 0.45
    for sx in (-1, 1):
        b.box((sx * 11.6, -14.6, 0.1), (2.2, 28.0, T), blk, bevel=0.1)
    b.box((0, -1.7, 0.1), (25.4, 2.2, T), blk, bevel=0.1)
    b.box((0, -27.5, 0.1), (25.4, 2.2, T), blk, bevel=0.1)
    b.box((4.5, -14.6, 0.32), (1.4, 26.5, 0.15), M["steel_dark"])                # 가림 날 (세로)
    b.box((-3.0, -22.0, 0.32), (17.0, 1.4, 0.15), M["steel_dark"])               # 가림 날 (가로)
    b.cyl((0, 0, 0.1), 0.45, 23, M["steel"], axis="x", segs=12)                  # 경첩 축
    b.box((0, -28.9, 0.25), (4.0, 0.8, 0.7), M["chrome"], bevel=0.15)            # 들어 올리는 손잡이
    fr = b.obj("P15_easel__frame", root, (0, 14.6, 1.95))
    fr["motion"] = "lift: rotate about local X 0 -> -60 deg"
    quad_obj("N13_print_easel__hidden", 12.7, 17.8, "N13_print_easel", root, (-2.6, -6.0, 1.63), normal="+z")
    return root


# ---------------------------------------------------------------- P11 계량 실린더 (눈금 20칸, 안의 액체는 Z 로 늘어남)
def graduate(loc=(0, 0, 0), rot=(0, 0, 0)):
    M = std_mats()
    b = MB()
    b.cyl((0, 0, 0.3), 3.7, 0.6, M["glass"], segs=6)                              # 육각 발
    b.tube((0, 0, 0.6 + 11.6), 2.5, 2.25, 23.2, M["glass"], bottom=0.3, segs=32)
    b.torus((0, 0, 23.8), 2.55, 0.2, M["glass"], segs=32, ring=6)
    b.box((0, -2.75, 23.75), (1.4, 0.9, 0.3), M["glass"], bevel=0.1)             # 따르는 입
    marks = mat("P11_marks", (0.9, 0.9, 0.85), 0, 0.6)
    for k in range(1, 21):
        long = (k % 5 == 0)
        b.arc_label((0, 0, 0.9 + 0.9 * k), 2.52, 95 if long else 55, 0.14, marks, segs=6)
    root = b.obj("P11_graduate", None, loc, rot)
    root["note"] = "눈금 20칸, 한 칸 0.9cm. 눈금 k 의 높이 = 바닥에서 0.9 + 0.9k cm"
    b = MB()
    b.cyl((0, 0, 9.0), 2.2, 18.0, mat("P11_liquid", (0.55, 0.38, 0.12), 0, 0.1, alpha=0.75), segs=24)
    liq = b.obj("P11_graduate__liquid", root, (0, 0, 0.9))
    liq.scale = (1, 1, 0.002)
    liq["motion"] = "level: scale local Z 0..1 (1 = 눈금 20칸 = 18 cm). 지금 0.002(빈 통)"
    return root


# ---------------------------------------------------------------- 약병 (뚜껑 따로)
def bottle(name, r, hb, sh, rn, body, capm, loc, rot=(0, 0, 0), label=None, tape=None, cap_h=1.8):
    M = std_mats()
    b = MB()
    b.cyl((0, 0, hb / 2), r, hb, body, segs=28)
    b.cyl((0, 0, hb + sh / 2), r, sh, body, r2=rn, segs=28)
    b.cyl((0, 0, hb + sh + 0.9), rn, 1.8, body, segs=20)
    b.torus((0, 0, hb + sh + 0.25), rn + 0.1, 0.12, body, segs=20, ring=6)
    if label:
        b.arc_label((0, 0, hb * 0.42), r + 0.03, 150, hb * 0.48, paper_mat(label, (0.8, 0.77, 0.66)), segs=12)
    if tape:
        b.arc_label((0, 0, hb * 0.42 + hb * 0.24 + 1.3), r + 0.05, 78, 1.9, paper_mat(tape, (0.85, 0.8, 0.62)), segs=8)
    root = b.obj(name, None, loc, rot)
    b = MB()
    b.cyl((0, 0, cap_h / 2 - 0.3), rn + 0.4, cap_h, capm, segs=24)
    for k in range(18):
        a = 2 * math.pi * k / 18
        b.box(((rn + 0.42) * math.cos(a), (rn + 0.42) * math.sin(a), cap_h / 2 - 0.3), (0.16, 0.3, cap_h - 0.3), capm, rot=(0, 0, math.degrees(a)))
    cap = b.obj(name + "__cap", root, (0, 0, hb + sh + 0.9))
    cap["motion"] = "open: rotate about local Z, then lift local +Z 3 cm"
    return root


def bottles(z_wing=89.8, z_ledge=89.6):
    """12 원액 병 셋, 13 조색액·세정액, 14 보관 병 셋 (배치안 번호)."""
    M = std_mats()
    out = []
    X = -215.5
    brown = M["glass_brown"]
    names = ["현상액 원액", "정지액 원액", "정착액 원액"]
    for k, y in enumerate((-77.5, -68.6, -59.7)):
        o = bottle("P08_chem_bottle_%d" % k, 4.0, 15.0, 3.0, 1.6, brown, M["black_plastic"], (X, y, z_wing), (0, 0, 90),
                   label="T08_label_%d" % k, tape="T08_tape_%d" % k)
        o["note"] = names[k]
        out.append(o)
    toner = mat("P08_toner_glass", (0.06, 0.05, 0.035), 0, 0.15)
    o = bottle("P08_chem_bottle_3", 3.5, 11.0, 2.4, 1.5, toner, M["bakelite"], (X, -87.0, z_wing), (0, 0, 90), label="T08_label_3", tape="T08_tape_3")
    o["note"] = "조색액 (엄마만 쓰던 것, 바랜 라벨)"
    out.append(o)
    o = bottle("P08_chem_bottle_4", 3.8, 16.0, 2.2, 1.7, M["white_plastic"], M["red_plastic"], (X, -95.4, z_wing), (0, 0, 90), label="T08_label_4", tape="T08_tape_4")
    o["note"] = "세정액"
    out.append(o)
    stor = mat("N15_bottle_plastic", (0.33, 0.2, 0.08), 0, 0.35)
    for k, y in enumerate((-44.0, -35.6, -27.2)):
        o = bottle("N15_storage_bottle_%d" % k, 3.7, 16.5, 2.0, 2.0, stor, M["white_plastic"], (-217.8, y, z_ledge), (0, 0, 90),
                   tape="T08_tape_storage_%d" % k, cap_h=2.0)
        o["note"] = "보관 병 (탄 약을 담는다): " + ["현상액", "정지액", "정착액"][k]
        out.append(o)
    return out


# ---------------------------------------------------------------- P07 트레이 4개 (30x25x5.5) + P10 집게 4개
def tray(k, loc):
    M = std_mats()
    m = mat("P07_tray_%d" % k, (0.80, 0.79, 0.74), 0, 0.4)
    b = MB()
    i = b.mi(m)
    H = 5.5

    def ring(w, d, z, rr=2.2, seg=4):
        pts = []
        for cx, cy, a0 in ((w / 2 - rr, d / 2 - rr, 0), (-w / 2 + rr, d / 2 - rr, 90), (-w / 2 + rr, -d / 2 + rr, 180), (w / 2 - rr, -d / 2 + rr, 270)):
            for s in range(seg + 1):
                a = math.radians(a0 + 90 * s / seg)
                pts.append(b.bm.verts.new((cx + rr * math.cos(a), cy + rr * math.sin(a), z)))
        return pts

    rings = [ring(26.0, 21.0, 0.0), ring(30.0, 25.0, H - 0.3, 2.6), ring(31.0, 26.0, H, 3.0), ring(29.4, 24.4, H, 2.3), ring(25.4, 20.4, 0.35, 1.9)]
    n = len(rings[0])
    for a, c in zip(rings, rings[1:]):
        for j in range(n):
            f = b.bm.faces.new((a[j], a[(j + 1) % n], c[(j + 1) % n], c[j]))
            f.material_index = i
            f.smooth = True
    f = b.bm.faces.new(list(reversed(rings[0]))); f.material_index = i
    f = b.bm.faces.new(rings[-1]); f.material_index = i
    for y in (-6.0, 0.0, 6.0):                                                   # 바닥 돋을 줄
        b.box((0, y, 0.5), (21.0, 0.8, 0.3), m, bevel=0.1)
    b.box((15.7, 0, H - 0.2), (1.2, 4.0, 0.4), m, bevel=0.15)                    # 따르는 귀
    root = b.obj("P07_dev_tray_%d" % k, None, loc)
    root["note"] = ["현상액", "정지액", "정착액", "수세(물)"][k]
    col = [(0.5, 0.42, 0.25), (0.6, 0.55, 0.3), (0.55, 0.55, 0.5), (0.5, 0.6, 0.62)][k]
    q = quad_obj("P07_dev_tray_%d__liquid__hidden" % k, 27.4, 22.4, "P07_liquid_%d" % k, root, (0, 0, 2.2), normal="+z", color=col)
    q["note"] = "약이 담겼을 때 켜는 수면"
    if k < 3:
        quad_obj("N13_print_tray_%d__hidden" % k, 12.7, 17.8, "N13_print_tray_%d" % k, root, (0, 0, 2.3), (0, 0, 90 + (k - 1) * 6), normal="+z")
    return root


def tongs(k, tray_loc):
    M = std_mats()
    tip = mat("P10_tip_%d" % k, [(0.6, 0.08, 0.05), (0.75, 0.6, 0.1), (0.1, 0.25, 0.55), (0.1, 0.45, 0.2)][k], 0, 0.7)
    b = MB()
    for sgn in (-1, 1):
        ang = sgn * 3.0
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        L = 17.5
        b.box((L / 2 * ca, 0, -L / 2 * sa), (L, 1.3, 0.22), M["bamboo"], rot=(0, ang, 0), bevel=0.05)
        b.box(((L + 0.9) * ca, 0, -(L + 0.9) * sa), (2.2, 1.4, 0.4), tip, rot=(0, ang, 0), bevel=0.1)
    b.box((0.9, 0, 0), (2.2, 1.5, 0.9), M["bamboo"], bevel=0.15)
    b.cyl((1.2, 0, 0), 0.25, 1.1, M["steel"], segs=10)
    x, y, z = tray_loc
    o = b.obj("P10_tongs_%d" % k, None, (x + 17.0, y - 8.5, z + 6.28), (0, 15, 158))
    o["note"] = "트레이 %d 의 집게 (테두리에 걸쳐 놓음). 끝 색 재질 P10_tip_%d" % (k, k)
    return o


# ---------------------------------------------------------------- P23 호박색 필터 (서랍 속) / 안전등 앞에 끼운 것
def amber_filter(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    M = std_mats()
    amber = mat("P23_filter_amber", (0.85, 0.38, 0.03), 0, 0.15, alpha=0.9)
    b = MB()
    b.box((0, 0, 0.17), (13.0, 15.0, 0.3), amber)
    for sx in (-1, 1):
        b.box((sx * 6.7, 0, 0.17), (0.6, 16.0, 0.42), M["steel_dark"])
    for sy in (-1, 1):
        b.box((0, sy * 7.7, 0.17), (14.0, 0.6, 0.42), M["steel_dark"])
    return b.obj(name, parent, loc, rot)


# ---------------------------------------------------------------- R08 전구 당김 줄
def bulb_cord():
    M = std_mats()
    b = MB()
    b.cyl((0, 0, -30.0), 0.09, 60.0, M["white_plastic"], segs=8)
    b.cyl((0, 0, -61.0), 0.55, 2.2, M["white_plastic"], r2=0.2, segs=14)
    b.cyl((0, 0, -0.6), 0.3, 1.2, M["brass"], segs=10)
    o = b.obj("R08_bulb__pull_cord", None, (3.2, 0, 216.5))
    o["motion"] = "pull: slide local -Z 3 cm, then back"
    return o
