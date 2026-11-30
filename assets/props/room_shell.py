"""Darkroom shell (method B in docs/기획/오브젝트_목록.md): walls, floor, ceiling, light-tight door, keypad, sealed window,
blackout curtain, drying lines, bulb on a cord, planning-wall board, vent. Blockout with flat materials; tiling
textures come later. Units: metres, Z up, origin at floor centre. X: west(-) -> east(+), Y: south(-) -> north(+).

usage: python room_shell.py <out.glb> [--preview out.png]
Run with a Python that has bpy (3d/data/extensions/unimate-local/venv).
"""
import math
import sys

import bpy

out = sys.argv[1]
preview = sys.argv[sys.argv.index("--preview") + 1] if "--preview" in sys.argv else None
W, L, H, T = 4.5, 6.0, 2.7, 0.15  # width (x), length (y), height, wall thickness

bpy.ops.wm.read_factory_settings(use_empty=True)
mats = {}


def mat(name, rgb, rough=0.8, metal=0.0, emit=None):
    if name in mats:
        return mats[name]
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)  # workbench preview colour
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = 3.0
    mats[name] = m
    return m


def box(name, size, loc, material, rot_z=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    o.rotation_euler[2] = rot_z
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    o.data.materials.append(material)
    return o


def cyl(name, r, depth, loc, material, rot=(0, 0, 0), verts=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(material)
    return o


black_wall = mat("wall_matte_black", (0.025, 0.025, 0.027), 0.95)
floor_m = mat("floor_checker_linoleum", (0.35, 0.33, 0.30), 0.7)
ceiling_m = mat("ceiling_black", (0.03, 0.03, 0.03), 0.95)
steel = mat("door_steel_rusty", (0.28, 0.27, 0.26), 0.55, 0.8)
rubber = mat("rubber_seal", (0.01, 0.01, 0.01), 0.9)
keypad_m = mat("keypad_body", (0.08, 0.08, 0.08), 0.6)
keypad_glow = mat("keypad_display", (0.05, 0.3, 0.1), 0.4, emit=(0.1, 0.9, 0.3))
cloth = mat("blackout_cloth", (0.015, 0.015, 0.015), 1.0)
tape = mat("gaffer_tape", (0.5, 0.5, 0.52), 0.6)
leak = mat("window_light_leak", (0.4, 0.7, 0.8), 0.5, emit=(0.4, 0.75, 0.9))
cord = mat("cord_black", (0.02, 0.02, 0.02), 0.7)
bulb_m = mat("bulb_tungsten", (1.0, 0.85, 0.6), 0.2, emit=(1.0, 0.75, 0.45))
string_m = mat("drying_line", (0.75, 0.72, 0.65), 0.9)
wood = mat("clothespin_wood", (0.55, 0.42, 0.28), 0.8)
board_m = mat("planning_board_cork", (0.35, 0.26, 0.17), 0.95)
vent_m = mat("vent_metal", (0.12, 0.12, 0.12), 0.5, 0.7)

# --- shell ---
box("R02_floor", (W, L, 0.05), (0, 0, -0.025), floor_m)
box("R03_ceiling", (W, L, 0.05), (0, 0, H + 0.025), ceiling_m)
door_w, door_h, door_x = 0.95, 2.05, 0.6  # door on the north wall, right of centre (as in the concept stills)
north_y = L / 2 + T / 2
# north wall with a door opening: three pieces
box("R01_wall_north_left", ((W / 2 + door_x - door_w / 2), T, H), ((-W / 2 + door_x - door_w / 2) / 2, north_y, H / 2), black_wall)
right_w = W / 2 - (door_x + door_w / 2)
box("R01_wall_north_right", (right_w, T, H), (door_x + door_w / 2 + right_w / 2, north_y, H / 2), black_wall)
box("R01_wall_north_top", (door_w, T, H - door_h), (door_x, north_y, door_h + (H - door_h) / 2), black_wall)
box("R01_wall_south", (W + 2 * T, T, H), (0, -L / 2 - T / 2, H / 2), black_wall)
box("R01_wall_west", (T, L, H), (-W / 2 - T / 2, 0, H / 2), black_wall)
# east wall with a small high window opening (1.0 x 0.6 at 1.6 m), sealed with cloth
win_w, win_h, win_z, win_y = 1.0, 0.6, 1.6, -0.4
east_x = W / 2 + T / 2
box("R01_wall_east_below", (T, L, win_z), (east_x, 0, win_z / 2), black_wall)
box("R01_wall_east_above", (T, L, H - win_z - win_h), (east_x, 0, win_z + win_h + (H - win_z - win_h) / 2), black_wall)
s_len = L / 2 + win_y - win_w / 2
box("R01_wall_east_side_s", (T, s_len, win_h), (east_x, -L / 2 + s_len / 2, win_z + win_h / 2), black_wall)
n_len = L / 2 - win_y - win_w / 2
box("R01_wall_east_side_n", (T, n_len, win_h), (east_x, L / 2 - n_len / 2, win_z + win_h / 2), black_wall)
box("R06_window_leak", (0.01, win_w, win_h), (east_x + 0.05, win_y, win_z + win_h / 2), leak)
box("R06_window_cloth", (0.01, win_w + 0.08, win_h + 0.08), (W / 2 - 0.005, win_y, win_z + win_h / 2), cloth)
for i, (dy, dz) in enumerate(((0, win_h / 2 + 0.03), (0, -win_h / 2 - 0.03))):
    box(f"R06_window_tape_h{i}", (0.012, win_w + 0.12, 0.05), (W / 2 - 0.012, win_y + dy, win_z + win_h / 2 + dz), tape)
for i, dy in enumerate((win_w / 2 + 0.03, -win_w / 2 - 0.03)):
    box(f"R06_window_tape_v{i}", (0.012, 0.05, win_h + 0.12), (W / 2 - 0.012, win_y + dy, win_z + win_h / 2), tape)

# --- door (separate leaf, frame, handle; pivot on the hinge side) ---
frame_t = 0.06
y_in = L / 2
box("R04_door_frame_l", (frame_t, 0.2, door_h), (door_x - door_w / 2 - frame_t / 2, y_in, door_h / 2), steel)
box("R04_door_frame_r", (frame_t, 0.2, door_h), (door_x + door_w / 2 + frame_t / 2, y_in, door_h / 2), steel)
box("R04_door_frame_top", (door_w + 2 * frame_t, 0.2, frame_t), (door_x, y_in, door_h + frame_t / 2), steel)
leaf = box("R04_door_leaf", (door_w - 0.01, 0.06, door_h - 0.01), (door_x, y_in + 0.02, door_h / 2), steel)
box("R04_door_seal", (door_w + 0.02, 0.01, door_h + 0.01), (door_x, y_in - 0.015, door_h / 2), rubber)
handle = cyl("R04_door_handle", 0.018, 0.16, (door_x + door_w / 2 - 0.12, y_in - 0.08, 1.0), steel, rot=(0, math.radians(90), 0))
for o in (leaf,):  # hinge on the west edge of the opening
    hinge = (door_x - door_w / 2, y_in, 0)
    bpy.context.scene.cursor.location = hinge
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    o.select_set(False)
handle.parent = leaf
handle.matrix_parent_inverse = leaf.matrix_world.inverted()

# --- keypad (body + 12 keys + display), right of the door ---
kx, kz = door_x + door_w / 2 + 0.25, 1.35
box("R05_keypad_body", (0.11, 0.025, 0.16), (kx, y_in - 0.0125, kz), keypad_m)
box("R05_keypad_display", (0.08, 0.004, 0.025), (kx, y_in - 0.027, kz + 0.055), keypad_glow)
for r in range(4):
    for col in range(3):
        box(f"R05_key_{r * 3 + col}", (0.022, 0.008, 0.016), (kx - 0.03 + col * 0.03, y_in - 0.029, kz + 0.02 - r * 0.024), keypad_m)
# "in use" lamp position marker above the door (the model is F15)
# --- blackout curtain on a rail, pushed to the west of the door ---
box("R07_curtain_rail", (2.0, 0.03, 0.03), (door_x - 0.3, y_in - 0.12, door_h + 0.2), steel)
for i in range(7):  # folds
    box(f"R07_curtain_fold_{i}", (0.09, 0.06, door_h + 0.15), (door_x - door_w / 2 - 0.55 + i * 0.075, y_in - 0.12 + (0.025 if i % 2 else -0.025), (door_h + 0.15) / 2), cloth)

# --- bulb on a long cord over the chair (room centre) ---
cord_len = 1.0
cyl("R08_bulb_cord", 0.004, cord_len, (0, 0, H - cord_len / 2), cord, verts=8)
cyl("R08_bulb_socket", 0.02, 0.06, (0, 0, H - cord_len - 0.03), cord)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, location=(0, 0, H - cord_len - 0.09), segments=16, ring_count=8)
bpy.context.object.name = "R08_bulb"
bpy.context.object.data.materials.append(bulb_m)

# --- two drying lines across the room (west -> east), sagging under their own weight (2026-11-22: the straight
# rods read as stiff bars, not string). Hooks on the walls at 2.2 m. Sag 12 cm -> 28 cm (2026-11-22, user: "줄이 늘어지면 좋겠음").
# Pins sit where assemble_room.py hangs prints (line 0) and film strips (line 1), plus a few empty ones.
LINE_Y = (0.6, -0.4)
SAG = 0.28


def line_z(li, x):
    return 2.2 + 0.03 * li - SAG * (1 - (2 * x / W) ** 2)


PIN_X = ([-1.7 + k * 0.62 for k in range(6)] + [-1.4, 0.55, 1.6],
         [-1.4 + k * 0.62 for k in range(6)] + [-1.9, 0.2, 1.75])
for li, y in enumerate(LINE_Y):
    pts = [(-W / 2 + W * t / 24, y, line_z(li, -W / 2 + W * t / 24)) for t in range(25)]
    cu = bpy.data.curves.new(f"R09_drying_line_{li}", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.0015, 2
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for pnt, (x, yy, z) in zip(sp.points, pts):
        pnt.co = (x, yy, z, 1)
    ob = bpy.data.objects.new(f"R09_drying_line_{li}", cu)
    ob.data.materials.append(string_m)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob.select_set(False)
    for side in (-1, 1):  # small wall hooks
        box(f"R09_hook_{li}_{side}", (0.03, 0.01, 0.01), (side * (W / 2 - 0.015), y, line_z(li, side * W / 2)), steel)
    for k, x in enumerate(PIN_X[li]):
        slope = -SAG * 8 * x / W ** 2  # dz/dx of the sag, so the pin sits square on the string
        o = box(f"R09_clothespin_{li}_{k}", (0.012, 0.01, 0.07), (x, y, line_z(li, x) - 0.02), wood)
        o.rotation_euler = (0, -math.atan(slope), 0)

# --- planning wall board on the east wall, north of the window ---
bx_y, bw, bh = 1.3, 2.4, 1.5
box("R10_planning_board", (0.02, bw, bh), (W / 2 - 0.01, bx_y, 1.05 + bh / 2), board_m)
# No red string (2026-11-22): it is a detective-board cliche from the old scenario, not in 기획_마스터.
# The wall is a photographer's wall: his own prints pinned by date (D-07 cropped prints, D-13 timetable, plan).

# --- light-tight vent high on the west wall ---
box("R11_vent", (0.05, 0.35, 0.35), (-W / 2 + 0.025, -1.5, 2.3), vent_m)

bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True)
print("exported", out)

if preview:
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_cavity = True
    for name in ("R03_ceiling", "R01_wall_south", "R01_wall_east_below", "R01_wall_east_above", "R01_wall_east_side_s", "R01_wall_east_side_n", "R06_window_cloth", "R06_window_leak"):
        bpy.data.objects[name].hide_render = True
    scene.render.resolution_x, scene.render.resolution_y = 1600, 1000
    cam_d = bpy.data.cameras.new("cam")
    cam_d.lens = 20
    cam = bpy.data.objects.new("cam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = (3.6, -5.2, 4.6)
    cam.rotation_euler = (math.radians(55), 0, math.radians(32))
    scene.world = bpy.data.worlds.new("w")
    scene.world.color = (0.2, 0.2, 0.22)
    scene.render.filepath = preview
    bpy.ops.render.render(write_still=True)
    print("preview", preview)
