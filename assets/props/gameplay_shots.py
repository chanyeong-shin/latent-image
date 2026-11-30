"""Full playthrough storyboard of docs/기획/기획_마스터.md (2026-11-22): every step a player goes through, in order.
Used by assets/concept/darkroom_gameplay.py (image generation) and assets/props/assemble_room.py --story ACT (Blender setup of
the same shot: camera, act light rig, a few state changes).

Each shot: id, Korean title, act rig, camera (loc, target, lens mm), state flags, picture text.
State flags (Blender): door=deg (door leaf open angle), drawer (desk top drawer pulled), filter=amber|green
(safelight colour already swapped), hang (developed print on the drying line), proj (enlarger image on the wall),
bulb (bare bulb on), mirror_off (black cloth removed), burnt (print burnt black on the light box),
cards (board slots filled), safe_open, ending=A|B|C.
Room coordinates: +x east, +y north, metres, floor z=0. Eye height 1.6 m.
"""

E = 1.6  # eye height
SHOTS = [
    # ---- title & opening (master 3장 0.) ----
    ("G00_title", "타이틀: 카메라 뷰파인더 프레임 너머의 닫힌 철문 (2026-xx-xx)", "act0",
     ((0.6, -0.6, 1.55), (0.6, 3.0, 1.1), 35), {"key": ((0.6, 1.0, 2.3), (0.6, 2.95, 1.0), 25)},
     "Title screen of the game seen through a camera viewfinder frame: thin focusing marks and a date stamp area in the "
     "corners (no readable text), through it a heavy grey steel door at the end of a dark room, faint green keypad glow."),
    ("G01_enter", "오프닝: 문을 열고 계단 쪽에서 암실로 들어선다", "act0",
     ((0.6, 2.4, E), (0.0, -1.5, 1.0), 24), {"door": 70},
     "First-person view just inside a darkroom doorway, the heavy steel door swung open behind, faint hallway light from "
     "the stairs falling in a long wedge across a black-and-white checker floor into a pitch-dark room."),
    ("G02_close_door", "오프닝: 철문을 닫는다", "act0",
     ((0.15, 1.6, 1.6), (0.65, 3.0, 1.0), 24), {"door": 12, "key": ((0.2, 2.2, 2.2), (0.6, 2.95, 1.0), 15)},
     "First-person: hands pushing a heavy grey steel door shut from the inside, the last thin line of hallway light "
     "narrowing at the edge, rubber seals, darkness."),
    ("G03_timer_lock", "오프닝: 안쪽 타이머 잠금을 스스로 건다", "act0",
     ((0.62, 2.5, 1.35), (0.98, 2.95, 1.27), 40), {},
     "First-person close shot: a hand turns the white minute dial of a small black timer lock box on the inside of a "
     "steel door and the steel bolt slides shut; green keypad glow beside it."),
    ("G04_in_use", "오프닝: '사용 중' 등을 켠다", "act0",
     ((0.0, 1.3, 1.6), (0.6, 2.93, 1.9), 28), {"key": ((0.2, 2.2, 1.3), (0.6, 2.93, 2.1), 30)},
     "Looking up at a small red 'in use' lamp box above a steel door flickering on, red glow blooming in the dark."),
    ("G05_safelight_on", "오프닝: 벽의 안전등 스위치를 눌러 빨간 빛이 켜진다", "act1",
     ((-0.6, -0.9, 1.6), (-2.0, 0.0, 1.3), 24), {},
     "First-person: a finger presses an old wall switch and a red darkroom safelight above a long stainless sink comes "
     "on, deep red light spreading over trays and brown bottles, the rest of the room emerging from black."),
    # ---- act 1 framing (2026) ----
    ("G10_first_look", "1막: 빨간 빛 속 방 전체를 처음 둘러본다", "act1",
     ((1.6, -2.2, E), (-0.6, 2.0, 1.0), 18), {},
     "Wide first-person view of a darkroom-workroom under one red safelight: sink with trays on the left, enlarger bench "
     "in the far corner, steel door ahead, pinned photographs on the right wall, a lone wooden chair in the middle."),
    ("G11_hook_floor", "1막 훅: 문 앞 바닥의 깨진 사진관 액자·앞치마·달력·술병", "act1",
     ((0.3, 1.3, 1.3), (0.3, 2.35, 0.0), 28), {},
     "Looking down at the floor inside the door under red light: a large wooden photo-studio frame face down in broken "
     "glass, a crumpled navy studio apron with a name tag, a torn shop calendar of May 2021, a broken green bottle."),
    ("G12_planning_wall", "1막: 동쪽 벽 계획 벽 — 오늘 날짜 계획표, 출퇴근 시간표, 잘린 감시 사진", "act1",
     ((-0.2, 1.2, 1.6), (2.24, 1.3, 1.6), 26), {"key": ((0.6, 1.3, 2.4), (2.24, 1.3, 1.7), 220)},
     "First-person facing a wall of pinned black-and-white prints of one middle-aged office worker taken from a "
     "distance, several cut with scissors, a hand-written commute timetable, a map with pen marks, a plan sheet for "
     "today, above a small wooden desk; red safelight light."),
    ("G13_cropped_photo", "1막: 계획 벽의 잘린 감시 사진을 집어 본다 (D-07)", "act1",
     ((1.0, 1.0, 1.6), (2.24, 1.2, 1.7), 32), {"key": ((1.3, 0.8, 2.3), (2.24, 1.2, 1.7), 180)},
     "Close first-person: a hand holds a scissor-cropped black-and-white photo of a middle-aged man raising his fist "
     "toward something cut out of the frame; red light; the pinned wall behind out of focus."),
    ("G14_cassette_1", "1막: 책상 녹음기로 카세트 1번 재생 — 파열음", "act1",
     ((1.0, 0.7, 1.55), (1.95, 1.05, 0.8), 28), {},
     "First-person at a small wooden desk: a finger presses play on a grey 1990s cassette recorder, a cassette turning "
     "in the window, other labelled cassettes in a row; red light."),
    ("G15_film_rewind", "1막 기믹: 망원 필름 카메라 되감기 해제 + 크랭크", "act1",
     ((1.0, 1.0, 1.55), (1.85, 1.25, 0.8), 30), {},
     "First-person close: two hands on a black 35mm SLR with a telephoto lens, a thumb pressing the rewind release "
     "button underneath while the other hand turns the rewind crank on top; red light."),
    ("G16_dev_tank_key", "1막: 싱크대 필름 현상 탱크를 열어 황동 열쇠를 꺼낸다", "act1",
     ((-1.0, 0.9, 1.6), (-1.85, 0.6, 0.95), 28), {},
     "First-person at a stainless darkroom sink: a black film developing tank opened, its spiral reel set aside, a small "
     "brass key with a paper tag in the palm; red light glinting on wet steel."),
    ("G17_drawer", "1막: 열쇠로 책상 서랍을 열고 호박색 필터와 3인칭 쪽지를 얻는다", "act1",
     ((1.25, 0.25, 1.35), (1.75, 1.0, 0.68), 28), {"drawer": True, "key": ((1.2, 0.6, 1.8), (1.75, 1.0, 0.7), 60)},
     "First-person looking into a pulled-open wooden desk drawer with the brass key in its lock: two square safelight "
     "filters, amber and dark green, and a folded hand-written note; red light."),
    ("G18_footsteps", "1막 이벤트: 천장 위 2층에서 발소리가 계단으로 내려온다", "act1",
     ((0.5, -0.9, 1.6), (0.0, 0.4, 2.5), 20), {},
     "First-person looking up at a stained ceiling of a red-lit darkroom, a bare bulb on a cord swaying slightly, dust "
     "falling from the ceiling as footsteps pass overhead."),
    ("G19_door_handle", "1막 이벤트: 철문 손잡이가 바깥에서 돌아간다", "act1",
     ((0.45, 2.15, 1.25), (0.95, 2.93, 1.0), 32), {"hall": True, "fx": ("dolly_zoom", 1.8)},
     "The lever handle of a heavy steel door turning down by itself from outside and stopping against the bolt; a thin "
     "line of hallway light under the door broken by the shadow of two feet; red light; nobody inside."),
    ("G1A_choice_A", "1막 선택 A (적의): 계획표 위에 칼을 꽂고 문을 노려본다", "act1",
     ((1.0, 0.1, 1.6), (2.24, 0.45, 1.3), 26), {"knife": True, "key": ((1.4, 0.2, 2.2), (2.24, 0.45, 1.3), 40)},
     "First-person: a utility knife pushed blade-first into the wall over today's plan sheet, the door glimpsed at the "
     "edge; hard red light, tension."),
    ("G1B_choice_B", "1막 선택 B (마주할 여지): 깨진 어머니 액자를 바로 세운다", "act1",
     ((0.1, 1.9, 1.1), (0.3, 2.85, 0.3), 32), {"frame_up": True},
     "First-person: two hands stand a broken wooden studio frame upright against the wall by the door; through cracked "
     "glass a faded photo of a smiling woman in front of a small photo studio; red light."),
    ("G1C_choice_C", "1막 선택 C (회피): 커튼 뒤에 숨어 타이머 소리를 막는다", "act1",
     ((0.55, 2.3, 1.3), (-0.25, 2.85, 1.0), 24), {"curtain_key": True},
     "Claustrophobic first-person from inside the folds of a black blackout curtain, a darkroom timer pressed against "
     "the chest, a sliver of red light through the curtain gap."),
    # ---- act 2 development (2025) ----
    ("G20_filter_swap", "2막: 안전등 필터를 호박색으로 바꾼다", "act2",
     ((-1.3, -0.1, 1.6), (-2.15, 0.0, 1.85), 32), {"filter": "amber"},
     "First-person: a hand slides an amber filter into a black safelight on the wall above a stainless sink, the light "
     "turning from red to warm amber."),
    ("G21_hidden_ink", "2막 기믹: 호박색 빛에서 숨은 빨간 잉크 동그라미가 드러난다", "act2",
     ((-1.05, 1.0, 1.55), (-1.68, 1.45, 0.93), 32), {"filter": "amber", "ink": True},
     "Close first-person over a contact sheet of small black-and-white frames on a steel counter: red ink circles that "
     "were invisible under red light now clearly visible under amber light."),
    ("G22_dilution", "2막 퍼즐: 계량 실린더로 약품을 희석해 트레이 4개를 채운다", "act2",
     ((-1.2, -1.2, 1.7), (-1.9, -0.2, 1.0), 26), {"filter": "amber"},
     "First-person: pouring brown developer from a brown bottle into a clear measuring graduate held up against the "
     "amber light, four shallow trays in a row on the steel sink, coloured tongs beside each."),
    ("G23_develop", "2막 퍼즐: 4단계 트레이로 인화지를 현상한다", "act2",
     ((-1.25, -1.25, 1.7), (-1.9, -0.45, 1.0), 30), {"filter": "amber", "print": True},
     "First-person: bamboo tongs rocking a sheet of photo paper in the second of four developing trays, the image "
     "starting to appear; amber light rippling on the liquid."),
    ("G24_crop_reveal", "2막 반전 ①: 잘려 나간 프레임 바깥 — 영정 앞 아버지의 뒷모습", "act2",
     ((-1.45, -0.95, 1.55), (-1.9, -0.4, 1.05), 38), {"filter": "amber", "print": True, "fx": ("push_in", 0.45)},
     "Close over a developing tray: the print shows the back of a middle-aged man sitting motionless before a memorial "
     "portrait, a bottle in his hand, his face unseen; amber reflections."),
    ("G25A_burn", "2막 선택 A: 라이트박스에 대어 인화지를 태운다", "act2",
     ((-1.2, 1.6, 1.4), (-1.8, 1.75, 0.95), 40), {"filter": "amber", "burnt": True},
     "First-person: a wet print pressed onto a glowing white light box, the image of the man going black from the "
     "edges; harsh white against amber."),
    ("G25B_hang", "2막 선택 B: 끝까지 현상해 건조줄에 건다", "act2",
     ((-0.8, 0.0, 1.8), (-0.6, 0.6, 2.05), 40), {"filter": "amber", "hang": True},
     "First-person: a hand clips a wet print of the man seen from behind onto a sagging drying line with a wooden "
     "clothespin, water dripping, amber backlight."),
    ("G25C_sink", "2막 선택 C: 물속에 가라앉혀 둔다", "act2",
     ((-1.35, -1.05, 1.6), (-1.9, -0.4, 1.0), 34), {"filter": "amber", "print": True},
     "Looking down into a dark developing tray: a print lies submerged, only a blurred shape and the reflection of the "
     "amber lamp on the surface."),
    ("G26_pinhole", "2막 기믹: 수제 핀홀 카메라 간유리에 뒤집힌 상 — 대형 카메라 속 열쇠", "act2",
     ((1.5, 1.75, 1.15), (1.95, 1.75, 0.82), 45), {"filter": "amber"},
     "Close first-person: a home-made black pinhole camera box on a desk, its frosted ground glass showing an upside-"
     "down image of a wooden large-format camera with a small key shape inside its bellows; a sketch of crossing rays."),
    ("G27_bellows_key", "2막: 대형 카메라 벨로우즈 속에서 열쇠를 꺼낸다", "act2",
     ((0.3, -1.4, 1.45), (-0.85, -2.5, 1.1), 26), {"filter": "amber", "key": ((0.2, -2.0, 1.6), (-0.85, -2.5, 1.1), 150)},
     "First-person: fingers reaching into the folds of the black bellows of a wooden large-format studio camera on a "
     "tripod and drawing out a small brass key; amber light on brass and wood."),
    ("G28_flat_file", "2막: 사슬 자물쇠를 풀고 도면함을 연다 — 휴업 신고서·재개발 안내문", "act2",
     ((-0.9, -1.4, 1.5), (-1.83, -1.6, 0.8), 30), {"filter": "amber"},
     "First-person: a heavy chain sliding off a grey steel flat-file cabinet, the brass padlock hanging open, a wide "
     "drawer pulled out with old drawings; on the wooden crate beside it two curling official paper notices."),
    ("G29_record", "2막: 그을린 상담 기록과 약병을 찾는다", "act2",
     ((-1.0, -1.0, 1.6), (-1.83, -1.6, 1.1), 28), {"filter": "amber", "key": ((-1.2, -1.3, 2.0), (-1.83, -1.6, 1.1), 50)},
     "Close first-person: a half-burnt clinic record with only a few words and a number 7 readable, and an orange "
     "prescription pill bottle, on top of a grey cabinet; amber light."),
    ("G2A_board_1", "2막 퍼즐: 1차 밀착 인화지 보드 — 사진·문서 카드를 역순으로 맞춘다", "act2",
     ((-1.2, 2.2, 1.6), (-1.9, 2.2, 0.92), 32), {"filter": "amber", "cards": 1},
     "Top-down first-person over a wooden bench: a board like a giant contact sheet with frame slots, hands placing "
     "photo and document cards into them, dates running in reverse order; amber light."),
    # ---- act 3 projection (2024-2021) ----
    ("G30_green", "3막: 필터를 짙은 초록으로 바꾼다", "act3a",
     ((-0.3, -0.5, E), (-2.15, 0.0, 1.8), 24), {"filter": "green", "fx": ("dutch", 9)},
     "Wide first-person: the darkroom drowned in a dim sickly dark-green safelight, the room looking underwater and "
     "unreal, the lone chair in the middle."),
    ("G31_neg_pos", "3막 반전 ②: 라이트박스 위 네거티브와 포지티브 — 문고리 앞의 망설임", "act3a",
     ((-1.25, 1.6, 1.4), (-1.8, 1.75, 0.95), 40), {"filter": "green"},
     "Close over a glowing light box: a negative strip where a dark figure seems to glare, beside a positive print where "
     "the same man stands in a dark corridor holding a door handle, neither entering nor leaving; loupe beside them."),
    ("G32_aperture", "3막 반전 ③: 확대기 조리개 f/2.8→f/11, 배경의 깨진 컵·병원 영수증이 선명해진다", "act3a",
     ((-1.25, 2.0, 1.45), (-1.85, 2.3, 1.1), 32), {"filter": "green", "enl": True, "fx": ("rack_focus", 0.35, 1.2, 2.0)},
     "First-person at a photographic enlarger: fingers turning the aperture ring, a sharp white cone of light onto the "
     "easel where the projected image shows a kitchen table with a broken cup and a hospital receipt in sharp focus."),
    ("G33_splice", "3막 퍼즐: 끊어진 테이프를 접합한다", "act3a",
     ((-1.3, 2.1, 1.3), (-1.68, 2.12, 0.92), 50), {"filter": "green"},
     "Macro first-person: two ends of brown cassette tape joined on an aluminium splicing block with a razor blade and "
     "white splicing tape; dim green light."),
    ("G34_speed_dial", "3막 퍼즐: 녹음기 속도 다이얼을 맞춰 침묵과 한숨을 복원한다", "act3a",
     ((1.35, 1.0, 1.25), (1.95, 1.0, 0.82), 45), {"filter": "green"},
     "Close first-person: a finger turning a small speed dial on a grey cassette recorder, the spliced tape turning in "
     "the window; dim green light."),
    ("G35_board_2", "3막 퍼즐: 카세트 5개·졸업사진·테스트 스트립으로 2차 타임라인", "act3a",
     ((-1.2, 2.2, 1.6), (-1.9, 2.2, 0.92), 32), {"filter": "green", "cards": 2},
     "Top-down over a bench: five cassette tapes, a middle-school graduation photo and test strips being arranged into a "
     "timeline on the contact-sheet board; dim green light."),
    ("G36_backdrop", "3막: 배경지를 끝까지 내려 안쪽 면의 기록을 본다", "act3a",
     ((-0.6, -1.4, 1.6), (-2.05, -2.75, 1.3), 26), {"filter": "green", "key": ((-0.9, -1.8, 2.3), (-2.05, -2.75, 1.2), 200)},
     "First-person: a tall painted-cloud studio backdrop pulled down, its inner side covered with old pencil notes and "
     "taped prints, lit by one narrow beam; dark green room."),
    ("G37_paper_safe", "3막: 완전한 어둠 속에서 인화지 보관함을 연다", "act0",
     ((-1.0, 1.2, 1.4), (-1.9, 1.8, 0.45), 26), {"key": ((-1.3, 1.4, 1.2), (-1.9, 1.8, 0.45), 40)},
     "Almost total darkness: a hand opening the drop-front of a black light-tight paper safe, only the faint luminous "
     "green timer hands giving shape."),
    ("G38_mirror_hint", "3막: '밝은 빛 아래서 거울과 방을 마주하라'는 단서 투사", "act3a",
     ((1.0, -1.0, E), (2.2, -1.95, 1.4), 32), {"filter": "green"},
     "First-person facing a small private corner: a wall mirror covered with black cloth and silver tape lit by a faint "
     "projected rectangle of light; dim green."),
    ("G39_pull_cord", "3막: 맨전구 줄을 당겨 방을 처음으로 환하게 켠다", "act3b",
     ((0.9, -1.7, 0.55), (0.0, 0.0, 1.15), 24), {"bulb": True, "fx": ("tilt_reveal", (0.0, -0.6, 0.0))},
     "Low first-person: a hand pulling the cord of a bare bulb over a lone wooden chair, the bulb flaring on, the whole "
     "room lit plainly for the first time, the chair's shadow on the checker floor."),
    ("G3A_lit_room", "3막: 처음 밝아진 방 전체", "act3b",
     ((2.0, -2.6, 1.65), (-1.4, 2.4, 1.0), 17.5), {"bulb": True},
     "Wide first-person of the whole darkroom-workroom under one bare bulb: every corner readable for the first time, "
     "honest and exposed, faded pale walls, the chair in the middle."),
    ("G3B_choice_A", "3막 선택 A (복수 고정): 찢긴 필름을 계획표 위에 핀으로 꽂는다", "act3b",
     ((1.0, 0.1, 1.6), (2.24, 0.45, 1.3), 26), {"bulb": True, "film": True},
     "First-person: a hand pinning cut and torn film strips over today's plan sheet on the wall; hard bulb light."),
    ("G3C_choice_B", "3막 선택 B: 접합한 필름을 확대기로 벽에 투사 — 옛 가족", "act3b",
     ((0.6, -0.5, 1.5), (-0.95, 2.98, 1.45), 24), {"bulb": True, "proj": True},
     "Wide first-person: an enlarger turned to the wall throws a large projected image through haze: a young family of "
     "three in front of a small photo studio, visible through splice lines; the lone chair in silhouette."),
    ("G3D_choice_C", "3막 선택 C: 거울 천을 벗기고 긁힌 거울에 빈 셔터", "act3b",
     ((1.2, -1.4, 1.6), (2.2, -1.95, 1.45), 28), {"bulb": True, "mirror_off": True},
     "First-person: the black cloth pulled off a wall mirror whose centre is scratched so no face shows; a camera raised "
     "toward it, the shutter clicking on nothing."),
    # ---- act 4 the original (2021.05.07) ----
    ("G40_mirror_memo", "4막: 긁힌 거울 테두리의 자필 메모", "act4",
     ((1.4, -1.6, 1.55), (2.2, -1.85, 1.45), 32), {"bulb": True, "mirror_off": True},
     "Close first-person: fingertips tracing small hand-written pencil lines on the wooden rim of a scratched mirror."),
    ("G41_candle", "4막: 라이터로 촛농을 녹여 마지막 단서를 꺼낸다", "act4",
     ((1.3, -1.75, 1.35), (2.1, -2.2, 0.65), 28), {"bulb": True},
     "Close first-person: a red lighter flame melting a burnt-down candle on a small shrine shelf, a tiny rolled slip of "
     "paper appearing in the wax, a framed graduation photo behind."),
    ("G42_board_3", "4막 퍼즐: 3차 보드 — 반복 숫자로 금고 번호를 맞춘다", "act4",
     ((-1.2, 2.2, 1.6), (-1.9, 2.2, 0.92), 32), {"bulb": True, "cards": 3},
     "Top-down over the contact-sheet board now full: cards and notes connected, the repeated numbers 2021 05 07 and "
     "exposure notes circled; warm bulb against teal shadows."),
    ("G43_safe_dial", "4막 퍼즐: 금고 다이얼을 돌린다", "act4",
     ((-1.2, -2.0, 0.85), (-1.45, -2.72, 0.55), 35), {"bulb": True, "key": ((-0.9, -2.1, 1.3), (-1.45, -2.65, 0.55), 60)},
     "Close first-person: fingers turning the brass dial of a small old black safe on a wooden crate; warm key on the "
     "brass, teal shadows."),
    ("G44_safe_open", "4막: 금고 문이 열리고 차광 봉투가 보인다", "act4",
     ((-1.2, -2.05, 0.9), (-1.45, -2.72, 0.55), 35), {"bulb": True, "safe_open": True},
     "First-person: the door of a small black safe swung open, inside a single black light-tight envelope; warm light "
     "spilling in."),
    ("G45_three_frames", "4막 클라이맥스: 2021.05.07 연속 3컷 네거티브와 가위 흠집", "act4",
     ((-1.1, 1.35, 1.5), (-1.8, 1.75, 0.95), 32), {"bulb": True, "frames": True, "fx": ("dolly_zoom", 1.6)},
     "Top-down close on a glowing light box: an uncut strip of three negatives: a woman crossing a street smiling, a "
     "violently blurred frame, an indistinct rainy street; a tiny half-made scissor nick between frame one and two."),
    ("G46_door_free", "4막: 타이머 잠금이 풀린 철문 앞에 선다", "act4",
     ((0.4, 1.6, E), (0.65, 3.0, 1.1), 28), {"bulb": True, "fx": ("push_in", 0.4)},
     "First-person standing before the steel door, the timer lock box at zero and its bolt drawn; cold teal dawn light "
     "at the door edges, the warm room behind."),
    # ---- endings (master 5.) ----
    ("GEA_1_stairs", "엔딩 A: 문을 열고 2층 계단으로 올라간다", "act4",
     ((0.6, 2.2, E), (0.6, 4.0, 1.8), 28), {"door": 80, "ending": "A"},
     "First-person through an open steel door: a narrow dark staircase going up to the family home, cold light from "
     "above, footsteps."),
    ("GEA_2_news", "엔딩 A: 암전 후 뉴스 속보 — 자택에서 50대 사망", "act4",
     ((0.6, -0.3, 1.6), (0.3, 0.9, 0.0), 30), {"ending": "A"},
     "Black screen fading to a grainy newspaper front page lying on a dark floor, headline area blurred and unreadable, "
     "a photo of a house; cold light."),
    ("GEB_1_burn", "엔딩 B: 계획 메모를 양동이에 넣고 라이터로 태운다", "act4",
     ((0.4, -1.4, 1.2), (1.0, -1.85, 0.2), 35), {"bulb": True, "ending": "B"},
     "First-person: folded plan notes dropped into a fire-blackened tin bucket and lit with a red lighter, small "
     "flames and rising ash; warm firelight against teal."),
    ("GEB_2_knock", "엔딩 B: 2층 방문 앞에서 처음으로 노크한다", "act4",
     ((0.6, 2.2, E), (0.6, 4.0, 1.8), 35), {"door": 80, "ending": "B"},
     "First-person at the top of a narrow staircase before a closed wooden apartment door, a hand raised to knock, "
     "warm light under the door."),
    ("GEC_1_belongings", "엔딩 C: 카메라·신분증·약병을 책상에 각 맞춰 내려놓는다", "act4",
     ((1.05, 0.75, 1.45), (1.93, 1.3, 0.8), 32), {"bulb": True, "ending": "C"},
     "First-person: on a small wooden desk a telephoto film camera, a home-made pinhole camera, an ID card and an orange "
     "pill bottle laid out squarely side by side, hands just leaving them."),
    ("GEC_2_dawn", "엔딩 C: 빈손으로 문밖 새벽빛 속으로 나간다", "act4",
     ((0.3, 0.8, E), (0.65, 3.0, 1.3), 28), {"door": 85, "ending": "C"},
     "First-person walking toward an open steel door into cold teal dawn light flooding the doorway, the frame "
     "narrowing like a viewfinder vignette."),
    ("G99_title_return", "타이틀 복귀: '게임 시작'이 사라진 메뉴, 빈 암실", "act3b",
     ((2.0, -2.6, 1.65), (-1.4, 2.4, 1.0), 20), {},
     "The title screen again through a camera viewfinder frame: the empty darkroom, the chair alone in the middle, "
     "everything still; no readable text."),
]
