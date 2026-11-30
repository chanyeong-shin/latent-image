# polish_lib.py : 다듬기(v2) 공용 도구. 낡은 질감 노드 묶음(POL_WEAR), 모서리 베벨, 굽기(Cycles CPU), 구운 재질 만들기
# 방식: 소품 한 묶음(뿌리 + 움직이는 자식)을 월드 자리 그대로 한 덩어리 사본(J)으로 합쳐 UV 를 펴고,
#       프로시저 재질(노이즈 + AO 틈 + 안쪽 AO 모서리)을 색 / (알파·거칠기·금속) / 노멀 세 장으로 굽는다.
#       구운 UV 를 원래 오브젝트로 되돌리고 재질 칸을 구운 재질(pol_<묶음>)로 바꾼다. 종이 재질 칸은 건드리지 않는다.
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector
from lib3 import *

BAKE = os.path.join(W, "bake")
os.makedirs(BAKE, exist_ok=True)


# ---------------------------------------------------------------- 재질 사전 (원래 재질 이름 → 낡은 모습)
def P(base, rough=0.5, metal=0.0, alpha=1.0, edge=(0.1, 0.09, 0.08), emetal=0.0, erough=0.6, edgeamt=0.3,
      dirt=(0.035, 0.028, 0.02), grime=0.5, rust=0.0, dust=0.5, var=0.25, scratch=0.4, stain=0.0, leather=0.0, wood=0.0, micro=0.3, bump=0.5):
    return dict(Base=base, Rough=rough, Metal=metal, Alpha=alpha, EdgeCol=edge, EdgeMetal=emetal, EdgeRough=erough, EdgeAmt=edgeamt,
                DirtCol=dirt, GrimeAmt=grime, RustAmt=rust, DustAmt=dust, Var=var, ScratchAmt=scratch, StainAmt=stain,
                LeatherAmt=leather, WoodAmt=wood, Micro=micro, Bump=bump)


