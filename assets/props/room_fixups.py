"""Fixes applied after the room is assembled (2026-11-22, user review of the Unity play view:
"objects pass through each other / float in the air", "the faucet points the wrong way").

Run inside Blender on the assembled room (room_layout.blend), e.g. at the end of assemble_room.py or live over MCP:
    exec(open(".../props/room_fixups.py", encoding="utf-8").read())
Every step is idempotent: running it twice gives the same room.
Finds: generated furniture is not the planned shape, so props placed at planned heights sink into it or hang in air.
"""
import math

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OBJ = bpy.data.objects


def meshes_of(root):
    return [m for m in [root] + list(root.children_recursive) if m.type == "MESH"]


def bounds(root):
    pts = [m.matrix_world @ Vector(c) for m in meshes_of(root) for c in m.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi


def move_to(name, x=None, y=None, base=None):
    """place a top-level object by its bounding-box centre (x, y) and bottom (base)"""
    o = OBJ.get(name)
    if o is None:
        return
    bpy.context.view_layer.update()
    lo, hi = bounds(o)
    c = (lo + hi) / 2
    if x is not None:
        o.location.x += x - c.x
    if y is not None:
        o.location.y += y - c.y
    if base is not None:
        o.location.z += base - lo.z
    bpy.context.view_layer.update()


def wood_board(name, lo, hi):
    if OBJ.get(name):
        bpy.data.objects.remove(OBJ[name], do_unlink=True)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = (Vector(lo) + Vector(hi)) / 2
    o.scale = Vector(hi) - Vector(lo)
    m = bpy.data.materials.get("board_wood") or bpy.data.materials.new("board_wood")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.30, 0.22, 0.15, 1)
    b.inputs["Roughness"].default_value = 0.8
    m.diffuse_color = (0.30, 0.22, 0.15, 1)
    me.materials.append(m)
    return o


# ---------------------------------------------------------------- 1. sink counter (F03)
# plan: 200 x 70 x 90 cm. The generated model was scaled by its longest side, which made the rim 1.14 m high.
# Squash its height so the rim is at 0.90 m (the faucet itself was turned to the wall side in the GLB:
# assets/props/fix_sink_faucet.py). The model's two side wings are an open frame; planks on them make the 200 cm top.
SINK_RIM = 0.90
sink = OBJ.get("F03_sink_counter")
if sink:
    sink.scale.z = sink.scale.x  # back to uniform before measuring (idempotent)
    bpy.context.view_layer.update()
    lo, hi = bounds(sink)
    # rim height measured on the model: 1.14 / total incl. faucet 1.54 at uniform scale
    rim_now = lo.z + (hi.z - lo.z) * (1.14 / 1.54)
    sink.scale.z *= (SINK_RIM - lo.z) / (rim_now - lo.z)
    bpy.context.view_layer.update()
    for side, (y0, y1) in (("s", (-1.0, -0.5)), ("n", (0.5, 1.0))):
        wood_board(f"F03_wing_board_{side}", (-2.22, y0, SINK_RIM - 0.03), (-1.6, y1, SINK_RIM))
    basin_floor = 0.655  # 0.83 m at the old height x 0.79
    # four trays in process order (develop, stop, fix, wash): two on the planks, two down in the basin
    trays = [n for n in ("P07_dev_tray_0", "P07_dev_tray_1", "P07_dev_tray_2", "P07_dev_tray_3") if OBJ.get(n)]
    for n, (x, y, z) in zip(trays, [(-1.84, -0.76, SINK_RIM), (-1.87, -0.21, basin_floor),
                                     (-1.87, 0.21, basin_floor), (-1.84, 0.76, SINK_RIM)]):
        move_to(n, x, y, z)
    # tongs rest across their tray (one per chemical tray)
    for n, (x, y, z) in zip(["P10_tongs_0", "P10_tongs_1", "P10_tongs_2"],
                            [(-1.84, -0.76, SINK_RIM + 0.006), (-1.87, -0.21, basin_floor + 0.006),
                             (-1.87, 0.21, basin_floor + 0.006)]):   # on the tray floor
        move_to(n, x, y, z)
    # timer, tank, graduate stand on the planks behind the trays, against the wall
    move_to("P09_timer", -2.13, 0.62, SINK_RIM)
    move_to("P12_dev_tank", -2.13, 0.88, SINK_RIM)
    move_to("P11_graduate", -2.13, -0.62, SINK_RIM)
    # water bottle and chemical jug: on the planks / floor where the trays get filled from (act 2 puzzle)
    move_to("C03_water_bottle", -2.13, -0.86, SINK_RIM)
    move_to("C04_chem_jug", -2.0, 1.12, 0.0)

