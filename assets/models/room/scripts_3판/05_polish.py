# 05_polish.py : F 단계(v2). 손으로 만든 소품을 낡게 다듬는다 (면 늘리기·베벨·구운 질감). roomB.blend(=room_3판_v1) → roomC.blend
# sh run.sh 05_polish.py <in.blend> <out.blend> [묶음 id ...]      (id 를 주면 그 묶음만: 시험용)
# 노드 이름·부모·원점·__hidden·종이 재질 칸은 그대로 둔다. 바꾼 크기는 끝에 REPORT 로 찍는다.
import bpy, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import *
from polish_lib import *
import polish_geo as geo

a = args()
src, dst, only = a[0], a[1], a[2:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, src))
std_mats()

B = "P08_chem_bottle_%d"
S = "N15_storage_bottle_%d"
CAM = ["P18_film_camera", "P18_film_camera__back_door", "P18_film_camera__rewind_button", "P18_film_camera__rewind_crank",
       "P18_film_camera__rewind_crank__arm", "N09_film_canister"]


def pairs(fmt, ks, parts=("", "__cap")):
    return [((fmt % 0) + p, (fmt % k) + p) for k in ks for p in parts]


G = [
    # 1. 약병·보관 병·실린더: 72각으로 다시 돌려 만들고(둥근 어깨·굽·입술·나사산·속벽), 얼룩과 먼지를 굽는다
    dict(id="P08a", objs=[B % 0, B % 0 + "__cap"], res=512, size=20, edge_r=0.2, bevel=None,
         pre=lambda: [geo.rebuild_bottle(B % k, 4.0, 15.0, 3.0, 1.6) for k in range(3)], clones=pairs(B, (1, 2))),
    dict(id="P08b", objs=[B % 3, B % 3 + "__cap"], res=512, size=16, edge_r=0.2, bevel=None,
         pre=lambda: geo.rebuild_bottle(B % 3, 3.5, 11.0, 2.4, 1.5)),
    dict(id="P08c", objs=[B % 4, B % 4 + "__cap"], res=512, size=20, edge_r=0.2, bevel=None,
         pre=lambda: geo.rebuild_bottle(B % 4, 3.8, 16.0, 2.2, 1.7)),
    dict(id="N15", objs=[S % 0, S % 0 + "__cap"], res=512, size=20, edge_r=0.2, bevel=None,
         pre=lambda: [geo.rebuild_bottle(S % k, 3.7, 16.5, 2.0, 2.0, cap_h=2.0, ribs=(2.2, 3.6, 5.0, 6.4, 7.8)) for k in range(3)], clones=pairs(S, (1, 2))),
    dict(id="P11", objs=["P11_graduate"], res=512, size=24, edge_r=0.15, bevel=None, pre=geo.rebuild_graduate),
    # 2. 서랍장·날개판
    dict(id="F10", objs=["F10_flat_file"], res=1024, size=110, nscale=1.2, ao=0.05, edge_r=0.9, bevel=0.25, samples=8),
    dict(id="F03s", objs=["F03_wing_board_s"], res=1024, size=90, nscale=1.3, ao=0.04, edge_r=0.6, bevel=0.2),
    dict(id="F03n", objs=["F03_wing_board_n"], res=1024, size=90, nscale=1.3, ao=0.04, edge_r=0.6, bevel=0.2, seed=11.3),
    # 3. 책상 서랍 속
    dict(id="F02d", objs=["F02_desk__drawer"], res=512, size=44, nscale=2.0, ao=0.04, edge_r=0.4, bevel=0.15),
    # 4. 차단기함: 몸통 어둡게, 레버는 밝은 상아색
    dict(id="N04", objs=["N04_breaker_box", "N04_breaker_box__door", "N04_breaker_box__lever_0"], res=1024, size=32, nscale=3.0, ao=0.025, edge_r=0.35, bevel=0.12,
         over={"g3_paint_cream": "N04_body_dark"}, pre=geo.rebuild_breaker_levers,
         clones=[("N04_breaker_box__lever_0", "N04_breaker_box__lever_1"), ("N04_breaker_box__lever_0", "N04_breaker_box__lever_2")]),
    # 5. 카메라
    dict(id="P18", objs=CAM, res=1024, size=14, edge_r=0.07, ao=0.012, bevel=0.04, pre=geo.camera_details, samples=8),
    # 6. 나머지
    dict(id="F05p", objs=["F05_enlarger__filter_drawer", "F05_enlarger__neg_carrier", "F05_enlarger__focus_knob"], res=512, size=14, edge_r=0.12, ao=0.012, bevel=0.05),
    dict(id="N01", objs=["N01_fan", "N01_fan__rotor", "N02_fan_cover"], res=1024, size=36, nscale=2.5, ao=0.03, edge_r=0.3, bevel=0.1),
    dict(id="N03", objs=["N03_fan_switch", "N03_fan_switch__lever"], res=256, size=11, edge_r=0.15, ao=0.01, bevel=0.06),
    dict(id="N05", objs=["N05_door_bolt", "N05_door_bolt__bar", "N05_door_bolt_keeper"], res=256, size=13, edge_r=0.12, ao=0.01, bevel=0.05),
    dict(id="P15", objs=["P15_easel", "P15_easel__frame"], res=512, size=30, edge_r=0.2, ao=0.02, bevel=0.07),
    dict(id="P07", objs=["P07_dev_tray_0"], res=512, size=30, edge_r=0.2, ao=0.03, bevel=None, clones=[("P07_dev_tray_0", "P07_dev_tray_%d" % k) for k in (1, 2, 3)]),
    dict(id="P10", objs=["P10_tongs_0"], res=256, size=18, edge_r=0.1, ao=0.01, bevel=0.03, clones=[("P10_tongs_0", "P10_tongs_%d" % k) for k in (1, 2, 3)]),
    dict(id="P12", objs=["P12_dev_tank", "P12_dev_tank__lid", "P12_dev_tank__reel"], res=512, size=11, edge_r=0.15, ao=0.012, bevel=0.05),
]

t00 = time.time()
for g in G:
    if only and g["id"] not in only:
        continue
    t0 = time.time()
    if g.get("pre"):
        g["pre"]()
    over = g.get("over", {})

    def kept(mn, over=over):
        p = over.get(mn, mn)
        return not isinstance(p, dict) and PRESETS.get(p) is None

    for n in g["objs"]:
        me = bpy.data.objects[n].data
        if g.get("bevel"):
            auto_bevel(me, g["bevel"], skip_mats=[m.name for m in me.materials if m and kept(m.name)])
        mark_sharp(me)
    bake_group(g)
    for main, clone in g.get("clones", []):
        clone_to(main, clone, kept)
    print("GROUP", g["id"], "sec", round(time.time() - t0, 1))

# 쓰이지 않게 된 것 치우기
for me in [m for m in bpy.data.meshes if m.users == 0]:
    bpy.data.meshes.remove(me)
for o in bpy.data.objects:
    if o.name.startswith("POL_"):
        bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, dst))
print("TOTAL sec", round(time.time() - t00, 1))
for r in geo.REPORT:
    print("REPORT", r)
