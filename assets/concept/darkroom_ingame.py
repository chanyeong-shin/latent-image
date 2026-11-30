"""In-game concept art (2026-11-21): how the room should look in the finished game.
The structure is fixed by Blender: assets/props/assemble_room.py renders the real 4.5 x 6 x 2.7 m room with the H layout
from six game cameras (eye height 1.6 m, about 65 degrees horizontal, 16:9) -> assets/concept/darkroom_ingame/structure/.
Each render goes to MiniMax H3 as a reference image and is repainted as a finished in-game frame, keeping the camera,
room size and placement. All six use the same lighting so they read as one room.

usage: python darkroom_ingame.py <3d folder> [name-filter ...] [--seed N]
Output: assets/concept/darkroom_ingame/
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 71
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

W, H = 2048, 1152
here = os.path.dirname(os.path.abspath(__file__))
STRUCT = os.path.join(here, "darkroom_ingame", "structure")

EDIT = (
    "Image 1 is a rough grey 3D blockout render of a room seen from a first-person game camera. Repaint it into "
    "the finished in-game frame of a high-quality first-person narrative mystery game rendered in real time "
    "(realistic physically based materials, baked and real-time lights, subtle film grain, no UI). KEEP EXACTLY "
    "the same camera position, lens and perspective, the same room size and proportions, the same walls, ceiling, "
    "door, curtain, window and drying lines, and every piece of furniture in the same place and at the same size. "
    "Every large edge of Image 1 (wall corners, ceiling line, floor line, door frame, furniture outlines) stays where it "
    "is in the frame; treat Image 1 like a line drawing to trace. Do not add doors or windows, do not open the "
    "window, do not widen or shrink the room. The grey peeling band and floor blotches in Image 1 are rough "
    "placeholders, do not copy them. Replace the flat grey "
    "placeholder cards and boxes with the finished objects described below. "
)
ROOM = (
    "The room: the back darkroom-workroom of the late mother's closed neighbourhood photo studio, on the ground "
    "floor of an old Korean two-storey shop-house; the father lives upstairs and the 21-year-old son now sleeps "
    "and works here. Old, dusty and lived in, not a ruin: matte black painted walls that have worn and peeled to "
    "grey plaster in a few small patches near the ceiling, one brown water-leak stain on the ceiling, a mostly "
    "clean black-and-white checker linoleum floor with a few faint chemical stains, a heavy grey steel door with a keypad and an inner timer lock, a small red "
    "'in use' lamp above it, a black blackout curtain, a small high window sealed with black cloth and tape. The "
    "drying lines carry a few black-and-white prints of varied subjects (streets, a house gate, trees, a family "
    "outing), not portraits, and some film strips. The long sink is a shallow stainless-steel "
    "darkroom counter with four separate developing trays on it and brown chemical bottles; the dry bench carries "
    "a column enlarger. The planning wall shows pinned black-and-white surveillance photos of one and the same "
    "middle-aged man in a grey suit taken from a distance in the street (not portraits or ID photos), a commute timetable, a street map with red string and a plan sheet. The "
    "son's things are around: a hoodie and backpack on the folding chair, textbooks, sneakers. "
)
LIGHT = (
    "Lighting, the same in every view: the bare bulb above the centre chair is on (warm white, the main light, a "
    "soft pool around the chair) and the red safelight above the sink glows (red spill on the west wall and the "
    "sink); the corners fall off into dark but stay readable for play. "
)
END = " No person, no hands, no text, captions or watermarks."

VIEWS = {
    "game1_start_to_door": "This view: from the centre looking at the steel door; on the floor in front of the door "
        "a wooden studio picture frame lies face down in scattered broken glass, with a crumpled navy studio apron, a "
        "torn May 2021 wall calendar and a broken green bottle.",
    "game2_door_to_room": "This view: from the door looking south down the room; the far wall has no door. Left half: the worn green "
        "armchair in front, the camp cot with a sleeping bag behind it. Centre: the old wooden chair under the bulb, "
        "and at the far wall a wooden large-format camera on a tripod and an umbrella studio light. Right: the grey "
        "flat-file cabinet wrapped in a chain with a small black dial safe on a crate beside it, and the long sink "
        "counter along the right edge.",
    "game3_se_corner": "This view: from the south-east corner across the whole room toward the door, the sink and "
        "dry bench on the left, the desk on the right.",
    "game4_sw_corner": "This view: from the south-west across the room to the door and the planning wall above "
        "the desk on the right.",
    "game5_planning_desk": "This view: looking at the east wall from the middle of the room. The planning wall fills the upper half of "
        "the frame, the small wooden desk stands under it at the bottom centre with the folding chair in front; on "
        "the desk a cassette recorder, five cassette tapes, a telephoto film camera, a small pinhole camera box, a "
        "club mug, an energy bar; a cardboard box on the floor at the left. No sink and no door in this view.",
    "game6_wet_side": "This view: looking along the west wall from the middle of the room toward the north-west corner. The long "
        "shallow sink counter fills the left and centre foreground with four trays, tongs, a measuring graduate, a "
        "darkroom timer and a row of brown bottles, the red safelight on the wall above it; beyond its far end the "
        "enlarger bench with a column enlarger in the corner; drying lines across the top. No door in this view.",
}

out = os.path.join(here, "darkroom_ingame")
os.makedirs(out, exist_ok=True)
log = []
for name, view in VIEWS.items():
    if wanted and not any(w in name for w in wanted):
        continue
    ref = c.upload(os.path.join(STRUCT, f"view_{name}_lit.png"))
    prompt = EDIT + view + " " + ROOM + LIGHT + END
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, ref_images=[ref],
                                  prefix=f"darkroom_ingame/{name}"), out, f"{name}_s{seed}")
    log.append({"name": name, "seed": seed, "size": [W, H], "ref": f"structure/view_{name}_lit.png", "sec": sec,
                "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("name", "sec", "file")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
