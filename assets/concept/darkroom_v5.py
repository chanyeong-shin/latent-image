"""Darkroom concept, round 6 (2026-11-21): docs/기획/기획_마스터.md, second pass.
Fixes from the v4 review: the building is lived in (father upstairs), not a ruin; the mother's photo studio must be
legible; the shop-house structure (front shop, stairs up) must read; Doyun's student life must show.
Each variant is one story beat (its light colour from the master's lighting table) with its own camera; the room
and its objects are the same in all of them.

usage: python darkroom_v5.py <3d folder> [name-filter ...] [--seed N]
Output: assets/concept/darkroom_v5/
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 51
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

W, H = 3136, 1344
CINE = [("h3_cinematic_v2.safetensors", 0.55)]  # lighter than v4 (0.85): it pulled everything toward grime

CONTEXT = (
    "The place: the back darkroom-workroom of a small Korean neighbourhood photo studio on the ground floor of an "
    "old two-storey shop-house in an old downtown street. The mother ran the studio alone; it closed five years "
    "ago after her death and the shutters stayed down, but the house is lived in: the father still lives upstairs "
    "and the son, a 21-year-old university student, now sleeps and works down here. So the room is old, dusty "
    "and a little damp with one brown leak stain on the ceiling, but it is NOT abandoned or ruined: no mould, no "
    "rubble, no collapsing walls; it is a used, personal room. Nobody is in it. "
)
# The plan's objects by compass side, so each camera can say which side it faces.
SET = (
    "About 4.5 by 6 metres with a low 2.7 metre ceiling. Matte black painted walls worn grey in places, a "
    "black-and-white checker linoleum floor with a drain and old chemical stains. "
    "North wall: a heavy light-tight steel door (it leads to the dark front shop of the studio and the narrow "
    "staircase up to the family home), a numeric keypad and a small inner timer lock on it, a small red 'in use' "
    "lamp box above, a black blackout curtain on a rail beside it. On the floor just inside the door: a large "
    "studio display frame lying face down in broken glass, a crumpled navy studio apron with a name tag, a torn "
    "shop wall calendar stopped at May 2021 and a broken green liquor bottle. "
    "West wall (wet side): a long shallow stainless-steel sink counter with four developing trays in a row, "
    "three tongs, a measuring graduate, a film developing tank, a darkroom timer with luminous hands, a row of "
    "brown chemical bottles with hand-written labels, a chemical jug and water bottles beneath, a safelight on "
    "the wall above with spare amber and green filters. North-west corner (dry side): a wooden bench with a "
    "column enlarger, an easel, a light box with a loupe, a paper cutter, a paper safe, an exposure notebook, "
    "negative sleeves, a tape splicing kit and photo-paper boxes. "
    "East wall: a planning wall of pinned, scissor-cropped surveillance photographs of a middle-aged office "
    "worker in a suit, his commute timetable, a street map with red string and a plan sheet for today; below it a "
    "small wooden desk with a cassette recorder, five labelled cassette tapes, a telephoto film camera, a "
    "home-made pinhole camera box, a university club mug, an ashtray and an energy bar, a folding metal chair. "
    "South-east corner (private corner): a worn armchair with a blanket, a folding camp cot with a sleeping bag, "
    "a low shelf kept like a small shrine with a framed middle-school graduation photo, a photo of the mother, a "
    "pill bottle and a burnt-down candle, a mirror covered with black cloth, a fire-blackened tin bucket and a "
    "lighter. South and south-west (the mother's studio): a wooden large-format camera on a tripod, a studio light "
    "with an umbrella, a rolled painted-cloud backdrop, a chained grey flat-file cabinet, a wooden crate with "
    "pasted notices and a small black dial safe on it, cardboard boxes, a faded price board for ID and family "
    "portraits and a few sample family portraits in frames, a studio posing stool. A light-tight vent high on "
    "the wall, a small window sealed with black cloth. Two drying lines with prints and film strips. In the "
    "centre an old wooden chair under a bare bulb on a long cord. "
    "The son's daily life is visible: a backpack and a hoodie over the folding chair, a phone charger cable, "
    "university textbooks stacked by the cot, a towel, a pair of sneakers by the cot. "
)
FILM = (
    "Shot on 35mm film, natural and grounded, fine grain, gentle halation, motivated practical lighting only, "
    "a still from a quiet Korean psychological drama. "
)
END = " Nobody is in the frame. No text, captions or watermarks."

VARIANTS = {
    "A_opening_dark": (CINE, FILM +
        "Beat: opening. Almost total darkness: only the luminous green hands of the timer, the small green keypad "
        "digits and the red 'in use' lamp glow; the shapes of the chair, the drying prints and the sink barely "
        "readable. Camera just inside the steel door looking south into the room, 24mm, eye height. "),
    "B_act1_red": (CINE, FILM +
        "Beat: act 1. Only the red safelight above the sink is on (deep red #D92B2B), red glints on the trays "
        "and the broken glass by the door, the planning wall half lost in red-black shadow. Camera in the "
        "south-east corner at standing height looking north-west, the door ahead, 28mm, focus on the chair. "),
    "C_act2_amber": (CINE, FILM +
        "Beat: act 2. The safelight now has its amber filter (#E88A24), warm honey light falling across the sink "
        "trays, a print floating in a tray, the hanging prints glowing; the mother's studio corner in warm "
        "shadow. Camera at the north-west dry bench looking south-east across the trays toward the private "
        "corner, 35mm, foreground enlarger out of focus. "),
    "D_act3_bulb": (CINE, FILM +
        "Beat: act 3. The bare bulb has just been switched on: plain warm-white light (#FFF4E0) fills the whole "
        "room evenly for the first time, everything clearly visible, honest and exposed, soft shadows under "
        "the furniture. Camera high in the south-west corner looking north-east over the mother's studio gear, "
        "20mm, deep focus, the whole room readable. "),
    "E_act4_dawn": (CINE, FILM +
        "Beat: act 4 and the ending. The steel door stands open: cold teal early-morning light (#6BA8B8) comes in "
        "from the front shop beyond, where a shop counter and the bottom of a narrow staircase going up are "
        "visible, and lies across the checker floor to the empty chair; the bare bulb still faintly on, warm "
        "against teal. Camera low in the south of the room looking north at the open door, 28mm. "),
    "F_green_dissociation": (CINE, FILM +
        "Beat: act 3 opening. Only a dim dark-green safelight filter (#1E5B3A): murky green, unreal, but clean "
        "and still the same lived-in room; the green falls on the planning wall and the covered mirror. Camera "
        "seated in the armchair in the south-east looking north along the east wall, the planning wall in steep "
        "perspective on the right, 24mm. "),
    "G_painterly_keyart": ([], "Look: a hand-painted narrative adventure game key art painting, confident "
        "digital brushwork, clear value groups and readable shapes, restrained palette of crimson safelight on "
        "the west wall, warm bulb on the chair and cool teal shadows. Wide view from a raised camera in the "
        "south-east corner looking north-west, the whole room readable. "),
    "H_isometric_layout": ([], "Look: a detailed isometric cutaway diorama of the room from above at 45 "
        "degrees, the ceiling and the south and east walls removed, like a miniature model or a game level "
        "layout render, every zone and object clearly separated and readable, soft even light with a warm bulb "
        "glow in the centre and a red safelight glow on the west wall; the north door slightly open onto a dark "
        "front shop with the bottom of a staircase. Plain dark background. "),
}

# The long object list drowns the light: repeat it at the end for the single-source beats.
TAIL = {
    "A_opening_dark": " IMPORTANT LIGHTING: the room is pitch black, at least 90 percent of the frame is near-black; only "
                      "three tiny light sources glow (green timer hands, green keypad digits, red lamp box) and only the "
                      "nearest edges catch their light. No other light at all, the bulb is off.",
    "B_act1_red": " IMPORTANT LIGHTING: the ONLY light is the small red safelight on the west wall; the whole frame is "
                  "monochrome deep red and black, strong falloff, the far corners black. The bulb is off.",
    "C_act2_amber": " IMPORTANT LIGHTING: the ONLY light is the small amber safelight on the west wall; the whole frame "
                    "is warm amber-orange and dark brown, strong falloff, the far corners dark. The bulb is off.",
    "F_green_dissociation": " IMPORTANT LIGHTING: the ONLY light is a dim dark-green safelight; the whole frame is "
                            "murky green and black, low key, strong falloff. The bulb is off.",
}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "darkroom_v5")
os.makedirs(out, exist_ok=True)
log = []
for name, (loras, look) in VARIANTS.items():
    if wanted and not any(w in name for w in wanted):
        continue
    prompt = look + CONTEXT + SET + TAIL.get(name, "") + END
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, prefix=f"darkroom_v5/{name}", loras=loras),
                       out, f"{name}_s{seed}")
    log.append({"name": name, "seed": seed, "size": [W, H], "loras": loras, "sec": sec,
                "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("name", "sec", "file")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
