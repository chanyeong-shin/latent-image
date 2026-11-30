"""Darkroom concept, round 4: the room dressed from docs/기획/암실_설정.md (Doyun is the player and is never shown; his
character lives only in the traces he left), with one meaning-bearing light colour per story beat.

usage: python darkroom_v3.py <3d folder> [name-filter ...] [--seed N] [--lora 0.85]
Output: assets/concept/darkroom_v3/
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
opt = lambda k, d: type(d)(args[args.index(k) + 1]) if k in args else d
seed, lora_w = opt("--seed", 31), opt("--lora", 0.85)
flag_vals = {args[i + 1] for i, a in enumerate(args[:-1]) if a in ("--seed", "--lora")}
wanted = [a for a in args if not a.startswith("--") and a not in flag_vals]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

W, H = 3136, 1344
LORAS = [("h3_cinematic_v2.safetensors", lora_w)] if lora_w > 0 else []

# Whole-room layout for wide shots. Fixtures only; which lamp is lit is said by the lighting block.
SET = (
    "The place is the back darkroom of a long-closed neighbourhood photo studio in a derelict building, secretly "
    "used for months as one young man's hideout; nobody is in it. Matte black walls peeling to grey concrete, "
    "stained black-and-white checker linoleum. Far wall: a heavy light-tight steel door with a numeric keypad, a "
    "small 'in use' warning lamp above it and a black blackout curtain pushed aside. Left wall, the wet side: a "
    "stainless-steel sink counter with four developing trays in a row, colour-coded tongs laid parallel, brown "
    "chemical bottles all wearing identical hand-written numbered labels, a large darkroom timer and a safelight "
    "fixture above. Far left corner, the dry side: a column photographic enlarger on a wooden bench with an "
    "easel, a light box, neatly filed negative sleeves and a light-tight paper safe. Right wall: an obsessively "
    "ordered planning wall of surveillance photographs of one house, evenly spaced in a grid, the man in them "
    "always faceless, a street map, a timetable and red string, above a desk with a cassette recorder and "
    "labelled cassette tapes. Near right corner: a private corner with a worn armchair, a folding camp cot with "
    "a sleeping bag, instant-noodle cups and water bottles, a framed graduation photograph standing perfectly "
    "straight, and a mirror covered with black cloth and tape. Back right: dusty leftovers of the old studio, a "
    "large-format camera under a focusing cloth, a chained flat-file cabinet and a small black safe. Two drying "
    "lines cross the room at head height with prints and film strips. In the centre an old wooden chair faces "
    "the door under a bare bulb on a long cord. "
)
FILM = (
    "Shot on 35mm motion picture film with an anamorphic lens: shallow depth of field, oval bokeh, soft "
    "halation, visible film grain, light haze in the air, rich crushed blacks, a strong cinematic colour grade. "
    "A frame from a slow-burn psychological mystery film, quiet and claustrophobic. Nobody is in the frame. No "
    "text, captions or watermarks."
)
WIDE = (
    "Camera: from the near right corner at standing eye height, close behind the out-of-focus edge of a drying "
    "line, 32mm anamorphic lens, focus on the wooden chair in the middle of the room, the far door soft. "
)

# Light colour = story beat. Each block says what is on, what is off and the grade, so they stay apart.
LIGHT = {
    "M0_darkness": (  # 기억 상실 / 오프닝: 잠상은 어둠 속에 있다
        "Lighting: almost total darkness, as for loading film: every lamp is off, the only light is the faint "
        "luminous green hands of the darkroom timer and the tiny glowing digits of the keypad on the far door, "
        "barely outlining the chair and the hanging prints; the eye has to search the blackness. "
    ),
    "M1_red": (  # 경계·위협·피(아버지) / 초반: 납치당했다고 믿는다
        "Lighting: only the red safelight above the sink is on, saturated deep crimson from one small source "
        "falling off into black, red glints on the wet trays and steel, no white or blue light anywhere. "
        "Red-and-black grade, threatening. "
    ),
    "M2_amber": (  # 온기·어머니·지나간 기억 / 개인 기록 쪽
        "Lighting: the safelight is fitted with a warm amber-orange filter instead of red, a soft honey-amber "
        "glow like old candlelight that falls most warmly on the armchair, the framed photograph and the cot in "
        "the near corner, the rest of the room in deep brown shadow. Warm, nostalgic, sad amber grade. "
    ),
    "M3_green": (  # 해리·비현실 / 중반: 두 기록의 경계가 무너진다
        "Lighting: a very dim dark-green inspection safelight is the only source, a sickly murky green that "
        "makes the room look underwater and unreal, faces in the photographs unreadable, deep green-black "
        "shadows. Uneasy, dissociated green grade. "
    ),
    "M4_bulb": (  # 진실·폭로 / 후반: 범인은 나였다
        "Lighting: only the bare bulb above the chair is on, hard warm-white top light like an interrogation, "
        "a tight hot circle on the chair and floor, everything else dropping into black, hard cord shadow. "
        "Amber-and-black high-contrast grade. "
    ),
    "M5_enlarger": (  # 기억의 투사 / 확대기 퍼즐
        "Lighting: only the enlarger is on, throwing a sharp cold white rectangle down onto its easel and a "
        "hard spill across the room that carves the chair and hanging prints out of the dark in silhouette. "
        "Cold white against black, noir grade. "
    ),
    "M6_dawn": (  # 바깥 세계·선택 / 탈출과 엔딩
        "Lighting: every lamp is off; cold early-morning daylight slices in as sharp blue-teal beams through "
        "rips in black cloth over a small high window and through the half-open steel door, crossing the haze "
        "and landing on the empty chair. Desaturated teal grade, quiet and final. "
    ),
}

# Zone details: no whole-room bible (keeps close-ups close); each in the light of its meaning.
ZONE = {
    "Z1_wet_side_red": (
        "Cinematic close medium still of a darkroom sink counter, first-person view from where someone stands "
        "working, 40mm anamorphic lens, shallow focus. Four shallow trays in a row with liquid; in the second "
        "tray a black-and-white print is half developed, an image of a house's front gate slowly appearing; "
        "colour-coded tongs laid exactly parallel; brown chemical bottles each with an identical hand-written "
        "numbered label; a taped hand-written process chart with times in seconds; a large timer with luminous "
        "hands. Lit only by a red safelight above, deep crimson and black, wet reflections. "
    ),
    "Z2_planning_wall_bulb": (
        "Cinematic medium still of an obsessive planning wall in a black-walled darkroom, straight-on at eye "
        "level, 40mm anamorphic lens. Dozens of black-and-white surveillance photographs of one two-storey house "
        "and its gate pinned in a perfectly even grid, taken from far away on different days, a middle-aged man "
        "in them always turned away or out of focus; in some, a woman is crossed out with a careful red grease-"
        "pencil X; a hand-marked street map, a hand-written timetable, red string pulled taut; below, a small "
        "desk with a portable cassette recorder and a row of labelled cassette tapes, pencils laid by length. "
        "Lit by a single hard bare bulb from above-left, deep black falloff. "
    ),
    "Z3_private_corner_amber": (
        "Cinematic medium still of a small private corner in a black-walled darkroom, low angle, 50mm anamorphic "
        "lens, shallow focus. A worn green armchair with a crumpled blanket, a folding camp cot with a sleeping "
        "bag, instant-noodle cups and water bottles; on a low shelf kept like a small shrine stands a framed "
        "middle-school graduation photograph of a boy in uniform holding flowers, perfectly straight, beside a "
        "faded photograph of a woman and a fan of test-strip prints of that same photograph; orange prescription "
        "pill bottles; a dented tin bucket blackened by fire with a half-burnt paper record. On the wall, a "
        "mirror completely covered with black cloth and gaffer tape. Lit by a warm amber safelight glow. "
    ),
    "Z4_enlarger_projection": (
        "Cinematic close still of a photographic enlarger in a dark darkroom, three-quarter view from the side, "
        "40mm anamorphic lens. The enlarger head on its column shines a sharp white rectangle down onto a metal "
        "easel, where the projected black-and-white image of a family of three standing in front of a house "
        "glows reversed as a negative; a negative strip sits in the carrier, a grain focuser and a loupe lie "
        "beside the easel, negative sleeves filed in dated order. Only the enlarger light, cold white spill "
        "against black. "
    ),
    "Z5_door_dawn": (
        "Cinematic medium still of a heavy light-tight steel door in a black-walled darkroom, from the middle of "
        "the room at seated eye height, 35mm anamorphic lens. Rubber seals, rust and scratches, a numeric keypad "
        "with a dim display, an unlit 'in use' lamp above, a black blackout curtain pulled aside; the empty "
        "wooden chair stands in the foreground left, out of focus. Cold blue dawn light leaks in thin lines "
        "around the door edges and through the haze. "
    ),
    "Z6_pov_waking_dark": (
        "First-person point-of-view film still of waking up on a wooden chair in a locked darkroom, the view "
        "looking down at one's own knees in dark jeans and then out into the room, 24mm lens, the edges blurred "
        "and the frame slightly tilted as if dazed. Hanging prints and film strips sway out of focus in front; "
        "beyond them the heavy steel door with its keypad. Almost total darkness lit only by a weak red "
        "safelight glow from the left and the green luminous hands of a timer. "
    ),
}

jobs = {f"room_{k}": v + WIDE + SET + FILM for k, v in LIGHT.items()}
jobs.update({f"zone_{k}": v + FILM for k, v in ZONE.items()})
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "darkroom_v3")
os.makedirs(out, exist_ok=True)
log = []
for name, prompt in jobs.items():
    if wanted and not any(w in name for w in wanted):
        continue
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, prefix=f"darkroom_v3/{name}", loras=LORAS),
                       out, f"{name}_s{seed}")
    log.append({"name": name, "seed": seed, "size": [W, H], "loras": LORAS, "sec": sec,
                "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("name", "sec", "file")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
