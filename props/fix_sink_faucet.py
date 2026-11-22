"""Fix the generated sink counter (F03): the model has its faucet on the FRONT edge (the side that faces the room),
spout pointing back over the basin. A darkroom sink has the faucet on the back edge against the wall.
Turns only the faucet vertices 180 deg about the counter's vertical centre axis: front edge -> back edge, spout over
the basin facing the room. (2026-11-22, user report from the Unity play view.)

usage: python fix_sink_faucet.py <F03_sink_counter.glb in> <out.glb>
"""
import math
import sys

import bpy  # before bmesh: the bpy wheel puts bmesh on the path
import bmesh
from mathutils import Matrix, Vector

src, dst = sys.argv[1:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)])
hi = Vector([max(p[i] for p in pts) for i in range(3)])
ctr = (lo + hi) / 2
height = hi.z - lo.z
# measured on this model: counter top at 74% of the height, faucet only above it, near x = 0 on the -y (front) half
top = lo.z + 0.748 * height
moved = 0
for o in meshes:
    mw, mwi = o.matrix_world, o.matrix_world.inverted()
    turn = mwi @ Matrix.Translation(Vector((ctr.x, ctr.y, 0))) @ Matrix.Rotation(math.pi, 4, "Z") \
        @ Matrix.Translation(Vector((-ctr.x, -ctr.y, 0))) @ mw
    bm = bmesh.new()
    bm.from_mesh(o.data)
    fau = set()
    for v in bm.verts:
        p = mw @ v.co
        if p.z > top and abs(p.x - ctr.x) < 0.1 and p.y < ctr.y - 0.09:
            v.co = turn @ v.co
            fau.add(v.index)
    moved += len(fau)
    # faces and edges that joined the faucet to the counter now stretch across the basin: remove them
    mixed = [f for f in bm.faces if 0 < sum(v.index in fau for v in f.verts) < len(f.verts)]
    bmesh.ops.delete(bm, geom=mixed, context="FACES_ONLY")
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_edges], context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
print("faucet vertices moved:", moved)
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB")
