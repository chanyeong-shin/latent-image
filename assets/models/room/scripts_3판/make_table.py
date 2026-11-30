# make_table.py : 04_export.py 가 남긴 nodes_3.json, 01_remove.py 가 남긴 removed.json 으로 assets/models/room/3판_노드표.md 를 만든다 (보통 파이썬)
# python make_table.py
import json, os, re, shutil, sys

W = r"C:\Users\scysc\AppData\Local\Temp\claude\roomwork"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOM = os.path.dirname(HERE)
nodes = json.load(open(os.path.join(W, "nodes_3.json"), encoding="utf-8"))
removed = json.load(open(os.path.join(W, "removed.json"), encoding="utf-8"))
by = {n["name"]: n for n in nodes}

# 노드 이름(앞부분) → (무엇, 유니티에서의 움직임, 쓰는 단계)
INFO = [
    ("F02_desk__drawer__front", "서랍 앞판 (원래 책상 텍스처)", "", "c-01"),
    ("F02_desk__drawer_cavity", "서랍이 빠진 뒤 보이는 책상 속 어두운 칸", "", "c-01"),
    ("F02_desk__drawer", "책상 둘째 서랍(남쪽 서랍 기둥). 안에 천에 싸인 카메라와 호박색 필터", "열기: 자기 축 Translate(0, 0, +0.32) (블렌더 로컬 -Y 32cm = 방의 서쪽으로)", "c-01"),
    ("P18_film_camera__rewind_crank__arm", "되감기 손잡이의 접힌 팔", "펴기: localEulerAngles.z 0 → 180 (블렌더 로컬 Y 180도)", "c-03"),
    ("P18_film_camera__rewind_crank", "되감기 손잡이 (위 왼쪽)", "돌리기: 자기 Y 축 (블렌더 로컬 Z). 2바퀴 반", "c-03"),
    ("P18_film_camera__rewind_button", "밑 되감기 단추", "누르기: Translate(0, +0.0008, 0)", "c-03"),
    ("P18_film_camera__back_door", "뒤 뚜껑 (경첩 = 쥔 사람 오른쪽 끝)", "열기: localEulerAngles.y 0 → +110 (블렌더 로컬 Z)", "c-02, c-03"),
    ("P18_film_camera", "N08 그날 카메라. 35mm SLR, 폭 14.2cm, 50mm 렌즈. 서랍의 자식", "", "c-01 ~ c-03"),
    ("T09_camera_sticker", "카메라 뒤 종이테이프 딱지 (뒤 뚜껑의 자식)", "", "c-02"),
    ("N09_film_canister__leader", "카메라 안에 걸린 필름 끝", "다 감으면 끔", "c-03"),
    ("N09_film_canister", "N09 필름 통 (카메라 왼쪽 칸)", "꺼내기: 뒤 뚜껑을 연 뒤 자유롭게", "c-03, e-01"),
    ("N07_camera_cloth__flat__hidden", "N07 펼친 천 (카메라를 꺼낸 뒤)", "시작할 때 꺼 둠", "c-01"),
    ("N07_camera_cloth", "N07 카메라를 싼 천 (카메라를 덮고 있음)", "카메라를 집으면 끄고 __flat 을 켠다", "c-01"),
    ("P23_safelight_filters", "P23 호박색 필터 한 장 (서랍 속)", "집으면 끄고 F14_safelight__filter_amber__hidden 을 켠다", "c-01, g-02"),
    ("F14_safelight__filter_amber__hidden", "안전등 앞에 끼워진 호박색 필터", "시작할 때 꺼 둠. g-02 에서 켬", "g-02"),
    ("P12_dev_tank__lid", "탱크 뚜껑", "풀기: localEulerAngles.y -30, 들기: Translate(0, +0.06 이상, 0)", "c-01, e-01, e-02"),
    ("P12_dev_tank__reel", "N09 현상 릴 (탱크 안, 위에 열쇠가 놓여 있음)", "꺼내기: Translate(0, +0.12 이상, 0). 감을 때 자기 Y 축으로 돎", "e-01"),
    ("P12_dev_tank", "현상 탱크. 검은 원통 지름 10 × 높이 11.7cm", "", "c-01, e-01, e-02"),
    ("P15_easel__frame", "이젤 틀 (경첩 = 벽 쪽 끝)", "들기: localEulerAngles.x 0 → +60 (블렌더 로컬 X -60도)", "g-02"),
    ("P15_easel", "인화 이젤. 받침판 26×31cm, 확대기 받침판 위", "", "g-02"),
    ("N13_print_easel__hidden", "이젤 위 인화지", "시작할 때 꺼 둠", "g-02"),
    ("P11_graduate__liquid", "실린더 안의 액체", "높이: localScale.y 0 → 1 (1 = 눈금 20칸 = 18cm). 지금 0.002", "d-02"),
    ("P11_graduate", "계량 실린더. 투명, 눈금 20칸(칸마다 0.9cm, 5칸마다 긴 눈금)", "", "d-02"),
    ("P08_chem_bottle_0", "원액 병: 현상액 (뚜껑 따로, 재질 칸 T08_label_0 / T08_tape_0)", "", "d-02"),
    ("P08_chem_bottle_1", "원액 병: 정지액", "", "d-02"),
    ("P08_chem_bottle_2", "원액 병: 정착액", "", "d-02"),
    ("P08_chem_bottle_3", "조색액 병 (엄마만 쓰던 것, 작고 검은 병)", "", "d-02"),
    ("P08_chem_bottle_4", "세정액 병 (흰 통, 빨간 뚜껑)", "", "d-02"),
    ("N15_storage_bottle_", "N15 보관 병 (탄 약을 담는 병, 재질 칸 T08_tape_storage_N)", "", "d-02, e-02, h-01"),
    ("__cap", "병 뚜껑", "열기: 자기 Y 축으로 돌리고 Translate(0, +0.03, 0)", "d-02, e-02"),
    ("P07_dev_tray_0", "트레이: 현상액 (30×25×5.5cm, 남쪽 날개판)", "", "h-01, h-02"),
    ("P07_dev_tray_1", "트레이: 정지액 (싱크 안)", "", "h-01"),
    ("P07_dev_tray_2", "트레이: 정착액 (싱크 안)", "", "h-01"),
    ("P07_dev_tray_3", "트레이: 수세 (북쪽 날개판)", "", "i-01"),
    ("__liquid__hidden", "트레이 수면", "시작할 때 꺼 둠. 약을 부으면 켬", "h-01"),
    ("N13_print_tray_", "트레이 속 인화지", "시작할 때 꺼 둠", "h-01, h-02"),
    ("P10_tongs_", "집게 (트레이 테두리에 걸쳐 놓음, 끝 색 재질 P10_tip_N). _3 은 새로 생김(수세)", "", "h-01"),
    ("F05_enlarger__focus_knob", "N12 초점 손잡이 (렌즈 대 북쪽 옆)", "돌리기: 자기 Z 축 (블렌더 로컬 Y)", "g-02"),
    ("F05_enlarger__neg_carrier", "N12 필름 끼우개 (머리 아래, 남쪽으로 빠짐)", "빼기: Translate(0, 0, +0.14) (블렌더 로컬 -Y 14cm)", "g-02, h-02"),
    ("F05_enlarger__filter_drawer", "램프 집 필터 서랍 (머리 앞면)", "빼기: Translate(0, 0, +0.06)", "g-02"),
    ("N10_film_strip_carrier__hidden", "N10 필름 띠 3컷 (끼우개 위)", "시작할 때 꺼 둠", "g-02, h-02"),
    ("N10_film_strip_lightbox__hidden", "N10 필름 띠 3컷 (라이트박스 위)", "시작할 때 꺼 둠", "f-01"),
    ("N10_film_strip_line__hidden", "N10 필름 띠 3컷 (건조줄에 걸림)", "시작할 때 꺼 둠", "e-02, f-01"),
    ("R11_vent", "빈 노드. 옛 환기구 이름을 남긴 환풍기 묶음(자식 N01, N02)", "", "b-04, k-05"),
    ("N01_fan__rotor", "환풍기 날개", "돌기: 자기 Z 축 (블렌더 로컬 Y)", "b-04, k-05"),
    ("N01_fan", "N01 환풍기 본체 35×35×9cm (보호 살 포함)", "", "b-04, k-05"),
    ("N02_fan_cover__dust", "덮개에 낀 먼지 판", "턴 뒤 끔", "k-05"),
    ("N02_fan_cover", "N02 덮개(먼지망, 나사 4)", "떼기: Translate(0, 0, +0.06 이상) 또는 끔", "k-05"),
    ("N03_fan_switch__lever", "스위치 레버", "localEulerAngles.x -25 = 꺼짐(지금), +25 = 켜짐", "b-04, k-05"),
    ("N03_fan_switch__glow", "스위치 야광 점 (재질 g3_glow_dot)", "", "b-03, b-04"),
    ("N03_fan_switch", "N03 환풍기 스위치 7×11.5cm", "", "b-04, k-05"),
    ("N04_breaker_box__lever_0", "차단기 레버 '등'", "localEulerAngles.x +30 = 올림(지금), -30 = 떨어짐", "k-05"),
    ("N04_breaker_box__lever_1", "차단기 레버 '환'", "localEulerAngles.x +30 = 올림(지금), -30 = 떨어짐", "b-04, k-05"),
    ("N04_breaker_box__lever_2", "차단기 레버 '콘'", "localEulerAngles.x +30 = 올림(지금), -30 = 떨어짐", "k-05"),
    ("N04_breaker_box__door", "차단기함 문 (경첩 = 보는 사람 오른쪽)", "열기: localEulerAngles.y 0 → +120", "b-04, k-05"),
    ("N04_breaker_box", "N04 차단기함(두꺼비집) 24×32×8cm, 철문 오른쪽 벽", "", "b-04, k-05"),
    ("T10_breaker_label_", "T10 차단기 딱지 (등 / 환 / 콘)", "", "k-05"),
    ("N05_door_bolt__bar", "빗장 막대 (손잡이 끝에 야광 점)", "잠그기: Translate(-0.035, 0, 0) (블렌더 로컬 +X 3.5cm, 문틀 쪽)", "b-02, j-06"),
    ("N05_door_bolt_keeper", "문틀의 빗장 받이 (R04_door_frame_r 의 자식)", "", "b-02"),
    ("N05_door_bolt", "N05 문 빗장 13×4.6cm (R04_door_leaf 의 자식이라 문과 함께 돈다)", "", "b-02, j-06"),
    ("N06_floor_cloth", "N06 문 앞 바닥 천", "", "b-01"),
    ("N16_photo_frame__picture", "액자 속 사진 평면 (재질 N16_photo)", "", "j-02, j-05"),
    ("N16_photo_frame__hidden", "N16 웃는 엄마 사진 액자 19×24cm, 동쪽 벽 북쪽 끝 1.5m", "시작할 때 꺼 둠. 희망 엔딩 뒤 켬", "j-02, j-05"),
    ("N13_print_line_", "N13 건조줄의 인화지 (집게 __pin 포함)", "시작할 때 꺼 둠", "i-01, j-02"),
    ("N14_torn_photo_", "N14 찢어진 사진 조각 (바닥)", "시작할 때 꺼 둠. 살해 엔딩 뒤 타이틀 방", "j-01, j-03, j-05"),
    ("N11_torn_film_", "N11 찢어진 필름 조각 (바닥)", "시작할 때 꺼 둠", "h-02, j-03, j-05"),
    ("T11_newspaper__hidden", "T11 신문 (책상 위)", "시작할 때 꺼 둠", "j-03"),
    ("D11_process_chart", "T04 엄마 순서표 판 (이름은 그대로, 재질 T04_order_sheet 로 새로)", "", "d-02, d-04"),
    ("T05_fan_warning", "T05 인쇄 경고문 「환 기」", "", "b-04, d-04"),
    ("T06_fan_note", "T06 환풍기 아래 엄마 쪽지", "", "b-04, d-04, k-05"),
    ("T07_note_", "T07 엄마 잔소리 쪽지 (가~자)", "", "d-03"),
    ("R08_bulb__pull_cord", "전구 당김 줄 (길이 62cm, 끝 높이 1.53m)", "당기기: Translate(0, -0.03, 0) 뒤 되돌림", "i-01"),
    ("P14_light_box__glass", "라이트박스 유백 판 (재질 P14_light_box__opal, 발광을 켤 곳)", "", "f-01"),
    ("F03_wing_board_", "싱크대 날개판 (물받이판 + 다리·가로대, 새로 만듦)", "", "d ~ i"),
    ("F10_flat_file", "도면함. 사슬·자물쇠 없는 5단 철제 서랍장으로 다시 만듦 (66.6×57×110cm)", "", "배경"),
]
CHANGED = [
    ("F05_enlarger", "기둥이 벽 쪽에 서도록 90도 돌리고 0.8배. 받침판 61×48cm 가 작업대 윗면 위에 놓임(전에는 1cm 파묻힘). 높이 88cm"),
    ("F03_sink_counter", "날개 자리(|y|>0.52m)의 얇은 틀·삐져나온 조각을 지움. 다리와 가로대는 F03_wing_board_s/n 에 들어 있음"),
    ("F02_desk", "둘째 서랍 앞판을 잘라 F02_desk__drawer 로 분리. 몸통에는 구멍이 남고 F02_desk__drawer_cavity 가 속을 막음"),
    ("P14_light_box", "몸통 그대로. 얼룩진 윗면 위에 P14_light_box__glass 를 덮음"),
    ("P04_key", "책상 위 → 현상 탱크 안(릴 위)으로 옮김"),
    ("F01_chair", "방 가운데 → 책상 앞(무릎 칸)으로 옮김, 책상을 향함"),
    ("D17_calendar", "바닥 → 책상 위 동쪽 벽 1.5m 에 걺"),
    ("C03_water_bottle", "싱크대 위 → 싱크대 아래 선반으로 옮김(약병 자리를 비움)"),
    ("P16_loupe", "라이트박스 유백 판 두께(4.5mm)만큼 올림"),
    ("P09_timer", "새 날개판 높이에 맞춰 2mm 내림"),
    ("P08_chem_bottle_5 ~ 8", "옛 생성 병 4개는 싱크대 아래에 그대로 둠(배경). 0~4 는 새 병으로 바뀜"),
]


