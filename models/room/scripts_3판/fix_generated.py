# fix_generated.py : 통짜 생성 모델을 손보는 함수들 (도면함, 싱크대, 라이트박스, 확대기, 책상 서랍)
import bpy, bmesh, math
from mathutils import Vector, Matrix
from lib3 import *


def child_mesh(name):
    return [c for c in bpy.data.objects[name].children if c.type == "MESH" and TAG not in c.keys()][0]


def keep_largest_island(bm, small=400):
    """이음매에서 갈라진 점을 붙인 뒤, 점이 small 개보다 적은 떨어진 덩어리를 지운다."""
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    seen = set(); isl = []
    for v in bm.verts:
        if v in seen: continue
        st = [v]; seen.add(v); vs = []
        while st:
            x = st.pop(); vs.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        isl.append(vs)
    isl.sort(key=len, reverse=True)
    dead = [v for vs in isl[1:] for v in vs if len(vs) < small]
    bmesh.ops.delete(bm, geom=dead, context="VERTS")
    return len(isl) - 1


def ray(p, d, ignore=()):
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    p = Vector(p)
    for _ in range(20):
        hit, loc, nor, idx, ob, mt = sc.ray_cast(dg, p, Vector(d))
        if not hit:
            return None
        if ob.name in ignore or ob.name.startswith(("DBG_", "NAV_")):
            p = loc + Vector(d).normalized() * 1e-4
            continue
        return loc
    return None


# ---------------------------------------------------------------- F10 도면함: 사슬·자물쇠가 몸통에 붙은 통짜라 손으로 다시 만든다
def fix_cabinet():
    """생성 모델은 사슬이 한 덩어리로 붙어 있고(색으로 떼어 보면 너덜너덜한 조각이 남는다) 윗면 무늬가 깨져 있다.
    같은 자리에 같은 크기(폭 66.6 x 깊이 57 x 높이 110)의 5단 철제 서랍장을 민무늬 칠 재질로 다시 만든다."""
    M = std_mats()
    remove_tree("F10_flat_file")
    paint = mat("F10_paint_plain", (0.24, 0.28, 0.30), 0.3, 0.5)
    paint_d = mat("F10_paint_dark", (0.12, 0.14, 0.15), 0.3, 0.55)
    Wd, D, H = 66.6, 57.0, 110.0
    b = MB()
    b.box((0, 0, 3), (Wd - 2, D - 2, 6), paint_d)                         # 받침
    b.box((0, 0, 6 + (H - 7.2) / 2), (Wd, D, H - 7.2), paint, bevel=0.4)    # 몸통
    b.box((0, 0, H - 0.6), (Wd + 0.8, D + 0.8, 1.2), paint, bevel=0.3)     # 윗판(민무늬)
    n, gap = 5, 1.0
    dh = (H - 7.2 - 2.0 - gap * (n + 1)) / n
    for k in range(n):
        zc = 6 + 1.0 + gap + dh / 2 + k * (dh + gap)
        b.box((0, -D / 2 - 0.5, zc), (Wd - 3.0, 1.4, dh), paint, bevel=0.25)               # 서랍 앞판
        b.box((0, -D / 2 - 1.15, zc - 1.0), (16, 0.5, 4.2), M["black_matte"])               # 손잡이 홈
        b.box((0, -D / 2 - 1.5, zc + 0.9), (16.6, 1.0, 0.8), M["chrome"], bevel=0.2)        # 손잡이 테
        b.box((-Wd / 2 + 9, -D / 2 - 1.3, zc + dh / 2 - 3.2), (8, 0.3, 3), M["steel"])       # 이름표 틀
        b.box((-Wd / 2 + 9, -D / 2 - 1.36, zc + dh / 2 - 3.2), (7, 0.3, 2.2), mat("F10_label_paper", (0.75, 0.72, 0.62), 0, 0.9))
    return b.obj("F10_flat_file", None, (-191.5, -159.0, 0), (0, 0, 90))