# ---------------------------------------------------------------- 1b. placements found wrong in the 2026-11-22 review
def shift(names, dz=0.0, dy=0.0, dx=0.0):
    for n in names:
        if OBJ.get(n):
            OBJ[n].location += Vector((dx, dy, dz))
    bpy.context.view_layer.update()


def bottom_to(name, z, others=()):
    """set the bottom of `name` to z and move `others` by the same amount (things standing on it)"""
    o = OBJ.get(name)
    if o is None:
        return
    bpy.context.view_layer.update()
    lo, _ = bounds(o)
    shift([name, *others], dz=z - lo.z)


# altar shelf (F08): its top is 0.522 m, everything on it hung 8 cm above. The newspaper also overhung the end.
if OBJ.get("F08_low_shelf"):
    flo, fhi = bounds(OBJ["F08_low_shelf"])
    on_paper = ["P21_candle", "P02_cassette_4", "P06_photo_frame", "D02_graduation_photo", "D10_mother_photo"]
    np_lo, np_hi = bounds(OBJ["D03_newspaper"])
    if np_lo.y < flo.y:                      # keep the paper on the shelf
        shift(["D03_newspaper", "P21_candle", "P02_cassette_4"], dy=flo.y + 0.01 - np_lo.y)
    bottom_to("D03_newspaper", fhi.z + 0.001)
    paper_top = bounds(OBJ["D03_newspaper"])[1].z
    bottom_to("P06_photo_frame", paper_top, ["D02_graduation_photo"])
    # mother's photo leans at the back against the wall, candle and cassette in front of it
    move_to("D10_mother_photo", fhi.x - 0.02, None, None)
    move_to("P21_candle", fhi.x - 0.13, None, None)
    move_to("P02_cassette_4", fhi.x - 0.2, None, None)
    for n in ("P21_candle", "P02_cassette_4", "D10_mother_photo"):
        bottom_to(n, paper_top)
    # the shelf top is an open frame where the pill bottle stood: put it on the newspaper next to the frame
    move_to("P19_pill_bottle", 2.16, -1.9, paper_top)

# enlarger bench: the contact sheet hung off the end of the bench and the test strips were half inside the
# enlarger baseboard. Both belong on the light box (that is what it is for); the loupe stays on top of them.
if OBJ.get("P14_light_box"):
    llo, lhi = bounds(OBJ["P14_light_box"])
    lc = (llo + lhi) / 2
    move_to("D14_contact_sheet", lc.x, llo.y + 0.12, lhi.z + 0.001)
    move_to("D10_test_strips", lc.x, lhi.y - 0.11, lhi.z + 0.001)
    move_to("P16_loupe", lc.x + 0.08, llo.y + 0.12, None)
    move_to("P16_loupe_ring", lc.x + 0.08, llo.y + 0.12, None)
    bottom_to("P16_loupe", lhi.z + 0.003, ["P16_loupe_ring"])
# paper cutter: was at 0.30 m under the bench where there is no shelf; the bench's lower shelf is at 0.44 m
bottom_to("P17_cutter_board", 0.44, ["P17_cutter_blade", "P17_cutter_handle"])


