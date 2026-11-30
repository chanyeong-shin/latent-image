# look.py : 아무 .blend 나 열어 지정한 시점으로 렌더한다 (확인용)
# sh run.sh look.py <blend> <prefix> [옵션] view...
#   view  = 이름:camx,camy,camz:tx,ty,tz[:lens]          방 안 시점 (점광, 그림자 없음)
#   solo  = solo=이름:오브젝트1+오브젝트2[:az,el[:lens]]    그 오브젝트(자식 포함)만 따로, 회색 배경
#   near  = near=이름:오브젝트[:az,el,dist배수[:lens]]      방 안에 둔 채 그 오브젝트를 가까이
#   옵션: noceil (천장 숨김)  hidden (__hidden 도 보임)  red (붉은 안전등)  res=1024
import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import *

a = args()
blend, prefix = a[0], a[1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, blend))
opts = [x for x in a[2:] if ":" not in x and "=" not in x or x.startswith("res=")]
res = 800
for x in opts:
    if x.startswith("res="):
        res = int(x[4:])
sc, cam, sun, pt, bg = render_setup((res, res))
for o in bpy.data.objects:
    if o.type == "LIGHT" and o not in (sun, pt):
        o.hide_render = True
    if o.name.startswith(("DBG_", "NAV_")):
        o.hide_render = True
    if any(x.name.endswith("__hidden") for x in [o] + ([o.parent] if o.parent else []) + ([o.parent.parent] if o.parent and o.parent.parent else [])):
        o.hide_render = "hidden" not in opts
    if o.name == "R03_ceiling" and "noceil" in opts:
        o.hide_render = True
base_hide = {o.name: o.hide_render for o in bpy.data.objects}
red = "red" in opts


def room_light(p):
    sun.hide_render = True
    pt.hide_render = False
    pt.location = Vector(p) + Vector((0, 0, 0.15))
    if red:
        bg.inputs[0].default_value = (0.25, 0.0, 0.0, 1); bg.inputs[1].default_value = 0.25
        pt.data.color = (1.0, 0.08, 0.03); pt.data.energy = 30
    else:
        bg.inputs[0].default_value = (0.45, 0.45, 0.45, 1); bg.inputs[1].default_value = 0.5
        pt.data.color = (1, 1, 1); pt.data.energy = 22


for v in a[2:]:
    if v in opts:
        continue
    for o in bpy.data.objects:
        o.hide_render = base_hide.get(o.name, o.hide_render)
    if v.startswith(("solo=", "near=")):
        kind, rest = v.split("=", 1)
        p = rest.split(":")
        name = p[0]
        objs = []
        for n in p[1].split("+"):
            o = bpy.data.objects.get(n)
            if o is None:
                print("MISSING", n)
                continue
            objs += tree(o)
        objs = [o for o in objs if o.type == "MESH" and (not base_hide.get(o.name) or "hidden" in opts)]
        if not objs:
            continue
        mn, mx = world_bbox(objs)
        c = (mn + mx) / 2
        r = max((mx - mn).length / 2, 0.01)
        ae = [float(x) for x in p[2].split(",")] if len(p) > 2 and p[2] else [35, 25]
        az, el = math.radians(ae[0]), math.radians(ae[1])
        mul = ae[2] if len(ae) > 2 else 1.0
        cam.data.lens = float(p[3]) if len(p) > 3 else 50
        fov = 2 * math.atan(18 / cam.data.lens)
        dist = r / math.sin(fov / 2) * 1.1 * mul
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        pos = c + d * dist
        look(cam, pos, c)
        if kind == "solo":
            keep = set(objs)
            for o in bpy.data.objects:
                if o.type == "MESH" and o not in keep:
                    o.hide_render = True
            sun.hide_render = False
            pt.hide_render = True
            bg.inputs[0].default_value = (0.45, 0.45, 0.45, 1); bg.inputs[1].default_value = 1.0
            q = d.to_track_quat("Z", "Y").to_euler()
            q.rotate_axis("X", math.radians(-20)); q.rotate_axis("Y", math.radians(25))
            sun.rotation_euler = q
        else:
            room_light(pos)
        render(os.path.join(OUT, "%s_%s.jpg" % (prefix, name)))
        print("RENDER", name, "size cm", [round(x * 100, 1) for x in (mx - mn)], "centre", [round(x, 3) for x in c])
    else:
        p = v.split(":")
        name = p[0]
        pos = [float(x) for x in p[1].split(",")]
        tgt = [float(x) for x in p[2].split(",")]
        cam.data.lens = float(p[3]) if len(p) > 3 else 20
        look(cam, pos, tgt)
        room_light(pos)
        if name.startswith("top"):
            pt.location = (0, 0, 2.5)
            pt.data.energy = 60
            cam.data.type = "ORTHO"
            cam.data.ortho_scale = 6.6
        else:
            cam.data.type = "PERSP"
        render(os.path.join(OUT, "%s_%s.jpg" % (prefix, name)))
        print("RENDER", name)