# ---------------------------------------------------------------- F03 싱크대: 삐져나온 조각 지우기 + 날개판·다리
def fix_sink():
    M = std_mats()
    o = child_mesh("F03_sink_counter")
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    mw = o.matrix_world
    n = keep_largest_island(bm, 30)                 # 따로 떠 있는 작은 조각
    # 날개 자리(|y|>0.52)의 원래 틀은 얇은 판과 삐져나온 선이 섞여 있어 통째로 지우고 다리·가로대를 새로 만든다
    dead = [f for f in bm.faces if abs((mw @ f.calc_center_median()).y) > 0.52]
    print("sink: faces removed in wing area", len(dead), "small islands", n)
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    # 싱크 몸통과 아래 선반 사이(z 0.25~0.60)에 남은 옛 다리 조각 (세로로 너덜너덜한 띠)
    strip = []
    for f in bm.faces:
        c = mw @ f.calc_center_median()
        if 0.2235 < c.z < 0.60 and abs(c.y) > 0.43:
            strip.append(f)
    if strip:
        ps = [mw @ f.calc_center_median() for f in strip]
        print("sink: leg remnants", len(strip), "x", round(min(p.x for p in ps), 3), round(max(p.x for p in ps), 3),
              "y", round(min(p.y for p in ps), 3), round(max(p.y for p in ps), 3))
        bmesh.ops.delete(bm, geom=strip, context="FACES")
    bm.to_mesh(me); bm.free()
    steel = mat("F03_wing_steel", (0.50, 0.52, 0.50), 0.9, 0.42)
    frame = mat("F03_frame_steel", (0.40, 0.42, 0.42), 0.9, 0.5)
    for tag, sgn in (("s", -1), ("n", 1)):
        b = MB()
        L, Wd = 50.0, 67.0          # y 길이, x 깊이.  원점 = 판 윗면 가운데
        b.box((0, 0, -1.0), (Wd, L, 2.0), steel)                           # 물받이판 (윗면 z=0)
        b.box((Wd / 2 - 0.6, 0, 0.5), (1.2, L, 1.0), steel, bevel=0.25)      # 앞 턱
        b.box((0, sgn * (L / 2 - 0.6), 0.5), (Wd, 1.2, 1.0), steel, bevel=0.25)   # 바깥 끝 턱 (싱크 쪽은 트여 있다)
        for k in range(9):                                                 # 물 빠지는 돋을 줄
            b.box((-26 + k * 6.5, -sgn * 1.0, 0.12), (0.9, L - 6, 0.24), steel, bevel=0.1)
        b.box((-Wd / 2 + 0.6, 0, 3.5), (1.2, L, 7.0), steel, bevel=0.25)     # 벽 쪽 물막이 (높이 7cm)
        for sx in (-1, 1):                                                 # 틀: 가로대와 다리 (바닥까지 89.8cm)
            b.box((sx * (Wd / 2 - 3.5), 0, -4.5), (3.5, L + 4, 5.0), frame)
            b.box((sx * (Wd / 2 - 3.5), sgn * (L / 2 - 3.0), -89.8 / 2 - 1.0), (3.5, 3.5, 87.8), frame, bevel=0.3)
            b.box((sx * (Wd / 2 - 3.5), 0, -68.5), (2.5, L + 4, 3.0), frame)
        b.box((0, sgn * (L / 2 - 3.0), -4.5), (Wd - 7, 3.0, 5.0), frame)
        b.box((0, sgn * (L / 2 - 3.0), -68.5), (Wd - 7, 2.5, 3.0), frame)
        b.obj("F03_wing_board_" + tag, None, (-189.75, sgn * 75.0, 89.8))


# ---------------------------------------------------------------- P14 라이트박스: 얼룩진 윗면을 깨끗한 유백 판으로 덮기
def fix_lightbox():
    o = child_mesh("P14_light_box")
    opal = mat("P14_light_box__opal", (0.92, 0.92, 0.88), 0.0, 0.25)
    mw = o.matrix_world
    xs, ys = [], []
    for v in o.data.vertices:              # 유백 판이 놓인 높은 면(z 0.985~0.9965)의 범위를 잰다
        p = mw @ v.co
        if 0.985 < p.z < 0.9965:
            xs.append(p.x); ys.append(p.y)
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    print("lightbox plateau", round(x0, 3), round(x1, 3), round(y0, 3), round(y1, 3))
    b = MB()
    b.box((0, 0, 0.2), ((x1 - x0) * 100 - 0.6, (y1 - y0) * 100 - 0.6, 0.4), opal, bevel=0.12)
    g = b.obj("P14_light_box__glass", None, ((x0 + x1) * 50, (y0 + y1) * 50, 99.25))
    g["note"] = "emissive-ready: Unity 에서 재질 P14_light_box__opal 의 발광을 켠다"
    return g