def top_of(support, x, y):
    """height of the highest face of `support` under (x, y)"""
    hits = []
    for m in meshes_of(OBJ[support]):
        inv = m.matrix_world.inverted()
        ok, loc, _n, _i = m.ray_cast(inv @ Vector((x, y, 3.0)), (inv.to_3x3() @ Vector((0, 0, -1))).normalized())
        if ok:
            hits.append((m.matrix_world @ loc).z)
    return max(hits) if hits else None


if OBJ.get("D04_burnt_record") and OBJ.get("F10_flat_file"):   # lies on the flat file top
    dlo, dhi = bounds(OBJ["D04_burnt_record"])
    t = top_of("F10_flat_file", (dlo.x + dhi.x) / 2, (dlo.y + dhi.y) / 2)
    if t is not None:
        bottom_to("D04_burnt_record", t + 0.001)
# notebook: there is no free bench top beside the enlarger baseboard; it lies on the paper safe under the bench
if OBJ.get("P20_notebook") and OBJ.get("P13_paper_safe"):
    slo, shi = bounds(OBJ["P13_paper_safe"])
    move_to("P20_notebook", (slo.x + shi.x) / 2, (slo.y + shi.y) / 2, shi.z + 0.001)
cot = [o.name for o in OBJ if o.name.startswith("F06_cot")]
if cot:
    leg_lo = min(bounds(OBJ[n])[0].z for n in cot if "leg" in n)
    if leg_lo > 0.001:
        shift(cot, dz=-leg_lo)                # the X legs stood 2 cm above the floor

# studio corner: the backdrop roll stood through the crate and the safe. Turn it to stand along the west wall.
if OBJ.get("F13_backdrop_roll"):
    OBJ["F13_backdrop_roll"].rotation_euler.z = math.radians(90)     # front faces east, into the room
    move_to("F13_backdrop_roll", -2.07, -2.55, 0.0)
# 'in use' lamp went through the curtain rail above the door: lift it above the rail (rail top 2.27 m)
if OBJ.get("F15_in_use_lamp") and OBJ.get("R07_curtain_rail"):
    bottom_to("F15_in_use_lamp", bounds(OBJ["R07_curtain_rail"])[1].z + 0.02)
# crumpled apron lay through the curtain folds: pull it 20 cm into the room
if OBJ.get("C09_apron"):
    alo, ahi = bounds(OBJ["C09_apron"])
    if ahi.y > 2.80:
        shift(["C09_apron"], dy=2.80 - ahi.y)


# ---------------------------------------------------------------- 2. settle resting props onto what is under them
RESTING = ("P", "C")          # props and clutter; documents (D) are mostly on walls / boards and placed by hand
NOT_RESTING = {"P25_inner_lock_timer", "P06_photo_frame",
               "P02_cassette_1", "P02_cassette_2"}   # cassettes 2 and 3 are hidden inside a drawer (desk, flat file)
# parts built from several top-level objects move with their main part
PARTS = {"C06_mug": ["C06_mug_handle"], "P16_loupe": ["P16_loupe_ring"],
         "P17_cutter_board": ["P17_cutter_blade", "P17_cutter_handle"]}
PART_OF = {p for v in PARTS.values() for p in v}
MAX_SHIFT = 0.15   # bigger corrections mean a see-through support or an intended hiding place: report, fix by hand
dg = bpy.context.evaluated_depsgraph_get()


def group_bvh(root):
    verts, polys = [], []
    for m in meshes_of(root):
        if not m.visible_get():
            continue
        ev = m.evaluated_get(dg)
        me = ev.to_mesh()
        off = len(verts)
        verts += [m.matrix_world @ v.co for v in me.vertices]
        polys += [[off + i for i in p.vertices] for p in me.polygons]
        ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys) if polys else None


bpy.context.view_layer.update()
TOPS = [o for o in bpy.context.scene.collection.all_objects
        if o.parent is None and meshes_of(o) and not o.name.startswith(("NAV", "DBG"))]
BVH, AREA = {}, {}
for o in TOPS:
    BVH[o.name] = group_bvh(o)
    lo, hi = bounds(o)
    AREA[o.name] = (hi.x - lo.x) * (hi.y - lo.y)


