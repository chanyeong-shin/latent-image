"""Blockout assembly: the room shell plus every generated prop at its real size and planned place, rendered from a
few cameras. A layout reference for the Blender/Unity scene, not the final dressing.

usage: python assemble_room.py <shell.glb> <props dir with ID.glb> <out dir> [--engine CYCLES|WORKBENCH]
Prop GLBs come out of Pixal3D normalised and facing -Y; each is scaled so its largest extent matches the largest
real dimension in objects.py, turned to face the given direction and dropped onto its base height.
Writes room_layout.blend, room_layout.glb and renders view_*.png into <out dir>.
"""
import math
import os
import sys

import bpy
from mathutils import Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from objects import OBJECTS  # noqa: E402

shell, props_dir, out_dir = sys.argv[1:4]
engine = sys.argv[sys.argv.index("--engine") + 1] if "--engine" in sys.argv else "CYCLES"
SIZE = {o["id"]: o["size"] for o in OBJECTS}
N, E, S, Wd = 180, 90, 0, -90  # facing: the direction the object's front points (room: +x east, +y north)

# id: [(x, y, base z, facing, extra rotation about x in degrees for things laid flat), ...]
# 2nd pass (2026-11-21): zones and roles from docs/기획/기획_마스터.md (1st floor of mother's closed photo studio).
LAYOUT = {
    # centre: the chair under the bare bulb, front to the room as in the concept still
    "F01_chair": [(0.0, 0.05, 0, S, 0)],
    # east: planning wall, desk, folding chair, recorder, cassette 1-2, camera, pinhole kit
    "F02_desk": [(1.93, 1.3, 0, Wd, 0)],
    "F18_folding_chair": [(1.35, 1.25, 0, E, 0)],
    "P03_cassette_recorder": [(1.95, 1.0, 0.75, Wd, 0)],
    "P02_cassette": [(2.02, 1.45, 0.75, Wd, -90), (1.95, 1.58, 0.75, Wd, -90),   # 1 desk, 2 drawer
                     (-1.83, -1.35, 0.75, E, -90),                                # 3 flat file
                     (1.7, -1.05, 0.45, Wd, -90),                                 # 4 armchair
                     (2.1, -2.12, 0.6, Wd, -90)],                                 # 5 shelf
    "P18_film_camera": [(1.85, 1.25, 0.75, Wd, 0)],
    "C07_ashtray": [(2.05, 1.85, 0.75, Wd, 0)],
    # north: door, in-use lamp; the act-1 hook (broken frame face down, liquor bottle, calendar, apron) by the door
    "F15_in_use_lamp": [(0.6, 2.93, 2.2, S, 0)],
    "P06_photo_frame": [(2.08, -1.95, 0.6, Wd, 0)],                              # holds D-02 on the shelf
    "P06_photo_frame_broken": [(0.3, 2.3, 0, S, -90)],                           # act 1 hook, face down by the door
    "C01_box_closed": [(1.95, 2.65, 0, Wd, 0)],
    # west (wet side): sink, 4 trays, 3 tongs, bottles, timer, graduate, dev tank, jug
    "F03_sink_counter": [(-1.88, 0.0, 0, E, 0)],
    "F14_safelight": [(-2.17, 0.0, 1.85, E, 0)],
    "P07_dev_tray": [(-1.9, y, 0.9, E, 0) for y in (-0.8, -0.4, 0.0, 0.4)],
    "P10_tongs": [(-1.62, y, 0.9, E, -90) for y in (-0.6, -0.2, 0.2)],
    "P08_chem_bottle": [(-2.05, -0.9 + 0.2 * i, 0.3, E, 0) for i in range(9)],
    "P09_timer": [(-2.05, 0.82, 0.9, E, 0)],
    "P11_graduate": [(-1.62, 0.86, 0.9, E, 0)],
    "P12_dev_tank": [(-1.78, 0.62, 0.9, E, 0)],
    "C04_chem_jug": [(-1.9, 0.55, 0, E, 0)],
    "C03_water_bottle": [(-1.7, -0.8, 0, E, 0)],
    # north-west (dry side): enlarger bench
    "F04_enlarger_bench": [(-1.9, 2.2, 0, E, 0)],
    "F05_enlarger": [(-2.0, 2.4, 0.9, E, 0)],
    "P15_easel": [(-1.85, 2.4, 0.9, E, 0)],
    "P14_light_box": [(-1.8, 1.75, 0.9, E, 0)],
    # P16 loupe: built in Blender (tiny glass tube), generated models were canisters
    "P22_negative_sleeves": [(-2.12, 2.85, 0.9, E, 0)],
    "P20_notebook": [(-1.72, 2.8, 0.9, E, -90)],
    "P13_paper_safe": [(-1.9, 1.8, 0.3, E, 0)],
    "C05_paper_box": [(-1.9, 2.2, 0.02, E, 0)],
    # south-east: private corner
    "F07_armchair": [(1.75, -1.15, 0, Wd, 0)],
    "F08_low_shelf": [(2.08, -1.95, 0, Wd, 0)],
    "F16_covered_mirror": [(2.2, -1.95, 1.15, Wd, 0)],
    "F17_bucket": [(1.0, -1.85, 0, Wd, 0)],
    "P05_lighter": [(0.8, -1.8, 0, Wd, -90)],
    "P19_pill_bottle": [(2.1, -1.75, 0.6, Wd, 0)],
    "P21_candle": [(2.1, -2.2, 0.6, Wd, 0)],
    # south / south-west: the old studio and the safe on its crate (act 4)
    "F09_crate": [(1.97, -0.10, 0, Wd, 0)],   # 2026-11-24: out of the corner behind the large camera (직접플레이_점검 H1)
    "P01_safe": [(1.97, -0.10, 0.4, Wd, 0)],
    "F10_flat_file": [(-1.83, -1.6, 0, E, 0)],
    "F11_large_format_camera": [(-0.85, -2.5, 0, N, 0)],
    "F12_studio_light": [(-0.15, -2.5, 0, N, 0)],
    "F13_backdrop_roll": [(-2.05, -2.75, 0, N, 0)],
    "P04_key": [(1.8, 1.65, 0.75, Wd, -90)],
}

# Objects the new scenario adds that have no model yet: grey stand-in boxes (cm, w x d x h) so the layout reads.
# Objects added by the new scenario now have models (3d/work/props_v2, 2026-11-22); D-17 stays a flat card.
LAYOUT.update({
    "P23_safelight_filters": [(1.75, 0.92, 0.75, Wd, -90)],     # in the desk drawer area (act 1)
    "P24_cassette_splicer": [(-1.68, 2.12, 0.9, E, 0)],          # dry bench
    "P25_inner_lock_timer": [(0.95, 2.93, 1.22, S, 0)],          # inside face of the door, above the handle (it hid the handle at 1.0)
    "P26_diy_camera_kit": [(1.95, 1.75, 0.75, Wd, 0)],           # desk
    "C02_energy_bar": [(1.75, 1.45, 0.75, Wd, -90)],             # desk
    "C08_broken_bottle": [(0.65, 2.05, 0, S, 90)],               # act 1 hook, lying by the door
    "C09_apron": [(-0.15, 2.45, 0, S, -90)],                     # act 1 hook, crumpled on the floor
})
STANDIN = {
    "D17_calendar": [((30, 45, 0.4), (1.0, 2.25, 0))],
}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=shell)
for _o in bpy.data.objects:  # glTF import uses quaternions; the door leaf is turned with euler angles
    _o.rotation_mode = "XYZ"
# The bulb hung at 1.6 m, right in a standing player's eye line. Raise it 0.5 m (cord 1.0 -> 0.5 m); the cord
# mesh is scaled from its top so it still meets the ceiling.
BULB_Z = 2.1
for o in bpy.data.objects:
    if o.name.startswith("R08_bulb_cord"):
        o.scale.z *= 0.5
        o.location.z += 0.25
    elif o.name.startswith("R08_bulb"):
        o.location.z += 0.5
missing = []


def import_prop(oid):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(props_dir, f"{oid}.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(oid, None)
    bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return root, new, lo, hi


def flat_mat(name, rgb, rough=0.8):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    return m


TEX_DIR = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "tex")  # stand-in images cropped from concept art


