"""Navigation set up in Blender (2026-11-22).
First version: viewpoint stations + limited look + click. User then chose free walking + click on an object
-> glide into a framed inspect view. Stations stay as spawn points / references; NAV_INSPECT cameras are the framed views.

Adds to the assembled room (room_layout.blend from assets/props/assemble_room.py):
  NAV_Sxx   camera per station: eye height, Unity-default lens, custom props yaw_limit / pitch_limit / neighbors / acts
  NAV_PATH  bezier curve per neighbour pair: the 0.6-1 s glide between stations (slight arc, eye height)
  NAV_HOT   empty per interactive object: which station it is clicked from, label, inspect distance
  NAV_debug visible markers (spheres, cones, tubes) for the map render only; not exported
Exports nav.glb (cameras + empties + curves as extras) for Unity, saves room_nav.blend, renders:
  nav_map.png (top-down plan of stations, paths, hotspots) and per station the left / centre / right look limits.

usage: python navigation.py <room_layout.blend> <out dir>
"""
import math
import os
import sys

import bpy
from mathutils import Vector

LIVE = "NAV_LIVE_OUT" in globals()   # exec()'d inside the open Blender (MCP) with NAV_LIVE_OUT = output dir
if LIVE:
    out = NAV_LIVE_OUT  # noqa: F821
    for o in [o for o in bpy.data.objects if o.name.startswith(("NAV_", "DBG_"))]:
        bpy.data.objects.remove(o, do_unlink=True)
    for cname in ("NAV", "NAV_debug"):
        if bpy.data.collections.get(cname):
            bpy.data.collections.remove(bpy.data.collections[cname])
else:
    src, out = sys.argv[1:3]
    bpy.ops.wm.open_mainfile(filepath=src)
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
EYE = 1.6
LENS = 17.5  # Unity default camera: 60 deg vertical FOV at 16:9

# id: (label, position x, y, look-at target, yaw limit deg, pitch limit deg, acts where reachable)
STATIONS = {
    "S01_door": ("철문 앞", (0.45, 1.75), (0.6, 3.0, 1.2), 60, 30, "0-4"),
    "S02_planning_wall": ("계획 벽", (1.0, 1.2), (2.24, 1.3, 1.5), 60, 30, "1-4"),
    "S03_desk": ("책상", (1.25, 0.55), (1.9, 1.15, 0.8), 50, 35, "1-4"),
    "S04_sink": ("싱크대(젖은 쪽)", (-1.05, 0.05), (-2.2, 0.0, 1.0), 60, 35, "1-4"),
    "S05_enlarger": ("확대기 작업대(마른 쪽)", (-1.15, 1.95), (-2.0, 2.4, 1.0), 55, 35, "1-4"),
    "S06_centre": ("방 가운데 의자", (0.0, -0.55), (0.6, 3.0, 1.0), 75, 30, "0-4"),
    "S07_private": ("개인 구석", (0.95, -1.35), (2.1, -2.1, 0.9), 60, 35, "1-4"),
    "S08_studio": ("사진관 구석·금고", (-0.15, -1.25), (-1.45, -2.6, 0.6), 60, 35, "1-4"),  # stands clear of the large-format camera
    "S09_curtain": ("커튼 뒤(1막 선택 C)", (-0.25, 2.72), (0.3, 1.0, 1.4), 25, 15, "1"),
}
# undirected moves between stations
EDGES = [("S06_centre", "S01_door"), ("S06_centre", "S02_planning_wall"), ("S06_centre", "S04_sink"),
         ("S06_centre", "S07_private"), ("S06_centre", "S08_studio"), ("S06_centre", "S05_enlarger"),
         ("S02_planning_wall", "S03_desk"), ("S01_door", "S02_planning_wall"), ("S04_sink", "S05_enlarger"),
         ("S07_private", "S08_studio"), ("S01_door", "S09_curtain")]