def settle(name):
    """drop / lift a prop so its bottom meets the highest surface under its footprint. Only things at least as big
    as the prop count as support (a loupe sunk into the light box must not lift the light box), never its own parts."""
    o = OBJ[name]
    bpy.context.view_layer.update()
    lo, hi = bounds(o)
    skip = {name, *PARTS.get(name, [])}
    supports = [n for n in BVH if n not in skip and BVH[n] and AREA[n] >= AREA[name] * 0.999]
    best = None
    for fx in (0.2, 0.5, 0.8):
        for fy in (0.2, 0.5, 0.8):
            start = Vector((lo.x + (hi.x - lo.x) * fx, lo.y + (hi.y - lo.y) * fy, hi.z + 0.005))
            for n in supports:
                loc, _nrm, _i, dist = BVH[n].ray_cast(start, Vector((0, 0, -1)), 1.5)
                if loc is not None and (best is None or loc.z > best):
                    best = loc.z
    if best is None:
        return None
    dz = best - lo.z
    if abs(dz) > MAX_SHIFT:
        too_far[name] = round(dz, 3)
        return None
    if abs(dz) > 0.004:
        for n in [name, *PARTS.get(name, [])]:
            if OBJ.get(n):
                OBJ[n].location.z += dz
        bpy.context.view_layer.update()
        BVH[name] = group_bvh(o)
        return round(dz, 3)
    return None


moved, too_far = {}, {}
order = sorted((o.name for o in TOPS if o.name[:1] in RESTING and o.name not in NOT_RESTING and o.name not in PART_OF),
               key=lambda n: -AREA[n])   # big things first, so small things land on their final place
for n in order:
    r = settle(n)
    if r:
        moved[n] = r
print("room_fixups settled:", moved)
print("room_fixups too far to settle (fix by hand):", too_far)

# ---------------------------------------------------------------- 3. push apart small props overlapping side by side
TOGETHER = {frozenset(p) for p in [("P06_photo_frame", "D02_graduation_photo"), ("C06_mug", "C06_mug_handle"),
            ("P16_loupe", "P16_loupe_ring"), ("P17_cutter_board", "P17_cutter_blade"),
            ("P17_cutter_board", "P17_cutter_handle"), ("P17_cutter_blade", "P17_cutter_handle")]}
SMALL = [o.name for o in TOPS if o.name[:1] in ("P", "C") and o.name not in PART_OF and o.name not in NOT_RESTING
         and AREA[o.name] < 0.12]
FOLLOW = {n: PARTS.get(n, []) for n in SMALL}
nudged = {}
for it in range(30):
    bpy.context.view_layer.update()
    B = {n: bounds(OBJ[n]) for n in SMALL}
    changed = False
    for i, a in enumerate(SMALL):
        for b in SMALL[i + 1:]:
            if frozenset((a, b)) in TOGETHER:
                continue
            (la, ha), (lb, hb) = B[a], B[b]
            ox = min(ha.x, hb.x) - max(la.x, lb.x)
            oy = min(ha.y, hb.y) - max(la.y, lb.y)
            oz = min(ha.z, hb.z) - max(la.z, lb.z)
            if ox <= 0.003 or oy <= 0.003 or oz <= 0.01:
                continue
            mover = a if AREA[a] < AREA[b] else b
            other = b if mover == a else a
            (lm, hm), (lo2, ho2) = B[mover], B[other]
            cm, co = (lm + hm) / 2, (lo2 + ho2) / 2
            if ox < oy:
                d = Vector(((ox + 0.01) * (1 if cm.x >= co.x else -1), 0, 0))
            else:
                d = Vector((0, (oy + 0.01) * (1 if cm.y >= co.y else -1), 0))
            shift([mover, *FOLLOW.get(mover, [])], dx=d.x, dy=d.y)
            nudged[mover] = nudged.get(mover, 0) + round(d.length, 3)
            B[mover] = bounds(OBJ[mover])
            changed = True
    if not changed:
        break
print("room_fixups nudged apart:", nudged)