# ---------------------------------------------------------------- F05 확대기: 기둥을 벽 쪽으로 돌리고 작업대에 맞게 줄임
ENL_OLD_C = Vector((-1.94, 2.40, 0.90))
ENL_NEW_C = Vector((-1.90, 2.40, 0.912))
ENL_S = 0.8


def fix_enlarger_pose():
    """받침판이 작업대(깊이 65cm)에 1cm 파묻혀 있고, 기둥이 옆(북쪽)에 서서 머리가 남쪽으로 뻗어 있었다.
    기둥이 벽 쪽에 서도록 90도 돌리고 0.8배로 줄여 받침판(61x48cm)이 작업대 윗면 안에 놓이게 한다."""
    e = bpy.data.objects["F05_enlarger"]
    X = Matrix.Translation(ENL_NEW_C) @ Matrix.Rotation(math.radians(90), 4, "Z") @ Matrix.Scale(ENL_S, 4) @ Matrix.Translation(-ENL_OLD_C)
    e.matrix_world = X @ e.matrix_world
    bpy.context.view_layer.update()
    mn, mx = world_bbox(tree(e))
    print("enlarger bbox", [round(v, 3) for v in mn], [round(v, 3) for v in mx])


def enlarger_parts(cfg=None):
    """N12: 초점 손잡이, 필름 끼우개(N10 필름 띠 포함), 램프 집 필터 서랍. fix_enlarger_pose 뒤에 부른다."""
    M = std_mats()
    bpy.context.view_layer.update()
    c = dict(drawer=(-164.6, 240.0, 150.0), carrier=(-190.0, 219.0, 136.5), knob=(-195.0, 257.2, 130.0))
    c.update(cfg or {})
    out = []
    # --- 필터 서랍: 머리 앞면에서 앞(+x)으로 6cm 빠진다
    b = MB()
    b.box((0, -0.4, 0), (6.2, 0.8, 2.0), M["black_plastic"], bevel=0.15)        # 앞판 (로컬 -y 가 앞)
    b.cyl((0, -1.2, 0), 0.5, 1.0, M["chrome"], axis="y", segs=16)                # 손잡이
    b.box((0, 3.5, -0.6), (5.6, 7.0, 0.3), M["steel_dark"])                      # 서랍 바닥
    b.box((0, 3.5, -0.3), (4.6, 5.6, 0.15), mat("F05_filter_gel", (0.75, 0.2, 0.45), 0, 0.2, alpha=0.6))
    o = b.obj("F05_enlarger__filter_drawer", None, c["drawer"], (0, 0, 90))
    o["motion"] = "slide local -Y (world +X) 0..6 cm"
    out.append(o)
    # --- 필름 끼우개: 머리 아래 틈에서 남쪽(-y)으로 14cm 빠진다
    b = MB()
    b.box((0, 7.0, 0), (8.5, 22.0, 0.5), M["steel_dark"], bevel=0.1)             # 판 (로컬 +y 가 안쪽)
    b.box((0, -5.0, 0), (5.0, 3.0, 0.9), M["black_plastic"], bevel=0.25)         # 손잡이 (밖으로 나와 있음)
    b.box((0, 9.0, 0.28), (4.0, 12.2, 0.06), M["black_matte"])                    # 필름 창 둘레
    o = b.obj("F05_enlarger__neg_carrier", None, c["carrier"])
    o["motion"] = "slide local -Y (world -Y, 남쪽) 0..14 cm"
    out.append(o)
    out.append(quad_obj("N10_film_strip_carrier__hidden", 3.5, 11.4, "N10_film_strip", o, (0, 9.0, 0.34), normal="+z", color=(0.1, 0.07, 0.05)))
    # --- 초점 손잡이: 렌즈 대 북쪽 옆, y 축으로 돈다
    b = MB()
    b.cyl((0, -1.5, 0), 0.5, 3.0, M["chrome"], axis="y", segs=16)                # 축 (몸통 속으로)
    b.cyl((0, 1.1, 0), 2.3, 2.2, M["black_plastic"], axis="y", segs=28)          # 손잡이
    for k in range(14):                                                           # 톱니 홈
        a = 2 * math.pi * k / 14
        b.box((2.3 * math.cos(a), 1.1, 2.3 * math.sin(a)), (0.35, 2.0, 0.35), M["black_matte"], rot=(0, -math.degrees(a), 0))
    b.cyl((0, 2.25, 0), 1.2, 0.15, M["chrome"], axis="y", segs=20)
    b.box((0, 2.3, 0.9), (0.25, 0.1, 1.0), M["white_plastic"])                   # 눈금 표시
    o = b.obj("F05_enlarger__focus_knob", None, c["knob"])
    o["motion"] = "rotate about local Y (초점: -180..+180 deg)"
    out.append(o)
    return out