# hotspot: (object name prefix in the scene, label, station, inspect distance m)
HOTSPOTS = [
    ("P25_inner_lock_timer", "안쪽 타이머 잠금", "S01_door", 0.35), ("F15_in_use_lamp", "사용 중 등", "S01_door", 0.6),
    ("P06_photo_frame_broken", "깨진 사진관 액자", "S01_door", 0.5), ("R04_door_handle", "철문 손잡이", "S01_door", 0.4),
    ("R07_curtain_fold_3", "암막 커튼", "S01_door", 0.8), ("D17_calendar", "찢긴 달력", "S01_door", 0.5),
    ("R10_planning_board", "계획 벽", "S02_planning_wall", 1.0), ("D07_cropped", "잘린 감시 사진", "S02_planning_wall", 0.4),
    ("R10_plan_today", "오늘 계획표", "S02_planning_wall", 0.4), ("D13_timetable", "출퇴근 시간표", "S02_planning_wall", 0.4),
    ("P03_cassette_recorder", "카세트 녹음기", "S03_desk", 0.45), ("P18_film_camera", "망원 필름 카메라", "S03_desk", 0.4),
    ("P26_diy_camera_kit", "수제 핀홀 카메라", "S03_desk", 0.35), ("F02_desk", "책상 서랍", "S03_desk", 0.6),
    ("P02_cassette_0", "카세트 1", "S03_desk", 0.3),
    ("F14_safelight", "안전등(필터)", "S04_sink", 0.6), ("P07_dev_tray_1", "현상 트레이", "S04_sink", 0.5),
    ("P12_dev_tank", "필름 현상 탱크", "S04_sink", 0.35), ("P11_graduate", "계량 실린더", "S04_sink", 0.35),
    ("P09_timer", "현상 타이머", "S04_sink", 0.4), ("D11_process_chart", "작업 순서표", "S04_sink", 0.5),
    ("F05_enlarger", "확대기", "S05_enlarger", 0.7), ("P14_light_box", "라이트박스", "S05_enlarger", 0.5),
    ("P13_paper_safe", "인화지 보관함", "S05_enlarger", 0.5), ("P24_cassette_splicer", "테이프 접합 키트", "S05_enlarger", 0.35),
    ("R08_bulb", "맨전구 줄", "S06_centre", 0.8), ("F01_chair", "의자", "S06_centre", 0.8),
    ("F16_covered_mirror", "덮인 거울", "S07_private", 0.6), ("P21_candle", "타다 남은 초", "S07_private", 0.35),
    ("F08_low_shelf", "제단 선반", "S07_private", 0.6), ("F17_bucket", "그을린 양동이", "S07_private", 0.5),
    ("F07_armchair", "안락의자(담요 아래 쪽지)", "S07_private", 0.7),
    ("F11_large_format_camera", "대형 카메라(벨로우즈)", "S08_studio", 0.7), ("F10_flat_file", "도면함", "S08_studio", 0.7),
    ("P01_safe", "금고", "S08_studio", 0.5), ("F13_backdrop_roll", "배경지", "S08_studio", 0.9),
]


def link(o, coll):
    coll.objects.link(o)
    return o


nav = bpy.data.collections.new("NAV")
sc.collection.children.link(nav)
dbg = bpy.data.collections.new("NAV_debug")
sc.collection.children.link(dbg)


def mat(name, rgb, emit=1.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m


M_ST, M_PATH, M_HOT = mat("nav_station", (0.1, 0.8, 1.0)), mat("nav_path", (1.0, 0.85, 0.2)), mat("nav_hot", (1.0, 0.3, 0.6))

cams = {}
for sid, (label, (x, y), tgt, yaw, pitch, acts) in STATIONS.items():
    cd = bpy.data.cameras.new(f"NAV_{sid}")
    cd.lens = LENS
    cam = link(bpy.data.objects.new(f"NAV_{sid}", cd), nav)
    cam.location = (x, y, EYE)
    cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam["nav_label"], cam["yaw_limit"], cam["pitch_limit"], cam["acts"] = label, yaw, pitch, acts
    cam["neighbors"] = ",".join(sorted({b for a, b in EDGES if a == sid} | {a for a, b in EDGES if b == sid}))
    cams[sid] = cam
    # debug marker: sphere at the floor spot + cone showing the facing direction
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(x, y, 0.05))
    s = bpy.context.object
    s.name = f"DBG_{sid}"
    s.data.materials.append(M_ST)
    for c in s.users_collection:
        c.objects.unlink(s)
    dbg.objects.link(s)
    d = (Vector(tgt) - Vector((x, y, EYE))).to_2d().normalized()
    bpy.ops.mesh.primitive_cone_add(radius1=0.1, depth=0.35, location=(x + d.x * 0.25, y + d.y * 0.25, 0.05),
                                    rotation=(0, math.radians(90), math.atan2(d.y, d.x)))
    k = bpy.context.object
    k.name = f"DBG_{sid}_dir"
    k.data.materials.append(M_ST)
    for c in k.users_collection:
        c.objects.unlink(k)
    dbg.objects.link(k)