def tex_mat(fname, emit=0.0):
    key = f"tex_{fname}_{emit}"
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    path = os.path.join(TEX_DIR, fname)
    if os.path.exists(path):
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = bpy.data.images.load(path)
        nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
        if emit:
            nt.links.new(tn.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit
    bsdf.inputs["Roughness"].default_value = 0.6
    return m


def card(name, size, loc, rot, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name, o.scale = name, size
    o.data.materials.append(material)
    if material.name.startswith("tex_"):
        # the default cube UVs show one slice of the image per face; give every face the whole image, upright for
        # faces whose normal is horizontal (wall cards) and as seen from above for the top face
        me = o.data
        uv = me.uv_layers.active.data
        for poly in me.polygons:
            n = poly.normal
            vs = [me.vertices[me.loops[li].vertex_index].co for li in poly.loop_indices]
            if abs(n.z) > 0.5:
                us = [(v.x, v.y) for v in vs]
            elif abs(n.x) > 0.5:
                us = [(-v.y * (1 if n.x < 0 else -1), v.z) for v in vs]
            else:
                us = [(v.x * (1 if n.y < 0 else -1), v.z) for v in vs]
            for li, (a, b) in zip(poly.loop_indices, us):
                uv[li].uv = (a + 0.5, b + 0.5)
    return o


# --massing: every prop is a plain box of its real size (layout only, no generated models). Used as the structure
# reference for the in-game concept art, so defects of the current models do not leak into it.
FIT_DEPTH = {"F03_sink_counter", "F05_enlarger"}
SCALE_BY_HEIGHT = {"F11_large_format_camera"}
PLACED = []
MASSING = "--massing" in sys.argv
mass_m = flat_mat("massing_grey", (0.42, 0.42, 0.42))
for oid, places in LAYOUT.items():
    if MASSING:
        w, d, h = SIZE[oid]
        for i, (x, y, z, facing, tilt) in enumerate(places):
            o = card(f"{oid}_{i}" if len(places) > 1 else oid, (w / 100, d / 100, h / 100), (0, 0, 0),
                     (math.radians(tilt), 0, math.radians(facing)), mass_m)
            bpy.context.view_layer.update()
            minz = min((o.matrix_world @ Vector(c)).z for c in o.bound_box)
            o.location = (x, y, z - minz)
        continue
    if not os.path.exists(os.path.join(props_dir, f"{oid}.glb")):
        missing.append(oid)
        continue
    for i, (x, y, z, facing, tilt) in enumerate(places):
        root, new, lo, hi = import_prop(oid)
        s = max(SIZE[oid]) / 100 / max(hi - lo)
        if oid in SCALE_BY_HEIGHT:  # longest side is not the planned one (e.g. bellows drawn fully extended)
            s = SIZE[oid][2] / 100 / (hi - lo).z
        centre = (lo + hi) / 2
        # re-centre on the footprint centre and the bottom, then scale, tilt, turn and place
        for o in new:
            if o.parent is root:
                o.location -= Vector((centre.x, centre.y, lo.z))
        root.scale = (s, s, s)
        root.rotation_euler = (math.radians(tilt), 0, math.radians(facing))
        bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
        minz = min(p.z for p in pts)
        root.location = (x, y, z - minz)
        root.name = f"{oid}_{i}" if len(places) > 1 else oid
        if oid in FIT_DEPTH:  # generated furniture deeper than planned: squash the depth axis to the real depth
            bpy.context.view_layer.update()
            pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
            ax = 0 if facing in (E, Wd) else 1
            cur = max(p[ax] for p in pts) - min(p[ax] for p in pts)
            k = SIZE[oid][1] / 100 / cur
            root.scale = (s, s * k, s)  # local y is the depth (props face -y before the turn)
        bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
        # keep it inside the walls (inner faces at x = +-2.25, y = +-3.0)
        dx = max(0, -2.24 - min(p.x for p in pts)) - max(0, max(p.x for p in pts) - 2.24)
        dy = max(0, -2.99 - min(p.y for p in pts)) - max(0, max(p.y for p in pts) - 2.99)
        root.location.x += dx
        root.location.y += dy
        PLACED.append((root, new, oid, z))

# Snap props that sit on furniture onto the real top surface of the generated model below them (generated
# furniture heights differ from the plan by a few cm, which buried the trays in the sink top).
if not MASSING:
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for root, new, oid, z in PLACED:
        if not (0.25 < z < 1.2) or oid[0] == "F":
            continue
        own = {o.name for o in new}
        meshes = [o for o in new if o.type == "MESH"]
        pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
        cx, cy = sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts)
        bottom = min(p.z for p in pts)
        start, hit, ob, loc = Vector((cx, cy, bottom + 0.6)), False, None, None
        for _ in range(8):  # step through the prop's own faces
            hit, loc, _, _, ob, _ = bpy.context.scene.ray_cast(dg, start, Vector((0, 0, -1)), distance=1.5)
            if not hit or ob.name not in own:
                break
            start = loc - Vector((0, 0, 0.001))
        if hit and ob.name not in own and abs(loc.z - bottom) < 0.25:
            root.location.z += loc.z - bottom
standin_m = flat_mat("standin_grey", (0.32, 0.3, 0.27))
for oid, items in STANDIN.items():
    for i, ((w, d, h), (x, y, z)) in enumerate(items):
        card(f"TODO_{oid}" if oid != "D17_calendar" else oid, (w / 100, d / 100, h / 100), (x, y, z + h / 200), (0, 0, 0),
             tex_mat("D-17_torn_calendar.png") if oid == "D17_calendar" else standin_m)

# --- documents (D, 기획_마스터 5장): flat cards where the master puts them. D-08 cassette labels and D-09 bottle
# labels are textures on P02/P08; D-06 was deleted from the master. Placement notes in docs/기획/오브젝트_목록.md 6장.
doc_m = flat_mat("doc_paper", (0.78, 0.76, 0.7))
DOCS = {
    "D01_id_card": ((8.6, 5.4, 0.1), (1.78, 1.55, 0.75), 0),          # on the desk (ending C lays it there)
    "D02_graduation_photo": ((13, 0.3, 18), (2.06, -1.95, 0.72), 90),  # inside the P06 frame on the shelf
    "D03_newspaper": ((30, 40, 0.3), (2.05, -2.15, 0.61), 0),          # folded on the shrine shelf
    "D04_burnt_record": ((21, 29.7, 0.2), (-1.83, -1.6, 1.11), 0),     # on the flat file (act 2)
    "D05_mirror_memo": ((10, 0.2, 7), (2.18, -1.7, 1.45), 90),         # on the mirror rim (act 4)
    "D10_mother_photo": ((10, 0.3, 15), (2.1, -2.08, 0.66), 90),       # mother's photo on the shelf
    "D10_test_strips": ((25, 20, 0.2), (-1.7, 2.05, 0.905), 0),        # test strips on the dry bench
    "D11_process_chart": ((30, 0.2, 21), (-2.22, -0.3, 1.45), 90),     # taped above the sink
    "D14_contact_sheet": ((25, 20, 0.2), (-1.68, 1.45, 0.93), 0),   # dry bench, beside the light box       # beside the trays (act 2 red ink)
    "D15_third_person_note": ((10, 15, 0.2), (1.75, -1.15, 0.46), 0),  # under the armchair blanket
    "D16_plan_drawing": ((50, 35, 0.2), (-1.83, -1.75, 0.765), 0),     # in/on the flat file
}
DOC_TEX = {"D01_id_card": "D-01_id_card.png", "D02_graduation_photo": "D-02_graduation_photo.png",
           "D03_newspaper": "D-03a_newspaper_mother.png", "D04_burnt_record": "record.png", "D05_mirror_memo": "D-05_mirror_memo.png",
           "D10_mother_photo": "D-10_mother_photo.png", "D10_test_strips": "D-10_test_strips.png",
           "D11_process_chart": "D-11_process_chart.png", "D14_contact_sheet": "D-14_contact_sheet.png",
           "D15_third_person_note": "D-15_third_person_note.png", "D16_plan_drawing": "D-16_studio_drawing.png"}
for oid, ((w, d, h), loc, rz) in DOCS.items():
    card(oid, (w / 100, d / 100, h / 100), loc, (0, 0, math.radians(rz)), tex_mat(DOC_TEX[oid]) if oid in DOC_TEX else doc_m)

# Built here because the generated models failed twice in four-view review (2026-11-22): F06 came out stool-sized,
# P17 as an upright panel / A-frame, C06 square. Simple shapes at the planned places.
def mesh_box(name, size, loc, material, rot=(0, 0, 0)):
    return card(name, size, loc, rot, material)


olive = flat_mat("cot_canvas_olive", (0.25, 0.27, 0.15), 0.9)
alu = flat_mat("cot_frame_alu", (0.35, 0.35, 0.36), 0.4)
bag = flat_mat("sleeping_bag_green", (0.08, 0.13, 0.08), 0.8)
cx, cy = 1.25, -2.6                                        # F06 camp cot, 190 x 70 x 45, long side east-west
mesh_box("F06_cot_canvas", (1.9, 0.66, 0.03), (cx, cy, 0.42), olive)
for side in (-1, 1):
    mesh_box(f"F06_cot_rail_{side}", (1.9, 0.03, 0.03), (cx, cy + side * 0.34, 0.42), alu)
for k, dx in enumerate((-0.85, 0.0, 0.85)):                # three X-leg pairs
    for sgn in (-1, 1):
        mesh_box(f"F06_cot_leg_{k}_{sgn}", (0.025, 0.025, 0.55), (cx + dx, cy, 0.21), alu, rot=(sgn * math.radians(50), 0, 0))
mesh_box("F06_sleeping_bag", (1.5, 0.56, 0.12), (cx + 0.1, cy, 0.5), bag)
mesh_box("F06_pillow", (0.4, 0.5, 0.1), (cx - 0.72, cy, 0.5), flat_mat("pillow_grey", (0.35, 0.34, 0.32)))

wood = flat_mat("cutter_board_wood", (0.45, 0.32, 0.18), 0.8)
steel = flat_mat("cutter_blade_steel", (0.6, 0.6, 0.62), 0.3)
px, py, pz = -1.9, 2.55, 0.3                               # P17 paper cutter lying flat, 40 x 35 x 10
mesh_box("P17_cutter_board", (0.35, 0.4, 0.02), (px, py, pz + 0.01), wood)
mesh_box("P17_cutter_blade", (0.03, 0.42, 0.015), (px + 0.16, py, pz + 0.07), steel, rot=(math.radians(18), 0, 0))
mesh_box("P17_cutter_handle", (0.03, 0.03, 0.1), (px + 0.16, py + 0.2, pz + 0.14), flat_mat("cutter_handle", (0.02, 0.02, 0.02)))

mug_m = flat_mat("mug_white", (0.8, 0.79, 0.75), 0.3)    # C06 round mug, 9 x 12 x 10 incl. handle
bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=0.095, location=(2.05, 0.82, 0.75 + 0.0475), vertices=32)
bpy.context.object.name = "C06_mug"
bpy.context.object.data.materials.append(mug_m)
bpy.ops.mesh.primitive_torus_add(major_radius=0.025, minor_radius=0.006, location=(2.05, 0.82 - 0.045, 0.75 + 0.05),
                                 rotation=(0, math.radians(90), 0))