def enlarger_probe():
    """부품 자리를 정하려고 머리 둘레를 잰다 (시험용)."""
    bpy.context.view_layer.update()
    for z in (1.30, 1.34, 1.38, 1.42, 1.46, 1.50, 1.54, 1.58):
        print("z", z, "front(+x)", [round(ray((-1.0, y, z), (-1, 0, 0)).x, 3) for y in (2.25, 2.32, 2.40, 2.48, 2.55)],
              "south", [round(r.y, 3) if r else None for r in [ray((x, 2.0, z), (0, 1, 0)) for x in (-2.1, -2.0, -1.9, -1.8, -1.7)]],
              "north", [round(r.y, 3) if r else None for r in [ray((x, 2.9, z), (0, -1, 0), ignore=("Mesh_0.042",)) for x in (-2.1, -2.0, -1.9, -1.8, -1.7)]])
    print("down", [[round(ray((x, y, 2.5), (0, 0, -1)).z, 3) for x in (-2.1, -2.0, -1.9, -1.8, -1.7, -1.62)] for y in (2.25, 2.4, 2.55)])
    print("up from base", [[round(ray((x, y, 0.98), (0, 0, 1)).z, 3) if ray((x, y, 0.98), (0, 0, 1)) else None for x in (-2.1, -2.0, -1.9, -1.8, -1.7, -1.62)] for y in (2.25, 2.4, 2.55)])


# ---------------------------------------------------------------- F02 책상: 서랍을 잘라 내 따로 미는 부품으로
DRAWER = dict(y0=0.775, y1=1.163, z0=0.462, z1=0.627, xf=1.651, xcut=1.70, depth=0.44)


