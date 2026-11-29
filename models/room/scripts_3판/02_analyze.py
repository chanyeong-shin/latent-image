# 02_analyze.py : 통짜 생성 모델의 치수를 잰다 (읽기만 함). 결과는 B 단계의 숫자를 정하는 데 썼다.
# sh run.sh 02_analyze.py
import bpy, bmesh, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import *

bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "roomA.blend"))
dg = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene


def mesh_of(name):
    return [c for c in bpy.data.objects[name].children if c.type == "MESH"][0]


def islands(name, top=12):
    o = mesh_of(name)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    seen = set(); out = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; seen.add(v.index); vs = []
        while st:
            x = st.pop(); vs.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        ps = [o.matrix_world @ x.co for x in vs]
        mn = [round(min(p[i] for p in ps), 3) for i in range(3)]; mx = [round(max(p[i] for p in ps), 3) for i in range(3)]
        out.append((len(vs), mn, mx))
    out.sort(reverse=True)
    print("ISLANDS", name, len(out))
    for t in out[:top]: print("   ", t)
    bm.free()


def down(x, y, z=2.6, skip=()):
    hit, loc, nor, idx, ob, mat = sc.ray_cast(dg, Vector((x, y, z)), Vector((0, 0, -1)))
    return (round(loc.z, 3), ob.name if ob else None, ob.parent.name if ob and ob.parent else None) if hit else None


def ray(p, d):
    hit, loc, nor, idx, ob, mat = sc.ray_cast(dg, Vector(p), Vector(d))
    return ([round(v, 3) for v in loc], ob.parent.name if ob and ob.parent else (ob.name if ob else None)) if hit else None


for n in ("F10_flat_file", "F03_sink_counter", "F05_enlarger", "P14_light_box", "F02_desk"):
    islands(n)

print("--- sink top heights (x from wall -2.24 to -1.55) at several y")
for y in (-0.95, -0.75, -0.55, -0.45, -0.3, -0.15, 0.0, 0.15, 0.3, 0.45, 0.55, 0.75, 0.95):
    print(y, [down(x, y, 1.5)[0] if down(x, y, 1.5) else None for x in (-2.23, -2.2, -2.17, -2.14, -2.11, -2.08, -2.05, -2.0, -1.9, -1.8, -1.7, -1.62, -1.58, -1.55)])
print("--- sink lower shelf")
for y in (-0.8, -0.3, 0.3, 0.8):
    print(y, [ray((x, y, 0.6), (0, 0, -1)) for x in (-2.15, -1.9, -1.65)])
print("--- bench top / enlarger base")
for y in (1.55, 1.75, 1.95, 2.1, 2.3, 2.5, 2.7, 2.85):
    print(y, [down(x, y, 2.6) for x in (-2.2, -2.0, -1.8, -1.66, -1.6)])
print("--- enlarger: horizontal rays from the front (+x side) toward the wall at heights")
for z in (0.92, 0.95, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 1.98):
    print(z, [ray((-1.0, y, z), (-1, 0, 0)) for y in (2.1, 2.25, 2.4, 2.55, 2.7)])
print("--- enlarger side rays from south (y-) toward north at x")
for z in (1.3, 1.4, 1.5, 1.6, 1.7):
    print(z, [ray((x, 1.2, z), (0, 1, 0)) for x in (-2.15, -2.0, -1.9, -1.8, -1.7)])
print("--- light box top")
for y in (1.56, 1.6, 1.65, 1.75, 1.85, 1.9, 1.94):
    print(y, [down(x, y, 1.3)[0] for x in (-1.98, -1.95, -1.92, -1.88, -1.8, -1.72, -1.68, -1.65, -1.62)])
print("--- desk front (rays from west toward east) : depth of the front face")
for z in (0.1, 0.2, 0.3, 0.4, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.79):
    print(z, [ray((1.0, y, z), (1, 0, 0))[0][0] if ray((1.0, y, z), (1, 0, 0)) else None for y in (0.72, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.7, 1.8, 1.88)])
print("desk top", [down(1.9, y, 1.2) for y in (0.8, 1.3, 1.8)])
print("--- cabinet F10 top & front")
print([down(x, -1.6, 1.5) for x in (-2.15, -1.83, -1.5)], [ray((-1.0, y, 0.6), (-1, 0, 0)) for y in (-1.9, -1.6, -1.3)])
print("safelight front", [ray((-1.5, 0.0, z), (-1, 0, 0)) for z in (1.88, 1.95, 2.0, 2.05)], [ray((-2.1, -0.5, z), (0, 1, 0)) for z in (1.9, 2.0)])
print("door", ray((0.6, 2.0, 1.2), (0, 1, 0)), ray((0.95, 2.0, 1.27), (0, 1, 0)), "frame", ray((1.1, 2.0, 1.2), (0, 1, 0)), "wall", ray((1.4, 2.0, 1.5), (0, 1, 0)))
print("west wall", ray((-1.0, -1.12, 1.3), (-1, 0, 0)), ray((-1.0, -1.5, 2.3), (-1, 0, 0)), "east wall", ray((1.0, 2.45, 1.5), (1, 0, 0)))
print("lines", [down(x, 0.6, 2.4) for x in (-1.8, -1.2, -0.6, 0.0, 0.6)])
print("bulb", down(0.0, 0.0, 2.69), "armchair", down(1.75, -1.15, 1.5), "chair", down(0, 0.05, 1.5))
