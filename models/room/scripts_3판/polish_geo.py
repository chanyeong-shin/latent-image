# polish_geo.py : 다듬기(v2)에서 모양을 다시 만드는 것 (병·뚜껑·실린더·차단기 레버) 과 덧붙이는 것 (카메라 디테일)
# 이름·부모·원점은 그대로 두고 메시만 바꾼다. 치수 cm.
import bpy, bmesh, math
from lib3 import *
from polish_lib import *

SEG = 72
REPORT = []          # 크기가 바뀐 것 (보고용)


def bottle_profile(r, hb, sh, rn, wall=0.28, ribs=None):
    zn, top = hb + sh, hb + sh + 1.8
    p = [(0, 0.35), (r * 0.55, 0.3), (r - 0.9, 0.12), (r - 0.6, 0.0)]
    for k in range(1, 7):
        a = math.radians(-90 + 15 * k)
        p.append((r - 0.6 + 0.6 * math.cos(a), 0.6 + 0.6 * math.sin(a)))
    for zc in (ribs or []):                       # 가로 홈 (보관 병)
        w, d = 0.42, 0.16
        p += [(r, zc - w), (r - d * 0.6, zc - w * 0.55), (r - d, zc), (r - d * 0.6, zc + w * 0.55), (r, zc + w)]
    p.append((r, hb - 0.5))
    p += bez((r, hb - 0.5), (r, hb + sh * 0.45), (rn, hb + sh * 0.5), (rn, zn), 10)
    p += [(rn, zn + 0.15), (rn + 0.13, zn + 0.22), (rn + 0.2, zn + 0.38), (rn + 0.13, zn + 0.52), (rn, zn + 0.6)]
    p += [(rn, zn + 0.85), (rn + 0.08, zn + 0.95), (rn, zn + 1.05), (rn, zn + 1.25), (rn + 0.08, zn + 1.35), (rn, zn + 1.45), (rn, top - 0.07), (rn - 0.07, top)]
    ri = rn - wall
    p += [(ri + 0.07, top), (ri, top - 0.07), (ri, zn)]
    p += bez((ri, zn), (ri, hb + sh * 0.5), (r - wall, hb + sh * 0.45), (r - wall, hb - 0.5), 8)
    p += [(r - wall, 1.0), (r - wall - 0.35, 0.65), (0, 0.65)]
    return p


def rebuild_bottle(name, r, hb, sh, rn, cap_h=1.8, ribs=None):
    o = bpy.data.objects[name]
    old = list(o.data.materials)                  # [몸통, (라벨), (테이프)]
    body = old[0]
    label = next((m for m in old if m.name.startswith("T08_label_")), None)
    tape = next((m for m in old if m.name.startswith("T08_tape_")), None)
    b = MB()
    b.mi(body)
    if label:
        b.mi(label)
    if tape:
        b.mi(tape)
    lathe(b, bottle_profile(r, hb, sh, rn, ribs=ribs), body, SEG)
    if label:                                      # 인쇄 라벨: 크기 그대로 (둘레 150도, 높이 = 몸통의 48%)
        b.arc_label((0, 0, hb * 0.42), r + 0.04, 150, hb * 0.48, label, segs=30)
    if tape:                                       # 엄마 종이테이프: 글 두 줄이 보이게 키움
        th = min(3.8, hb * 0.34 - 0.5)
        tw = 6.6
        ang = math.degrees(tw / (r + 0.07))
        zc = hb * 0.66 + 0.2 + th / 2
        b.arc_label((0, 0, zc), r + 0.07, ang, th, tape, segs=16)
        REPORT.append("%s 테이프 칸(%s): 가로 %.1f x 세로 %.1f cm (전: %.1f x 1.9), 가운데 높이 %.1f cm, 둘레 %.0f도" % (name, tape.name, tw, th, math.radians(78) * (r + 0.05), zc, ang))
    set_mesh(o, b)
    # 뚜껑: 원점 = 병 입 높이(hb+sh+0.9) 그대로. 속이 빈 뚜껑 + 잔 톱니
    c = bpy.data.objects[name + "__cap"]
    capm = c.data.materials[0]
    ro, z0, z1 = rn + 0.4, -0.3, cap_h - 0.3
    b = MB()
    prof = [(ro - 0.05, z0), (ro, z0 + 0.06), (ro, z1 - 0.2), (ro - 0.06, z1 - 0.07), (ro - 0.2, z1), (0, z1),
            (0, z1 - 0.28), (ro - 0.3, z1 - 0.28), (ro - 0.28, z0)]
    lathe(b, prof, capm, 48, closed=True)
    n = 40
    for k in range(n):
        a = 2 * math.pi * k / n
        b.box(((ro + 0.01) * math.cos(a), (ro + 0.01) * math.sin(a), (z0 + z1) / 2 - 0.05), (0.14, 0.16, cap_h - 0.45), capm, rot=(0, 0, math.degrees(a)), bevel=0.04)
    set_mesh(c, b)