STEEL_EDGE = dict(edge=(0.16, 0.15, 0.14), emetal=0.85, erough=0.45)
PRESETS = {
    "g3_chrome": P((0.58, 0.58, 0.59), 0.27, 1.0, edge=(0.36, 0.27, 0.13), emetal=1.0, erough=0.45, edgeamt=0.4, grime=0.45, rust=0.22, dust=0.45, var=0.2, scratch=0.7, micro=0.15),
    "g3_steel": P((0.30, 0.30, 0.31), 0.48, 1.0, edge=(0.5, 0.5, 0.5), emetal=1.0, erough=0.35, edgeamt=0.3, grime=0.65, rust=0.5, dust=0.5, scratch=0.6),
    "g3_steel_dark": P((0.075, 0.075, 0.08), 0.55, 0.9, edge=(0.3, 0.3, 0.3), emetal=1.0, erough=0.4, edgeamt=0.42, grime=0.5, rust=0.45, dust=0.6, scratch=0.5),
    "g3_stainless": P((0.36, 0.37, 0.36), 0.42, 0.95, edgeamt=0.0, grime=0.5, rust=0.2, dust=0.4, scratch=0.8, stain=0.7),
    "g3_brass": P((0.42, 0.27, 0.08), 0.45, 1.0, edge=(0.6, 0.45, 0.18), emetal=1.0, erough=0.3, edgeamt=0.3, dirt=(0.03, 0.035, 0.02), grime=0.75, dust=0.4),
    "g3_black_plastic": P((0.018, 0.018, 0.02), 0.42, edge=(0.075, 0.07, 0.065), erough=0.65, edgeamt=0.4, dirt=(0.11, 0.095, 0.075), grime=0.35, dust=0.65, var=0.35, scratch=0.7),
    "g3_black_matte": P((0.012, 0.012, 0.012), 0.85, edge=(0.06, 0.06, 0.06), erough=0.7, edgeamt=0.25, dirt=(0.1, 0.09, 0.07), grime=0.3, dust=0.45, scratch=0.3),
    "g3_rubber": P((0.016, 0.016, 0.016), 0.9, edgeamt=0.15, dirt=(0.1, 0.085, 0.07), grime=0.3, dust=0.45, scratch=0.2, micro=0.5),
    "g3_leatherette": P((0.02, 0.018, 0.017), 0.68, edge=(0.075, 0.068, 0.06), erough=0.8, edgeamt=0.33, dirt=(0.14, 0.12, 0.09), grime=0.3, dust=0.5, scratch=0.35, leather=1.0, bump=0.9),
    "g3_white_plastic": P((0.56, 0.52, 0.39), 0.45, edge=(0.42, 0.37, 0.27), erough=0.7, edgeamt=0.25, dirt=(0.09, 0.06, 0.03), grime=0.7, dust=0.5, scratch=0.5, stain=0.5),
    "g3_red_plastic": P((0.30, 0.03, 0.025), 0.45, edge=(0.42, 0.14, 0.11), erough=0.7, edgeamt=0.3, grime=0.55, dust=0.55, scratch=0.5),
    "g3_bakelite": P((0.035, 0.018, 0.012), 0.38, edge=(0.11, 0.07, 0.045), erough=0.6, edgeamt=0.3, dirt=(0.1, 0.085, 0.065), grime=0.35, dust=0.6, scratch=0.6),
    "g3_paint_cream": P((0.42, 0.37, 0.25), 0.5, edgeamt=0.4, grime=0.75, rust=0.25, dust=0.5, scratch=0.5, stain=0.5, **STEEL_EDGE),
    "g3_white_enamel": P((0.55, 0.53, 0.45), 0.4, edgeamt=0.45, grime=0.6, dust=0.4, scratch=0.6, **STEEL_EDGE),
    "g3_bamboo": P((0.36, 0.25, 0.11), 0.6, edge=(0.5, 0.38, 0.2), edgeamt=0.2, dirt=(0.05, 0.03, 0.015), grime=0.75, dust=0.2, scratch=0.3, wood=0.7, stain=0.4),
    "g3_lens_glass": P((0.008, 0.01, 0.016), 0.06, edgeamt=0.0, dirt=(0.2, 0.19, 0.17), grime=0.25, dust=0.4, var=0.1, scratch=0.25, micro=0.0, bump=0.15),
    "g3_lens_coat": P((0.03, 0.016, 0.065), 0.06, 0.3, edgeamt=0.0, dirt=(0.2, 0.19, 0.17), grime=0.2, dust=0.35, var=0.3, scratch=0.2, micro=0.0, bump=0.15),
    "g3_glass_brown": P((0.115, 0.04, 0.007), 0.09, alpha=0.9, edgeamt=0.0, dirt=(0.14, 0.11, 0.07), grime=0.55, dust=0.8, var=0.2, scratch=0.35, stain=0.55, micro=0.05, bump=0.3),
    "g3_glass_clear": P((0.62, 0.66, 0.6), 0.14, alpha=0.3, edgeamt=0.0, dirt=(0.3, 0.21, 0.07), grime=0.55, dust=0.5, var=0.15, scratch=0.8, stain=0.8, micro=0.05, bump=0.3),
    "P08_toner_glass": P((0.016, 0.012, 0.009), 0.12, edgeamt=0.0, dirt=(0.15, 0.13, 0.1), grime=0.45, dust=0.65, scratch=0.4, stain=0.5, micro=0.05, bump=0.3),
    "N15_bottle_plastic": P((0.10, 0.052, 0.018), 0.42, edge=(0.2, 0.12, 0.055), erough=0.7, edgeamt=0.3, dirt=(0.13, 0.11, 0.08), grime=0.4, dust=0.6, scratch=0.7, stain=0.5),
    "F10_paint_plain": P((0.125, 0.155, 0.16), 0.52, edgeamt=0.68, grime=0.7, rust=0.85, dust=0.6, scratch=0.7, stain=0.4, **STEEL_EDGE),
    "F10_paint_dark": P((0.05, 0.06, 0.062), 0.6, edgeamt=0.55, grime=0.7, rust=0.85, dust=0.6, scratch=0.5, **STEEL_EDGE),
    "F10_label_paper": P((0.48, 0.42, 0.3), 0.9, edgeamt=0.0, grime=0.7, dust=0.3, scratch=0.0, stain=0.6),
    "F03_wing_steel": P((0.30, 0.31, 0.30), 0.42, 0.95, edgeamt=0.0, dirt=(0.05, 0.045, 0.03), grime=0.65, rust=0.3, dust=0.25, var=0.3, scratch=0.9, stain=0.8, micro=0.2),
    "F03_frame_steel": P((0.16, 0.17, 0.17), 0.58, 0.7, edge=(0.4, 0.4, 0.4), emetal=1.0, erough=0.4, edgeamt=0.3, grime=0.65, rust=0.62, dust=0.4, scratch=0.5, stain=0.5),
    "F02_drawer_wood": P((0.075, 0.04, 0.024), 0.72, edge=(0.2, 0.125, 0.07), erough=0.85, edgeamt=0.45, dirt=(0.012, 0.009, 0.007), grime=0.7, dust=0.55, scratch=0.6, wood=1.0, bump=0.8),
    "N04_box_paint": P((0.055, 0.068, 0.058), 0.55, edgeamt=0.6, grime=0.7, rust=0.6, dust=0.6, scratch=0.6, stain=0.6, **STEEL_EDGE),
    "N04_body_dark": P((0.03, 0.02, 0.015), 0.4, edge=(0.1, 0.07, 0.05), erough=0.6, edgeamt=0.35, dirt=(0.1, 0.085, 0.065), grime=0.4, dust=0.6, scratch=0.5),
    "N04_lever_ivory": P((0.74, 0.68, 0.5), 0.42, edge=(0.5, 0.44, 0.3), erough=0.6, edgeamt=0.2, dirt=(0.2, 0.14, 0.07), grime=0.35, dust=0.15, var=0.12, scratch=0.3),
    "N01_fan_body": P((0.27, 0.25, 0.18), 0.55, edgeamt=0.5, dirt=(0.03, 0.025, 0.018), grime=0.85, rust=0.45, dust=0.7, scratch=0.4, stain=0.7, **STEEL_EDGE),
    "N01_fan_blade": P((0.2, 0.2, 0.18), 0.5, 0.1, edgeamt=0.4, dirt=(0.03, 0.026, 0.02), grime=0.9, rust=0.2, dust=0.9, scratch=0.3, **STEEL_EDGE),
    "N02_fan_cover": P((0.3, 0.28, 0.2), 0.58, edgeamt=0.5, dirt=(0.03, 0.025, 0.018), grime=0.85, rust=0.45, dust=0.7, scratch=0.5, stain=0.7, **STEEL_EDGE),
    "P15_easel_base": P((0.5, 0.35, 0.035), 0.5, edgeamt=0.5, grime=0.5, rust=0.3, dust=0.4, scratch=0.8, **STEEL_EDGE),
    "N09_canister_label": P((0.45, 0.33, 0.06), 0.45, 0.2, edgeamt=0.3, grime=0.4, dust=0.3, scratch=0.6, **STEEL_EDGE),
}
for _k in range(4):
    PRESETS["P07_tray_%d" % _k] = P((0.55, 0.53, 0.44), 0.42, edge=(0.4, 0.37, 0.3), erough=0.7, edgeamt=0.2, dirt=(0.12, 0.075, 0.03), grime=0.75, dust=0.3, scratch=0.8, stain=0.6)