def info(name):
    for k, what, move, step in INFO:            # 1) 같은 이름
        if name == k:
            return what, move, step
    if name.endswith("__pin"):
        return ("건조줄 집게 (인화지의 자식)", "", "i-01")
    for k, what, move, step in INFO:            # 2) 끝이 같은 부품 (__cap 등)
        if k.startswith("__") and name.endswith(k):
            return what, move, step
    for k, what, move, step in INFO:            # 3) 번호가 붙는 묶음
        if k.endswith("_") and name.startswith(k):
            return what, move, step
    return None


def size(n):
    s = n.get("size_cm")
    return "–" if not s else "%g × %g × %g" % tuple(s)


L = []
A = L.append
A("# 3판 노드표 (room_layout_3판.glb)")
A("")
A("- 만든 날: 2026-11-29. 원본 `blender_work/room_layout.blend`(레포 밖) → `assets/models/room/room_3판_v1.blend` → `unity/Assets/Room/room_layout_3판.glb`")
A("- 다시 만들기: `assets/models/room/scripts_3판/README.md` 순서대로. 옛 `room_layout.glb` 는 그대로 있다.")
A("- 노드 %d개(옛 것 280개), 삼각형 약 %d만 개(옛 것 약 130만), 파일 165MB(옛 것 420MB)." % (len(nodes), round(sum(n["tris"] for n in nodes) / 10000)))
A("")
A("## 읽는 법")
A("")
A("- **좌표**: 블렌더 (x, y, z) = 유니티 (-x, z, -y). 블렌더에서 x 는 서(-)/동(+), y 는 남(-)/북(+, 철문 쪽), z 는 위.")
A("- **크기**: 그 노드 메시만의 방 기준 가로(x) × 세로(y) × 높이(z) cm. 자식은 포함하지 않는다.")
A("- **움직임**: 유니티 기준으로 적었다. `Translate(...)` 는 `transform.Translate(v, Space.Self)`(m), 각도는 `localEulerAngles`. 블렌더 로컬 축과의 관계는 X → 유니티 -X, Y → 유니티 -Z, Z → 유니티 +Y 이고, 블렌더 Z 회전 +θ = 유니티 Y +θ, 블렌더 X 회전 +θ = 유니티 X -θ, 블렌더 Y 회전 +θ = 유니티 Z -θ. **부호는 블렌더에서만 확인했고 유니티에서는 돌려 보지 않았다.** 각 부품의 원점은 경첩·축에 있다.")
A("- **`__hidden`**: 이름 끝(또는 부모 이름 끝)이 `__hidden` 인 노드는 게임을 시작할 때 꺼 두는 것이다. glb 안에서는 모두 보이는 상태라 유니티에서 꺼야 한다.")
A("- **이름 규칙**: `<id>__<부품>`. `SetupFreeWalk.Matches()` 가 `id_` 로 시작하는 이름을 같은 물건으로 묶으므로 부품을 눌러도 그 id 의 핫스팟이 된다.")
A("- **충돌 상자(COL_*)**: glb 에 들어 있지 않다. `Editor/SetupFreeWalk.cs` 가 방의 맨 위 노드 가운데 이름이 F·C01·P01 로 시작하고 바닥에 선 것마다 `COL_<이름>` 을 만든다. 아래 '충돌 상자' 절 참고.")
A("")
A("## 1. 새로 생긴 노드")
A("")
A("| 노드 | 부모 | 무엇 | 크기(cm) | 움직임 (유니티) | 쓰는 단계 |")
A("| --- | --- | --- | --- | --- | --- |")
new = [n for n in nodes if n["gen3"]]
unknown = []
for n in sorted(new, key=lambda n: n["name"]):
    i = info(n["name"])
    if i is None:
        if n["name"].endswith("__pin"):
            i = ("건조줄 집게 (인화지의 자식)", "", "i-01")
        else:
            unknown.append(n["name"]); i = (n.get("note") or "", "", "")
    A("| `%s` | %s | %s | %s | %s | %s |" % (n["name"], "`%s`" % n["parent"] if n["parent"] else "–", i[0], size(n), i[1] or (n.get("motion") or "–"), i[2] or "–"))
