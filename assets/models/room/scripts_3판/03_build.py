# 03_build.py : B·C 단계. 고친 모델·새 소품·종이 평면을 방에 놓는다. roomA.blend → roomB.blend
# sh run.sh 03_build.py
import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import *
import fix_generated as FG
import props_a as PA
import props_b as PB
import papers as PP

bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "roomA.blend"))
for o in [o for o in bpy.data.objects if o.name.startswith("DBG_")]:     # 옛 길찾기 확인용 구슬 (내보내지 않는 것)
    bpy.data.objects.remove(o)
std_mats()
upd = bpy.context.view_layer.update

# ---- 통짜 모델 손보기
FG.fix_cabinet()
FG.fix_sink()
FG.fix_lightbox()
FG.fix_enlarger_pose()
FG.enlarger_parts(dict(drawer=(-165.3, 255.5, 150.0), carrier=(-193.0, 222.4, 142.6), knob=(-195.0, 253.6, 139.6)))
drawer = FG.fix_desk_drawer()
upd()

# ---- 서랍 속: 천에 싸인 카메라 + 호박색 필터 (서랍의 자식이라 함께 밀린다)
cam = PA.camera(drawer, (0, 13.5, 1.35), (0, 0, 12))
PA.cloth("N07_camera_cloth", 23.5, 17.0, drawer, (0, 12.2, 1.32), (0, 0, 12), lump=(-7.7, 7.7, -5.0, 3.9, 9.9), seed=3)
PA.cloth("N07_camera_cloth__flat__hidden", 30.0, 21.0, drawer, (0, 13.0, 1.3), (0, 0, 12), seed=5)
PA.amber_filter("P23_safelight_filters", drawer, (1.0, 32.5, 1.32), (0, 0, 90))
f = PA.amber_filter("F14_safelight__filter_amber__hidden", None, (-204.9, 0.0, 194.5), (0, 90, 0))
f["note"] = "안전등 앞에 끼운 호박색 필터. g-02 에서 켠다 (붉은 창을 덮는다)"

# ---- 싱크대 위
Z_WING = 89.8
tank = PA.tank((-213.0, 88.0, Z_WING), (0, 0, 90))
key = bpy.data.objects["P04_key"]                 # 열쇠는 탱크 안, 릴 위에 눕혀 둔다
upd()
mn, mx = world_bbox(tree(key))
key.location += Vector((-2.13, 0.88, 0.898 + 0.0505)) - Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
PA.graduate((-213.0, -51.5, Z_WING), (0, 0, 90))
PA.bottles(Z_WING, 89.6)
TR = [(-184.0, -76.0, Z_WING), (-190.5, -21.0, 65.2), (-190.5, 21.0, 65.2), (-184.0, 76.0, Z_WING)]
for k, p in enumerate(TR):
    PA.tray(k, p)
    PA.tongs(k, p)
for n, dz in (("P09_timer", -0.002),):
    bpy.data.objects[n].location.z += dz
bpy.data.objects["C03_water_bottle"].location = (-2.05, -0.30, 0.2215)       # 생수병: 약병 자리를 비우고 아래 선반으로
bpy.data.objects["P16_loupe"].location.z += 0.0045                           # 루페: 새 유백 판 위로
bpy.data.objects["P16_loupe_ring"].location.z += 0.0045

# ---- 확대기 받침판 위의 이젤
PA.easel((-188.5, 240.0, 95.95), (0, 0, 90))

# ---- 벽·문·천장
PB.fan()
PB.fan_switch()
PB.breaker_box()
PB.door_bolt()
PB.photo_frame()
PA.bulb_cord()
PA.cloth("N06_floor_cloth", 40.0, 20.0, None, (62.0, 283.0, 0.0), (0, 0, 6), color="cloth_blue", seed=9)

# ---- 남기는 가구 자리 옮기기 (사용자 결정: 의자 하나 + 안락의자)
ch = bpy.data.objects["F01_chair"]
ch.location = (1.30, 1.52, 0.0)
ch.rotation_euler = (0, 0, math.radians(CHAIR_ROT if "CHAIR_ROT" in globals() else -90))
cal = bpy.data.objects["D17_calendar"]            # 달력: 바닥에 있던 것을 책상 위 벽에 건다
cal.location = (2.246, 1.30, 1.50)
cal.rotation_euler = (math.radians(90), 0, math.radians(-90))

upd()
PP.all_papers()
upd()
PP.write_list(os.path.join(W, "papers_list.txt"))

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, "roomB.blend"))
print("BUILD DONE objects", len(bpy.data.objects), "gen3", len([o for o in bpy.data.objects if TAG in o.keys()]))
