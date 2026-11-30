# 06_export_v2.py : roomC.blend(다듬은 것) → room_layout_3_v2.glb + nodes_3_v2.json. v1 의 노드 정보(nodes_3.json)와 견주어
# 이름·부모·원점 자리가 그대로인지 확인하고, 크기가 바뀐 노드를 찍는다.  sh run.sh 06_export_v2.py
import bpy, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import *

bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "roomC.blend"))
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
out = os.path.join(W, "room_layout_3_v2.glb")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_lights=True, use_selection=True)      # v1 과 같은 설정


def dims(o):
    if o.type != "MESH":
        return None
    mn, mx = world_bbox([o])
    return [round((mx[i] - mn[i]) * 100, 1) for i in range(3)]


rows = []
for o in sel:
    rows.append(dict(name=o.name, type=o.type, parent=o.parent.name if o.parent else None,
                     loc=[round(v, 3) for v in o.matrix_world.translation], rot=[round(v, 4) for v in o.matrix_world.to_euler()], size_cm=dims(o),
                     mats=[m.name for m in o.data.materials if m] if o.type == "MESH" else [],
                     tris=sum(len(p.vertices) - 2 for p in o.data.polygons) if o.type == "MESH" else 0))
json.dump(rows, open(os.path.join(W, "nodes_3_v2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
old = {r["name"]: r for r in json.load(open(os.path.join(W, "nodes_3.json"), encoding="utf-8"))}
new = {r["name"]: r for r in rows}
print("names only in v1", sorted(set(old) - set(new)), "only in v2", sorted(set(new) - set(old)))
bad = [n for n in new if n in old and (old[n]["parent"] != new[n]["parent"] or max(abs(a - b) for a, b in zip(old[n]["loc"], new[n]["loc"])) > 1e-3)]
print("parent/origin changed", bad)
for n in sorted(new):
    if n in old and old[n]["size_cm"] and new[n]["size_cm"] and max(abs(a - b) for a, b in zip(old[n]["size_cm"], new[n]["size_cm"])) > 0.25:
        print("SIZE", n, old[n]["size_cm"], "->", new[n]["size_cm"])
keptmats = lambda r: sorted(m for m in r["mats"] if not m.startswith(("g3_", "pol_")))
for n in sorted(new):
    if n in old and [m for m in keptmats(old[n]) if m.startswith(("T0", "T1", "N10", "N11", "N13", "N14", "P10_tip", "P11_", "P14", "P07_liquid", "N02_dust", "N16"))] != \
            [m for m in keptmats(new[n]) if m.startswith(("T0", "T1", "N10", "N11", "N13", "N14", "P10_tip", "P11_", "P14", "P07_liquid", "N02_dust", "N16"))]:
        print("PAPER MATS CHANGED", n, old[n]["mats"], new[n]["mats"])
print("EXPORTED", round(os.path.getsize(out) / 1e6, 1), "MB", "tris", sum(r["tris"] for r in rows), "(v1 tris", sum(r["tris"] for r in old.values()), ")")
