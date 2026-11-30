"""Darkroom concept, round 5 (2026-11-21): the room from docs/기획/기획_마스터.md (the back darkroom of Doyun's mother's
closed photo studio on the ground floor, father living upstairs), drawn as several deliberately different looks.
Every variant carries the same object bible (the plan's F/P/C/R/D list); look, light, camera and extra dressing
change per variant.

usage: python darkroom_v4.py <3d folder> [name-filter ...] [--seed N]
Output: assets/concept/darkroom_v4/
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 41
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

W, H = 3136, 1344
CINE = [("h3_cinematic_v2.safetensors", 0.85)]

# The plan's objects. Same text in every variant so every look contains the same room.
SET = (
    "The room: the back darkroom-workroom of a small neighbourhood photo studio that a mother ran alone and that "
    "has been shut for five years, on the ground floor of an old shop-house; her son, a university student, now "
    "keeps a camp bed here; nobody is in the room. About 4.5 by 6 metres, low 2.7 metre ceiling with a brown "
    "water-leak stain. Black-and-white checker linoleum floor with a drain and chemical stains. "
    "North wall: a heavy light-tight steel door with a numeric keypad and a small inner timer lock fitted on it, a "
    "small red 'in use' warning lamp box above it, a black blackout curtain on a rail beside it. Just inside the "
    "door on the floor: a smashed framed photograph of the studio lying face down in broken glass, a crumpled "
    "studio apron with a name tag, a torn shop wall calendar stopped at May 2021, and a broken liquor bottle. "
    "West wall (wet side): a long stainless-steel sink counter with four shallow developing trays in a row, three "
    "tongs, a measuring graduate, a film developing tank, a big darkroom timer with luminous hands, a row of brown "
    "chemical bottles with hand-written labels, a large chemical jug and water bottles under it, a safelight "
    "fixture on the wall above with spare coloured filters. North-west corner (dry side): a wooden bench with a "
    "column photographic enlarger, an enlarging easel, a light box with a loupe, a paper cutter, a light-tight "
    "paper safe, an exposure notebook, negative sleeves, a tape splicing kit and boxes of photo paper. "
    "East wall: a planning wall of pinned, scissor-cropped surveillance photographs of a middle-aged office "
    "worker, a commute timetable, a street map with red string and a plan sheet for today's date, above a "
    "small wooden desk with a cassette recorder, five labelled cassette tapes, a telephoto film camera, a "
    "home-made pinhole camera box, a mug, an ashtray, an energy bar and a folding metal chair in front of it. "
    "South-east corner (private corner): a worn armchair with a blanket, a folding camp cot with a sleeping bag, "
    "a low shelf kept like a shrine with a framed middle-school graduation photo, a photo of the mother, a "
    "prescription pill bottle and a burnt-down candle, a mirror covered with black cloth, a fire-blackened tin "
    "bucket with a lighter beside it. South and south-west (the mother's old studio): a large-format wooden camera on a "
    "tripod, a studio light with an umbrella, a rolled paper backdrop, a chained flat-file cabinet, a wooden "
    "crate with a small black dial safe on it, cardboard boxes. A light-tight vent high on the wall, a small "
    "window sealed with black cloth and tape. Two drying lines cross the room with prints and film strips. In "
    "the centre, an old wooden chair under a bare bulb on a long cord. "
)

VARIANTS = {
    "V1_noir_film": (
        CINE,
        "Look: a frame from a slow-burn Korean psychological thriller film, shot on 35mm with an anamorphic lens, "
        "shallow depth of field, film grain, haze. Only the bare bulb is on: a hot tight circle on the chair, the "
        "rest falling to black, a faint red safelight glow at the left edge. Camera in the south-east corner at standing eye height "
        "looking north-west: the wet side on the left, the steel door ahead, 28mm, focus on the chair. Crushed blacks, amber-and-black grade. "
        "Extra dressing: cigarette smoke hanging under the bulb, a dripping tap. ",
    ),
    "V2_mothers_studio_nostalgia": (
        CINE,
        "Look: warm, nostalgic and sad, like a faded 1990s Korean family photo album. The safelight wears an amber "
        "filter, honey-gold glow, dust motes. The mother's old studio is the strongest presence: faded studio "
        "backdrop half unrolled with painted clouds, old price board for ID photos and family portraits, sample "
        "portrait frames on the wall, a studio stool, a Polaroid on the counter, a dusty child's toy camera. "
        "Reverse angle: camera low just inside the steel door looking south, so the mother's old studio corner is "
        "straight ahead, the planning desk on the left and the wet side on the right, the chair in the middle ground, 24mm. Soft focus edges, film grain, warm brown grade. ",
    ),
    "V3_cold_damp_dread": (
        CINE,
        "Look: cold, damp and dreadful. A sickly dark-green inspection safelight is the only light, the room looks "
        "underwater; black mould blooms where the ceiling leaks, water pooled on the checker floor reflecting the "
        "green, peeling paint hanging in strips, rust on every steel edge, condensation on the bottles. Camera "
        "in the north-west corner at crouching height looking south-east, the private corner and cot ahead, 21mm, slight Dutch tilt. Desaturated teal-green grade, "
        "heavy grain. Extra dressing: a dead moth on the light box, a buzzing fly strip, a towel on the cot. ",
    ),
    "V4_painterly_game_concept": (
        [],
        "Look: a hand-painted video game environment concept painting, loose confident digital brushwork, "
        "readable shapes and clear value groups, painterly textures, like key art for a narrative adventure "
        "game. Colour script: deep crimson safelight on the left wall against cool teal shadows on the right, "
        "the bare bulb picking out the chair. Wide establishing view from a raised camera in the south-west corner "
        "looking north-east: the door on the left, the planning wall ahead, the whole room readable. Extra dressing: scattered prints on the floor, a tangle of extension cords. ",
    ),
    "V5_isometric_diorama": (
        [],
        "Look: a detailed isometric cutaway diorama of the whole room seen from above at 45 degrees, the ceiling "
        "and two near walls removed, like a miniature model or a level layout render for a game, every zone and "
        "object clearly visible and separated, soft studio lighting with a warm bulb glow in the centre and a "
        "red safelight glow on the wet side, tilt-shift look. Clean dark background around the cutaway. ",
    ),
    "V6_bw_red_accent": (
        CINE,
        "Look: high-contrast black-and-white film noir photograph with a single colour: only the red of the "
        "safelight, the red string on the planning wall and the red 'in use' lamp stay red, everything else "
        "pure monochrome. Hard raking light through the slatted vent, long graphic shadows of the drying lines "
        "across the floor. Camera centred and symmetrical on the steel door in the north wall from behind the chair, 35mm. ",
    ),
    "V7_obsessive_maximal": (
        CINE,
        "Look: claustrophobic and overwhelming. Every surface of the right and far walls is covered edge to edge "
        "with pinned photographs, contact sheets, notes and maps joined by red string; prints hang densely from "
        "the drying lines like curtains; stacks of photo-paper boxes and labelled cassette boxes pile up. "
        "Mixed light: red safelight plus the cold white rectangle of the enlarger projecting onto the easel. "
        "Camera sitting on the cot in the south-east corner looking north along the east planning wall, "
        "which fills the right half of the frame in steep perspective, the desk below it, 24mm, cluttered foreground. Gritty grain. ",
    ),
    "V8_controlled_minimal": (
        CINE,
        "Look: unnervingly tidy and controlled. Everything is aligned at right angles and evenly spaced: tongs "
        "parallel, bottles in a perfect row, cassettes in a straight line, photographs in an exact grid, the "
        "cot made with sharp corners; only the smashed frame and broken bottle by the door break the order. "
        "Even, cold early-morning blue-teal daylight leaks around the door and the sealed window, very quiet. "
        "Camera standing at the steel door in the north-east looking south-west across the whole room, "
        "the wet side on the right, the old studio corner at the back, 28mm, deep focus. Pale desaturated grade. ",
    ),
}

ENDING = " Nobody is in the frame. No text, captions or watermarks."
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "darkroom_v4")
os.makedirs(out, exist_ok=True)
log = []
for name, (loras, look) in VARIANTS.items():
    if wanted and not any(w in name for w in wanted):
        continue
    prompt = look + SET + ENDING
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, prefix=f"darkroom_v4/{name}", loras=loras),
                       out, f"{name}_s{seed}")
    log.append({"name": name, "seed": seed, "size": [W, H], "loras": loras, "sec": sec,
                "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("name", "sec", "file")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