for a, b in EDGES:
    pa, pb = cams[a].location.copy(), cams[b].location.copy()
    mid = (pa + pb) / 2
    side = Vector((-(pb - pa).y, (pb - pa).x, 0)).normalized() * 0.15  # slight arc so the glide feels like a step
    cu = bpy.data.curves.new(f"NAV_PATH_{a}_{b}", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(2)
    for bp, co in zip(sp.bezier_points, (pa, mid + side, pb)):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = link(bpy.data.objects.new(f"NAV_PATH_{a}_{b}", cu), nav)
    o["duration_s"] = round(min(1.0, max(0.6, (pb - pa).length / 3.5)), 2)
    vis = o.copy()
    vis.data = cu.copy()
    vis.data.bevel_depth = 0.025
    vis.name = f"DBG_PATH_{a}_{b}"
    vis.location.z = -EYE + 0.06
    vis.data.materials.append(M_PATH)
    dbg.objects.link(vis)

missing = []
HOT = []  # (prefix, label, sid, dist, meshes, ctr, lo, hi, objs)
for prefix, label, sid, dist in HOTSPOTS:
    objs = [o for o in bpy.data.objects if o.name == prefix or o.name.startswith(prefix + ".") or o.name.startswith(prefix + "_")]
    objs = [o for o in objs if not o.name.startswith(("NAV", "DBG"))]
    if not objs:
        missing.append(prefix)
        continue
    pts = []
    for o in objs:
        for m in [o] + list(o.children_recursive):
            if m.type == "MESH":
                pts += [m.matrix_world @ Vector(c) for c in m.bound_box]
    if not pts:
        missing.append(prefix)
        continue
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2
    meshes = {m for o in objs for m in [o] + list(o.children_recursive) if m.type == "MESH"}
    HOT.append((prefix, label, sid, dist, meshes, ctr, lo, hi, objs))
    e = link(bpy.data.objects.new(f"NAV_HOT_{prefix}", None), nav)
    e.empty_display_type, e.empty_display_size = "SPHERE", 0.08
    e.location = ctr
    e["nav_label"], e["station"], e["inspect_distance"], e["target_object"] = label, sid, dist, prefix
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.06, location=(ctr.x, ctr.y, max(ctr.z, 0.06)), subdivisions=2)
    h = bpy.context.object
    h.name = f"DBG_HOT_{prefix}"
    h.data.materials.append(M_HOT)
    for c in h.users_collection:
        c.objects.unlink(h)
    dbg.objects.link(h)
print("hotspots missing:", missing)

# --- framed inspect view per hotspot (free-walk design: click -> glide here) ---
# 2026-11-22 v2 (user: "the angle changes, it looks odd; show the object properly from the front"):
# the camera looks at the object's FRONT, square on, centred. Front = the prop's facing from the layout (its local -Y
# turned by the placement), or the wall normal for things on a wall. Flat things lying on a surface are seen from
# above (from their front side). Low things are looked down on a little more, as a person bending over would.
# Distance: the whole object fits the frame with a margin. If something is in the way: look down more, then
# come closer with a wider lens; only as a last resort fall back to the side angle (reported).
INSPECT_LENS, WIDE_LENS, SENSOR = 28.0, 18.0, 36.0
dg = bpy.context.evaluated_depsgraph_get()


def vfov(lens):  # vertical FOV at 16:9, Blender sensor fit horizontal
    return 2 * math.atan(SENSOR * 9 / 16 / 2 / lens)


def hfov(lens):
    return 2 * math.atan(SENSOR / 2 / lens)


def blocked(target_meshes, a, b):
    d = b - a
    left, o = d.length, a.copy()
    d.normalize()
    while left > 0.02:
        hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, o, d, distance=left)
        if not hit:
            return None
        top = ob.original
        while top.parent:
            top = top.parent
        # drying lines, pins, hanging prints and film strips are thin; looking past them is fine.
        # Things touching the target (photos pinned on the board, papers on the desk) are part of what we look at.
        near = CUR_BOX is not None and all(CUR_BOX[0][k] - 0.03 <= loc[k] <= CUR_BOX[1][k] + 0.03 for k in range(3))
        if (not near and ob.original not in target_meshes and not ob.name.startswith(("NAV", "DBG", "R03_ceiling", "R08_bulb_cord"))
                and not top.name.startswith(("R09", "D12"))):
            return ob.name
        step = (loc - o).length + 0.005
        o, left = loc + d * 0.005, left - step
    return None


