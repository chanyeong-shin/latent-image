# 04_export.py : D 단계. roomB.blend → room_layout_3판.glb (임시 폴더에 room_layout_3.glb 로 쓴 뒤 복사) + 노드 정보 json
# sh run.sh 04_export.py
import bpy, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import *

bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "roomB.blend"))
bpy.context.view_layer.update()
sel = []
for o in bpy.data.objects:
    nav = o.name.startswith(("NAV_", "DBG_")) or any(c.name.startswith("NAV") for c in o.users_collection)
    o.hide_render = False
    o.hide_viewport = False
    o.hide_set(False)
    o.select_set(not nav)
    if not nav:
        sel.append(o)
print("export objects", len(sel))
# 옛 glb 와 같은 방식: GLB, 조명 포함, 고른 것만 (길찾기 NAV 는 뺀다)
bpy.ops.export_scene.gltf(filepath=os.path.join(W, "room_layout_3.glb"), export_format="GLB", export_lights=True, use_selection=True)


def dims(o):
    if o.type != "MESH":
        return None
    mn, mx = world_bbox([o])
    return [round((mx[i] - mn[i]) * 100, 1) for i in range(3)]


rows = []
for o in sel:
    rows.append(dict(name=o.name, type=o.type, parent=o.parent.name if o.parent else None,
                     loc=[round(v, 3) for v in o.matrix_world.translation], size_cm=dims(o),
                     gen3=TAG in o.keys(), motion=o.get("motion"), note=o.get("note"),
                     mats=[m.name for m in o.data.materials if m] if o.type == "MESH" else [],
                     tris=sum(len(p.vertices) - 2 for p in o.data.polygons) if o.type == "MESH" else 0))
json.dump(rows, open(os.path.join(W, "nodes_3.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("EXPORTED", os.path.getsize(os.path.join(W, "room_layout_3.glb")) // 1000000, "MB", "tris", sum(r["tris"] for r in rows))
