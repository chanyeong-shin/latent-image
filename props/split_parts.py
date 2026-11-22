"""Split the moving parts out of generated props (방_제작_계획 4단계, 2026-11-22).
The generated meshes are one piece; a moving part is cut off with a box (bisect by plane, keep the inside), the cut
is filled, and the rest of the body stays. Each output GLB holds the body and the part as separate objects, with the
part's origin on its hinge / slide axis so Unity can rotate or slide it.

Cut boxes are in the prop's own normalised frame after import (front = -Y, up = +Z), measured from its bounds.

usage: python split_parts.py <props dir with ID.glb> <out dir>
"""
import os
import sys

import bpy
import bmesh  # available once bpy is imported
from mathutils import Vector

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)

# id: (part name, box in fractions of the bounds (x0,x1, y0,y1, z0,z1), pivot in fractions (x,y,z), motion note)
PARTS = {
    "P01_safe": ("door", (0.08, 0.86, 0.0, 0.16, 0.06, 0.94), (0.08, 0.08, 0.5), "hinge on the left edge, rotate -Z up to 110 deg"),
    "F02_desk": ("drawer_top", (0.665, 0.955, 0.0, 0.8, 0.705, 0.86), (0.81, 0.0, 0.78), "slide along -Y up to 0.35 m"),
    "P03_cassette_recorder": ("cassette_door", (0.6, 0.92, 0.0, 0.14, 0.2, 0.7), (0.76, 0.05, 0.2), "hinge on the bottom edge, rotate +X up to 45 deg"),
    "F10_flat_file": ("drawer_top", (0.05, 0.95, 0.0, 0.95, 0.62, 0.78), (0.5, 0.0, 0.7), "slide along -Y up to 0.5 m"),
}


def bounds(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))


def keep_box(obj, lo, hi, inside):
    """Bisect obj by the 6 planes of the box and keep the inside (inside=True) or delete the inside (False)."""
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    mw = obj.matrix_world
    inv = mw.inverted()
    planes = [((lo.x, 0, 0), (1, 0, 0)), ((hi.x, 0, 0), (-1, 0, 0)), ((0, lo.y, 0), (0, 1, 0)),
              ((0, hi.y, 0), (0, -1, 0)), ((0, 0, lo.z), (0, 0, 1)), ((0, 0, hi.z), (0, 0, -1))]
    for co, no in planes:
        co_l = inv @ Vector(co)
        no_l = (inv.to_3x3().transposed().inverted() @ Vector(no)).normalized()
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co_l, plane_no=no_l)
    dead = []
    for f in bm.faces:
        c = mw @ f.calc_center_median()
        is_in = lo.x - 1e-4 <= c.x <= hi.x + 1e-4 and lo.y - 1e-4 <= c.y <= hi.y + 1e-4 and lo.z - 1e-4 <= c.z <= hi.z + 1e-4
        if is_in != inside:
            dead.append(f)
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    edges = [e for e in bm.edges if e.is_boundary]
    if edges:
        bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    bm.to_mesh(me)
    bm.free()


for oid, (pname, box, piv, note) in PARTS.items():
    path = os.path.join(src, oid + ".glb")
    if not os.path.exists(path):
        print("missing", oid)
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lo, hi = bounds(meshes)
    size = hi - lo
    blo = Vector((lo.x + size.x * box[0], lo.y + size.y * box[2], lo.z + size.z * box[4]))
    bhi = Vector((lo.x + size.x * box[1], lo.y + size.y * box[3], lo.z + size.z * box[5]))
    for m in meshes:
        part = m.copy()
        part.data = m.data.copy()
        bpy.context.scene.collection.objects.link(part)
        part.name = f"{oid}_{pname}"
        keep_box(part, blo, bhi, True)
        keep_box(m, blo, bhi, False)
        m.name = f"{oid}_body"
        pivot = Vector((lo.x + size.x * piv[0], lo.y + size.y * piv[1], lo.z + size.z * piv[2]))
        bpy.context.scene.cursor.location = pivot
        bpy.ops.object.select_all(action="DESELECT")
        part.select_set(True)
        bpy.context.view_layer.objects.active = part
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
        part["motion"] = note
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, f"{oid}.glb"), export_format="GLB", export_extras=True)
    print("split", oid, pname, note)