def top_level(o):
    while o.parent:
        o = o.parent
    return o


def front_of(objs, lo, hi):
    """(horizontal front direction, mode) of a hotspot object"""
    size, c = hi - lo, (lo + hi) / 2
    if size.x < 0.04 and size.z > 0.05:          # thin card / board on an east or west wall
        return Vector((-math.copysign(1, c.x), 0, 0)), "front"
    if size.y < 0.04 and size.z > 0.05:          # on a north or south wall
        return Vector((0, -math.copysign(1, c.y), 0)), "front"
    root = top_level(objs[0])
    rz = root.matrix_world.to_euler("XYZ").z
    f = Vector((math.sin(rz), -math.cos(rz), 0))  # local -Y turned by the placement
    # lying flat on a surface (seen from above): props and papers only, not fittings like the door handle
    flat = size.z < 0.1 and size.z < 0.3 * max(size.x, size.y) and not objs[0].name.startswith("R")
    return f, ("top" if flat else "front")


# where the automatic front view is not the right one: prefix -> (camera, look-at, lens)
FRONT_OVERRIDE = {
    # the curtain hangs beside the door; look at the whole curtain, not one fold
    "R07_curtain_fold_3": ((-0.2, 1.55, 1.3), (-0.2, 2.88, 1.1), 18.0),
    # the hotspot box includes the cord up to the ceiling; frame the bulb and its pull string
    "R08_bulb": ((0.0, -0.6, 1.7), (0.0, 0.0, 1.98), 28.0),
}

INSPECT = []
CUR_BOX = None
for prefix, label, sid, dist, meshes, ctr, lo, hi, objs in HOT:
    size = hi - lo
    CUR_BOX = (lo, hi)
    how = "front"
    if prefix in FRONT_OVERRIDE:
        cam_xyz, look_xyz, lens = FRONT_OVERRIDE[prefix]
        cam, look, how = Vector(cam_xyz), Vector(look_xyz), "manual"
    else:
        f, mode = front_of(objs, lo, hi)
        look = ctr.copy()
        depth = abs(size.x * f.x) + abs(size.y * f.y)
        width = abs(size.x * f.y) + abs(size.y * f.x)
        tall = depth if mode == "top" else size.z
        if mode == "top":
            el0 = 65
        else:
            el0 = 35 if ctr.z < 0.45 else 20 if ctr.z < 0.95 else 6
        best = None
        for lens in (INSPECT_LENS, WIDE_LENS):
            d_fit = max(tall / 2 / math.tan(vfov(lens) / 2), width / 2 / math.tan(hfov(lens) / 2)) * 1.3 + depth / 2
            d = max(d_fit, 0.22, dist * 0.6)
            if d > 1.6 and lens == INSPECT_LENS:
                continue
            for el in range(el0, 86, 10):
                for k in (1.0, 0.8, 0.65):
                    r = math.radians(el)
                    cam = ctr + (f * math.cos(r) + Vector((0, 0, 1)) * math.sin(r)) * d * k
                    inside = -2.22 < cam.x < 2.22 and -2.97 < cam.y < 2.97 and 0.15 < cam.z < 2.6
                    if inside and not blocked(meshes, ctr, cam):
                        best = (cam, lens, el, k)
                        break
                if best:
                    break
            if best:
                break
        if best:
            cam, lens, el, k = best
            how = f"{mode} el{el} x{k}"
        else:   # last resort: the side angle from its station, as before
            st = Vector((*STATIONS[sid][1], EYE))
            base = (st - ctr).to_2d().normalized()
            lens, how = WIDE_LENS, "fallback"
            d = max(0.6, dist + 0.3)
            for turn in (0, 25, -25, 50, -50, 75, -75):
                rr = math.radians(turn)
                dirv = Vector((base.x * math.cos(rr) - base.y * math.sin(rr), base.x * math.sin(rr) + base.y * math.cos(rr), 0))
                cam = ctr + dirv * d + Vector((0, 0, 0.35))
                if not blocked(meshes, ctr, cam):
                    break
            print("inspect view: no clear front view for", prefix)
    cd = bpy.data.cameras.new(f"NAV_INSPECT_{prefix}")
    cd.lens = lens
    c = link(bpy.data.objects.new(f"NAV_INSPECT_{prefix}", cd), nav)
    c.location = cam
    c.rotation_euler = (look - cam).to_track_quat("-Z", "Y").to_euler()
    c["nav_label"], c["target_object"], c["yaw_limit"], c["pitch_limit"], c["how"] = label, prefix, 20, 15, how
    INSPECT.append(dict(id=prefix, label=label, station=sid, lens=lens, how=how,
                        cam=[round(v, 3) for v in cam], look=[round(v, 3) for v in look],
                        size=[round(v, 3) for v in size]))