bpy.context.object.name = "C06_mug_handle"
bpy.context.object.data.materials.append(mug_m)

# P16 loupe built here: a 4 x 5 cm clear tube with a black eyepiece ring, on the light box
glass = bpy.data.materials.new("loupe_glass")
glass.use_nodes = True
gb = glass.node_tree.nodes["Principled BSDF"]
gb.inputs["Transmission Weight"].default_value, gb.inputs["Roughness"].default_value = 1.0, 0.05
bpy.ops.mesh.primitive_cylinder_add(radius=0.02, depth=0.045, location=(-1.8, 1.75, 0.9 + 0.08 + 0.0225), vertices=24)
bpy.context.object.name = "P16_loupe"
bpy.context.object.data.materials.append(glass)
bpy.ops.mesh.primitive_cylinder_add(radius=0.021, depth=0.012, location=(-1.8, 1.75, 0.9 + 0.08 + 0.051), vertices=24)
bpy.context.object.name = "P16_loupe_ring"
bpy.context.object.data.materials.append(flat_mat("loupe_ring", (0.02, 0.02, 0.02), 0.5))

# --- surfaces: procedural stand-ins for the wall / floor / ceiling textures (step 6 of the plan) ---
def surface(m, kind):
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    noise.inputs["Detail"].default_value = 8.0
    nt.links.new(geo.outputs["Position"], noise.inputs["Vector"])
    grime = nt.nodes.new("ShaderNodeMapRange")
    grime.inputs["From Min"].default_value, grime.inputs["From Max"].default_value = 0.35, 0.75
    grime.inputs["To Min"].default_value, grime.inputs["To Max"].default_value = 0.55, 1.0
    nt.links.new(noise.outputs["Fac"], grime.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    nt.links.new(grime.outputs[0], mul.inputs[7])
    nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
    if kind == "floor":  # black / off-white linoleum checker, 30 cm tiles
        chk = nt.nodes.new("ShaderNodeTexChecker")
        chk.inputs["Scale"].default_value = 1 / 0.3
        chk.inputs["Color1"].default_value = (0.5, 0.47, 0.4, 1)
        chk.inputs["Color2"].default_value = (0.025, 0.025, 0.025, 1)
        nt.links.new(geo.outputs["Position"], chk.inputs["Vector"])
        nt.links.new(chk.outputs["Color"], mul.inputs[6])
        bsdf.inputs["Roughness"].default_value = 0.55
    elif kind == "wall":  # matte black paint, peeled to grey concrete near the ceiling
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        jag = nt.nodes.new("ShaderNodeMath")
        jag.operation = "MULTIPLY_ADD"
        nt.links.new(noise.outputs["Fac"], jag.inputs[0])
        jag.inputs[1].default_value, jag.inputs[2].default_value = 0.7, -0.35
        zz = nt.nodes.new("ShaderNodeMath")
        zz.operation = "ADD"
        nt.links.new(sep.outputs["Z"], zz.inputs[0])
        nt.links.new(jag.outputs[0], zz.inputs[1])
        gt = nt.nodes.new("ShaderNodeMath")
        gt.operation = "GREATER_THAN"
        gt.inputs[1].default_value = 2.25
        nt.links.new(zz.outputs[0], gt.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs[6].default_value = (0.42, 0.41, 0.38, 1)  # faded pale grey paint
        mix.inputs[7].default_value = (0.3, 0.29, 0.26, 1)  # bare plaster where it peeled
        nt.links.new(gt.outputs[0], mix.inputs[0])
        nt.links.new(mix.outputs[2], mul.inputs[6])
        bsdf.inputs["Roughness"].default_value = 0.92
    else:  # ceiling: stained grey concrete (water leak R-03)
        mul.inputs[6].default_value = (0.45, 0.44, 0.41, 1)
        bsdf.inputs["Roughness"].default_value = 0.95


for m in bpy.data.materials:  # the board and the window tape read too bright against the black walls
    if m.name.startswith(("planning_board_cork", "gaffer_tape")) and m.use_nodes and "Principled BSDF" in m.node_tree.nodes:
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.045, 0.04, 1)
    if MASSING:  # plain shell, pale walls and ceiling: a real darkroom is black only around the enlarger
        if m.name.startswith(("wall_matte_black", "ceiling_black")) and m.use_nodes and "Principled BSDF" in m.node_tree.nodes:
            m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.45, 0.44, 0.41, 1)
        continue
    for prefix, kind in (("floor_checker", "floor"), ("wall_matte_black", "wall"), ("ceiling_black", "ceiling")):
        if m.name.startswith(prefix):
            m.use_nodes = True
            surface(m, kind)

# --- flat-card stand-ins for the documents (D) until their textures exist ---
import random
rng = random.Random(7)
paper = flat_mat("paper_white", (0.75, 0.73, 0.66))
photo_ms = [flat_mat(f"photo_{i}", (g, g * 0.97, g * 0.9)) for i, g in enumerate((0.12, 0.2, 0.3, 0.42, 0.55))]
film = flat_mat("film_strip", (0.05, 0.04, 0.03), 0.3)
xw = 2.225  # planning board face on the east wall
for r in range(4):  # D-07 surveillance photos, 5 x 4
    for c in range(5):
        card(f"D07_photo_{r}_{c}", (0.004, 0.15, 0.1), (xw, 0.35 + c * 0.32 + rng.uniform(-0.03, 0.03), 2.25 - r * 0.22 + rng.uniform(-0.02, 0.02)),
             (math.radians(rng.uniform(-4, 4)), 0, 0), tex_mat(f"surv_{(r * 5 + c) % 6}.png") if os.path.isdir(TEX_DIR) else rng.choice(photo_ms))
card("D13_timetable", (0.004, 0.21, 0.297), (xw, 2.25, 1.35), (0, 0, 0), tex_mat("timetable.png"))
card("R10_plan_today", (0.004, 0.21, 0.297), (xw, 0.45, 1.3), (0, 0, 0), tex_mat("R-10_plan_today.png"))
card("D13_street_map", (0.004, 0.42, 0.3), (xw, 1.75, 1.2), (0, 0, 0), tex_mat("D-13_street_map.png"))
card("D07_cropped", (0.004, 0.2, 0.27), (xw, 1.15, 1.25), (0, 0, 0), tex_mat("D-07_cropped.png"))
for k in range(0 if MASSING else 6):  # D-12 prints and film strips hanging from the drying lines
    x = -1.7 + k * 0.62
    sag = lambda li, xx: 2.2 + 0.03 * li - 0.28 * (1 - (2 * xx / 4.5) ** 2)  # same sag as room_shell.py (SAG)
    card(f"D12_print_{k}", (0.2, 0.004, 0.25), (x, 0.6, sag(0, x) - 0.15), (0, math.radians(rng.uniform(-3, 3)), 0), rng.choice(photo_ms))
    card(f"R09_film_{k}", (0.035, 0.002, 0.3), (x + 0.3, -0.4, sag(1, x + 0.3) - 0.17), (0, math.radians(rng.uniform(-2, 2)), 0), film)

