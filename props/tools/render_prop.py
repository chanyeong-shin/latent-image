"""Render a prop GLB for checking: the four Pixal3D rig views (flat texture, to compare with the source views) and
a lit three-quarter beauty view. Run with a Python that has bpy (3d/data/extensions/unimate-local/venv).

usage: python render_prop.py <glb> <out_prefix> [--size N]
Writes <out_prefix>_front/left/back/right.png (flat) and <out_prefix>_beauty.png (studio light, 3/4 from above).
"""
import argparse
import math
import sys

import bpy
from mathutils import Vector

p = argparse.ArgumentParser()
p.add_argument("glb")
p.add_argument("out")
p.add_argument("--size", type=int, default=768)
a = p.parse_args(sys.argv[1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a.glb)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
hi = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
centre, extent = (lo + hi) / 2, max(hi - lo)

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.color_type = "TEXTURE"
scene.world = bpy.data.worlds.new("w")
scene.render.resolution_x = scene.render.resolution_y = a.size
scene.render.image_settings.file_format = "PNG"
cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam


def shoot(path, az, el, scale):
    r, e = math.radians(az), math.radians(el)
    d = 4 * extent
    cam.location = centre + Vector((d * math.sin(r) * math.cos(e), -d * math.cos(r) * math.cos(e), d * math.sin(e)))
    cam.rotation_euler = (math.radians(90) - e, 0, r)
    cam_data.ortho_scale = scale
    cam_data.clip_end = 10 * d
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


scene.display.shading.light = "FLAT"
scene.world.color = (0, 0, 0)
for name, az in (("front", 0), ("left", 90), ("back", 180), ("right", 270)):
    shoot(f"{a.out}_{name}.png", az, 0, extent * 1.15)
scene.display.shading.light = "STUDIO"
scene.display.shading.studio_light = "outdoor.sl" if "outdoor.sl" in [s.name for s in bpy.context.preferences.studio_lights] else scene.display.shading.studio_light
scene.display.shading.show_cavity = True
scene.display.shading.show_shadows = True
scene.world.color = (0.16, 0.16, 0.17)
shoot(f"{a.out}_beauty.png", -35, 22, extent * 1.35)
print("rendered", a.out)
