# lib3.py : 3판 방 작업 공용 도구 (재질, 기본 도형, 렌더)
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Euler

W = r"C:\Users\scysc\AppData\Local\Temp\claude\roomwork"
OUT = os.path.join(W, "out")
TAG = "gen3"          # 이번 작업에서 만든 것 표시 (custom property)


def args():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


# ---------- 재질 ----------
def mat(name, color=(0.8, 0.8, 0.8), metal=0.0, rough=0.5, alpha=1.0, emit=None, emit_strength=1.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    c = tuple(color) + (1.0,) if len(color) == 3 else tuple(color)
    b.inputs["Base Color"].default_value = c
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    if emit is not None:
        b.inputs["Emission Color"].default_value = tuple(emit) + (1.0,)
        b.inputs["Emission Strength"].default_value = emit_strength
    m.diffuse_color = c[:3] + (alpha,)
    m.use_backface_culling = False
    return m


M = {}


def std_mats():
    """자주 쓰는 재질."""
    d = dict(
        black_plastic=((0.025, 0.025, 0.028), 0.0, 0.45),
        black_matte=((0.02, 0.02, 0.02), 0.0, 0.85),
        leatherette=((0.035, 0.033, 0.03), 0.0, 0.75),
        chrome=((0.72, 0.72, 0.74), 1.0, 0.28),
        steel=((0.45, 0.46, 0.47), 1.0, 0.45),
        steel_dark=((0.18, 0.18, 0.19), 1.0, 0.5),
        stainless=((0.55, 0.57, 0.56), 1.0, 0.38),
        paint_grey=((0.36, 0.39, 0.40), 0.1, 0.55),
        paint_grey_light=((0.55, 0.57, 0.55), 0.1, 0.5),
        paint_cream=((0.72, 0.68, 0.56), 0.0, 0.5),
        bakelite=((0.07, 0.04, 0.03), 0.0, 0.35),
        rubber=((0.03, 0.03, 0.03), 0.0, 0.9),
        brass=((0.65, 0.48, 0.2), 1.0, 0.4),
        wood=((0.33, 0.2, 0.11), 0.0, 0.6),
        wood_dark=((0.12, 0.07, 0.045), 0.0, 0.6),
        wood_light=((0.55, 0.4, 0.24), 0.0, 0.6),
        bamboo=((0.62, 0.48, 0.27), 0.0, 0.5),
        white_plastic=((0.82, 0.81, 0.76), 0.0, 0.4),
        red_plastic=((0.55, 0.05, 0.04), 0.0, 0.4),
        cloth_grey=((0.33, 0.33, 0.31), 0.0, 0.95),
        cloth_blue=((0.16, 0.2, 0.27), 0.0, 0.95),
        dust=((0.42, 0.4, 0.36), 0.0, 1.0),
        lens_glass=((0.02, 0.03, 0.06), 0.0, 0.05),
        white_enamel=((0.85, 0.85, 0.82), 0.0, 0.3),
    )
    for k, (c, me, r) in d.items():
        M[k] = mat("g3_" + k, c, me, r)
    M["glass"] = mat("g3_glass_clear", (0.8, 0.9, 0.88), 0.0, 0.05, alpha=0.22)
    M["glass_brown"] = mat("g3_glass_brown", (0.2, 0.09, 0.02), 0.0, 0.08, alpha=0.88)
    M["glow"] = mat("g3_glow_dot", (0.6, 0.9, 0.6), 0.0, 0.5, emit=(0.45, 1.0, 0.55), emit_strength=0.6)
    return M


def paper_mat(name, color=(0.86, 0.84, 0.76)):
    return mat(name, color, 0.0, 0.85)


# ---------- 메시 만들기 ----------
def _axis_rot(bm, vs, axis):
    if axis == "x":
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"), verts=vs)
    elif axis == "y":
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, "X"), verts=vs)


