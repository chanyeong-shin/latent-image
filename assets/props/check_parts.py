"""Render each split prop closed and opened, to check the cut and the pivot. usage: python check_parts.py <dir> <out.png>"""
import math
import os
import sys

import bpy
from mathutils import Vector

d, out = sys.argv[1:3]
OPEN = {"door": ("rot", 2, math.radians(-100)), "drawer_top": ("move", 1, -0.35), "cassette_door": ("rot", 0, math.radians(-45))}
files = sorted(f for f in os.listdir(d) if f.endswith(".glb"))
tiles = []
for fn in files:
    for state in ("closed", "open"):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=os.path.join(d, fn))
        for o in bpy.data.objects:
            o.rotation_mode = "XYZ"
        meshes = [o for o in bpy.data.objects if o.type == "MESH"]
        part = next(o for o in meshes if not o.name.endswith("_body"))
        kind = next(k for k in OPEN if part.name.endswith(k))
        pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        size = max(hi - lo)
        if state == "open":
            how, ax, v = OPEN[kind]
            if how == "rot":
                r = list(part.rotation_euler); r[ax] += v; part.rotation_euler = r
            else:
                part.location[ax] += v * size
        for o in meshes:
            if o is part:
                m = bpy.data.materials.new("hl")
                m.diffuse_color = (1.0, 0.45, 0.1, 1)
        sc = bpy.context.scene
        sc.render.engine = "BLENDER_WORKBENCH"
        sc.display.shading.light = "STUDIO"
        sc.display.shading.color_type = "TEXTURE"
        sc.display.shading.show_cavity = True
        sc.render.resolution_x = sc.render.resolution_y = 600
        sc.world = bpy.data.worlds.new("w")
        sc.world.color = (0.25, 0.25, 0.27)
        cd = bpy.data.cameras.new("c"); cd.lens = 50
        cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
        ctr = (lo + hi) / 2
        cam.location = ctr + Vector((0.9, -1.4, 0.8)) * size * 1.6
        cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(os.path.dirname(out), f"_{fn[:-4]}_{state}.png")
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        tiles.append(p)
print("rendered", len(tiles))
