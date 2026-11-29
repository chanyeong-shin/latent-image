# props_b.py : 손으로 만드는 소품 2 (환풍기·덮개, 스위치, 차단기함, 문 빗장, 액자)
# 벽에 붙는 것: 원점 = 벽면 위의 가운데, 앞 = 로컬 -Y (벽에서 방 쪽으로)
import bpy, bmesh, math
from mathutils import Vector
from lib3 import *


# ---------------------------------------------------------------- R11 환풍기 = N01 본체·날개 + N02 덮개(먼지망)
def fan(loc=(-225.0, -150.0, 230.0), rot=(0, 0, 90)):
    M = std_mats()
    root = empty("R11_vent", None, loc, rot)
    root["note"] = "옛 환기구 자리. 이름을 남겨 옛 누르기 대상이 그대로 돈다 (자식 = N01, N02)"
    body = mat("N01_fan_body", (0.62, 0.6, 0.5), 0.0, 0.55)
    b = MB()
    b.box((0, -0.3, 0), (35, 0.6, 35), M["black_matte"])                         # 벽 구멍 (어두운 뒤판)
    for sz in (-1, 1):
        b.box((0, -4.5, sz * 16.0), (35, 9, 3), body, bevel=0.3)
    for sx in (-1, 1):
        b.box((sx * 16.0, -4.5, 0), (3, 9, 29.2), body, bevel=0.3)
    for sx in (-1, 1):                                                          # 네 모서리 채움 (둥근 구멍이 네모 틀 안에 앉게)
        for sz in (-1, 1):
            b.box((sx * 13.0, -8.3, sz * 13.0), (3.4, 1.0, 3.4), body)
    b.tube((0, -4.6, 0), 15.0, 14.4, 8.0, M["steel_dark"], axis="y", segs=40)    # 바람 통
    b.cyl((0, -2.6, 0), 4.2, 4.0, M["steel_dark"], axis="y", segs=24)            # 모터
    for k in range(3):                                                          # 모터 받침 살
        a = 90 + 120 * k
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        b.box((9.4 * ca, -1.6, 9.4 * sa), (11.0, 0.5, 1.2), M["steel"], rot=(0, -a, 0))
    # 보호 살 (날개 앞, 본체에 붙어 있음)
    for r in (5.0, 9.8, 14.2):
        b.torus((0, -8.4, 0), r, 0.18, M["steel"], axis="y", segs=40, ring=6)
    for k in range(4):
        a = 45 * k
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        b.box((0, -8.4, 0), (28.6, 0.3, 0.3), M["steel"], rot=(0, a, 0))
    b.cyl((0, -8.5, 0), 2.0, 0.3, M["steel"], axis="y", segs=20)
    n01 = b.obj("N01_fan", root, (0, 0, 0))
    # 날개
    blade = mat("N01_fan_blade", (0.5, 0.5, 0.46), 0.1, 0.5)
    b = MB()
    b.cyl((0, 0, 0), 2.4, 2.6, blade, axis="y", segs=20)
    b.cyl((0, -1.5, 0), 1.2, 0.6, M["steel"], axis="y", segs=16)
    for k in range(4):
        a = 90 * k
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        b.box((8.0 * ca, 0, -8.0 * sa), (11.5, 0.25, 7.0), blade, rot=(28, a, 0), bevel=0.1)
    rotor = b.obj("N01_fan__rotor", n01, (0, -6.3, 0))
    rotor["motion"] = "spin about local Y"
    # 덮개 (먼지망): 나사 4개, 떼어 낼 수 있다
    cov = mat("N02_fan_cover", (0.7, 0.68, 0.58), 0.0, 0.6)
    b = MB()
    for sz in (-1, 1):
        b.box((0, -1.1, sz * 17.2), (36.6, 2.2, 2.2), cov, bevel=0.3)
    for sx in (-1, 1):
        b.box((sx * 17.2, -1.1, 0), (2.2, 2.2, 32.2), cov, bevel=0.3)
    for k in range(-7, 8):
        b.box((k * 2.15, -1.3, 0), (0.28, 0.28, 32.4), M["steel_dark"])
        b.box((0, -1.5, k * 2.15), (32.4, 0.28, 0.28), M["steel_dark"])
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.cyl((sx * 17.2, -2.3, sz * 17.2), 0.55, 0.3, M["chrome"], axis="y", segs=12)
            b.box((sx * 17.2, -2.47, sz * 17.2), (0.8, 0.06, 0.14), M["steel_dark"], rot=(0, 30, 0))
    cover = b.obj("N02_fan_cover", root, (0, -9.0, 0))
    cover["motion"] = "remove: slide local -Y 6 cm 이상 (또는 끔). 털어 낸 뒤 다시 낀다"
    q = quad_obj("N02_fan_cover__dust", 32.0, 32.0, "N02_dust", cover, (0, -0.95, 0), normal="-y", color=(0.33, 0.31, 0.27))
    q["note"] = "먼지 낀 판. 턴 뒤에는 끈다"
    return root


