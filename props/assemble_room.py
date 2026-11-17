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
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from objects import OBJECTS  # noqa: E402

shell, props_dir, out_dir = sys.argv[1:4]
engine = sys.argv[sys.argv.index("--engine") + 1] if "--engine" in sys.argv else "CYCLES"
SIZE = {o["id"]: o["size"] for o in OBJECTS}
N, E, S, Wd = 180, 90, 0, -90  # facing: the direction the object's front points (room: +x east, +y north)

# id: [(x, y, base z, facing, extra rotation about x in degrees for things laid flat), ...]
LAYOUT = {
    "F01_chair": [(0.0, 0.3, 0, N, 0)],
    "F02_desk": [(1.93, 1.3, 0, Wd, 0)],
    "F18_folding_chair": [(1.35, 1.25, 0, E, 0)],
    "F03_sink_counter": [(-1.88, 0.0, 0, E, 0)],
    "F04_enlarger_bench": [(-1.9, 2.2, 0, E, 0)],
    "F05_enlarger": [(-2.0, 2.4, 0.9, E, 0)],
    "F14_safelight": [(-2.17, 0.0, 1.85, E, 0)],
    "F15_in_use_lamp": [(0.6, 2.93, 2.2, S, 0)],
    "F06_camp_cot": [(0.85, -2.58, 0, N, 0)],
    "F07_armchair": [(1.75, -1.3, 0, Wd, 0)],
    "F08_low_shelf": [(2.08, -1.95, 0, Wd, 0)],
    "F16_covered_mirror": [(2.2, -1.95, 1.15, Wd, 0)],
    "F17_bucket": [(1.45, -2.0, 0, Wd, 0)],
    "F09_crate": [(-1.05, 2.7, 0, S, 0)],
    "F10_flat_file": [(-1.83, -1.6, 0, E, 0)],
    "F11_large_format_camera": [(-0.95, -2.45, 0, N, 0)],
    "F12_studio_light": [(-0.2, -2.45, 0, N, 0)],
    "F13_backdrop_roll": [(-2.05, -2.75, 0, N, 0)],
    "P01_safe": [(-1.05, 2.7, 0.4, S, 0)],
    "P03_cassette_recorder": [(1.95, 1.0, 0.75, Wd, 0)],
    "P02_cassette": [(2.02, 1.45, 0.75, Wd, -90), (2.02, 1.53, 0.75, Wd, -90), (1.98, 1.62, 0.75, Wd, -90)],
    "P18_film_camera": [(1.85, 1.25, 0.75, Wd, 0)],
    "P20_notebook": [(1.95, 0.82, 0.75, Wd, -90)],
    "P04_key": [(1.8, 1.65, 0.75, Wd, -90)],
    "C06_mug": [(1.85, 1.8, 0.75, Wd, 0)],
    "C07_ashtray": [(2.05, 1.85, 0.75, Wd, 0)],
    "P07_dev_tray": [(-1.9, y, 0.9, E, 0) for y in (-0.8, -0.4, 0.0, 0.4)],
    "P09_timer": [(-2.05, 0.82, 0.9, E, 0)],
    "P11_graduate": [(-1.66, 0.82, 0.9, E, 0)],
    "P10_tongs": [(-1.62, y, 0.9, E, -90) for y in (-0.6, -0.2, 0.2)],
    "P08_chem_bottle": [(-2.05, y, 0.3, E, 0) for y in (-0.75, -0.6, -0.45, -0.3)],
    "C04_chem_jug": [(-1.9, 0.55, 0, E, 0)],
    "P14_light_box": [(-1.8, 1.82, 0.9, E, 0)],
    "P16_loupe": [(-1.8, 1.82, 0.98, E, 0)],
    "P15_easel": [(-1.85, 2.4, 0.9, E, 0)],
    "P13_paper_safe": [(-2.08, 1.72, 0.9, E, 0)],
    "P22_negative_sleeves": [(-2.15, 2.85, 0.9, E, 0)],
    "P12_dev_tank": [(-1.75, 2.85, 0.9, E, 0)],
    "P17_paper_cutter": [(-1.15, 0.0, 0, E, 0)],  # parked on the floor near the sink until a place is chosen
    "C05_paper_box": [(-1.9, 2.2, 0.02, E, 0)],
    "P06_photo_frame": [(2.08, -1.95, 0.6, Wd, 0)],
    "P19_pill_bottle": [(2.1, -1.75, 0.6, Wd, 0)],
    "P21_candle": [(2.1, -2.17, 0.6, Wd, 0)],
    "P05_lighter": [(1.3, -1.85, 0, Wd, -90)],
    "C02_noodle_cup": [(0.1, -1.95, 0, N, 0)],
    "C03_water_bottle": [(0.28, -2.02, 0, N, 0)],
    "C08_burner": [(0.45, -1.75, 0, N, 0)],
    "C01_box_closed": [(-0.35, -2.75, 0, N, 0)],
}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=shell)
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


for oid, places in LAYOUT.items():
    if not os.path.exists(os.path.join(props_dir, f"{oid}.glb")):
        missing.append(oid)
        continue
    for i, (x, y, z, facing, tilt) in enumerate(places):
        root, new, lo, hi = import_prop(oid)
        s = max(SIZE[oid]) / 100 / max(hi - lo)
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

# lights: red safelight, bulb over the chair, cold leak at the window
scene = bpy.context.scene
for name, loc, col, power, size in (("light_safelight", (-2.0, 0.0, 1.8), (1.0, 0.05, 0.03), 60, 0.15),
                                     ("light_bulb", (0.0, 0.0, 1.62), (1.0, 0.72, 0.45), 45, 0.05),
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

os.makedirs(out_dir, exist_ok=True)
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


def look(name, loc, target, lens, cutaway=False):
    SHOTS.append((name, loc, target, lens, cutaway))


def shoot(name, loc, target, lens, cutaway, lit):
    for o in hide_for_cutaway:
        o.hide_render = cutaway
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam_d.lens = lens
    fill.hide_render = not lit
    scene.render.filepath = os.path.join(os.path.abspath(out_dir), f"view_{name}{'_lit' if lit else ''}.png")
    bpy.ops.render.render(write_still=True)


look("overview_cutaway", (0.0, -5.6, 5.2), (0.0, 0.4, 0.6), 18, cutaway=True)
look("from_se_corner", (1.9, -2.7, 1.6), (-0.6, 1.2, 0.9), 16)
look("wet_side", (-0.3, -0.9, 1.6), (-2.0, 0.6, 0.9), 22)
look("planning_desk", (0.2, 0.0, 1.6), (2.1, 1.4, 1.0), 22)
look("private_corner", (-0.2, -0.6, 1.5), (1.9, -2.3, 0.6), 22)
look("door", (0.2, -1.8, 1.4), (0.5, 3.0, 1.2), 22)
for lit in (False, True):
    for shot in SHOTS:
        shoot(*shot, lit)
print("missing:", missing)
print("done", out_dir)
