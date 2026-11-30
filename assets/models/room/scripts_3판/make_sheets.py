# make_sheets.py : render_all.sh 의 결과를 확인용 묶음 그림으로 만든다 (보통 파이썬)
# python make_sheets.py      → docs/design_review/research/방_3판/*.jpg
import os
from sheet import sheet

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
DST = os.path.join(REPO, "design_review", "research", "방_3판")
OLD = os.path.join(REPO, "design_review", "research", "모델점검_2026-11-29", "낱장")
os.makedirs(DST, exist_ok=True)

sheet(os.path.join(DST, "방_전체.jpg"), 4, [
    "R_sw.jpg=남서 구석에서 (눈높이 1.6m, 중립 조명)", "R_se.jpg=남동 구석에서", "R_nw.jpg=북서(확대기 옆)에서", "R_ne.jpg=북동(문 옆)에서",
    "Rred_sw.jpg=남서 · 붉은 안전등 느낌", "Rred_se.jpg=남동 · 붉은 안전등 느낌", "Rred_nw.jpg=북서 · 붉은 안전등 느낌", "Rred_ne.jpg=북동 · 붉은 안전등 느낌",
    "R_top.jpg=위에서 (시작 상태, 위가 북쪽)", "Rh_top.jpg=위에서 (꺼 두는 것까지 모두 켬)", "Rh_line.jpg=건조줄 사진 세 장 (켠 모습)", "R_door.jpg=철문: 빗장·차단기함·바닥 천",
], cell=640, title="방 3판 전체 — room_layout_3판.glb 로 내보낸 방 (블렌더 렌더)")

A = [
    "R_cam_a.jpg=P18 카메라 · 앞 (폭 14.2cm)", "R_cam_b.jpg=P18 카메라 · 뒤 (딱지 T09)", "R_cloth.jpg=N07 카메라를 싼 천",
    "Ro_cam_open.jpg=뒤 뚜껑 열림 + 필름 통 N09", "Ro_cam_top.jpg=위에서: 되감기 손잡이(폄)", "Ro_drawer_p.jpg=제자리: 연 서랍 속 카메라·필터",
    "R_desk_a.jpg=F02 책상 (서랍 닫힘)", "Ro_drawer.jpg=F02 둘째 서랍 열림 (32cm)", "R_desk.jpg=제자리: 책상·의자·달력",
    "R_tank_a.jpg=P12 현상 탱크 (지름 10 × 11.7cm)", "Ro_tank_open.jpg=뚜껑 엶: 릴 위의 열쇠", "R_tank_p.jpg=제자리: 북쪽 날개판, 타이머 옆",
    "R_easel_a.jpg=P15 이젤 (26 × 31cm)", "Ro_easel_open.jpg=틀 듦 + 인화지", "R_bench.jpg=제자리: 확대기 받침판 위",
    "R_grad_a.jpg=P11 계량 실린더 (눈금 20칸)", "Ro_grad_liq.jpg=액체 높이 0.6", "R_sinkS.jpg=제자리: 약병 줄 끝",
]
B = [
    "R_bott_a.jpg=P08 세정액·조색액·원액 병 셋", "R_stor.jpg=N15 보관 병 셋", "R_sink.jpg=제자리: 싱크대 뒤쪽 줄",
    "R_tray_a.jpg=P07 트레이 30×25 + P10 집게", "R_tray_b.jpg=트레이 · 옆에서", "R_trays.jpg=제자리: 현상·정지·정착·수세",
    "R_enl_a.jpg=F05 확대기 (기둥이 벽 쪽) + 이젤", "R_enl_b.jpg=F05 확대기 · 남쪽에서", "R_enl_p.jpg=제자리: 확대기 머리",
    "Ro_carrier_p.jpg=N12 필름 끼우개 뺌 (필름 띠)", "Ro_knob_p.jpg=N12 초점 손잡이", "Ro_fdrawer_p.jpg=필터 서랍 뺌",
    "R_fan_a.jpg=R11 환풍기 + 덮개 N02 (먼지)", "Ro_fan_open.jpg=덮개 뗌: 날개 N01", "R_fanwall.jpg=제자리: 서쪽 벽 2.3m",
    "R_sw_a.jpg=N03 환풍기 스위치 (꺼짐)", "Ro_sw_on.jpg=N03 켜짐", "R_sw_p.jpg=제자리: 벽 1.3m",
]
C = [
    "R_brk_a.jpg=N04 차단기함 (문 닫힘)", "Ro_brk_open.jpg=문 엶: 레버 등·환·콘", "R_brk_p.jpg=제자리: 철문 오른쪽 1.5m",
    "R_bolt_a.jpg=N05 문 빗장 (풀림)", "Ro_bolt_lock.jpg=N05 잠김 (막대 3.5cm)", "R_bolt_p.jpg=제자리: 손잡이 위",
    "R_lb_a.jpg=P14 라이트박스 (깨끗한 유백 판)", "Rh_lb_h.jpg=필름 띠 N10 올림", "R_lb_p.jpg=제자리: 작업대 남쪽 끝",
    "R_sink_a.jpg=F03 싱크대 + 새 날개판·다리", "R_sink_b.jpg=F03 · 끝에서", "R_wall_p.jpg=제자리: 싱크대와 벽의 쪽지",
    "R_cab_a.jpg=F10 도면함 (사슬 없음, 민무늬 칠)", "R_cab_b.jpg=F10 · 옆에서", "R_cab_p.jpg=제자리",
    "R_filt_a.jpg=P23 호박색 필터 (서랍 속)", "Rh_safel.jpg=F14 안전등에 끼운 모습", "R_safel.jpg=F14 안전등 (처음: 붉은 창)",
]
D = [
    "R_cord_a.jpg=R08 전구 + 당김 줄", "R_cord_p.jpg=제자리: 방 가운데", "Rh_deskH.jpg=T11 신문 (책상 위, 켠 모습)",
    "Rh_frame_a.jpg=N16 액자 (19 × 24cm)", "Rh_frame_p.jpg=제자리: 동쪽 벽 북쪽 끝 1.5m", "Rh_line.jpg=N13 건조줄 사진 세 장",
    "R_warn_p.jpg=T05 경고문 · T06 쪽지 · 스위치", "Rh_trays.jpg=트레이 수면 + 인화지 N13", "Rh_floor.jpg=N14 찢어진 사진 · N11 필름 (바닥)",
]
for i, items in enumerate((A, B, C, D), 1):
    sheet(os.path.join(DST, "새소품_%02d.jpg" % i), 3, items, cell=560,
          title="새 소품·고친 모델 %d/4 — 따로 본 것 2장 + 방 안 제자리 1장" % i)