# lights: red safelight, bulb over the chair (with a tight pool on it, as in the concept), cold leak at the window
scene = bpy.context.scene
for name, loc, col, power, size in (("light_safelight", (-2.0, 0.0, 1.8), (1.0, 0.05, 0.03), 40, 0.15),
                                     ("light_bulb", (0.0, 0.0, BULB_Z), (1.0, 0.78, 0.52), 60, 0.05),
                                     ("light_window", (2.1, -0.4, 1.9), (0.45, 0.7, 1.0), 25, 0.5)):
    ld = bpy.data.lights.new(name, "POINT" if size < 0.3 else "AREA")
    ld.color, ld.energy = col, power
    if ld.type == "AREA":
        ld.size = size
    lo_ = bpy.data.objects.new(name, ld)
    lo_.location = loc
    scene.collection.objects.link(lo_)
    if ld.type == "AREA":
        lo_.rotation_euler = (0, math.radians(90), 0)  # emit toward -x, into the room
sd = bpy.data.lights.new("light_bulb_pool", "SPOT")
sd.energy, sd.color, sd.spot_size, sd.spot_blend, sd.shadow_soft_size = 450, (1.0, 0.8, 0.55), math.radians(70), 0.7, 0.04
spot = bpy.data.objects.new("light_bulb_pool", sd)
spot.location = (0.0, 0.0, BULB_Z - 0.02)
scene.collection.objects.link(spot)

os.makedirs(out_dir, exist_ok=True)
if not MASSING:  # sink height, resting props, overlaps found in the 2026-11-22 review (assets/props/room_fixups.py)
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "room_fixups.py"), encoding="utf-8").read(),
         {"__name__": "room_fixups"})
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "room_layout.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(out_dir, "room_layout.glb"), export_format="GLB", export_lights=True)

scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.world = bpy.data.worlds.new("w")
if engine == "CYCLES":
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dev_type in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dev_type
            prefs.get_devices()
            for d in prefs.devices:
                d.use = True
            scene.cycles.device = "GPU"
            break
        except Exception:
            continue
    scene.cycles.samples = 160
    scene.cycles.use_denoising = True
    scene.world.color = (0.003, 0.003, 0.004)
    scene.view_settings.look = "AgX - High Contrast" if "AgX - High Contrast" in [l.name for l in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items] else "None"
else:
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "TEXTURE"
    scene.display.shading.show_cavity = True
    scene.world.color = (0.2, 0.2, 0.22)

cam_d = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_d)
scene.collection.objects.link(cam)
scene.camera = cam
hide_for_cutaway = [o for o in bpy.data.objects if o.name.startswith(("R03_ceiling", "R01_wall_south"))]


# a soft ceiling fill used only for the "_lit" layout-check renders, so the props can be read
fill_d = bpy.data.lights.new("check_fill", "AREA")
fill_d.size, fill_d.energy, fill_d.color = 4.0, 900, (1.0, 0.95, 0.9)
fill = bpy.data.objects.new("check_fill", fill_d)
fill.location = (0.0, 0.0, 2.6)
scene.collection.objects.link(fill)
SHOTS = []
GAME_LENS = 17.5  # Unity default camera: 60 deg vertical = about 91.5 deg horizontal at 16:9


def look(name, loc, target, lens, cutaway=False, res=(1920, 1080), bulb_only=False, roll=0.0):
    SHOTS.append((name, loc, target, lens, cutaway, res, bulb_only, roll, None))


def shoot(name, loc, target, lens, cutaway, res, bulb_only, roll, lit, st=None):
    if st is not None:
        apply_state(st)
        key = add_light("st_key", "SPOT", tuple(Vector(loc) + Vector((0.3, 0.3, 0.5))), srgb(ACT_KEY[STORY_ACT]), ACT_KEY_W[STORY_ACT] * 0.6, aim=tuple(target), spot=25, blend=0.5)
        STATE_OBJS.append(key)
    if not LIGHT_ACT:
        bpy.data.objects["light_safelight"].hide_render = bulb_only  # the concept still is the bare-bulb state
    scene.render.resolution_x, scene.render.resolution_y = res
    cut = cutaway if isinstance(cutaway, tuple) else (("R03_ceiling", "R01_wall_south") if cutaway else ())
    for o in bpy.data.objects:  # cutaway: True = ceiling + south wall, or a tuple of name prefixes to hide
        if o.name.startswith(("R03_ceiling", "R01_wall", "R06_window")):
            o.hide_render = bool(cut) and o.name.startswith(cut)
    cam.location = loc
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat("-Z", "Y")
    cam.rotation_euler = (q @ Quaternion((0, 0, 1), math.radians(roll))).to_euler()  # roll = dutch tilt
    cam_d.lens = lens
    cam_d.dof.use_dof = False
    if st is not None and st.get("dof"):  # rack focus: (focus distance m, f-stop)
        cam_d.dof.use_dof = True
        cam_d.dof.focus_distance, cam_d.dof.aperture_fstop = st["dof"]
    fill.hide_render = (not lit) or bool(LIGHT_ACT)
    tag = f"_{LIGHT_ACT}" if LIGHT_ACT else ('_lit' if lit else '')
    scene.render.filepath = os.path.join(os.path.abspath(out_dir), f"view_{name}{tag}.png")
    bpy.ops.render.render(write_still=True)


# gimmick staging (assets/concept/darkroom_stage_i2i.py): key beats of 기획_마스터 3장, rendered with --light of that act
look("stage_a0_timer_lock", (0.62, 2.5, 1.35), (0.98, 2.95, 1.27), 40)  # side along the door face
look("stage_a1_door_handle", (0.3, 1.85, 0.8), (0.9, 2.95, 0.7), 24)   # handle centred, floor gap below   # low: handle + light under the door
look("stage_a2_tray", (-1.4, 0.05, 1.5), (-1.9, -0.4, 1.08), 32)         # close on the second tray
look("stage_a3_enlarger", (-0.9, 1.7, 1.5), (-1.8, 2.3, 1.0), 28)
look("stage_a3_pull_cord", (0.9, -1.7, 0.55), (0.0, 0.0, 1.15), 24)    # low: chair under the bulb
look("stage_a4_safe", (-1.2, -2.0, 0.75), (-1.45, -2.72, 0.55), 40)     # close on the dial
# Unity PlayerCamera match (unity/Assets/Editor/BuildDarkroomScene.cs): 60 deg vertical FOV, 16:9 -> 17.5 mm
look("unity_match", (0.0, -1.6, 1.6), (0.6, 3.0, 1.0), GAME_LENS)
# room reference (assets/concept/darkroom_ref.py): the one accurate photo of the room
look("ref1_overview", (0.0, -4.4, 7.6), (0.0, 0.3, 0.0), 24, cutaway=True)
look("ref2_eye_se", (1.9, -2.7, 1.6), (-1.2, 2.2, 1.0), GAME_LENS)
# cinematic cameras (assets/concept/darkroom_cine2.py): one film technique each, on the same layout
look("cine1_worms_eye_chair", (0.15, -1.2, 0.25), (0.0, 1.5, 1.3), 18, res=(2048, 858))
look("cine2_top_down_chair", (0.25, -0.35, 2.6), (0.0, 0.15, 0.0), 14, res=(2048, 858))
look("cine3_long_lens_door", (2.0, -2.85, 1.35), (0.55, 3.0, 1.05), 50, res=(2048, 858))
look("cine4_dutch_private_corner", (-1.4, 1.6, 1.7), (1.6, -2.4, 0.6), 20, res=(2048, 858), roll=-12)
look("cine5_through_enlarger", (-1.75, 2.75, 1.35), (0.5, -1.2, 0.8), 22, res=(2048, 858))
look("cine6_silhouette_door", (-0.2, -2.0, 0.9), (0.4, 3.0, 1.2), 32, res=(2048, 858))
look("cine7_high_diagonal_safe", (1.9, 2.6, 2.4), (-1.4, -2.6, 0.4), 20, res=(2048, 858))
look("cine8_symmetry_door", (0.6, -2.85, 1.45), (0.6, 3.0, 1.25), 24, res=(2048, 858))
# per-act cameras for the in-game concept (docs/기획/기획_마스터.md 2장 zones, 6장 light): each looks at its act's zone.
# GAME_LENS matches Unity's default camera (60 degrees vertical = about 91.5 degrees horizontal at 16:9). The first
# in-game concepts used 24-28 mm (65-74 degrees), narrower than the game and so the room looked cramped.
look("act_room_overview", (0.0, -4.4, 7.6), (0.0, 0.3, 0.0), 24, cutaway=True)
look("act0_opening_door", (0.4, -1.6, 1.6), (0.6, 3.0, 1.0), GAME_LENS)
look("act1_planning_wall", (-1.6, -2.4, 1.65), (2.2, 2.4, 1.1), GAME_LENS)
look("act2_wet_side", (1.6, -2.0, 1.6), (-2.2, 1.0, 0.9), GAME_LENS)
look("act3_enlarger", (1.4, -0.6, 1.6), (-2.1, 2.6, 1.0), GAME_LENS)
look("act3_bulb_room", (2.0, -2.6, 1.65), (-1.4, 2.4, 1.0), GAME_LENS)
look("act4_safe", (0.6, 2.6, 1.6), (-0.6, -3.0, 0.8), GAME_LENS)
# in-game cameras: eye height 1.6 m, 28 mm on 36 mm = about 65 degrees horizontal, 16:9 (the structure references
# for the in-game concept art in assets/concept/darkroom_ingame.py)
look("game1_start_to_door", (-0.1, -1.0, 1.6), (0.6, 3.0, 1.0), 28)
look("game2_door_to_room", (0.55, 2.55, 1.6), (-0.4, -3.0, 0.9), 28)
look("game3_se_corner", (1.95, -2.1, 1.65), (-1.4, 2.4, 1.0), 24)
look("game4_sw_corner", (-1.0, -1.85, 1.65), (2.0, 2.6, 1.0), 24)
look("game5_planning_desk", (-0.7, 0.6, 1.6), (2.25, 1.4, 1.25), 28)
look("game6_wet_side", (0.4, -1.4, 1.6), (-2.2, 1.1, 0.95), 28)
look("concept_match", (0.3, -1.95, 1.8), (0.2, 3.0, 0.7), 13, res=(2048, 878), bulb_only=True)
look("overview_cutaway", (0.0, -5.6, 5.2), (0.0, 0.4, 0.6), 18, cutaway=True)
look("from_se_corner", (1.9, -2.7, 1.6), (-0.6, 1.2, 0.9), 16)
look("wet_side", (-0.3, -0.9, 1.6), (-2.0, 0.6, 0.9), 22)
look("planning_desk", (0.2, 0.0, 1.6), (2.1, 1.4, 1.0), 22)
look("private_corner", (-0.2, -0.6, 1.5), (1.9, -2.3, 0.6), 22)
look("door", (0.2, -1.8, 1.4), (0.5, 3.0, 1.2), 22)
# --- per-act lighting rigs (--light ACT): real lights + haze, rebuilt from the chosen concepts in
# assets/concept/darkroom_light (L10 opening, L02 act1, L05 act2, L06+L04 act3a, L07 act3b, L08 act4) and the light
# colours of 기획_마스터 6장. Writes lights only; the layout stays as planned.
LIGHT_ACT = sys.argv[sys.argv.index("--light") + 1] if "--light" in sys.argv else ""