# ---------------------------------------------------------------- N03 환풍기 스위치
def fan_switch(loc=(-225.0, -112.0, 130.0), rot=(0, 0, 90)):
    M = std_mats()
    b = MB()
    b.box((0, -0.5, 0), (7.0, 1.0, 11.5), M["paint_cream"], bevel=0.25)
    b.box((0, -1.05, 0.5), (3.2, 0.3, 5.0), M["white_plastic"], bevel=0.1)
    b.box((0, -1.2, 0.5), (1.3, 0.2, 2.6), M["black_matte"])
    for sz in (-1, 1):
        b.cyl((0, -1.05, sz * 4.6), 0.35, 0.2, M["steel"], axis="y", segs=10)
    root = b.obj("N03_fan_switch", None, loc, rot)
    b = MB()
    b.cyl((0, -1.0, 0), 0.5, 2.0, M["white_plastic"], axis="y", r2=0.62, segs=14)
    b.cyl((0, 0, 0), 0.6, 1.0, M["white_plastic"], axis="x", segs=12)
    lev = b.obj("N03_fan_switch__lever", root, (0, -1.1, 0.5), (25, 0, 0))
    lev["motion"] = "toggle: rotate about local X, +25 deg = 꺼짐(아래, 지금), -25 deg = 켜짐(위)"
    b = MB()
    b.cyl((0, 0, 0), 0.45, 0.16, M["glow"], axis="y", segs=14)
    g = b.obj("N03_fan_switch__glow", root, (0, -1.08, -3.2))
    g["note"] = "야광 점 (재질 g3_glow_dot, 발광)"
    return root


# ---------------------------------------------------------------- N04 차단기함 (두꺼비집): 문 + 레버 3 (등 / 환 / 콘)
def breaker_box(loc=(136.0, 300.0, 150.0), rot=(0, 0, 0)):
    M = std_mats()
    paint = mat("N04_box_paint", (0.42, 0.44, 0.42), 0.3, 0.55)
    b = MB()
    Wd, H, D = 24.0, 32.0, 8.0
    b.box((0, -0.3, 0), (Wd, 0.6, H), paint)
    for sx in (-1, 1):
        b.box((sx * (Wd / 2 - 0.4), -D / 2, 0), (0.8, D, H), paint)
    for sz in (-1, 1):
        b.box((0, -D / 2, sz * (H / 2 - 0.4)), (Wd, D, 0.8), paint)
    b.box((0, -2.6, 0), (Wd - 1.6, 0.8, H - 1.6), M["bakelite"])                 # 속판
    for k, x in enumerate((-7.0, 0.0, 7.0)):
        b.box((x, -4.0, -2.5), (5.0, 2.0, 11.0), M["paint_cream"], bevel=0.3)      # 차단기 몸통 (사기)
        b.box((x, -5.05, -2.5), (1.9, 0.2, 5.2), M["black_matte"])                # 레버 홈
        for sz in (-1, 1):
            b.cyl((x, -5.0, -2.5 + sz * 4.4), 0.45, 0.3, M["brass"], axis="y", segs=10)
        b.cyl((x, -3.4, -11.5), 0.5, 6.0, M["black_plastic"], segs=8)             # 아래로 나가는 전선
    b.cyl((0, -3.4, 13.0), 0.7, 5.0, M["black_plastic"], segs=8)                  # 위에서 들어오는 전선
    root = b.obj("N04_breaker_box", None, loc, rot)
    names = ["등", "환", "콘"]
    for k, x in enumerate((-7.0, 0.0, 7.0)):
        b = MB()
        b.box((0, -1.3, 0), (1.5, 2.6, 1.3), M["black_plastic"], bevel=0.2)
        b.cyl((0, 0, 0), 0.7, 1.5, M["black_plastic"], axis="x", segs=12)
        lv = b.obj("N04_breaker_box__lever_%d" % k, root, (x, -5.0, -2.5), (-30, 0, 0))
        lv["motion"] = "rotate about local X: -30 deg = 올림(켜짐, 지금), +30 deg = 떨어짐(꺼짐)"
        lv["note"] = "레버 " + names[k]
        q = quad_obj("T10_breaker_label_%d" % k, 4.6, 2.4, "T10_breaker_label_%d" % k, root, (x, -3.05, 6.2), normal="-y", color=(0.8, 0.76, 0.6))
        q["note"] = "딱지 글: " + names[k]
    b = MB()
    b.box((-Wd / 2, -0.3, 0), (Wd + 0.6, 0.6, H + 0.6), paint, bevel=0.2)
    b.box((-Wd + 1.8, -1.0, 0), (1.2, 0.9, 3.0), M["steel"], bevel=0.2)          # 손잡이
    for sz in (-1, 1):
        b.cyl((0, -0.3, sz * 10.0), 0.4, 4.0, M["steel"], segs=10)               # 경첩
    door = b.obj("N04_breaker_box__door", root, (Wd / 2, -D - 0.05, 0))
    door["motion"] = "open: rotate about local Z 0 -> +120 deg (경첩은 보는 사람의 오른쪽)"
    return root