print("inspect views:", {h["id"]: h["how"] for h in INSPECT})


def to_unity(v):  # Blender (x, y, z) -> Unity (-x, z, -y)
    return [round(-v[0], 3), round(v[2], 3), round(-v[1], 3)]


import json
data = {
    "note": "Unity coordinates. Generated by assets/props/navigation.py from room_layout.blend.",
    "eye_height": EYE,
    "spawn": [dict(id=sid, label=v[0], pos=to_unity((v[1][0], v[1][1], EYE)), look=to_unity(v[2]), acts=v[5])
              for sid, v in STATIONS.items()],
    "hotspots": [dict(id=h["id"], label=h["label"], cam=to_unity(h["cam"]), look=to_unity(h["look"]),
                      fov=round(math.degrees(vfov(h["lens"])), 1), yaw_limit=20, pitch_limit=15,
                      size=[h["size"][0], h["size"][2], h["size"][1]]) for h in INSPECT],
}
with open(os.path.join(out, "nav_data.json"), "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)

if not LIVE:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "room_nav.blend"))
# export only NAV objects (cameras, curves as extras, empties)
bpy.ops.object.select_all(action="DESELECT")
for o in nav.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, "nav.glb"), export_format="GLB", use_selection=True,
                          export_cameras=True, export_extras=True)

# --- renders ---
prev_engine, prev_cam, prev_res = sc.render.engine, sc.camera, (sc.render.resolution_x, sc.render.resolution_y)
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "MATERIAL"
sc.display.shading.show_cavity = True
sc.world = bpy.data.worlds.new("w")
sc.world.color = (0.18, 0.18, 0.2)
hide = [o for o in bpy.data.objects if o.name.startswith(("R03_ceiling", "R08_bulb_cord"))]
for o in hide:
    o.hide_render = True
mapcam_d = bpy.data.cameras.new("map")
mapcam_d.type, mapcam_d.ortho_scale = "ORTHO", 7.2
mapcam = bpy.data.objects.new("map", mapcam_d)
sc.collection.objects.link(mapcam)
mapcam.location, mapcam.rotation_euler = (0, 0, 8), (0, 0, 0)
sc.camera = mapcam
sc.render.resolution_x, sc.render.resolution_y = 1200, 1500
sc.render.filepath = os.path.join(out, "nav_map.png")
if not LIVE:
    bpy.ops.render.render(write_still=True)
bpy.data.objects.remove(mapcam, do_unlink=True)

for o in dbg.objects:
    o.hide_render = True
for o in hide:
    o.hide_render = False
sc.render.resolution_x, sc.render.resolution_y = 960, 540
for sid, cam in (cams.items() if not LIVE else []):
    base = cam.rotation_euler.copy()
    sc.camera = cam
    for tag, dyaw in (("L", 1), ("C", 0), ("R", -1)):
        cam.rotation_euler = base.copy()
        cam.rotation_euler.z = base.z + math.radians(cam["yaw_limit"]) * dyaw
        sc.render.filepath = os.path.join(out, f"view_{sid}_{tag}.png")
        bpy.ops.render.render(write_still=True)
    cam.rotation_euler = base

# inspect views (what the player sees right after clicking)
sc.render.resolution_x, sc.render.resolution_y = 640, 360
for c in [o for o in nav.objects if o.name.startswith("NAV_INSPECT_")]:
    sc.camera = c
    sc.render.filepath = os.path.join(out, "inspect", c.name[len("NAV_INSPECT_"):] + ".png")
    bpy.ops.render.render(write_still=True)
sc.render.engine, sc.camera = prev_engine, prev_cam
sc.render.resolution_x, sc.render.resolution_y = prev_res
print("done", out)