A("")
A("## 2. 바뀐 노드 (이름은 그대로)")
A("")
A("| 노드 | 무엇이 바뀌었나 |")
A("| --- | --- |")
for k, v in CHANGED:
    A("| `%s` | %s |" % (k, v))
A("")
A("같은 이름으로 새로 만든 것(1절에 있음): `P18_film_camera`, `P12_dev_tank`, `P15_easel`, `P11_graduate`, `P07_dev_tray_0~3`, `P10_tongs_0~2`, `P08_chem_bottle_0~4`, `P23_safelight_filters`, `F03_wing_board_s/n`, `F10_flat_file`, `D11_process_chart`, `R11_vent`.")
A("")
A("## 3. 지운 노드")
A("")
A("| 묶음 | 지운 것 |")
A("| --- | --- |")
for why, names in removed.items():
    if why.startswith("새 모델로"):
        continue
    if names:
        A("| %s | %s |" % (why, ", ".join("`%s`" % x for x in names)))
A("")
A("조명 노드 `light_bulb`, `light_bulb_pool`, `light_safelight`, `light_window` 는 그대로 들어 있다. 옛 조명 묶음 `LockDialGlow`·`LockNook`·`Act3a_Green` 은 glb 가 아니라 `BuildDarkroomScene.cs` 가 만드는 것이라 유니티에서 빼야 한다.")
A("")
A("## 4. 임시로 누르던 물건 → 진짜 노드")
A("")
A("| 단계 | 지금 `steps3.json` 이 가리키는 것 | 새 glb 에서 | 바꿀 이름 |")
A("| --- | --- | --- | --- |")
for r in [
    ("b-02, j-06 빗장", "`P25_inner_lock_timer`", "없음(지움)", "`N05_door_bolt` (막대 `N05_door_bolt__bar`)"),
    ("b-04 환풍기 스위치", "`R11_vent`", "있음(환풍기 묶음 전체). 그대로 두면 환풍기를 누르게 된다", "`N03_fan_switch`"),
    ("k-05 먼지망", "`R11_vent`", "있음", "`N02_fan_cover`"),
    ("k-05 두꺼비집", "`F15_in_use_lamp`", "있음(문 위 등 그대로)", "`N04_breaker_box` (가운데 레버 `N04_breaker_box__lever_1`)"),
    ("c-01 서랍", "`F02_desk`", "있음. 서랍 부품 `F02_desk__drawer` 가 같은 핫스팟에 묶인다", "그대로"),
    ("c-02 ~ c-03 카메라", "`P18_film_camera`", "있음(서랍 속, 천 `N07_camera_cloth` 아래)", "그대로. 서랍이 닫혀 있으면 누를 수 없다"),
    ("d-02 약 타기", "`C04_chem_jug`", "있음(바닥의 통 그대로)", "`P08_chem_bottle_0~4`, `P11_graduate`, `N15_storage_bottle_0~2`"),
    ("h-01 집게", "`P10_tongs_0~2`", "있음 + `P10_tongs_3`", "그대로"),
    ("g-02 필터", "`P23_safelight_filters`", "있음(서랍 속)", "그대로"),
]:
    A("| %s | %s | %s | %s |" % r)