def srgb(h):
    h = h.lstrip("#")
    return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4))


def add_light(name, kind, loc, col, power, aim=None, size=0.05, spot=None, blend=0.4):
    ld = bpy.data.lights.new(name, kind)
    ld.color, ld.energy = col, power
    if kind == "SPOT":
        ld.spot_size, ld.spot_blend = math.radians(spot or 60), blend
    if kind in ("POINT", "SPOT"):
        ld.shadow_soft_size = size
    if kind == "AREA":
        ld.size = size
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    if aim:
        o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(o)
    return o


def haze(density, col=(1, 1, 1)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 1.35))
    v = bpy.context.object
    v.name, v.scale = "rig_haze", (4.45, 5.95, 2.65)
    m = bpy.data.materials.new("rig_haze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = density
    vol.inputs["Color"].default_value = (*col, 1)
    nt.links.new(vol.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Volume"])
    v.data.materials.append(m)


if LIGHT_ACT:
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        o.hide_render = True
    scene.world.color = (0.0005, 0.0005, 0.0006)
    # the bulb mesh is emissive and opaque: no shadow from it (the point light sits inside it), glowing only
    # when the bulb is on (act3b, act4)
    for o in bpy.data.objects:
        if o.name.startswith("R08_bulb") and o.type == "MESH":
            o.visible_shadow = False
            if LIGHT_ACT not in ("act3b", "act4") and not o.name.startswith("R08_bulb_"):
                o.hide_render = True
    SAFE = (-2.12, 0.0, 1.85)          # F14 on the west wall
    BULB = (0.0, 0.0, BULB_Z)          # R-08
    ENL = (-2.0, 2.4, 1.75)            # F05 lamp head
    if LIGHT_ACT == "act0":            # L10: only tiny glows
        add_light("rig_timer", "POINT", (-2.0, 0.82, 1.05), srgb("#3CFF7A"), 0.6, size=0.03)
        add_light("rig_keypad", "POINT", (1.3, 2.9, 1.4), srgb("#3CFF7A"), 2.5, size=0.02)  # i2i: strong green panel
        add_light("rig_inuse", "POINT", (0.6, 2.85, 2.2), srgb("#FF2A1A"), 2.0, size=0.05)
        haze(0.01)
    elif LIGHT_ACT == "act1":          # L02: one red safelight cone through haze
        add_light("rig_safe", "SPOT", SAFE, srgb("#D92B2B"), 260, aim=(0.4, -0.2, 0.0), spot=75, blend=0.5)
        add_light("rig_safe_fill", "POINT", (-1.9, 0.0, 1.8), srgb("#D92B2B"), 25, size=0.15)  # i2i: red spill on ceiling/walls
        scene.world.color = tuple(0.012 * v for v in srgb("#D92B2B"))
        add_light("rig_inuse", "POINT", (0.6, 2.85, 2.2), srgb("#FF2A1A"), 8, size=0.05)  # lights the door face for the handle beat
        add_light("rig_hall_gap", "AREA", (0.6, 2.9, 0.01), srgb("#FFE8C8"), 6, aim=(0.6, 1.5, 0.0), size=0.9)  # hallway light under the door
        haze(0.035)
    elif LIGHT_ACT == "act2":          # L05: warm amber, soft
        add_light("rig_safe", "SPOT", SAFE, srgb("#E88A24"), 160, aim=(-1.6, -0.2, 0.9), spot=80, blend=0.6)
        add_light("rig_shelf_glow", "POINT", (1.7, -1.9, 1.0), srgb("#E88A24"), 6, size=0.3)
        scene.world.color = (0.006, 0.006, 0.008)  # i2i: cool shadows keep the room readable around the amber pool
        haze(0.02, (1.0, 0.85, 0.65))
    elif LIGHT_ACT == "act3a":         # L06 + L04: dim green ambience, hard white enlarger beam
        add_light("rig_green", "AREA", SAFE, srgb("#1E5B3A"), 60, aim=(0.5, 0.0, 0.0), size=0.6)
        add_light("rig_enlarger", "SPOT", (-1.85, 2.3, 1.4), srgb("#FFFFFF"), 160, aim=(-1.85, 2.25, 0.9), spot=30, blend=0.1)  # under the lamp head, onto the easel
        haze(0.04, (0.8, 1.0, 0.85))
    elif LIGHT_ACT == "act3b":         # L07: bare bulb, hard top light
        # L07 is a tight pool under the bulb; pale walls bounce a point light everywhere, so the bulb is a
        # downward spot with a weak point for the ceiling glow
        add_light("rig_bulb", "SPOT", (0, 0, BULB_Z - 0.05), srgb("#FFF4E0"), 260, aim=(0, 0, 0), spot=85, blend=0.5, size=0.03)
        add_light("rig_bulb_glow", "POINT", BULB, srgb("#FFF4E0"), 6, size=0.03)
        haze(0.02)
    elif LIGHT_ACT == "act4":          # L08: teal blade through the door gap, warm bulb dying behind
        leaf = bpy.data.objects.get("R04_door_leaf")
        if leaf:
            leaf.rotation_euler.z = math.radians(25)    # door ajar, swinging into the room (hinge on the west edge)
            if bpy.data.objects.get("R04_door_seal"):
                bpy.data.objects["R04_door_seal"].hide_render = True
        add_light("rig_dawn", "SPOT", (0.75, 2.95, 1.9), srgb("#6BA8B8"), 700, aim=(-0.3, -1.5, 0.0), spot=24, blend=0.15)  # through the door gap
        add_light("rig_bulb", "POINT", BULB, srgb("#FFF4E0"), 5, size=0.03)
        add_light("rig_dawn_fill", "AREA", (0.6, 2.8, 2.2), srgb("#6BA8B8"), 40, aim=(0, -2.0, 0.5), size=1.2)  # i2i: teal room tone
        haze(0.03, (0.85, 0.95, 1.0))

only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""
FX = "--fx" in sys.argv

# --- every beat of 기획_마스터 3장 (assets/concept/darkroom_puzzles/장면목록.md) + room endings of 5장 (--beats ACT) ---
# (id, act rig, target object name or (x, y, z), camera distance m, lens mm, height above target m)
# The camera stands on the room-centre side of its target; a readability key (act colour) lights the target.
BEATS = [
    ("A0-1_timer_lock", "act0", "P25_inner_lock_timer", 0.6, 40, 0.1),
    ("A0-2_in_use_switch", "act0", "F15_in_use_lamp", 1.2, 35, -0.4),
    ("A1-1_hook_floor", "act1", "P06_photo_frame_broken", 1.0, 28, 0.9),
    ("A1-2_planning_wall", "act1", "R10_planning_board", 2.0, 28, 0.0),
    ("A1-3_cassette_1", "act1", "P03_cassette_recorder", 0.6, 40, 0.35),
    ("A1-4_film_rewind", "act1", "P18_film_camera", 0.55, 45, 0.35),
    ("A1-5_dev_tank_key", "act1", "P12_dev_tank", 0.6, 40, 0.4),
    ("A1-6_drawer_filter_note", "act1", "F02_desk", 1.1, 32, 0.6),
    ("A1-7_door_handle", "act1", "R04_door_handle", 1.1, 24, -0.2),
    ("A1-8A_hostility", "act1", "R10_plan_today", 0.8, 35, 0.1),
    ("A1-8B_upright_frame", "act1", "P06_photo_frame_broken", 0.7, 32, 0.6),
    ("A1-8C_hide_curtain", "act1", "R07_curtain_fold_3", 0.9, 28, 0.0),
    ("A2-1_filter_swap_ink", "act2", "F14_safelight", 0.9, 32, -0.3),
    ("A2-2_dilution", "act2", "P11_graduate", 0.7, 40, 0.3),
    ("A2-3_crop_reveal", "act2", "P07_dev_tray_1", 0.7, 40, 0.5),
    ("A2-3A_burn_print", "act2", "P14_light_box", 0.7, 40, 0.4),
    ("A2-3B_hang_print", "act2", "D12_print_2", 1.0, 40, -0.2),
    ("A2-3C_sink_print", "act2", "P07_dev_tray_2", 0.6, 45, 0.5),
    ("A2-4_pinhole", "act2", "P26_diy_camera_kit", 0.5, 45, 0.25),
    ("A2-5_bellows_key", "act2", "F11_large_format_camera", 1.0, 35, 0.0),
    ("A2-6_flatfile_notices", "act2", "F10_flat_file", 1.3, 30, 0.3),
    ("A2-7_board_1", "act2", "F04_enlarger_bench", 1.0, 32, 0.7),
    ("A3-1_neg_pos", "act3a", "P14_light_box", 0.6, 40, 0.4),
    ("A3-2_aperture_focus", "act3a", "F05_enlarger", 1.0, 30, 0.0),
    ("A3-3_tape_splice", "act3a", "P24_cassette_splicer", 0.5, 45, 0.35),
    ("A3-4_backdrop_papersafe", "act3a", "F13_backdrop_roll", 1.6, 28, -0.3),
    ("A3-5_pull_cord", "act3b", "F01_chair", 1.8, 24, -0.1),
    ("A3-6A_pin_film", "act3b", "R10_plan_today", 0.7, 40, 0.1),
    ("A3-6B_project_wall", "act3b", (-0.95, 2.98, 1.45), 2.6, 24, -0.2),  # bare wall between bench and curtain
    ("A3-6C_empty_shutter", "act3b", "F16_covered_mirror", 1.0, 35, 0.0),
    ("A4-1_mirror_memo", "act4", "F16_covered_mirror", 0.7, 40, 0.0),
    ("A4-2_candle_wax", "act4", "P21_candle", 0.5, 45, 0.25),
    ("A4-3_safe_dial", "act4", "P01_safe", 0.7, 40, 0.2),
    ("A4-4_three_frames", "act4", "P14_light_box", 0.6, 40, 0.45),
    ("A4-5_door_unlocked", "act4", "R04_door_leaf", 2.2, 28, -0.4),
    ("END-B_burn_plan", "act4", "F17_bucket", 0.9, 35, 0.6),
    ("END-C_belongings_desk", "act4", "F02_desk", 1.0, 32, 0.6),
]
ACT_KEY = {"act0": "#B8FFD0", "act1": "#FF5040", "act2": "#FFB060", "act3a": "#D8F0E8", "act3b": "#FFF4E0", "act4": "#FFE0B0"}
ACT_KEY_W = {"act0": 10, "act1": 75, "act2": 80, "act3a": 35, "act3b": 30, "act4": 45}
# fixed cameras where the automatic one was blocked or dark (first review of the 37 renders)
BEAT_CAM = {
    "A1-6_drawer_filter_note": (1.05, 0.75, 1.45),   # folding chair blocked the desk
    "END-C_belongings_desk": (1.05, 0.75, 1.45),
    "A2-3C_sink_print": (-1.3, 0.4, 1.5),            # tap blocked the tray
    "A1-8C_hide_curtain": (0.5, 1.9, 1.3),
    "A2-5_bellows_key": (0.25, -1.95, 1.25),
    "A1-2_planning_wall": (0.0, 1.3, 1.6),
}
BEAT_ACT = sys.argv[sys.argv.index("--beats") + 1] if "--beats" in sys.argv else ""


def world_center(name):
    obs = [o for o in bpy.data.objects if o.name == name or o.name.startswith(name + ".")]
    if not obs:
        return None
    pts = []
    for o in obs:
        for m in [o] + list(o.children_recursive):
            if m.type == "MESH":
                pts += [m.matrix_world @ Vector(c) for c in m.bound_box]
    if not pts:
        return None
    return sum(pts, Vector()) / len(pts)


STORY_ACT = sys.argv[sys.argv.index("--story") + 1] if "--story" in sys.argv else ""
if STORY_ACT:  # full playthrough storyboard (assets/props/gameplay_shots.py), one act rig per run
    from gameplay_shots import SHOTS as STORY
    bpy.context.view_layer.update()
    SHOTS.clear()
    glow = lambda name, rgb, k: (lambda m: (m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].__setattr__("default_value", (*rgb, 1)),
                                            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].__setattr__("default_value", k), m)[2])(flat_mat(name, rgb))
    # stair blockout beyond the north door for the endings
    stair_m = flat_mat("stair_concrete", (0.3, 0.29, 0.27))
    for k in range(10):
        card(f"story_stair_{k}", (1.0, 0.28, 0.18), (0.6, 3.35 + k * 0.28, 0.09 + k * 0.18), (0, 0, 0), stair_m)
    for side in (-1, 1):
        card(f"story_stairwall_{side}", (0.1, 3.2, 3.6), (0.6 + side * 0.55, 4.6, 1.8), (0, 0, 0), stair_m)
    card("story_landing_door", (0.9, 0.05, 2.0), (0.6, 6.15, 2.8), (0, 0, 0), flat_mat("upstairs_door", (0.35, 0.25, 0.16)))
    stair_light = add_light("story_stair_light", "AREA", (0.6, 4.8, 4.4), srgb("#B8C8D8"), 250, aim=(0.6, 4.2, 0.0), size=1.2)
    base_objs = set(bpy.data.objects)
    # readable fill: the generated frames keep a soft ambient in the act colour; without it the Blender shots read
    # black around the beam. A large weak area light at the ceiling, act-coloured.
    FILL_W = {"act0": 6, "act1": 45, "act2": 45, "act3a": 35, "act3b": 0, "act4": 40}
    if FILL_W[STORY_ACT]:
        add_light("story_fill", "AREA", (0.0, 0.0, 2.6), srgb(ACT_KEY[STORY_ACT]), FILL_W[STORY_ACT], aim=(0, 0, 0), size=4.0)
    for sid, title, act, (loc, tgt, lens), st, text in STORY:
        if act != STORY_ACT:
            continue
        SHOTS.append((f"story_{sid}", loc, tgt, lens, False, (1920, 1080), False, 0.0, st))
    STATE_OBJS = []
    PARTS_DIR = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "parts_split")
    SPLIT = {}

    def swap_split(oid):
        """Replace a placed prop by its split version (assets/props/split_parts.py) at the same transform."""
        root = bpy.data.objects.get(oid)
        path = os.path.join(PARTS_DIR, oid + ".glb")
        if root is None or not os.path.exists(path):
            return None
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        new = [o for o in bpy.data.objects if o not in before]
        holder = bpy.data.objects.new(oid + "_split", None)
        bpy.context.scene.collection.objects.link(holder)
        for o in new:
            o.rotation_mode = "XYZ"
            if o.parent is None:
                o.parent = holder
        # the split GLB is in the original normalised frame: reuse the placed root's child offset, scale, turn, place
        child = next(c for c in root.children)
        for o in new:
            if o.parent is holder:
                o.location += child.location
        holder.matrix_world = root.matrix_world.copy()
        for c in root.children_recursive:
            c.hide_render = True
        part = next(o for o in new if o.type == "MESH" and not o.name.endswith("_body"))
        return part

    for oid in ("P01_safe", "F02_desk"):
        SPLIT[oid] = swap_split(oid)

    def apply_state(st):
        for o in STATE_OBJS:
            bpy.data.objects.remove(o, do_unlink=True)
        STATE_OBJS.clear()
        leaf = bpy.data.objects.get("R04_door_leaf")
        if leaf:
            leaf.rotation_euler.z = math.radians(st.get("door", 25 if STORY_ACT == "act4" else 0))
        seal = bpy.data.objects.get("R04_door_seal")  # room_shell.py builds the seal as a full door-size plate
        if seal:
            seal.hide_render = st.get("door", 25 if STORY_ACT == "act4" else 0) > 5
        def add(o):
            STATE_OBJS.append(o)
            return o
        fr = bpy.data.objects.get("P06_photo_frame_broken")
        if fr is not None:
            if not hasattr(apply_state, "fr0"):
                apply_state.fr0 = (fr.location.copy(), fr.rotation_euler.copy())
            fr.location, fr.rotation_euler = apply_state.fr0[0].copy(), apply_state.fr0[1].copy()
            if st.get("frame_up"):  # B choice: the frame stood up against the wall by the door
                fr.rotation_euler.x = 0.0
                fr.location = (0.3, 2.9, fr.location.z + 0.18)
        # door open: the light comes from the stairwell outside, not from a spot inside the room's haze
        dawn = bpy.data.objects.get("rig_dawn")
        if dawn is not None:
            if not hasattr(apply_state, "dawn0"):
                apply_state.dawn0 = (dawn.location.copy(), dawn.rotation_euler.copy())
            if st.get("door", 0) > 30:
                dawn.location = (0.6, 3.6, 1.8)
                dawn.rotation_euler = (Vector((0.3, 0.5, 0.0)) - dawn.location).to_track_quat("-Z", "Y").to_euler()
            else:
                dawn.location, dawn.rotation_euler = apply_state.dawn0[0].copy(), apply_state.dawn0[1].copy()
        if st.get("door", 0) > 30 and STORY_ACT == "act0":
            add(add_light("st_hall_wedge", "SPOT", (0.6, 3.5, 1.6), srgb("#FFE8C8"), 250, aim=(0.3, 1.0, 0.0), spot=35, blend=0.3))  # below the lintel
        if st.get("hall"):
            add(add_light("st_hall", "AREA", (0.6, 2.95, 0.03), srgb("#FFE8C8"), 60, aim=(0.6, 1.8, 0.0), size=0.9))
            add(add_light("st_handle", "SPOT", (0.35, 2.15, 1.45), srgb("#FF4030"), 70, aim=(0.95, 2.92, 1.0), spot=20, blend=0.4))
        if st.get("key"):  # extra readability key: (pos, target, watts)
            pos, tgt, wt = st["key"]
            add(add_light("st_extra_key", "SPOT", pos, srgb(ACT_KEY[STORY_ACT]), wt, aim=tgt, spot=28, blend=0.5))
        if st.get("curtain_key"):
            add(add_light("st_curtain", "SPOT", (0.9, 2.0, 1.8), srgb("#FF4030"), 60, aim=(-0.25, 2.85, 1.0), spot=30, blend=0.5))
        dr = SPLIT.get("F02_desk")
        if dr is not None:
            if not hasattr(apply_state, "dr0"):
                apply_state.dr0 = dr.location.copy()
            dr.location = apply_state.dr0.copy()
            if st.get("drawer"):
                dr.location.y -= 0.45  # local -Y = out of the desk front (normalised units)
        sd = SPLIT.get("P01_safe")
        if sd is not None:
            sd.rotation_euler.z = math.radians(-100) if st.get("safe_open") else 0.0
        if st.get("drawer"):
            add(card("st_filter_a", (0.2, 0.2, 0.01), (1.55, 1.0, 0.69), (0, 0, 0), glow("filter_amber", (0.9, 0.5, 0.1), 0.5)))
            add(card("st_filter_g", (0.2, 0.2, 0.01), (1.6, 1.22, 0.69), (0, 0, 0), glow("filter_green", (0.1, 0.4, 0.2), 0.3)))
        if st.get("hang"):
            add(card("st_hung_print", (0.25, 0.004, 0.19), (-0.6, 0.6, 1.95), (0, 0, 0), tex_mat("print_reveal.png")))
        if st.get("print"):    # the print surfacing in the second tray
            add(card("st_tray_print", (0.24, 0.18, 0.002), (-1.9, -0.4, 1.1), (0, 0, math.radians(90)), tex_mat("print_reveal.png", 0.8)))
        if st.get("ink"):      # contact sheet with red circles under amber light
            add(card("st_contact", (0.25, 0.2, 0.002), (-1.68, 1.45, 0.935), (0, 0, math.radians(90)), tex_mat("contact_ink.png", 0.4)))
        if st.get("knife"):    # act 1 choice A: utility knife in the plan sheet
            add(card("st_knife_blade", (0.004, 0.02, 0.09), (2.215, 0.5, 1.34), (math.radians(40), 0, 0), flat_mat("blade", (0.7, 0.7, 0.72), 0.2)))
            add(card("st_knife_body", (0.02, 0.025, 0.12), (2.19, 0.43, 1.25), (math.radians(40), 0, 0), flat_mat("knife_yellow", (0.8, 0.6, 0.05))))
        if st.get("film"):     # act 3 choice A: torn film strips pinned over the plan
            add(card("st_torn_film", (0.004, 0.2, 0.28), (2.215, 0.5, 1.32), (0, 0, 0), tex_mat("torn_film.png")))
        if st.get("frames"):   # act 4: the uncut three-frame negative on the light box
            add(card("st_three_frames", (0.3, 0.1, 0.002), (-1.8, 1.75, 0.995), (0, 0, math.radians(90)), tex_mat("three_frames.png", 1.0)))
        if st.get("proj"):
            add(card("st_projection", (0.9, 0.004, 0.6), (-0.95, 2.97, 1.45), (0, 0, 0), tex_mat("family.png", 2.5)))
        if st.get("enl"):
            add(card("st_easel_image", (0.3, 0.24, 0.002), (-1.85, 2.3, 0.985), (0, 0, 0), glow("easel_image", (0.9, 0.9, 0.88), 1.5)))
        if st.get("burnt"):
            add(card("st_burnt", (0.24, 0.18, 0.003), (-1.8, 1.75, 0.99), (0, 0, 0), flat_mat("burnt_print", (0.02, 0.02, 0.02))))
        if st.get("mirror_off"):
            mm = flat_mat("scratched_mirror", (0.55, 0.57, 0.6), 0.12)
            mm.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
            add(card("st_mirror_glass", (0.01, 0.44, 0.62), (2.185, -1.95, 1.5), (0, 0, 0), mm))
        if st.get("ending") == "A" and STORY_ACT == "act4" and not st.get("door"):  # the news page on the floor
            add(card("st_newspaper", (0.55, 0.4, 0.003), (0.3, 0.9, 0.002), (0, 0, math.radians(12)), tex_mat("newspaper.png")))
            add(add_light("st_news_key", "SPOT", (0.4, 0.4, 1.8), srgb("#D8E8F0"), 60, aim=(0.3, 0.9, 0.0), spot=25, blend=0.5))
        if st.get("ending") == "B" and not st.get("door"):  # the fire in the bucket
            add(add_light("st_fire", "POINT", (1.0, -1.85, 0.35), srgb("#FF8A30"), 25, size=0.08))
        if st.get("safe_open"):
            add(add_light("st_safe_key", "SPOT", (-0.9, -2.2, 1.3), srgb("#FFE0B0"), 60, aim=(-1.45, -2.6, 0.55), spot=25, blend=0.5))
            # hollow look: a dark recessed liner box just inside the door opening, lit by a small warm point
            add(card("st_safe_liner_back", (0.22, 0.01, 0.18), (-1.45, -2.66, 0.55), (0, 0, 0), flat_mat("safe_inside", (0.02, 0.018, 0.016))))
            for sx in (-1, 1):
                add(card(f"st_safe_liner_side{sx}", (0.01, 0.12, 0.18), (-1.45 + sx * 0.11, -2.6, 0.55), (0, 0, 0), flat_mat("safe_inside", (0.02, 0.018, 0.016))))
            add(card("st_safe_liner_floor", (0.22, 0.12, 0.01), (-1.45, -2.6, 0.46), (0, 0, 0), flat_mat("safe_inside", (0.02, 0.018, 0.016))))
            add(card("st_envelope", (0.15, 0.1, 0.01), (-1.45, -2.62, 0.47), (0, 0, 0), flat_mat("envelope_black", (0.03, 0.03, 0.03))))
            add(add_light("st_safe_inside", "POINT", (-1.45, -2.58, 0.6), srgb("#FFE0B0"), 2, size=0.03))
        if st.get("cards"):
            add(card("st_board", (0.34, 0.5, 0.01), (-1.75, 2.45, 1.02), (0, 0, 0), flat_mat("contact_board", (0.12, 0.11, 0.1))))
            for n in range(st["cards"] * 4):
                CARD_TEX = ["D-07_surv_1.png", "D-02_graduation_photo.png", "D-04_burnt_record.png", "D-10_mother_photo.png",
                            "D-07_cropped.png", "corridor_handle.png", "kitchen_table.png", "D-03a_newspaper_mother.png",
                            "family.png", "D-08_cassette_label_3.png", "frame3_street.png", "D-15_third_person_note.png"]
                add(card(f"st_card_{n}", (0.09, 0.065, 0.003), (-1.86 + (n % 3) * 0.11, 2.27 + (n // 3) * 0.09, 1.028), (0, 0, 0),
                         tex_mat(CARD_TEX[n % len(CARD_TEX)], 0.15)))
        if st.get("bulb") and STORY_ACT != "act3b":
            add(add_light("st_bulb", "POINT", (0, 0, BULB_Z), srgb("#FFF4E0"), 40, size=0.03))
        sl = bpy.data.objects.get("rig_safe") or bpy.data.objects.get("rig_green")
        # key light on the shot's target so the subject reads (puzzle readability rule)
        return

if BEAT_ACT:
    bpy.context.view_layer.update()
    SHOTS.clear()
    for bid, act, tgt, dist, lens, up in BEATS:
        if act != BEAT_ACT:
            continue
        t = Vector(tgt) if isinstance(tgt, tuple) else world_center(tgt)
        if t is None:
            print("beat target missing", bid, tgt)
            continue
        d = Vector((-t.x, -t.y, 0))
        d = d.normalized() if d.length > 1e-3 else Vector((0, -1, 0))
        loc = t + d * dist
        loc.z = max(t.z + up, 0.3)
        if bid in BEAT_CAM:
            loc = Vector(BEAT_CAM[bid])
            d = Vector((loc.x - t.x, loc.y - t.y, 0)).normalized()
        if bid == "A3-6B_project_wall":  # the projected family photo glowing on the wall
            pm = bpy.data.materials.new("projection_glow")
            pm.use_nodes = True
            em = pm.node_tree.nodes["Principled BSDF"]
            em.inputs["Emission Color"].default_value, em.inputs["Emission Strength"].default_value = (1, 0.97, 0.9, 1), 3.0
            card("beat_projection", (0.9, 0.004, 0.6), (t.x, t.y - 0.01, t.z), (0, 0, 0), pm)
        side = Vector((-d.y, d.x, 0)) * 0.35
        add_light(f"key_{bid}", "SPOT", tuple(loc + side + Vector((0, 0, 0.45))), srgb(ACT_KEY[act]), ACT_KEY_W[act],
                  aim=tuple(t), spot=22, blend=0.45)
        look(f"beat_{bid}", tuple(loc), tuple(t), lens)
# Stage accents (2026-11-22): in the concept frames the subject of each beat catches the light and the rest falls
# to black; in the first Blender pass the subject sat in the dark. Motivated by the act's own sources.
# Stage accents (2026-11-22). Rule for every puzzle beat: the object the player has to read or operate is the
# brightest thing in frame (a "readability key" from a motivated source), the rest may stay dark. A puzzle that is
# only readable after i2i is not readable in the game.
if LIGHT_ACT and only.startswith("stage_"):
    if only.startswith("stage_a0"):   # timer lock: keypad glow rakes across the lock box and dial
        add_light("acc_keypad_rake", "SPOT", (1.25, 2.85, 1.3), srgb("#3CFF7A"), 14, aim=(0.95, 2.93, 1.27), spot=40, blend=0.5)
        add_light("acc_lock_key", "SPOT", (0.75, 2.6, 1.5), srgb("#B8FFD0"), 8, aim=(0.95, 2.93, 1.27), spot=18, blend=0.4)
    if only.startswith("stage_a1"):   # door handle: hallway light under the door + red key on handle and lock
        add_light("acc_hall_floor", "AREA", (0.6, 2.95, 0.03), srgb("#FFE8C8"), 60, aim=(0.6, 1.8, 0.0), size=0.9)
        add_light("acc_handle_red", "SPOT", (0.35, 2.15, 1.45), srgb("#FF4030"), 70, aim=(0.95, 2.92, 1.0), spot=20, blend=0.4)
        add_light("acc_handle_spec", "SPOT", (1.3, 2.4, 1.05), srgb("#FFD0C0"), 20, aim=(0.955, 2.92, 1.0), spot=12, blend=0.3)  # glint on the lever
    if only.startswith("stage_a2"):   # tray: amber pool on the second tray and the surfacing print
        bpy.data.objects["rig_safe"].hide_render = True
        add_light("acc_tray", "SPOT", (-2.05, -0.4, 1.8), srgb("#E88A24"), 60, aim=(-1.9, -0.4, 1.1), spot=30, blend=0.6)
        card("acc_print_in_tray", (0.24, 0.18, 0.002), (-1.9, -0.4, 1.105), (0, 0, math.radians(8)), flat_mat("print_surfacing", (0.55, 0.5, 0.45), 0.2))
    if only.startswith("stage_a3_enl"):  # enlarger: projected image on the easel + cold rim on the column and lens
        add_light("acc_green_fill", "POINT", (-1.2, 1.6, 1.8), srgb("#1E5B3A"), 10, size=0.3)
        proj = flat_mat("projected_print", (0.85, 0.85, 0.82), 0.4)
        card("acc_projected_image", (0.3, 0.24, 0.002), (-1.85, 2.3, 0.985), (0, 0, 0), proj)  # on top of the easel blades
        add_light("acc_enlarger_rim", "SPOT", (-1.1, 1.9, 1.9), srgb("#D8F0E8"), 25, aim=(-1.95, 2.4, 1.45), spot=25, blend=0.5)
    if only.startswith("stage_a4"):   # safe: warm key on the dial, teal rim on the body
        add_light("acc_safe_key", "SPOT", (-0.9, -2.2, 1.3), srgb("#FFE0B0"), 70, aim=(-1.45, -2.6, 0.55), spot=22, blend=0.4)
        add_light("acc_safe_rim", "SPOT", (-2.1, -2.2, 1.0), srgb("#6BA8B8"), 40, aim=(-1.45, -2.72, 0.55), spot=35, blend=0.5)
if FX:  # camera-move techniques (assets/concept/연출_기법.md): each move rendered as start / middle / end frames
    out_shots = []
    for sh in SHOTS:
        st = sh[8] or {}
        fx = st.get("fx")
        if not fx:
            continue
        name, loc, tgt, lens = sh[0], Vector(sh[1]), Vector(sh[2]), sh[3]
        for k, t in enumerate((0.0, 0.5, 1.0)):
            s2 = dict(st)
            if fx[0] == "dolly_zoom":    # vertigo: move toward the target while widening, the subject keeps its size
                f = 1.0 + (fx[1] - 1.0) * t
                l2 = tgt - (tgt - loc).normalized() * ((tgt - loc).length / f)
                out_shots.append((f"{name}_dollyzoom{k}", tuple(l2), tuple(tgt), lens / f, False, sh[5], False, sh[7], s2))
            elif fx[0] == "rack_focus":  # focus pulls from near (fx[1]) to far (fx[2]) at f-stop fx[3]
                s2["dof"] = (fx[1] + (fx[2] - fx[1]) * t, fx[3])
                out_shots.append((f"{name}_rack{k}", sh[1], sh[2], lens, False, sh[5], False, sh[7], s2))
            elif fx[0] == "push_in":     # slow push toward the target
                l2 = loc + (tgt - loc) * fx[1] * t
                out_shots.append((f"{name}_push{k}", tuple(l2), sh[2], lens, False, sh[5], False, sh[7], s2))
            elif fx[0] == "dutch":       # the frame slowly tilts to fx[1] degrees
                out_shots.append((f"{name}_dutch{k}", sh[1], sh[2], lens, False, sh[5], False, fx[1] * t, s2))
            elif fx[0] == "tilt_reveal":  # camera tilts from fx[1] (e.g. the floor) up to the subject
                t0 = Vector(fx[1])
                out_shots.append((f"{name}_tilt{k}", sh[1], tuple(t0 + (tgt - t0) * t), lens, False, sh[5], False, sh[7], s2))
    SHOTS[:] = out_shots
for lit in ((False,) if LIGHT_ACT else (False, True)):
    for shot in SHOTS:
        if only and not shot[0].startswith(only):
            continue
        shoot(*shot[:8], lit, shot[8])
print("missing:", missing)
print("done", out_dir)