class MB:
    """bmesh 로 도형을 쌓아 하나의 메시 오브젝트로 만든다. 좌표 단위는 cm (obj() 에서 m 로 바꾼다)."""

    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []

    def mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _post(self, vs, rot, c):
        if rot is not None:
            bmesh.ops.rotate(self.bm, cent=(0, 0, 0), matrix=Euler([math.radians(a) for a in rot]).to_matrix(), verts=vs)
        bmesh.ops.translate(self.bm, vec=Vector(c), verts=vs)

    def box(self, c, s, m, bevel=0.0, rot=None, segs=2):
        """c 중심, s 크기."""
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        vs = r["verts"]
        bmesh.ops.scale(self.bm, vec=Vector(s), verts=vs)
        if bevel > 0:
            edges = list({e for v in vs for e in v.link_edges})
            seen = set(self.bm.verts) - set(vs)
            bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=segs, affect="EDGES", profile=0.5)
            vs = [v for v in self.bm.verts if v not in seen]
        i = self.mi(m)
        for f in {f for v in vs for f in v.link_faces}:
            f.material_index = i
        self._post(vs, rot, c)
        return vs

    def cyl(self, c, r, h, m, axis="z", segs=32, r2=None, cap=True, smooth=True, rot=None):
        """c 중심(길이의 가운데), r 반지름, h 길이. r2 를 주면 원뿔대 (r = 축의 - 쪽, r2 = + 쪽)."""
        rr = bmesh.ops.create_cone(self.bm, cap_ends=cap, cap_tris=False, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=h)
        vs = rr["verts"]
        i = self.mi(m)
        for f in {f for v in vs for f in v.link_faces}:
            f.material_index = i
            f.smooth = smooth and len(f.verts) == 4
        _axis_rot(self.bm, vs, axis)
        self._post(vs, rot, c)
        return vs

    def tube(self, c, ro, ri, h, m, axis="z", segs=32, bottom=0.0, m_in=None, rot=None):
        """속이 빈 원통. bottom>0 이면 그 두께의 바닥이 있다(축의 - 쪽)."""
        n = segs
        i_out, i_in = self.mi(m), self.mi(m_in or m)
        ring = lambda r, z: [self.bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z)) for k in range(n)]
        z0, z1 = -h / 2, h / 2
        zi = z0 + bottom
        a, b, cc, d = ring(ro, z0), ring(ro, z1), ring(ri, z1), ring(ri, zi)
        vs = a + b + cc + d
        for k in range(n):
            j = (k + 1) % n
            f = self.bm.faces.new((a[k], a[j], b[j], b[k])); f.smooth = True; f.material_index = i_out
            f = self.bm.faces.new((b[k], b[j], cc[j], cc[k])); f.material_index = i_out
            f = self.bm.faces.new((cc[k], cc[j], d[j], d[k])); f.smooth = True; f.material_index = i_in
            if bottom <= 0:
                f = self.bm.faces.new((d[k], d[j], a[j], a[k])); f.material_index = i_out
        if bottom > 0:
            f = self.bm.faces.new(list(reversed(a))); f.material_index = i_out
            f = self.bm.faces.new(d); f.material_index = i_in
        _axis_rot(self.bm, vs, axis)
        self._post(vs, rot, c)
        return vs

    def quad(self, c, w, h, m, normal="-y", rot=None):
        """UV 0..1 인 평면. normal: 면이 바라보는 쪽. w 는 가로(보는 사람 기준), h 는 세로. UV (0,0) = 보는 사람의 왼쪽 아래."""
        hw, hh = w / 2, h / 2
        if normal == "-y":      # 보는 사람이 -y 쪽에 서서 +y 를 본다: 왼쪽 = -x
            P = [(-hw, 0, -hh), (hw, 0, -hh), (hw, 0, hh), (-hw, 0, hh)]
        elif normal == "+y":
            P = [(hw, 0, -hh), (-hw, 0, -hh), (-hw, 0, hh), (hw, 0, hh)]
        elif normal == "+z":    # 위에서 내려다봄, 글 위쪽 = +y
            P = [(-hw, -hh, 0), (hw, -hh, 0), (hw, hh, 0), (-hw, hh, 0)]
        elif normal == "+x":    # 보는 사람이 +x 쪽에서 -x 를 본다: 왼쪽 = -y
            P = [(0, -hw, -hh), (0, hw, -hh), (0, hw, hh), (0, -hw, hh)]
        elif normal == "-x":    # 왼쪽 = +y
            P = [(0, hw, -hh), (0, -hw, -hh), (0, -hw, hh), (0, hw, hh)]
        vs = [self.bm.verts.new(p) for p in P]
        f = self.bm.faces.new(vs)
        f.material_index = self.mi(m)
        for l, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            l[self.uv].uv = uv
        self._post(vs, rot, c)
        return vs

    def arc_label(self, c, r, ang, h, m, segs=8, facing=-90.0):
        """원통 겉에 붙는 굽은 띠(라벨). c = 원통 축 위의 띠 가운데, ang = 감는 각도(도), facing = 가운데가 향하는 방향(도, -90 = -y). UV 0..1."""
        i = self.mi(m)
        cols = []
        a0 = math.radians(facing - ang / 2)
        for k in range(segs + 1):
            a = a0 + math.radians(ang) * k / segs
            x, y = r * math.cos(a), r * math.sin(a)
            cols.append((self.bm.verts.new((x, y, -h / 2)), self.bm.verts.new((x, y, h / 2)), k / segs))
        for k in range(segs):
            (a_, b_, u0), (c_, d_, u1) = cols[k], cols[k + 1]
            f = self.bm.faces.new((a_, c_, d_, b_))
            f.material_index = i
            f.smooth = True
            for l, uv in zip(f.loops, [(u0, 0), (u1, 0), (u1, 1), (u0, 1)]):
                l[self.uv].uv = uv
        allv = [v for t in cols for v in t[:2]]
        bmesh.ops.translate(self.bm, vec=Vector(c), verts=allv)
        return allv

    def torus(self, c, R, r, m, axis="z", segs=32, ring=8, rot=None):
        i = self.mi(m)
        g = [[self.bm.verts.new(((R + r * math.cos(2 * math.pi * b / ring)) * math.cos(2 * math.pi * a / segs),
                                  (R + r * math.cos(2 * math.pi * b / ring)) * math.sin(2 * math.pi * a / segs),
                                  r * math.sin(2 * math.pi * b / ring))) for b in range(ring)] for a in range(segs)]
        for a in range(segs):
            for b in range(ring):
                f = self.bm.faces.new((g[a][b], g[(a + 1) % segs][b], g[(a + 1) % segs][(b + 1) % ring], g[a][(b + 1) % ring]))
                f.material_index = i
                f.smooth = True
        vs = [v for row in g for v in row]
        _axis_rot(self.bm, vs, axis)
        self._post(vs, rot, c)
        return vs

    def obj(self, name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), unit=0.01, recalc=True):
        """메시 오브젝트로 만든다. loc 은 부모 기준(cm), rot 은 도. unit=0.01 → cm 를 m 로."""
        bmesh.ops.scale(self.bm, vec=(unit, unit, unit), verts=self.bm.verts)
        if recalc:
            # 닫힌 덩어리만 법선을 다시 맞춘다 (평면 한 장은 만든 방향 그대로)
            closed = [f for f in self.bm.faces if all(not e.is_boundary for e in f.edges)]
            if closed:
                bmesh.ops.recalc_face_normals(self.bm, faces=closed)
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        o[TAG] = 1
        if parent is not None:
            o.parent = parent
        o.location = Vector(loc) * unit
        o.rotation_euler = Euler([math.radians(a) for a in rot])
        if o.name != name:
            print("WARN name clash:", name, "->", o.name)
        return o