pairs = [("P18", "R_cam_a.jpg", "카메라 14cm·50mm·부품 분리"), ("P12", "Ro_tank_open.jpg", "탱크: 원통 + 뚜껑·릴"),
         ("P15", "Ro_easel_open.jpg", "이젤: 받침판 + 경첩 틀"), ("R11", "Ro_fan_open.jpg", "환풍기: 본체·날개·덮개"),
         ("P14", "R_lb_a.jpg", "라이트박스: 깨끗한 유백 판"), ("P11", "Ro_grad_liq.jpg", "실린더: 투명·눈금·액체"),
         ("F03", "R_sink_a.jpg", "싱크대: 물받이판·다리"), ("F10", "R_cab_a.jpg", "도면함: 사슬 없이 다시 만듦"),
         ("F05", "R_enl_a.jpg", "확대기: 방향·크기 + 부품"), ("F02", "Ro_drawer.jpg", "책상: 서랍이 열림"),
         ("P07", "R_tray_a.jpg", "트레이 30×25 + 집게"), ("P08", "R_bott_a.jpg", "약병: 종류별 + 뚜껑 분리")]
items = []
for k, after, label in pairs:
    items.append(os.path.join(OLD, k + "_iso0.jpg") + "=전 · " + k)
    items.append(after + "=후 · " + label)
items += ["before_se.jpg=전 · 방 (남동 구석에서)", "R_se.jpg=후 · 방 (남동 구석에서)", "before_top.jpg=전 · 위에서", "R_top.jpg=후 · 위에서"]
sheet(os.path.join(DST, "고친것_전후.jpg"), 4, items, cell=520, title="고친 모델 전 · 후 (왼쪽이 전, 오른쪽이 후)")