A("")
A("## 5. 충돌 상자 (COL_*)")
A("")
A("`SetupFreeWalk` 를 새 glb 로 다시 돌리면 저절로 이렇게 된다.")
A("")
A("- 없어지는 것: `COL_F06_*`(간이침대), `COL_F08_low_shelf`, `COL_F09_crate`, `COL_F13_backdrop_roll`, `COL_F16_*`, `COL_F17_bucket`, `COL_F18_folding_chair`, `COL_C01_box_closed`, `COL_P01_safe`.")
A("- 새로 생기는 것: `COL_F03_wing_board_s`, `COL_F03_wing_board_n`(싱크대 양 날개. 전에는 높이가 3cm 라 상자가 없었다), `COL_F10_flat_file`(새 서랍장).")
A("- 자리가 바뀌는 것: `COL_F01_chair`(책상 앞), `COL_F05_enlarger` 는 작업대 위라 전처럼 생기지 않는다.")
A("- 조심: `F02_desk__drawer`, `F05_enlarger__*`, `F14_safelight__filter_amber__hidden` 은 이름이 F 로 시작하는 맨 위 노드지만 바닥에서 0.5m 보다 높거나 높이 20cm 미만이라 상자가 생기지 않는다(규칙 그대로일 때).")
A("")
A("## 6. 종이·사진 평면")
A("")
A("전체 목록(재질 이름·크기·위치)은 `assets/models/room/3판_종이_목록.txt`. 모든 평면은 UV 0..1 이고 재질 하나씩을 갖는다. 사진은 어디서나 12.7 × 17.8cm.")
open(os.path.join(ROOM, "3판_노드표.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
shutil.copyfile(os.path.join(W, "papers_list.txt"), os.path.join(ROOM, "3판_종이_목록.txt"))
sys.stdout.reconfigure(encoding="utf-8")
print("table rows", len(new), "unknown", unknown)