def rebuild_graduate():
    o = bpy.data.objects["P11_graduate"]
    glass = o.data.materials[0]
    marks = o.data.materials[1]
    b = MB()
    b.mi(glass); b.mi(marks)
    lathe(b, [(0, 0), (3.55, 0), (3.7, 0.12), (3.7, 0.45), (3.55, 0.6), (0, 0.6)], glass, 6, a0=math.pi / 2)        # 육각 발
    RO, RI = 2.55, 2.22
    prof = [(0, 0.6), (2.95, 0.6), (2.95, 0.85), (2.85, 1.0), (RO, 1.35), (RO, 23.2), (2.6, 23.6), (2.72, 23.93), (2.66, 24.0),
            (2.5, 24.0), (2.4, 23.9), (2.28, 23.5), (RI, 23.0), (RI, 1.25), (2.05, 0.98), (0, 0.9)]
    vs = lathe(b, prof, glass, SEG)
    for v in vs:                                   # 따르는 입: 테두리 한쪽(-Y)을 밖으로 민다
        if v.co.z > 22.4 and (abs(v.co.x) + abs(v.co.y)) > 0.1:
            a = math.atan2(v.co.y, v.co.x)
            da = (a + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi
            t = min(1.0, (v.co.z - 22.4) / 1.6)
            dr = 0.72 * math.exp(-(da / 0.33) ** 2) * t * t
            rr = math.hypot(v.co.x, v.co.y)
            v.co.x *= (rr + dr) / rr; v.co.y *= (rr + dr) / rr
    for k in range(1, 21):                         # 눈금: 크기·자리 그대로
        b.arc_label((0, 0, 0.9 + 0.9 * k), RO + 0.02, 95 if k % 5 == 0 else 55, 0.14, marks, segs=12)
    set_mesh(o, b)


def rebuild_breaker_levers():
    """레버를 밝은 상아색으로, 조금 길게(2.6 → 3.0cm). 몸통에는 축 높이의 흰 기준선을 넣어 올림/내림이 멀리서도 보이게 한다."""
    ivory = mat("N04_lever_ivory", (0.74, 0.68, 0.5), 0, 0.42)
    for k in range(3):
        o = bpy.data.objects["N04_breaker_box__lever_%d" % k]
        b = MB()
        b.box((0, -1.5, 0), (1.5, 3.0, 1.25), ivory, bevel=0.3, segs=3)
        b.box((0, -2.75, 0), (1.7, 0.5, 1.45), ivory, bevel=0.18)          # 손끝 턱
        b.cyl((0, 0, 0), 0.7, 1.5, ivory, axis="x", segs=20)
        set_mesh(o, b)
    REPORT.append("N04_breaker_box__lever_0~2: 레버 길이 2.6 → 3.0 cm (끝에 턱 1.7x0.5x1.45). 원점·회전 그대로")
    box = bpy.data.objects["N04_breaker_box"]
    b = MB()
    for x in (-7.0, 0.0, 7.0):
        for sx in (-1, 1):
            b.box((x + sx * 1.75, -5.03, -2.5), (1.1, 0.12, 0.32), ivory)   # 축 높이 기준선 (레버 홈 양옆)
    add_mesh(box, b)


def camera_details():
    M = std_mats()
    o = bpy.data.objects["P18_film_camera"]
    Z2, ZL = 7.3, 3.7
    b = MB()
    ch, bp, st, sd, lg = M["chrome"], M["black_plastic"], M["steel"], M["steel_dark"], M["lens_glass"]
    coat = bpy.data.materials["g3_lens_coat"]
    # 렌즈: 필터 나사 고리, 이름 고리, 코팅된 앞 알, 마운트 쪽 가는 크롬 고리, 조리개 고리 턱
    b.tube((0, -5.66, ZL), 2.86, 2.58, 0.28, bp, axis="y", segs=48)
    b.tube((0, -5.47, ZL), 2.25, 1.62, 0.12, bp, axis="y", segs=48)
    b.cyl((0, -5.43, ZL), 1.62, 0.04, lg, axis="y", segs=40)
    b.cyl((0, -5.45, ZL), 1.25, 0.03, coat, axis="y", segs=40)
    b.cyl((0, -5.47, ZL), 0.7, 0.03, lg, axis="y", segs=32)
    b.tube((0, -2.62, ZL), 3.0, 2.8, 0.14, ch, axis="y", segs=48)
    b.tube((0, -3.02, ZL), 2.98, 2.8, 0.1, ch, axis="y", segs=48)
    for sx in (-1, 1):                                                           # 조리개 고리 손잡이 턱
        b.box((sx * 2.9, -3.3, ZL), (0.5, 0.9, 0.7), bp, bevel=0.12)
    b.box((0, -3.95, ZL + 2.97), (0.12, 0.26, 0.1), M["red_plastic"])            # 거리 기준 빨간 점
    # 앞: 창(측광 창), 끈 고리, 플래시 단자
    b.box((3.9, -1.83, 6.55), (1.9, 0.1, 1.15), ch, bevel=0.04)
    b.box((3.9, -1.87, 6.55), (1.5, 0.08, 0.8), lg)
    for sx in (-1, 1):
        b.box((sx * 6.55, -1.95, 6.3), (0.5, 0.4, 0.75), ch, bevel=0.1)
        b.torus((sx * 6.55, -2.2, 5.95), 0.42, 0.07, st, axis="y", segs=16, ring=6)
    b.tube((5.6, -1.92, 2.6), 0.32, 0.16, 0.26, st, axis="y", segs=14)
    b.cyl((5.6, -1.86, 2.6), 0.16, 0.1, sd, axis="y", segs=10)
    # 위: 셔터 단추 받침·홈, 다이얼 톱니, 필름 수 창, 핫슈 레일
    b.tube((-4.85, -0.75, Z2 + 0.13), 0.66, 0.42, 0.26, ch, segs=24)
    b.cyl((-4.85, -0.75, Z2 + 0.515), 0.17, 0.05, sd, segs=12)
    for k in range(30):
        a = 2 * math.pi * k / 30
        b.box((-3.3 + 1.1 * math.cos(a), 0.1 + 1.1 * math.sin(a), Z2 + 0.33), (0.1, 0.12, 0.5), st, rot=(0, 0, math.degrees(a)))
    b.cyl((-1.6, -0.9, Z2 + 0.17), 0.36, 0.03, lg, segs=16)
    b.tube((-1.6, -0.9, Z2 + 0.12), 0.6, 0.48, 0.2, ch, segs=20)
    for sx in (-1, 1):
        b.box((sx * 0.8, 0.2, 9.27), (0.32, 1.9, 0.12), st, bevel=0.04)
    # 접안 창 테
    b.box((0, 1.98, 8.0), (1.6, 0.1, 1.15), sd, bevel=0.04)
    # 밑: 전지 뚜껑, 나사 머리
    b.cyl((3.0, 0.2, 0.05), 0.85, 0.1, ch, segs=24)
    b.box((3.0, 0.2, -0.005), (1.1, 0.14, 0.04), sd)
    for x, y in ((-6.2, -1.2), (6.2, -1.2), (-6.2, 1.2), (6.2, 1.2)):
        b.cyl((x, y, 0.07), 0.2, 0.08, st, segs=10)
    add_mesh(o, b)
