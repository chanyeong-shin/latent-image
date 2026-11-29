# verify_glb.py : 내보낸 glb 를 빈 블렌더에 다시 불러 노드 수·이름을 세고 한 장 렌더한다 (내보내기 확인)
# sh run.sh verify_glb.py
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import *

bpy.ops.wm.read_factory_settings(use_empty=True)
GLB = args()[0] if args() else "room_layout_3.glb"          # v2 확인: sh run.sh verify_glb.py room_layout_3_v2.glb
bpy.ops.import_scene.gltf(filepath=os.path.join(W, GLB))
objs = list(bpy.data.objects)
names = [o.name for o in objs]
print("glb objects", len(objs), "mesh", len([o for o in objs if o.type == "MESH"]), "lights", len([o for o in objs if o.type == "LIGHT"]))
need = ["N01_fan", "N01_fan__rotor", "N02_fan_cover", "N03_fan_switch", "N03_fan_switch__lever", "N04_breaker_box", "N04_breaker_box__lever_1",
        "N05_door_bolt", "N05_door_bolt__bar", "P18_film_camera__back_door", "P12_dev_tank__lid", "P12_dev_tank__reel", "F02_desk__drawer",
        "F05_enlarger__focus_knob", "F05_enlarger__neg_carrier", "P11_graduate__liquid", "R08_bulb__pull_cord", "D11_process_chart", "R11_vent",
        "F05_enlarger", "P07_dev_tray_0", "P07_dev_tray_3", "P10_tongs_3", "R09_drying_line_0", "R04_door_handle", "F14_safelight", "F15_in_use_lamp"]
print("missing", [n for n in need if n not in names])
for n in ("N05_door_bolt", "P18_film_camera", "N03_fan_switch__lever", "F02_desk__drawer"):
    o = bpy.data.objects[n]
    print(n, "parent", o.parent.name if o.parent else None, "world", [round(v, 3) for v in o.matrix_world.translation])
bad = [o.name for o in objs if o.type == "MESH" and any(len(o.data.uv_layers) == 0 for _ in [0]) and o.name.startswith(("T0", "T1", "N13", "N14", "N10", "N11", "D11"))]
print("paper quads without UV", bad)
sc, cam, sun, pt, bg = render_setup((900, 900))
for o in objs:
    if o.type == "LIGHT":
        o.hide_render = True
    if "__hidden" in o.name or (o.parent and "__hidden" in o.parent.name):
        o.hide_render = True
sun.hide_render = True
bg.inputs[1].default_value = 0.5
for nm, pos, tgt in (("se", (1.95, -2.7, 1.6), (-1, 1.5, 1.1)), ("nw", (-1.3, 2.7, 1.6), (1, -1.5, 1.0))):
    cam.data.lens = 15
    look(cam, pos, tgt)
    pt.location = (pos[0], pos[1], pos[2] + 0.15)
    render(os.path.join(OUT, "glb%s_%s.jpg" % ("_v2" if "v2" in GLB else "", nm)))
print("VERIFY DONE")