# ---------------------------------------------------------------- 노드 묶음
class NB:
    """노드 나무를 짧게 쓰는 도우미. 값은 소켓이거나 숫자."""

    def __init__(self, tree):
        self.t, self.n, self.l = tree, tree.nodes, tree.links

    def _in(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.l.new(v, sock)
        elif v is not None:
            sock.default_value = v

    def m(self, op, a, b=None, c=None, clamp=False):
        n = self.n.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        self._in(n.inputs[0], a); self._in(n.inputs[1], b); self._in(n.inputs[2], c)
        return n.outputs[0]

    def sm(self, x, lo, hi):
        n = self.n.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"
        self._in(n.inputs[0], x); self._in(n.inputs[1], lo); self._in(n.inputs[2], hi)
        n.inputs[3].default_value = 0.0; n.inputs[4].default_value = 1.0
        return n.outputs[0]

    def mixc(self, f, a, b):
        n = self.n.new("ShaderNodeMix"); n.data_type = "RGBA"; n.clamp_factor = True
        self._in(n.inputs[0], f)
        self._in(n.inputs[6], a if isinstance(a, bpy.types.NodeSocket) else tuple(a) + (1,))
        self._in(n.inputs[7], b if isinstance(b, bpy.types.NodeSocket) else tuple(b) + (1,))
        return n.outputs[2]

    def mixf(self, f, a, b):
        n = self.n.new("ShaderNodeMix"); n.data_type = "FLOAT"; n.clamp_factor = True
        self._in(n.inputs[0], f); self._in(n.inputs[2], a); self._in(n.inputs[3], b)
        return n.outputs[0]

    def vm(self, op, a, b=None, s=None):
        n = self.n.new("ShaderNodeVectorMath"); n.operation = op
        self._in(n.inputs[0], a)
        if b is not None:
            self._in(n.inputs[1], b)
        if s is not None:
            self._in(n.inputs["Scale"], s)
        return n.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH") else n.outputs[0]

    def noise(self, vec, scale, detail=3.0, rough=0.55):
        n = self.n.new("ShaderNodeTexNoise")
        self._in(n.inputs["Vector"], vec); n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
        return n.outputs[0]

    def sep(self, vec):
        n = self.n.new("ShaderNodeSeparateXYZ"); self._in(n.inputs[0], vec); return n.outputs

    def comb(self, x, y, z):
        n = self.n.new("ShaderNodeCombineXYZ")
        self._in(n.inputs[0], x); self._in(n.inputs[1], y); self._in(n.inputs[2], z)
        return n.outputs[0]


GROUP_INPUTS = [("Base", "C"), ("Rough", "F"), ("Metal", "F"), ("Alpha", "F"), ("EdgeCol", "C"), ("EdgeMetal", "F"), ("EdgeRough", "F"), ("EdgeAmt", "F"),
                ("DirtCol", "C"), ("GrimeAmt", "F"), ("RustAmt", "F"), ("DustAmt", "F"), ("Var", "F"), ("ScratchAmt", "F"), ("StainAmt", "F"),
                ("LeatherAmt", "F"), ("WoodAmt", "F"), ("Micro", "F"), ("Bump", "F"), ("Scale", "F"), ("AODist", "F"), ("EdgeR", "F"), ("Seed", "F")]


def wear_group():
    g = bpy.data.node_groups.get("POL_WEAR")
    if g:
        return g
    g = bpy.data.node_groups.new("POL_WEAR", "ShaderNodeTree")
    for nm, t in GROUP_INPUTS:
        g.interface.new_socket(nm, in_out="INPUT", socket_type="NodeSocketColor" if t == "C" else "NodeSocketFloat")
    g.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor")
    g.interface.new_socket("Pack", in_out="OUTPUT", socket_type="NodeSocketColor")
    g.interface.new_socket("Normal", in_out="OUTPUT", socket_type="NodeSocketVector")
    b = NB(g)
    gi = g.nodes.new("NodeGroupInput").outputs
    go = g.nodes.new("NodeGroupOutput").inputs
    tc = g.nodes.new("ShaderNodeTexCoord").outputs
    geo = g.nodes.new("ShaderNodeNewGeometry").outputs
    seedv = b.comb(gi["Seed"], b.m("MULTIPLY", gi["Seed"], 1.7), b.m("MULTIPLY", gi["Seed"], 0.37))
    Pw = tc["Object"]                                   # J 는 월드 자리 그대로라 Object = 월드(m)
    Pn = b.vm("ADD", b.vm("SCALE", Pw, s=gi["Scale"]), seedv)
    n1 = b.noise(Pn, 5.0, 3.0, 0.55)                    # 큰 얼룩
    n2 = b.noise(Pn, 24.0, 4.0, 0.6)                    # 중간
    n3 = b.noise(Pn, 110.0, 2.0, 0.5)                   # 잔 알갱이
    # 틈(바깥 AO)과 볼록 모서리(안쪽 AO)
    ao = g.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.only_local = True
    g.links.new(gi["AODist"], ao.inputs["Distance"])
    aoin = g.nodes.new("ShaderNodeAmbientOcclusion"); aoin.samples = 8; aoin.only_local = True; aoin.inside = True
    g.links.new(gi["EdgeR"], aoin.inputs["Distance"])
    aov = ao.outputs["AO"]
    crev = b.sm(b.m("SUBTRACT", 1.0, aov), 0.12, 0.6)
    edge = b.m("MULTIPLY", b.sm(b.m("SUBTRACT", 1.0, aoin.outputs["AO"]), 0.12, 0.5), b.sm(aov, 0.55, 0.85))
    chips = b.m("MULTIPLY", b.m("MULTIPLY", b.sm(n2, 0.66, 0.72), b.sm(n1, 0.5, 0.62)), 0.75)
    e2 = b.m("ADD", b.m("MULTIPLY", edge, b.m("MULTIPLY_ADD", n2, 0.9, 0.55)), chips)
    T = b.m("SUBTRACT", 1.0, gi["EdgeAmt"])
    wear = b.m("MULTIPLY", b.sm(e2, T, b.m("ADD", T, 0.12)), b.sm(gi["EdgeAmt"], 0.0, 0.05))
    # 녹
    rsum = b.m("ADD", b.m("ADD", b.m("MULTIPLY", n1, 0.6), b.m("MULTIPLY", n2, 0.4)), b.m("ADD", b.m("MULTIPLY", crev, 0.25), b.m("MULTIPLY", wear, 0.15)))
    Tr = b.m("SUBTRACT", 1.02, b.m("MULTIPLY", gi["RustAmt"], 0.55))
    rust = b.m("MULTIPLY", b.sm(rsum, Tr, b.m("ADD", Tr, 0.1)), b.sm(gi["RustAmt"], 0.0, 0.05))
    # 때
    gsum = b.m("ADD", b.m("ADD", crev, b.m("MULTIPLY", b.sm(n1, 0.45, 0.75), 0.5)), b.m("MULTIPLY", n3, 0.25))
    grime = b.m("MULTIPLY", gi["GrimeAmt"], gsum, clamp=True)
    # 먼지 (위를 보는 면)
    nz = b.sep(geo["Normal"])[2]
    up = b.sm(nz, 0.3, 0.95)
    dpat = b.sm(b.m("ADD", b.m("MULTIPLY", n2, 0.55), b.m("MULTIPLY", n1, 0.6)), 0.38, 0.78)      # 고르게 덮지 않고 군데군데
    dust = b.m("MULTIPLY", gi["DustAmt"], b.m("ADD", b.m("MULTIPLY", up, b.m("MULTIPLY_ADD", dpat, 0.6, 0.15)), b.m("MULTIPLY", n1, 0.1)), clamp=True)
    # 흘러내린 자국 (옆면)
    side = b.m("SUBTRACT", 1.0, b.m("ABSOLUTE", nz))
    stn = b.noise(b.vm("MULTIPLY", Pn, (1.0, 1.0, 0.035)), 55.0, 2.0, 0.5)
    streak = b.m("MULTIPLY", b.m("MULTIPLY", gi["StainAmt"], side), b.sm(stn, 0.55, 0.78), clamp=True)
    # 긁힘 (두 방향의 길쭉한 무늬)
    s1 = b.sm(b.noise(b.vm("MULTIPLY", Pn, (0.02, 1.0, 1.0)), 260.0, 1.0, 0.5), 0.70, 0.76)
    s2 = b.sm(b.noise(b.vm("MULTIPLY", Pn, (1.0, 0.6, 0.02)), 240.0, 1.0, 0.5), 0.71, 0.77)
    sc = b.m("MULTIPLY", gi["ScratchAmt"], b.m("MULTIPLY", b.m("MAXIMUM", s1, s2), b.sm(n1, 0.3, 0.6)), clamp=True)
    # 가죽 결 / 나뭇결
    vor = g.nodes.new("ShaderNodeTexVoronoi"); vor.feature = "F1"
    g.links.new(Pw, vor.inputs["Vector"]); vor.inputs["Scale"].default_value = 620.0
    leath = b.sm(vor.outputs["Distance"], 0.05, 0.55)
    wg = b.noise(b.vm("MULTIPLY", Pw, (30.0, 1.6, 30.0)), 9.0, 5.0, 0.65)
    # ---- 색
    vfac = b.m("ADD", 1.0, b.m("MULTIPLY", gi["Var"], b.m("ADD", b.m("MULTIPLY", b.m("SUBTRACT", n1, 0.5), 1.6), b.m("MULTIPLY", b.m("SUBTRACT", n3, 0.5), 0.5))))
    c = b.vm("SCALE", gi["Base"], s=vfac)
    c = b.vm("SCALE", c, s=b.mixf(gi["WoodAmt"], 1.0, b.m("MULTIPLY_ADD", wg, 1.1, 0.45)))
    c = b.vm("SCALE", c, s=b.mixf(gi["LeatherAmt"], 1.0, b.m("MULTIPLY_ADD", leath, 0.35, 0.75)))
    c = b.mixc(wear, c, gi["EdgeCol"])
    c = b.mixc(b.m("MULTIPLY", sc, 0.4), c, (0.3, 0.29, 0.27))
    rcol = b.vm("SCALE", (0.13, 0.045, 0.016), s=b.m("MULTIPLY_ADD", n3, 1.0, 0.5))
    c = b.mixc(rust, c, rcol)
    c = b.mixc(grime, c, gi["DirtCol"])
    c = b.mixc(b.m("MULTIPLY", streak, 0.6), c, gi["DirtCol"])
    c = b.mixc(dust, c, (0.23, 0.205, 0.17))
    g.links.new(c, go["Color"])
    # ---- 거칠기 / 금속 / 알파
    r = b.m("ADD", gi["Rough"], b.m("ADD", b.m("MULTIPLY", b.m("SUBTRACT", n1, 0.5), b.m("MULTIPLY", gi["Var"], 0.6)), b.m("MULTIPLY", sc, 0.3)))
    r = b.mixf(wear, r, gi["EdgeRough"])
    r = b.mixf(rust, r, 0.9)
    r = b.mixf(b.m("MULTIPLY", grime, 0.75), r, 0.85)
    r = b.mixf(b.m("MULTIPLY", streak, 0.5), r, 0.8)
    r = b.mixf(dust, r, 0.95)
    r = b.m("MAXIMUM", b.m("MINIMUM", r, 1.0), 0.04)
    me = b.mixf(wear, gi["Metal"], gi["EdgeMetal"])
    me = b.m("MULTIPLY", me, b.m("SUBTRACT", 1.0, rust))
    me = b.m("MULTIPLY", me, b.m("SUBTRACT", 1.0, b.m("MULTIPLY", grime, 0.8)))
    me = b.m("MULTIPLY", me, b.m("SUBTRACT", 1.0, dust), clamp=True)
    op = b.m("ADD", b.m("ADD", b.m("MULTIPLY", grime, 0.8), b.m("MULTIPLY", dust, 0.9)), b.m("ADD", b.m("MULTIPLY", sc, 0.5), b.m("ADD", rust, b.m("MULTIPLY", streak, 0.5))), clamp=True)
    al = b.mixf(op, gi["Alpha"], 1.0)
    cc = g.nodes.new("ShaderNodeCombineColor")
    g.links.new(al, cc.inputs[0]); g.links.new(r, cc.inputs[1]); g.links.new(me, cc.inputs[2])
    g.links.new(cc.outputs[0], go["Pack"])
    # ---- 높이 → 노멀
    h = b.m("MULTIPLY", b.m("SUBTRACT", n3, 0.5), b.m("MULTIPLY", gi["Micro"], 0.25))
    h = b.m("SUBTRACT", h, b.m("MULTIPLY", wear, 0.5))
    h = b.m("ADD", h, b.m("MULTIPLY", rust, b.m("MULTIPLY_ADD", n3, 0.5, 0.3)))
    h = b.m("SUBTRACT", h, b.m("MULTIPLY", sc, 0.4))
    h = b.m("ADD", h, b.m("MULTIPLY", gi["LeatherAmt"], b.m("MULTIPLY", leath, 0.7)))
    h = b.m("ADD", h, b.m("MULTIPLY", gi["WoodAmt"], b.m("MULTIPLY", b.m("SUBTRACT", wg, 0.5), 0.5)))
    bp = g.nodes.new("ShaderNodeBump")
    g.links.new(gi["Bump"], bp.inputs["Strength"]); bp.inputs["Distance"].default_value = 0.001
    g.links.new(h, bp.inputs["Height"])
    g.links.new(bp.outputs["Normal"], go["Normal"])
    return g


def wrapper_mat(name, preset, extra):
    """굽기용 재질: POL_WEAR → 발광(색) / 발광(묶음) / BSDF(노멀). 출력 연결을 바꿔 가며 굽는다."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    gn = nt.nodes.new("ShaderNodeGroup"); gn.node_tree = wear_group()
    vals = dict(preset); vals.update(extra)
    for k, v in vals.items():
        s = gn.inputs[k]
        s.default_value = (tuple(v) + (1.0,)) if isinstance(v, (tuple, list)) else float(v)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    e1 = nt.nodes.new("ShaderNodeEmission"); nt.links.new(gn.outputs["Color"], e1.inputs[0])
    e2 = nt.nodes.new("ShaderNodeEmission"); nt.links.new(gn.outputs["Pack"], e2.inputs[0])
    bs = nt.nodes.new("ShaderNodeBsdfDiffuse"); nt.links.new(gn.outputs["Normal"], bs.inputs["Normal"])
    img = nt.nodes.new("ShaderNodeTexImage")
    m["_shaders"] = 1
    return m, dict(col=e1, pack=e2, nrm=bs, out=out, img=img)


# ---------------------------------------------------------------- 메시 손질
def mark_sharp(me, angle=50.0):
    """모든 면을 부드럽게 하고 각이 큰 모서리만 날카롭게 표시한다 (glTF 로 나갈 때 노멀이 갈라진다)."""
    bm = bmesh.new(); bm.from_mesh(me)
    lim = math.radians(angle)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0.0) < lim
        else:
            e.smooth = True
    bm.to_mesh(me); bm.free()


def auto_bevel(me, width_cm, skip_mats=()):
    """베벨이 없는 닫힌 덩어리(상자·원통 끝)의 날카로운 모서리를 깎는다. 얇은 것은 그만큼 덜 깎고, 평면(종이)은 건드리지 않는다."""
    bm = bmesh.new(); bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    seen = set(); n_done = 0
    skip_idx = {i for i, m in enumerate(me.materials) if m and m.name in skip_mats}
    for v0 in list(bm.verts):
        if v0 in seen or not v0.is_valid:
            continue
        st = [v0]; seen.add(v0); vs = []
        while st:
            x = st.pop(); vs.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen:
                    seen.add(y); st.append(y)
        edges = {e for v in vs for e in v.link_edges}
        faces = {f for v in vs for f in v.link_faces}
        if len(faces) < 6 or any(len(e.link_faces) != 2 for e in edges) or any(f.material_index in skip_idx for f in faces):
            continue
        sharp = [e for e in edges if e.calc_face_angle(0.0) > math.radians(55)]
        if not sharp:
            continue
        # 덩어리의 가장 얇은 치수: 날카로운 모서리에 닿은 모든 모서리의 길이 가운데 가장 짧은 것
        near = {e2 for e in sharp for v in e.verts for e2 in v.link_edges}
        shortest = min(e.calc_length() for e in near)
        off = min(width_cm * 0.01, shortest * 0.22)
        if off < 0.0006:                      # 톱니 같은 잔 조각은 그대로 둔다
            continue
        before = set(bm.verts)
        bmesh.ops.bevel(bm, geom=sharp, offset=off, segments=2, affect="EDGES", profile=0.5, clamp_overlap=True)
        seen |= set(bm.verts) - before
        n_done += 1
    bm.to_mesh(me); bm.free()
    return n_done


def merge_slots(me):
    """같은 재질이 든 칸을 하나로 합치고 빈 칸을 없앤다."""
    mats = list(me.materials)
    first = {}
    remap = []
    for i, m in enumerate(mats):
        first.setdefault(m.name if m else None, i)
        remap.append(first[m.name if m else None])
    used = sorted(set(remap))
    new_index = {old: k for k, old in enumerate(used)}
    idx = np.zeros(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get("material_index", idx)
    lut = np.array([new_index[remap[i]] for i in range(len(mats))], dtype=np.int32)
    keep = [mats[i] for i in used]
    me.materials.clear()                      # clear() 가 면의 칸 번호를 0 으로 돌리므로 번호는 그 뒤에 넣는다
    for m in keep:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", lut[idx])
    me.update()


def set_mesh(obj, mb, name=None):
    """MB 로 쌓은 것을 그 오브젝트의 메시로 바꿔 넣는다 (이름·부모·원점은 그대로)."""
    bmesh.ops.scale(mb.bm, vec=(0.01, 0.01, 0.01), verts=mb.bm.verts)
    closed = [f for f in mb.bm.faces if all(not e.is_boundary for e in f.edges)]
    if closed:
        bmesh.ops.recalc_face_normals(mb.bm, faces=closed)
    old = obj.data
    me = bpy.data.meshes.new(name or obj.name)
    mb.bm.to_mesh(me); mb.bm.free()
    for m in mb.mats:
        me.materials.append(m)
    obj.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return me


def add_mesh(obj, mb):
    """MB 로 쌓은 것을 그 오브젝트의 메시에 덧붙인다 (재질 칸은 이름으로 맞춘다)."""
    bmesh.ops.scale(mb.bm, vec=(0.01, 0.01, 0.01), verts=mb.bm.verts)
    bmesh.ops.recalc_face_normals(mb.bm, faces=[f for f in mb.bm.faces if all(not e.is_boundary for e in f.edges)])
    me = obj.data
    names = [m.name for m in me.materials]
    lut = []
    for m in mb.mats:
        if m.name not in names:
            me.materials.append(m); names.append(m.name)
        lut.append(names.index(m.name))
    for f in mb.bm.faces:
        f.material_index = lut[f.material_index]
    tmp = bpy.data.meshes.new("tmp_add"); mb.bm.to_mesh(tmp); mb.bm.free()
    bm = bmesh.new(); bm.from_mesh(me); bm.from_mesh(tmp)
    bm.to_mesh(me); bm.free()
    bpy.data.meshes.remove(tmp)


def lathe(b, prof, m, segs=64, closed=False, a0=0.0):
    """(반지름, 높이) 꺾은선을 Z 축으로 돌린다. 반지름 0 인 점은 꼭짓점 하나. closed = 마지막 점과 첫 점을 잇는다."""
    i = b.mi(m)
    rings = []
    for r, z in prof:
        if r <= 1e-6:
            rings.append([b.bm.verts.new((0, 0, z))])
        else:
            rings.append([b.bm.verts.new((r * math.cos(a0 + 2 * math.pi * k / segs), r * math.sin(a0 + 2 * math.pi * k / segs), z)) for k in range(segs)])
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for A, B in pairs:
        if len(A) == 1 and len(B) == 1:
            continue
        for k in range(segs):
            j = (k + 1) % segs
            if len(A) == 1:
                f = b.bm.faces.new((A[0], B[j], B[k]))
            elif len(B) == 1:
                f = b.bm.faces.new((A[k], A[j], B[0]))
            else:
                f = b.bm.faces.new((A[k], A[j], B[j], B[k]))
            f.material_index = i
            f.smooth = True
    return [v for r in rings for v in r]


def bez(p0, p1, p2, p3, n):
    out = []
    for k in range(1, n + 1):
        t = k / n
        u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out


# ---------------------------------------------------------------- 굽기
def _img(name, res, noncolor=False):
    im = bpy.data.images.get(name)
    if im:
        bpy.data.images.remove(im)
    im = bpy.data.images.new(name, res, res, alpha=True)
    if noncolor:
        im.colorspace_settings.name = "Non-Color"
    return im


def _px(im):
    a = np.empty(im.size[0] * im.size[1] * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(-1, 4)


def _save(name, res, arr, path, noncolor, jpeg):
    im = _img(name, res, noncolor)
    im.pixels.foreach_set(arr.reshape(-1).astype(np.float32))
    im.filepath_raw = path
    im.file_format = "JPEG" if jpeg else "PNG"
    if jpeg:
        im.save(quality=90)
    else:
        im.save()
    bpy.data.images.remove(im)
    im = bpy.data.images.load(path)
    im.name = name
    if noncolor:
        im.colorspace_settings.name = "Non-Color"
    im.pack()
    return im


def final_mat(name, im_c, im_orm, im_n, blend):
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexImage"); tc.image = im_c
    nt.links.new(tc.outputs["Color"], bs.inputs["Base Color"])
    to = nt.nodes.new("ShaderNodeTexImage"); to.image = im_orm
    sp = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(to.outputs["Color"], sp.inputs[0])
    nt.links.new(sp.outputs[1], bs.inputs["Roughness"])
    nt.links.new(sp.outputs[2], bs.inputs["Metallic"])
    tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = im_n
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    if blend:
        nt.links.new(tc.outputs["Alpha"], bs.inputs["Alpha"])
        m.surface_render_method = "BLENDED"
    m.use_backface_culling = False
    m["pol"] = 1
    return m


def bake_group(g):
    """g: dict(id, objs=[이름], res, size(cm), over={재질: 사전 이름 또는 P()}, edge_r(cm), seed)"""
    gid, res = g["id"], g.get("res", 512)
    objs = [bpy.data.objects[n] for n in g["objs"]]
    over = g.get("over", {})

    def preset(mn):
        p = over.get(mn, mn)
        if isinstance(p, dict):
            return p
        return PRESETS.get(p)

    bpy.context.view_layer.update()
    # ---- 합친 사본 J (월드 자리)
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")
    dl = bm.faces.layers.int.new("del")
    src = []
    fmap = []
    for oi, o in enumerate(objs):
        me = o.data
        tmp = me.copy(); tmp.transform(o.matrix_world)
        n0 = len(bm.faces)
        bm.from_mesh(tmp)
        bm.faces.ensure_lookup_table()
        dl = bm.faces.layers.int["del"]
        for pi in range(n0, len(bm.faces)):
            f = bm.faces[pi]
            mt = me.materials[f.material_index]
            if mt is None or preset(mt.name) is None:
                f[dl] = 1
            else:
                if mt.name not in src:
                    src.append(mt.name)
                f.material_index = src.index(mt.name)
                fmap.append((oi, pi - n0))
        bpy.data.meshes.remove(tmp)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[dl] == 1], context="FACES")
    jm = bpy.data.meshes.new("POL_J")
    bm.to_mesh(jm); bm.free()
    J = bpy.data.objects.new("POL_J", jm)
    bpy.context.scene.collection.objects.link(J)
    assert len(jm.polygons) == len(fmap), (len(jm.polygons), len(fmap))
    size_m = g.get("size", 20.0) * 0.01
    extra = dict(Scale=g.get("nscale", 0.6 / size_m), AODist=g.get("ao", size_m * 0.12), EdgeR=g.get("edge_r", 0.3) * 0.01, Seed=g.get("seed", (sum(map(ord, gid)) % 97) * 0.37))
    wraps = []
    for mn in src:
        wm, parts = wrapper_mat("POLW_%s_%s" % (gid, mn), preset(mn), extra)
        jm.materials.append(wm)
        wraps.append((wm, parts))
    # ---- UV
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    J.select_set(True)
    bpy.context.view_layer.objects.active = J
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=6.0 / res, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    # ---- 굽기
    sc = bpy.context.scene
    old_engine = sc.render.engine
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = g.get("samples", 6)
    sc.cycles.use_denoising = False
    hidden = []
    for o in objs:
        hidden.append((o, o.hide_render)); o.hide_render = True
    ims = dict(col=_img("POLB_col", res), pack=_img("POLB_pack", res, True), nrm=_img("POLB_nrm", res, True))
    for key, typ in (("col", "EMIT"), ("pack", "EMIT"), ("nrm", "NORMAL")):
        for wm, p in wraps:
            nt = wm.node_tree
            for l in list(p["out"].inputs["Surface"].links):
                nt.links.remove(l)
            nt.links.new(p[key].outputs[0], p["out"].inputs["Surface"])
            p["img"].image = ims[key]
            for n in nt.nodes:
                n.select = False
            p["img"].select = True
            nt.nodes.active = p["img"]
        bpy.ops.object.bake(type=typ, margin=3, use_clear=True)
    for o, h in hidden:
        o.hide_render = h
    sc.render.engine = old_engine
    col, pack, nrm = _px(ims["col"]), _px(ims["pack"]), _px(ims["nrm"])
    blend_src = [mn for mn in src if preset(mn)["Alpha"] < 0.999]
    rgba = col.copy()
    rgba[:, 3] = np.where(col[:, 3] > 0, pack[:, 0], 1.0)
    orm = np.ones_like(pack); orm[:, 1] = pack[:, 1]; orm[:, 2] = pack[:, 2]
    empty_px = nrm[:, 3] <= 0
    nrm = nrm.copy(); nrm[empty_px, :3] = (0.5, 0.5, 1.0); nrm[:, 3] = 1.0
    if not blend_src:
        rgba[:, 3] = 1.0
    im_c = _save("pol_%s_C" % gid, res, rgba, os.path.join(BAKE, "pol_%s_C.%s" % (gid, "png" if blend_src else "jpg")), False, not blend_src)
    im_o = _save("pol_%s_ORM" % gid, res, orm, os.path.join(BAKE, "pol_%s_ORM.jpg" % gid), True, True)
    im_n = _save("pol_%s_N" % gid, res, nrm, os.path.join(BAKE, "pol_%s_N.jpg" % gid), True, True)
    for im in ims.values():
        bpy.data.images.remove(im)
    m_op = final_mat("pol_" + gid, im_c, im_o, im_n, False)
    m_bl = final_mat("pol_" + gid + "_glass", im_c, im_o, im_n, True) if blend_src else None
    # ---- UV 와 재질을 원래 오브젝트로
    juv = jm.uv_layers.active.data
    for (oi, pi), jp in zip(fmap, jm.polygons):
        me = objs[oi].data
        uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
        p = me.polygons[pi]
        assert p.loop_total == jp.loop_total
        for k in range(p.loop_total):
            uv.data[p.loop_start + k].uv = juv[jp.loop_start + k].uv
    for o in objs:
        me = o.data
        for i, mt in enumerate(me.materials):
            if mt is not None and preset(mt.name) is not None:
                me.materials[i] = m_bl if mt.name in blend_src else m_op
        merge_slots(me)
    bpy.data.objects.remove(J)
    bpy.data.meshes.remove(jm)
    for wm, _ in wraps:
        bpy.data.materials.remove(wm)
    print("BAKED", gid, res, "src mats", src, "faces", len(fmap))
    return m_op, m_bl


def clone_to(main_name, clone_name, is_kept):
    """main 의 다듬은 메시를 clone 에 복사하고, 굽지 않은 재질 칸(종이·끝 색)은 clone 의 원래 것으로 되돌린다."""
    a, c = bpy.data.objects[main_name], bpy.data.objects[clone_name]
    kept_a = [m for m in a.data.materials if m and not m.get("pol")]
    kept_c = [m for m in c.data.materials if m and is_kept(m.name)]
    assert len(kept_a) == len(kept_c), (main_name, clone_name, [m.name for m in kept_a], [m.name for m in kept_c])
    old = c.data
    me = a.data.copy()
    me.name = clone_name
    for i, m in enumerate(me.materials):
        if m in kept_a:
            me.materials[i] = kept_c[kept_a.index(m)]
    c.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
