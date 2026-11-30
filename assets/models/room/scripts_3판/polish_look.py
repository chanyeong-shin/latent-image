# polish_look.py : 다듬기 전·후 확인 렌더. 소품마다 큰 불(흰빛)과 붉은 안전등 두 가지로 따로 찍는다.
# sh run.sh polish_look.py <blend> <prefix> [res=640] [보기 이름 ...]     → out\<prefix>_<보기>_w.jpg / _r.jpg
import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import *

r = math.radians
D = bpy.data.objects


def pose_brk():
    D["N04_breaker_box__door"].rotation_euler.z = r(118)
    D["N04_breaker_box__lever_1"].rotation_euler.x = r(30)        # 가운데 '환' 만 떨어진 상태


def pose_tank():
    D["P12_dev_tank__lid"].location.z += 0.07
    D["P12_dev_tank__lid"].location.x += 0.10


def pose_cam():
    D["N07_camera_cloth"].hide_render = True
    D["N09_film_canister__leader"].hide_render = True


def pose_fan():
    D["N02_fan_cover"].location.y -= 0.0
    D["N02_fan_cover__dust"].hide_render = True


def pose_fan_open():
    D["N02_fan_cover"].location.x += 0.14
    D["N02_fan_cover"].location.z -= 0.22
    D["N02_fan_cover__dust"].hide_render = True


def pose_drawer():
    for n in ("N07_camera_cloth", "P18_film_camera", "P23_safelight_filters"):
        for o in tree(D[n]):
            o.hide_render = True


B = "+".join("P08_chem_bottle_%d" % k for k in range(5))
ST = "+".join("N15_storage_bottle_%d" % k for k in range(3))
# 이름: (오브젝트들, 방위각, 높이각, 렌즈, 자세 함수)
VIEWS = {
    "bott": (B, 8, 10, 50, None),
    "bott2": ("P08_chem_bottle_0+P08_chem_bottle_4", 20, 18, 60, None),
    "stor": (ST + "+P11_graduate", 8, 10, 50, None),
    "grad": ("P11_graduate+N15_storage_bottle_2", 25, 22, 60, None),
    "cab": ("F10_flat_file", 28, 18, 50, None),
    "cab2": ("F10_flat_file", -35, 40, 50, None),
    "wing": ("F03_wing_board_s", 35, 28, 50, None),
    "wing2": ("F03_wing_board_n", -40, 12, 50, None),
    "drawer": ("F02_desk__drawer", 215, 48, 50, pose_drawer),
    "brk": ("N04_breaker_box", -75, 8, 50, pose_brk),
    "brk2": ("N04_breaker_box", -100, 5, 85, pose_brk),
    "cam": ("P18_film_camera", 215, 22, 60, pose_cam),
    "cam2": ("P18_film_camera", 150, 35, 60, pose_cam),
    "cam3": ("P18_film_camera", 20, 30, 60, pose_cam),
    "enl": ("F05_enlarger__filter_drawer+F05_enlarger__neg_carrier+F05_enlarger__focus_knob", 30, 30, 60, None),
    "fan": ("R11_vent", 35, 8, 50, pose_fan),
    "fan2": ("R11_vent", 40, 12, 50, pose_fan_open),
    "sw": ("N03_fan_switch", 30, 10, 60, None),
    "bolt": ("N05_door_bolt+N05_door_bolt_keeper", -110, 18, 60, None),
    "easel": ("P15_easel", 30, 35, 50, None),
    "tray": ("P07_dev_tray_0+P10_tongs_0", 40, 35, 50, None),
    "tank": ("P12_dev_tank", 30, 28, 60, pose_tank),
}

a = args()
blend, prefix = a[0], a[1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, blend))
D = bpy.data.objects          # 파일을 연 뒤에 다시 잡는다
res = 640
names = []
for x in a[2:]:
    if x.startswith("res="):
        res = int(x[4:])
    else:
        names.append(x)
sc, cam, sun, pt, bg = render_setup((res, res), samples=32)
pt.hide_render = True
for o in D:
    if o.type == "LIGHT" and o not in (sun, pt):
        o.hide_render = True
    if any(x.name.endswith("__hidden") for x in [o] + ([o.parent] if o.parent else []) + ([o.parent.parent] if o.parent and o.parent.parent else [])):
        o.hide_render = True
base_hide = {o.name: o.hide_render for o in D}
state = {o.name: (o.location.copy(), o.rotation_euler.copy()) for o in D}
# 채움 빛 (반대쪽에서 약하게)
fill = bpy.data.objects.new("fill_g3", bpy.data.lights.new("fill_g3", "SUN"))
sc.collection.objects.link(fill)
fill.data.use_shadow = False

for name in (names or VIEWS.keys()):
    spec, az, el, lens, pose = VIEWS[name]
    for o in D:
        if o.name in base_hide:
            o.hide_render = base_hide[o.name]
        if o.name in state:
            o.location, o.rotation_euler = state[o.name][0].copy(), state[o.name][1].copy()
    objs = []
    for n in spec.split("+"):
        if D.get(n) is None:
            print("MISSING", n); continue
        objs += tree(D[n])
    if pose:
        pose()
    bpy.context.view_layer.update()
    objs = [o for o in objs if o.type == "MESH" and not o.hide_render]
    keep = set(objs)
    for o in D:
        if o.type == "MESH" and o not in keep:
            o.hide_render = True
    mn, mx = world_bbox(objs)
    c = (mn + mx) / 2
    rad = max((mx - mn).length / 2, 0.01)
    cam.data.lens = lens
    fov = 2 * math.atan(18 / lens)
    d = Vector((math.cos(r(az)) * math.cos(r(el)), math.sin(r(az)) * math.cos(r(el)), math.sin(r(el))))
    look(cam, c + d * (rad / math.sin(fov / 2) * 1.08), c)
    q = d.to_track_quat("Z", "Y").to_euler()
    q.rotate_axis("X", r(-35)); q.rotate_axis("Y", r(30))
    sun.rotation_euler = q
    q2 = d.to_track_quat("Z", "Y").to_euler()
    q2.rotate_axis("X", r(15)); q2.rotate_axis("Y", r(-55))
    fill.rotation_euler = q2
    for tag in ("w", "r"):
        if tag == "w":      # 큰 불: 따뜻한 흰빛 전구
            bg.inputs[0].default_value = (0.2, 0.19, 0.17, 1); bg.inputs[1].default_value = 1.0
            sun.data.color = (1.0, 0.94, 0.84); sun.data.energy = 3.2
            fill.data.color = (1.0, 0.95, 0.9); fill.data.energy = 0.7
        else:               # 붉은 안전등
            bg.inputs[0].default_value = (0.05, 0.0, 0.0, 1); bg.inputs[1].default_value = 1.0
            sun.data.color = (1.0, 0.07, 0.03); sun.data.energy = 3.0
            fill.data.color = (1.0, 0.05, 0.02); fill.data.energy = 0.5
        render(os.path.join(OUT, "%s_%s_%s.jpg" % (prefix, name, tag)))
    print("RENDER", name, "size cm", [round(x * 100, 1) for x in (mx - mn)])