def fix_desk_drawer():
    """책상 남쪽 서랍 기둥의 둘째 서랍(앞판 39x16.5cm)을 잘라 낸다. 앞판은 원래 텍스처 그대로,
    뒤의 통은 새로 만든다. 책상 몸통에는 어두운 안쪽 벽(빈 칸)을 넣는다."""
    M = std_mats()
    D = DRAWER
    o = child_mesh("F02_desk")
    me = o.data
    mw = o.matrix_world.copy()
    inv = mw.inverted()
    bm = bmesh.new(); bm.from_mesh(me)
    lo, hi = Vector((1.0, D["y0"], D["z0"])), Vector((D["xcut"], D["y1"], D["z1"]))
    planes = [((hi.x, 0, 0), (1, 0, 0)), ((0, lo.y, 0), (0, 1, 0)), ((0, hi.y, 0), (0, 1, 0)), ((0, 0, lo.z), (0, 0, 1)), ((0, 0, hi.z), (0, 0, 1))]
    nm = inv.to_3x3().transposed().inverted()
    for co, no in planes:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=inv @ Vector(co), plane_no=(nm @ Vector(no)).normalized())
    bm.faces.ensure_lookup_table()
    inside = []
    for f in bm.faces:
        c = mw @ f.calc_center_median()
        if lo.x <= c.x <= hi.x + 1e-4 and lo.y - 1e-4 <= c.y <= hi.y + 1e-4 and lo.z - 1e-4 <= c.z <= hi.z + 1e-4:
            inside.append(f)
    print("desk: drawer front faces", len(inside))
    bm.faces.index_update()
    keep = {f.index for f in inside}
    bm2 = bm.copy()
    bm2.faces.ensure_lookup_table()
    bmesh.ops.delete(bm2, geom=[f for f in bm2.faces if f.index not in keep], context="FACES")
    bmesh.ops.delete(bm, geom=inside, context="FACES")
    bm.to_mesh(me); bm.free()
    # 서랍 뿌리: 앞판 아래 가운데, 로컬 -Y = 빼는 방향(월드 -X)
    yc = (D["y0"] + D["y1"]) / 2
    Wd = (D["y1"] - D["y0"]) * 100 - 0.6        # 서랍 통 너비
    Hh = (D["z1"] - D["z0"]) * 100
    L = D["depth"] * 100
    wood_in = mat("F02_drawer_wood", (0.30, 0.19, 0.11), 0, 0.7)
    b = MB()
    y_in = 1.2                                    # 앞판 뒤부터 통 시작 (로컬 +y 가 책상 안쪽)
    b.box((0, y_in + L / 2, 0.9), (Wd - 1.6, L, 0.8), wood_in)                                # 바닥
    for sx in (-1, 1):
        b.box((sx * (Wd / 2 - 0.9), y_in + L / 2, 0.5 + (Hh - 4.5) / 2), (1.0, L, Hh - 4.5), wood_in)     # 옆
    b.box((0, y_in + L - 0.5, 0.5 + (Hh - 4.5) / 2), (Wd - 1.6, 1.0, Hh - 4.5), wood_in)       # 뒤
    b.box((0, y_in + 0.5, 0.5 + (Hh - 3.0) / 2), (Wd - 1.6, 1.0, Hh - 3.0), wood_in)            # 앞판 뒤 덧판
    root = b.obj("F02_desk__drawer", None, (D["xf"] * 100, yc * 100, D["z0"] * 100), (0, 0, -90))
    root["motion"] = "slide local -Y (world -X) 0..32 cm"
    bpy.context.view_layer.update()
    fm = bpy.data.meshes.new("F02_desk__drawer__front")      # 원래 텍스처의 앞판
    bm2.transform(root.matrix_world.inverted() @ mw)
    bm2.to_mesh(fm); bm2.free()
    fm.materials.append(me.materials[0])
    fo = bpy.data.objects.new("F02_desk__drawer__front", fm)
    bpy.context.scene.collection.objects.link(fo)
    fo[TAG] = 1
    fo.parent = root
    # 책상 몸통 안쪽 벽 (서랍이 빠지면 보이는 빈 칸): 5면
    dark = mat("F02_cavity_dark", (0.05, 0.035, 0.025), 0, 0.9)
    b = MB()
    cw, ch, cl = Wd + 0.6, Hh, L + 3.0
    b.quad((0, cl / 2, 0), cw, cl, dark, normal="+z")
    b.quad((0, cl / 2, ch), cw, cl, dark, normal="+z")
    b.quad((-cw / 2, cl / 2, ch / 2), cl, ch, dark, normal="+x")
    b.quad((cw / 2, cl / 2, ch / 2), cl, ch, dark, normal="+x")
    b.quad((0, cl, ch / 2), cw, ch, dark, normal="-y")
    b.obj("F02_desk__drawer_cavity", None, (D["xf"] * 100 + 0.3, yc * 100, D["z0"] * 100), (0, 0, -90))
    return root


def open_pose():
    """확인용: 움직이는 부품을 연 자세로 (저장본에는 쓰지 않는다)."""
    D = bpy.data.objects
    r = math.radians
    D["F02_desk__drawer"].location.x -= 0.32
    D["F05_enlarger__neg_carrier"].location.y -= 0.14
    D["F05_enlarger__filter_drawer"].location.x += 0.06
    D["N07_camera_cloth"].scale = (0.001, 0.001, 0.001)
    D["P18_film_camera__back_door"].rotation_euler.z = r(100)
    D["P18_film_camera__rewind_crank__arm"].rotation_euler.y = r(180)
    D["P12_dev_tank__lid"].location.z += 0.09
    D["P12_dev_tank__lid"].location.y += 0.11
    D["N04_breaker_box__door"].rotation_euler.z = r(115)
    D["N04_breaker_box__lever_1"].rotation_euler.x = r(30)
    D["P15_easel__frame"].rotation_euler.x = r(-50)
    D["N02_fan_cover"].location.y -= 0.12
    D["N05_door_bolt__bar"].location.x += 0.035
    D["N03_fan_switch__lever"].rotation_euler.x = r(-25)
    D["P11_graduate__liquid"].scale.z = 0.6
