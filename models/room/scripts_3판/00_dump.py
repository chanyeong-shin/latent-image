# 00_dump.py : 원본 .blend 의 노드 목록을 json 으로 뽑는다 (읽기만 함)
# blender -b <blend> -P 00_dump.py -- <out.json>
import bpy, json, sys
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
rows = []
for o in bpy.data.objects:
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box] if o.type in {"MESH", "CURVE"} else []
    mn = [round(min(v[i] for v in bb), 3) for i in range(3)] if bb else None
    mx = [round(max(v[i] for v in bb), 3) for i in range(3)] if bb else None
    rows.append(dict(name=o.name, type=o.type, parent=o.parent.name if o.parent else None,
                     loc=[round(v, 3) for v in o.matrix_world.translation], mn=mn, mx=mx,
                     rot=[round(v, 3) for v in o.matrix_world.to_euler()], scale=[round(v, 3) for v in o.matrix_world.to_scale()],
                     mats=[s.material.name if s.material else None for s in o.material_slots],
                     tris=sum(len(p.vertices) - 2 for p in o.data.polygons) if o.type == "MESH" else 0,
                     colls=[c.name for c in o.users_collection], hide=o.hide_render,
                     props={k: str(o[k])[:80] for k in o.keys()}))
info = dict(objects=rows, collections=[c.name for c in bpy.data.collections], scenes=[s.name for s in bpy.data.scenes],
            images=[(i.name, list(i.size), i.filepath, bool(i.packed_file)) for i in bpy.data.images],
            world=bpy.context.scene.world.name if bpy.context.scene.world else None, engine=bpy.context.scene.render.engine)
json.dump(info, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("DUMPED", len(rows))