def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), unit=0.01):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.empty_display_size = 0.05
    o[TAG] = 1
    if parent is not None:
        o.parent = parent
    o.location = Vector(loc) * unit
    o.rotation_euler = Euler([math.radians(a) for a in rot])
    if o.name != name:
        print("WARN name clash:", name, "->", o.name)
    return o


def quad_obj(name, w, h, matname, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), normal="-y", color=(0.86, 0.84, 0.76)):
    """종이 한 장: UV 0..1, 재질 이름 = matname. 원점 = 가운데. 크기(cm)는 custom property 로도 남긴다."""
    b = MB()
    b.quad((0, 0, 0), w, h, paper_mat(matname, color), normal=normal)
    o = b.obj(name, parent, loc, rot)
    o["paper_w_cm"], o["paper_h_cm"] = float(w), float(h)
    return o


def remove_tree(name):
    """이름의 오브젝트와 자식을 모두 지운다."""
    o = bpy.data.objects.get(name)
    if not o:
        return 0
    n = 0
    for c in list(o.children_recursive) + [o]:
        me = c.data if c.type == "MESH" else None
        bpy.data.objects.remove(c, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)
        n += 1
    return n


def world_bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))


def tree(o):
    return [o] + list(o.children_recursive)


# ---------- 렌더 ----------
def render_setup(res=(800, 800), samples=24):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 90
    sc.view_settings.view_transform = "Standard"
    try:
        sc.eevee.taa_render_samples = samples
    except Exception:
        pass
    w = bpy.data.worlds.get("w_g3") or bpy.data.worlds.new("w_g3")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.45, 0.45, 0.45, 1)
    bg.inputs[1].default_value = 1.0
    for n in ("cam_g3", "sun_g3", "pt_g3"):
        if bpy.data.objects.get(n):
            bpy.data.objects.remove(bpy.data.objects[n])
    cam = bpy.data.objects.new("cam_g3", bpy.data.cameras.new("cam_g3"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.clip_start, cam.data.clip_end = 0.005, 100
    sun = bpy.data.objects.new("sun_g3", bpy.data.lights.new("sun_g3", "SUN"))
    sc.collection.objects.link(sun)
    sun.data.energy = 2.5
    sun.data.use_shadow = False
    pt = bpy.data.objects.new("pt_g3", bpy.data.lights.new("pt_g3", "POINT"))
    sc.collection.objects.link(pt)
    pt.data.energy = 22
    pt.data.use_shadow = False
    return sc, cam, sun, pt, bg


def look(obj, frm, to):
    obj.location = frm
    obj.rotation_euler = (Vector(to) - Vector(frm)).to_track_quat("-Z", "Y").to_euler()


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
