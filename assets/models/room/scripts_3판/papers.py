# papers.py : 종이·사진·필름 평면 (UV 0..1, 재질 이름 = 나중에 그림을 입힐 id)
# 벽에 붙는 것은 앞 = 로컬 -Y 로 만들고 Z 로 돌려 벽을 등지게 한다 (서쪽 벽 = 90도, 동쪽 벽 = -90도, 북쪽 벽 = 0도)
import bpy, math
from mathutils import Vector
from lib3 import *
import fix_generated as FG

WEST_X = -225.0 + 0.3        # 서쪽 벽면에서 3mm 띄움


def wall_w(name, matname, w, h, y, z, tilt=0.0, color=(0.86, 0.84, 0.76), note=None):
    o = quad_obj(name, w, h, matname, None, (WEST_X, y, z), (0, tilt, 90), normal="-y", color=color)
    if note:
        o["note"] = note
    return o


def all_papers():
    out = []
    # T04 엄마 순서표: 옛 순서표 판 자리(싱크대 위 벽 1.45m). 노드 이름은 게임이 쓰는 D11_process_chart 그대로
    out.append(wall_w("D11_process_chart", "T04_order_sheet", 30.0, 21.0, -30.0, 145.0, 0, (0.88, 0.86, 0.78), "T04 「도윤이랑 약 타는 법」"))
    # T05 인쇄 경고문 「환 기」: 환풍기 아래 1.65m
    out.append(wall_w("T05_fan_warning", "T05_fan_warning", 14.8, 21.0, -150.0, 165.0, 0, (0.9, 0.9, 0.86), "T05 인쇄 경고문 「환 기」"))
    # T06 엄마 쪽지: 스위치 바로 위 1.5m
    out.append(wall_w("T06_fan_note", "T06_fan_note", 10.0, 8.0, -112.0, 150.0, -3, (0.9, 0.84, 0.5), "T06 환풍기 쪽지"))
    # T07 잔소리 쪽지 9장 (가~자), 저마다 제 물건 가까이
    notes = [("가", "수건은 여기", 72, 124, 3), ("나", "나갈 때 물 잠그기", 5, 136, -2), ("다", "도윤이 간식은 2층에", 42, 160, 4),
             ("라", "앞치마 꼭 입기", 93, 148, -4), ("마", "병은 쓰고 바로 닫기", -70, 127, 2), ("바", "라디오 소리 줄이기", 70, 170, -3),
             ("사", "집게는 자기 트레이에만", 30, 138, 3), ("아", "불 끄고 나가기", -62, 168, -2), ("자", "조색액은 엄마만 만져", -93, 136, 4)]
    for k, (ga, text, y, z, tilt) in enumerate(notes):
        out.append(wall_w("T07_note_%d" % k, "T07_note_%d" % k, 9.0, 7.0, y, z, tilt, (0.9, 0.84, 0.5), "T07 %s: %s" % (ga, text)))
    # N13 인화지 (12.7 x 17.8, 어디서나 같은 크기): 건조줄 세 장
    bpy.context.view_layer.update()
    for k, x in enumerate((-1.15, -0.72, -0.29)):
        hit = FG.ray((x, 0.6, 2.5), (0, 0, -1))
        zl = hit.z if hit and hit.z > 1.8 else 1.95
        o = quad_obj("N13_print_line_%d__hidden" % k, 12.7, 17.8, "N13_print_line_%d" % k, None, (x * 100, 60.0, zl * 100 - 1.0 - 8.9), (0, 0, 0), normal="-y")
        o["note"] = "건조줄에 걸린 사진 %d (줄 높이 %.3f m)" % (k + 1, zl)
        b = MB()
        b.box((0, 0, 0), (1.0, 1.2, 6.5), std_mats()["wood_light"])
        b.obj("N13_print_line_%d__pin" % k, o, (0, 0, 8.9 - 1.6))
        out.append(o)
    # N10 필름 띠 3컷 (11.4 x 3.5): 라이트박스 위, 건조줄 (확대기 끼우개의 것은 enlarger_parts 에서)
    g = bpy.data.objects["P14_light_box__glass"]
    o = quad_obj("N10_film_strip_lightbox__hidden", 11.4, 3.5, "N10_film_strip", None, (g.location.x * 100, g.location.y * 100, g.location.z * 100 + 0.45), (0, 0, 90), normal="+z", color=(0.1, 0.07, 0.05))
    out.append(o)
    hit = FG.ray((-1.62, 0.6, 2.5), (0, 0, -1))
    zl = hit.z if hit and hit.z > 1.8 else 2.06
    o = quad_obj("N10_film_strip_line__hidden", 3.5, 11.4, "N10_film_strip", None, (-162.0, 60.0, zl * 100 - 1.0 - 5.7), (0, 0, 0), normal="-y", color=(0.1, 0.07, 0.05))
    out.append(o)
    # T11 신문 (살해 엔딩): 책상 위
    out.append(quad_obj("T11_newspaper__hidden", 27.0, 39.0, "T11_newspaper", None, (193.0, 150.0, 80.5), (0, 0, -98), normal="+z", color=(0.78, 0.76, 0.68)))
    # N14 찢어진 사진 세 조각 / N11 찢어진 필름 두 조각 (바닥)
    for k, (x, y, w, h, r) in enumerate(((-62, 96, 12.7, 9.3, 17), (-38, 118, 12.7, 8.5, -38), (-78, 128, 7.0, 9.0, 64))):
        out.append(quad_obj("N14_torn_photo_%d__hidden" % k, w, h, "N14_torn_photo_%d" % k, None, (x, y, 0.25 + 0.05 * k), (0, 0, r), normal="+z"))
    for k, (x, y, r) in enumerate(((-118, 152, 25), (-104, 139, -50))):
        out.append(quad_obj("N11_torn_film_%d__hidden" % k, 5.7, 3.5, "N11_torn_film_%d" % k, None, (x, y, 0.25), (0, 0, r), normal="+z", color=(0.1, 0.07, 0.05)))
    return out