# ---------------------------------------------------------------- N05 문 빗장 (문짝의 자식)
def door_bolt():
    M = std_mats()
    leaf = bpy.data.objects["R04_door_leaf"]
    bpy.context.view_layer.update()
    world = Vector((1.000, 2.98, 1.277))            # 옛 타이머 잠금 자리. 문 앞면(고무 막) y=2.98
    local = leaf.matrix_world.inverted() @ world
    b = MB()
    b.box((0, -0.15, 0), (13.0, 0.3, 4.6), M["steel"], bevel=0.1)
    for x in (-0.5, 5.2):
        b.box((x, -1.15, 0), (1.5, 2.0, 3.2), M["steel_dark"], bevel=0.25)       # 빗장 고리 2
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.cyl((sx * 5.9 - 0.1 * sx, -0.33, sz * 1.7), 0.28, 0.12, M["steel_dark"], axis="y", segs=8)
    root = b.obj("N05_door_bolt", leaf, (local.x * 100, local.y * 100, local.z * 100))
    b = MB()
    b.cyl((0, 0, 0), 0.6, 12.6, M["chrome"], axis="x", segs=16)                  # 막대 (x -6.3 .. 6.3)
    b.cyl((-4.6, -1.0, 0), 0.45, 2.0, M["chrome"], axis="y", segs=12)            # 손잡이
    b.cyl((-4.6, -2.1, 0), 0.75, 0.6, M["black_plastic"], axis="y", segs=14)
    b.cyl((-4.6, -2.43, 0), 0.4, 0.08, M["glow"], axis="y", segs=12)             # 야광 점
    bar = b.obj("N05_door_bolt__bar", root, (0, -1.15, 0))
    bar["motion"] = "lock: slide local +X 0 -> 3.5 cm (문틀 쪽으로). 지금 = 풀림"
    # 문틀의 받이 구멍
    b = MB()
    b.box((0, 0, 0), (0.3, 3.0, 4.2), M["steel"], bevel=0.05)
    b.cyl((-0.1, 0, 0), 0.75, 0.2, M["black_matte"], axis="x", segs=14)
    k = b.obj("N05_door_bolt_keeper", bpy.data.objects["R04_door_frame_r"], (107.4, 296.85, 127.7))
    return root


# ---------------------------------------------------------------- N16 웃는 엄마 사진 액자 (동쪽 벽 북쪽 끝)
def photo_frame(loc=(225.0, 245.0, 150.0), rot=(0, 0, -90)):
    M = std_mats()
    b = MB()
    for sz in (-1, 1):
        b.box((0, -0.9, sz * 11.0), (19.0, 1.8, 2.0), M["wood_dark"], bevel=0.25)
    for sx in (-1, 1):
        b.box((sx * 8.5, -0.9, 0), (2.0, 1.8, 20.0), M["wood_dark"], bevel=0.25)
    b.box((0, -0.45, 0), (15.2, 0.5, 20.2), mat("N16_mat_board", (0.82, 0.8, 0.72), 0, 0.9))
    root = b.obj("N16_photo_frame__hidden", None, loc, rot)
    root["note"] = "희망 엔딩 뒤에만 보인다"
    quad_obj("N16_photo_frame__picture", 12.7, 17.8, "N16_photo", root, (0, -0.72, 0), normal="-y")
    return root
