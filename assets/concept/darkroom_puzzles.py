"""Cinematic concept art for every gimmick, puzzle and choice beat in docs/기획/기획_마스터.md (2026-11-22, second pass).
Source: 3장 (acts 0-4 and the A/B/C choices), 4장 (camera / optics gimmicks). Light colour per act from 6장.

The first pass (try1_flat/) added a whole-room description to every prompt: all 35 frames came out as the same
evenly lit wide first-person view. This pass writes each scene as a film shot: shot size, lens, camera angle,
foreground / background layers, and a lighting design with one motivated practical source, high contrast, rim
light, haze and falloff into black. No whole-room text; only the few things in each frame.

usage: python darkroom_puzzles.py <3d folder> [id-filter ...] [--seed N]
Output: assets/concept/darkroom_puzzles/ (+ 장면목록.md written from SCENES)
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 211
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

W, H = 2048, 864
CINE = [("h3_cinematic_v2.safetensors", 0.85)]

FILM = (
    "A frame from a slow-burn Korean psychological thriller film. Cinematography: 2.39:1 anamorphic, shot on 35mm, "
    "low-key lighting from one motivated practical source, high contrast with deep crushed blacks and negative "
    "fill, a thin rim light separating the subject from the dark, light haze in the air catching the beam, the "
    "background falling off into darkness with oval bokeh, film grain, halation, a restrained colour grade. "
)
SET = "Inside an old darkroom in a closed neighbourhood photo studio; dark, quiet, lived in. "
NOBODY = ("The young man himself is never seen: no face, no head, no shoulders, no body and no silhouette of a "
          "person; only his hands and forearms in a dark sleeve may enter at the frame edge. ")
END = " No text, captions or watermarks; any writing in the scene is small and illegible."

# id: (Korean title, shot description incl. framing and lighting)
SCENES = {
    "A0-1_timer_lock": ("오프닝: 철문 안쪽 타이머 잠금(P25)을 스스로 건다",
        "Insert shot, 50mm, low side angle along the inside face of a heavy grey steel door: a small black lock box "
        "with a white mechanical minute dial and a steel bolt; a hand turns the dial, the bolt slides shut. Light: "
        "almost total darkness; only the green glow of a keypad beside the door rakes across the scratched steel "
        "and the knuckles, everything else black."),
    "A0-2_in_use_switch": ("오프닝: '사용 중' 등(F15)과 안전등 스위치를 켠다",
        "Close-up, 85mm, from below: a small red 'in use' lamp box above a dark steel door frame flickering on, its "
        "red glow blooming in the haze; a finger on an old toggle switch in the soft-focus foreground. Light: the red "
        "lamp is the only source, red light falls in a fan down the door, the rest is black."),
    "A1-1_hook_floor": ("1막 훅: 깨진 사진관 액자·앞치마·2021년 5월 달력·깨진 술병",
        "Low ground-level shot, 24mm, camera on the checker floor: in the foreground broken glass shards catching "
        "red light, a large wooden studio display frame lying face down, a crumpled navy apron with a white name "
        "tag, a torn wall calendar page for May 2021, a broken green bottle; the bottom of a steel door in the dark "
        "background. Light: red darkroom safelight from high left (#D92B2B), glints on glass, long shadows."),
    "A1-2_planning_wall": ("1막: 계획 벽 — 오늘 날짜 계획표, 출퇴근 시간표, 가위로 자른 감시 사진(D-07)",
        "Medium close-up, 40mm, slightly low, slow push-in on an empty wall with nobody in front of it and no hands: a wall of black-and-white surveillance photos of one "
        "middle-aged office worker in a grey suit seen from far away, several cut with scissors, a street map with "
        "taut red string, a commute timetable, a plan sheet for today. Light: a single red safelight from the left "
        "rakes across the wall (#D92B2B), the photos half in shadow, the right side black."),
    "A1-3_cassette_1": ("1막: 카세트 1번 재생 — 파열음과 숨소리",
        "Extreme close-up, 100mm macro, eye level with a desk: the window of a grey 1990s portable cassette recorder, "
        "the tape reels starting to turn, a finger lifting off the play key; a row of labelled cassettes out of focus "
        "behind. Light: red safelight glow from behind (#D92B2B) as a rim on the plastic, the front side in shadow."),
    "A1-4_film_rewind": ("1막 기믹: 망원 필름 카메라(P18) 되감기 해제 버튼 + 크랭크",
        "Insert, 100mm macro, top three-quarter angle: the top plate of a black 35mm SLR, fingers unfolding and "
        "turning the rewind crank while a thumb holds the release button on the base, the long telephoto lens "
        "leading out of frame. Light: a hard red key from the side (#D92B2B), specular highlights on the chrome "
        "edges, black background."),
    "A1-5_dev_tank_key": ("1막: 필름 현상 탱크(P12) 안에서 황동 열쇠 회수",
        "Overhead insert, 50mm: on dark wet stainless steel a black film developing tank with its lid off, a spiral "
        "reel lying beside it, and an open palm holding a small tarnished brass key with a paper tag. Light: red "
        "safelight from above (#D92B2B), reflections in the water drops, edges of the frame black."),
    "A1-6_drawer_filter_note": ("1막: 책상 서랍을 열어 호박색 필터(P23)와 3인칭 쪽지(D-15)",
        "High angle close-up, 35mm, looking down into an old wooden desk drawer just pulled open, the brass key in "
        "its lock in the foreground: two square filter glasses, amber and dark green, in thin black frames and a "
        "folded hand-written note. Light: red light spills into the drawer from above, the amber glass glows faintly."),
    "A1-7_door_handle": ("1막 이벤트: 2층에서 내려온 아버지가 문 손잡이를 돌린다",
        "Tense close-up, 85mm, tight on the lever handle of a heavy steel door from inside: the handle slowly turns "
        "down by itself and stops against the drawn bolt. Under the door, a thin bright line of hallway light broken "
        "by the shadow of two feet. Nobody is visible. Light: the red safelight from behind camera, the door "
        "half in black, the bright gap the only clean light."),
    "A1-8A_hostility": ("1막 선택 A (적의): 계획표 위에 실행 도구를 꽂아 둔다",
        "Close-up, 50mm, low angle against the planning wall: a utility knife pushed blade-first into the cork, "
        "pinning today's plan sheet; behind it, out of focus, the dark steel door. Light: hard red side light "
        "(#D92B2B) making the blade gleam, heavy shadow, tension."),
    "A1-8B_upright_frame": ("1막 선택 B (마주할 여지): 깨진 어머니 액자를 바로 세운다",
        "Medium close-up, 50mm, low side angle: two hands stand a broken wooden studio frame upright against a dark "
        "wall; through the cracked glass a faded photo of a smiling woman in front of a small photo studio. Light: "
        "soft red glow from the side and a faint warm reflection in the glass; quiet, tender."),
    "A1-8C_hide_curtain": ("1막 선택 C (회피): 커튼 뒤에 숨어 타이머 소리를 막는다",
        "Claustrophobic close-up, 35mm, inside the folds of a heavy black blackout curtain: a darkroom timer "
        "clutched against a dark sleeve, its luminous green hands the only light; a vertical sliver of red light "
        "through the curtain gap; strong vignette."),
    "A2-1_filter_swap_ink": ("2막 기믹: 필터를 호박색으로 바꾸자 숨은 빨간 잉크 표시가 드러난다",
        "Close-up, 50mm, below a wall-mounted black safelight lamp: a hand slides a glowing amber filter glass into "
        "its slot; on the steel counter below, out of focus then sharp, a contact sheet where red pencil circles "
        "have just appeared. Light: the new amber light (#E88A24) floods down in a cone through haze, deep brown "
        "around."),
    "A2-2_dilution": ("2막 퍼즐: 계량 실린더로 약품 희석, 트레이 4개 채우기",
        "Medium close-up, 85mm, eye level with a clear measuring graduate held up against the light: brown developer "
        "being poured in, the liquid glowing amber; four shallow trays in a row on the steel sink soft behind, "
        "coloured tongs beside each. Light: amber safelight (#E88A24) behind the graduate as a backlight, black "
        "background."),
    "A2-3_crop_reveal": ("2막 반전 ①: 트레이 속에서 잘려 나간 프레임 바깥이 떠오른다",
        "Overhead close-up, 50mm, looking straight down into a developing tray: bamboo tongs rock a black-and-white "
        "print under shimmering liquid; the image is surfacing: the back of a middle-aged man seated motionless "
        "before a memorial portrait with a bottle in his hand, seen from behind, his face not visible. Light: amber "
        "(#E88A24) reflections rippling on the liquid, black around the tray."),
    "A2-3A_burn_print": ("2막 선택 A: 라이트박스 빛으로 인화지를 감광해 태운다",
        "Close-up, 50mm, low angle: a wet print pressed flat on a glowing white light box, the image of a man seen "
        "from behind turning black from the edges; the harsh white glow lights the underside of a hand from below "
        "against the amber dark. Light: hard white from below, amber rim."),
    "A2-3B_hang_print": ("2막 선택 B: 끝까지 현상해 건조줄에 건다",
        "Close-up, 85mm, nobody in the frame and no hands: only a drying line with a wooden clothespin holding a wet black-and-white print showing a middle-aged man seen from behind, seated before a memorial portrait, hangs from a wooden "
        "clothespin, a drop of water falling from its corner frozen in the amber backlight; other prints soft in the "
        "foreground. Light: amber safelight behind (#E88A24), silhouettes, haze."),
    "A2-3C_sink_print": ("2막 선택 C: 물속에 가라앉혀 둔다",
        "Top-down extreme close-up, 100mm: the surface of a dark tray of liquid; under it a print lies submerged, "
        "only a blurred shape and the reflection of the amber lamp on the surface. Light: a single amber reflection "
        "(#E88A24), everything else black, still."),
    "A2-4_pinhole": ("2막 기믹: 수제 핀홀 카메라 간유리에 180도 뒤집혀 맺힌 상",
        "Macro close-up, 100mm, over the shoulder of a small home-made black pinhole camera box: on its frosted "
        "ground-glass back glows an upside-down, mirrored image of a wooden large-format studio camera; a pencil "
        "sketch of crossing light rays out of focus beside it. Light: the faint glowing image is the brightest thing, "
        "amber rim on the box."),
    "A2-5_bellows_key": ("2막: 대형 카메라 벨로우즈 속에서 열쇠를 찾는다",
        "Close-up, 50mm, side angle: fingers reach into the deep folds of the black leather bellows of a wooden "
        "large-format camera with brass fittings and draw out a small brass key. Light: amber key light from the "
        "side catching brass and varnished wood, the bellows' folds in deep shadow."),
    "A2-6_flatfile_notices": ("2막: 도면함과 궤짝 — 휴업 신고서·재개발 안내문, 상담 기록·약병",
        "Medium close-up, 35mm, low angle: a heavy chain slipping off a grey steel flat-file cabinet, the brass "
        "padlock hanging open; beside it the side of a wooden crate with two curling official paper notices; a "
        "half-burnt clinic record and an orange pill bottle on the open drawer. Light: amber from above left, hard "
        "shadows of the chain."),
    "A2-7_board_1": ("2막 퍼즐: 1차 밀착 인화지 보드 — 사진·문서 카드 맞추기",
        "High angle close-up, 35mm, over a dark wooden bench: a board like a giant contact sheet with empty frame "
        "slots, hands placing small photo and document cards into them, dates running in reverse along the edges. "
        "Light: a pool of amber light on the board, the bench edges falling to black."),
    "A3-1_neg_pos": ("3막 반전 ②: 네거티브에선 노려보던 실루엣, 포지티브에선 문고리 앞의 망설임",
        "Close-up, 85mm, low angle across a glowing light box: a negative strip and a positive print side by side "
        "under a loupe; in the negative a dark figure seems to glare, in the print the same figure is a man seen "
        "from behind in a dark corridor holding a door handle. Light: the light box glows white from below, dim "
        "dark-green ambience (#1E5B3A) around, black background."),
    "A3-2_aperture_focus": ("3막 반전 ③: 확대기 조리개 f/2.8→f/11, 초점이 배경의 깨진 컵·영수증으로",
        "Close-up, 50mm, from the side of a photographic enlarger (a chrome column with a lamp head and bellows fixed above a baseboard, not a hand-held camera): fingers turn the aperture ring on the enlarger's lens; a "
        "sharp cone of white light falls through haze onto the easel below, where the projected image shows a sharp "
        "kitchen table with a broken cup and a hospital receipt. Light: the white beam (#FFFFFF) is the only bright "
        "light, dark green (#1E5B3A) in the shadows."),
    "A3-3_tape_splice": ("3막 퍼즐: 끊어진 카세트를 접합하고 녹음기 속도 다이얼을 맞춘다",
        "Macro insert, 100mm: on an aluminium splicing block a razor blade and white splicing tape join two ends of "
        "brown cassette tape; a recorder's speed dial soft behind. Light: a small hard green-tinted key (#1E5B3A) "
        "from the side, specular on the blade, black background."),
    "A3-4_backdrop_papersafe": ("3막: 배경지 안쪽 면의 기록과 완전 암흑 속 인화지 보관함",
        "Wide-ish shot, 28mm, low: a tall painted-cloud studio backdrop pulled down to the floor, its pale inner "
        "side covered with old pencil notes and taped prints, lit by a single narrow beam of projected white light; "
        "the rest of the room pitch dark green-black."),
    "A3-5_pull_cord": ("3막: 맨전구 줄을 당겨 방을 처음으로 환하게 켠다",
        "Low angle medium shot, 24mm, from the floor: a hand pulls the cord of a bare bulb hanging over a lone wooden "
        "chair; the bulb just flaring on (#FFF4E0), its hard light exploding through the haze, the chair's shadow "
        "thrown long across the checker floor, the walls revealed for the first time."),
    "A3-6A_pin_film": ("3막 선택 A (복수 고정): 찢긴 필름 조각을 계획표 위에 핀으로 겹쳐 꽂는다",
        "Close-up, 85mm: a hand pushes a pin through cut and torn strips of film negatives over a plan sheet on a "
        "wall; hard top light from a bare bulb (#FFF4E0), the film strips casting sharp little shadows, low bass mood."),
    "A3-6B_project_wall": ("3막 선택 B: 접합한 필름을 확대기로 벽에 투사 — 옛 가족",
        "Wide shot, 24mm, from behind a lone wooden chair in silhouette: an enlarger turned to the wall throws a "
        "large projected image across the pale wall through haze, visible through splice lines and scratches: a "
        "young family of three in front of a small photo studio, faces small and soft. The projector beam is the "
        "only light."),
    "A3-6C_empty_shutter": ("3막 선택 C: 거울 천을 벗기고 긁힌 거울에 빈 셔터",
        "Close-up, 50mm: a black cloth half pulled off a wall mirror whose centre is so scratched that no reflection "
        "of a face shows, only smeared light; a camera raised toward it; the bare bulb behind about to go dark. "
        "Light: hard bulb backlight, the mirror flaring, deep shadow."),
    "A4-1_mirror_memo": ("4막: 거울 천을 벗겨 긁힌 유리 테두리의 자필 메모(D-05)",
        "Extreme close-up, 100mm macro: fingertips trace small hand-written pencil lines on the wooden rim of a "
        "scratched mirror, black cloth and silver tape hanging off the corner. Light: warm bulb (#FFF4E0) from above, "
        "a cold teal tone (#6BA8B8) in the scratched glass."),
    "A4-2_candle_wax": ("4막: 라이터로 촛농을 녹여 마지막 단서를 꺼낸다",
        "Macro close-up, 100mm, eye level with a small shrine shelf: a red plastic lighter's flame melts the "
        "hardened wax of a burnt-down candle on a saucer, a tiny rolled slip of paper appearing in the wax; a framed "
        "graduation photo out of focus behind. Light: the flame is the key light, warm orange on the wax, teal "
        "darkness around."),
    "A4-3_safe_dial": ("4막 퍼즐: 금고 다이얼을 돌린다 (2021.05.07)",
        "Close-up, 85mm, low angle on a small old black steel safe standing on a wooden crate with paper notices: "
        "fingers turn the brass combination dial, the worn numbers catching warm bulb light (#FFF4E0), cold teal "
        "(#6BA8B8) on the black steel, the background black."),
    "A4-4_three_frames": ("4막 클라이맥스: 금고 속 2021.05.07 연속 3컷 네거티브",
        "Top-down close-up, 85mm, on a glowing light box: an uncut strip of three negative frames beside a black "
        "light-tight envelope: a woman walking across a street, then a violently blurred frame, then an indistinct "
        "dark rainy street (not graphic); between the first and second frame a tiny half-made scissor nick in the "
        "film edge, the focal point. Light: white from below only, everything around black. Silence."),
    "A4-5_door_unlocked": ("4막: 타이머 잠금이 풀린 철문 앞에 선다",
        "Medium shot, 35mm, low and slightly behind a dark wooden chair: the heavy steel door, its timer lock box "
        "at zero and its bolt drawn back; cold teal dawn light (#6BA8B8) leaks in thin lines around the door edges "
        "and through haze; warm bulb light fading behind. Nobody in the frame."),
}

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "darkroom_puzzles")
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "장면목록.md"), "w", encoding="utf-8") as f:
    f.write("# 기믹·퍼즐 시네마틱 컨셉 장면 목록\n\n근거: docs/기획/기획_마스터.md 3장(막별 진행·선택), 4장(카메라·광학 기믹), "
            "6장(막별 조명). 생성 스크립트 `assets/concept/darkroom_puzzles.py`.\n\n| ID | 장면 |\n|---|---|\n")
    for sid, (title, _) in SCENES.items():
        f.write(f"| {sid} | {title} |\n")
log = []
for sid, (title, shot) in SCENES.items():
    if wanted and not any(w in sid for w in wanted):
        continue
    prompt = FILM + shot + " " + SET + NOBODY + END
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, loras=CINE, prefix=f"darkroom_puzzles/{sid}"),
                       out, f"{sid}_s{seed}")
    log.append({"id": sid, "title": title, "seed": seed, "sec": sec, "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("id", "sec")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