def write_list(path):
    """id → 재질 → 크기 → 위치 표 (종이·사진 평면 전부)."""
    bpy.context.view_layer.update()
    rows = []
    for o in bpy.data.objects:
        if "paper_w_cm" not in o.keys():
            continue
        p = o.matrix_world.translation
        n = (o.matrix_world.to_3x3() @ o.data.polygons[0].normal).normalized()
        face = max((("+X(동)", n.x), ("-X(서)", -n.x), ("+Y(북)", n.y), ("-Y(남)", -n.y), ("+Z(위)", n.z), ("-Z", -n.z)), key=lambda t: t[1])[0]
        par = o.parent.name if o.parent else "-"
        rows.append((o.name, o.data.materials[0].name, o["paper_w_cm"], o["paper_h_cm"], p.x, p.y, p.z, face, par, o.get("note", "")))
    arc = []
    for o in bpy.data.objects:          # 병에 감긴 굽은 라벨은 병 메시의 재질 칸
        if o.type == "MESH" and TAG in o.keys():
            for m in o.data.materials:
                if m and m.name.startswith("T08_"):
                    arc.append((m.name, o.name, o.get("note", "")))
    rows.sort()
    with open(path, "w", encoding="utf-8") as f:
        f.write("# 3판 종이·사진 평면 목록 (assets/models/room/scripts_3판/papers.py 가 만든다)\n")
        f.write("# 좌표는 블렌더 월드(m): x 서(-)/동(+), y 남(-)/북(+), z 위. 유니티 좌표 = (-x, z, -y)\n")
        f.write("# UV 는 0..1 (보는 쪽에서 왼쪽 아래가 0,0). 이름 끝이 __hidden 이면 시작할 때 꺼 두는 것\n")
        f.write("# 노드 이름 | 재질 이름(그림을 입힐 곳) | 가로 x 세로 cm | 가운데 위치 x, y, z | 바라보는 쪽 | 부모 | 설명\n\n")
        for r in rows:
            f.write("%s | %s | %.1f x %.1f | %.3f, %.3f, %.3f | %s | %s | %s\n" % r)
        f.write("\n# 병에 감긴 굽은 라벨 (평면이 아니라 병 메시 안의 재질 칸, UV 0..1 가로로 펼침)\n")
        f.write("# 재질 이름 | 병 노드 | 병 설명 | 크기\n")
        for m, o, note in sorted(arc):
            kind = "인쇄 라벨 (병 둘레 150도, 높이 = 병 몸통의 48%)" if "label" in m else "엄마 종이테이프 (둘레 78도, 높이 1.9 cm)"
            f.write("%s | %s | %s | %s\n" % (m, o, note, kind))
    print("paper list", len(rows), "quads,", len(arc), "bottle labels")
