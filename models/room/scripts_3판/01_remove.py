# 01_remove.py : A 단계. 옛 이야기 소품을 지운다. room_src.blend → roomA.blend
# sh run.sh 01_remove.py
import bpy, os, sys, json, fnmatch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import *

bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "room_src.blend"))

# 적용_계획 X01~X15 + 사용자 결정(배경지·재단기, 의자·선반·궤짝·상자, 실사 얼굴 사진)
REMOVE = {
    "X01 계획 벽": ["R10_planning_board", "R10_plan_today"],
    "X02 감시 사진": ["D07_*", "D14_contact_sheet"],
    "X03 지도·시간표": ["D13_timetable", "D13_street_map"],
    "X04 금고·키패드": ["P01_safe", "R05_*"],
    "X05 카세트·녹음기": ["P02_cassette_*", "P03_cassette_recorder", "P24_cassette_splicer"],
    "X06 핀홀 카메라": ["P26_diy_camera_kit", "P04_key_2"],
    "X08 옛 단서": ["D01_id_card", "P19_pill_bottle", "D04_burnt_record", "D15_third_person_note", "D16_plan_drawing",
                 "D03_newspaper", "D02_graduation_photo"],
    "X09 거울": ["F16_covered_mirror", "D05_mirror_memo"],
    "X10 초·라이터·양동이": ["P21_candle", "P05_lighter", "F17_bucket"],
    "X11 지내던 흔적": ["F06_*", "C02_energy_bar", "C07_ashtray", "C08_broken_bottle", "C06_mug*"],
    "X12 깨진 액자": ["P06_photo_frame_broken"],
    "X13 타이머 잠금": ["P25_inner_lock_timer"],
    "X14 줄의 옛 인화지·필름": ["D12_print_*", "R09_film_*"],
    "사용자 결정: 배경지·재단기": ["F13_backdrop_roll", "P17_cutter_*"],
    "사용자 결정: 남동쪽 정리(의자 하나·안락의자만 남김)": ["F18_folding_chair", "F08_low_shelf", "F09_crate", "C01_box_closed"],
    "실사 얼굴 사진": ["D10_mother_photo", "D10_test_strips"],
    "선반이 없어져 뜨는 옛 액자(N16 으로 새로 만듦)": ["P06_photo_frame"],
    "새 모델로 바꿀 것(B 단계에서 같은 이름으로 다시 만듦)": ["R11_vent", "P18_film_camera", "P12_dev_tank", "P15_easel", "P11_graduate",
                                             "F03_wing_board_*", "P07_dev_tray_*", "P10_tongs_*", "P23_safelight_filters",
                                             "P08_chem_bottle_0", "P08_chem_bottle_1", "P08_chem_bottle_2", "P08_chem_bottle_3", "P08_chem_bottle_4",
                                             "D11_process_chart"],
}
log = {}
names = [o.name for o in bpy.data.objects]
for why, pats in REMOVE.items():
    done = []
    for p in pats:
        for n in fnmatch.filter(names, p):
            o = bpy.data.objects.get(n)
            if o is None or o.name.startswith(("NAV_", "DBG_")):
                continue
            if o.parent and any(fnmatch.fnmatch(o.parent.name, q) for q in pats):
                continue          # 부모와 함께 지워진다
            if remove_tree(n):
                done.append(n)
    log[why] = done
    print(why, len(done), done[:6])

# 쓰는 곳이 없어진 메시·재질·그림 정리 (파일 크기)
for _ in range(3):
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

json.dump(log, open(os.path.join(W, "removed.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("LEFT objects", len([o for o in bpy.data.objects if not o.name.startswith(("NAV_", "DBG_"))]), "images", len(bpy.data.images))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, "roomA.blend"))
