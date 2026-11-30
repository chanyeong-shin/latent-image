"""i2i pass on the Blender lighting renders (2026-11-22).
Pipeline: chosen lighting concepts (assets/concept/darkroom_light) -> real lights + haze in Blender per act
(assets/props/assemble_room.py --massing --light ACT) -> assets/concept/darkroom_blender/lit/*.png -> this script repaints the
boxes into finished objects while KEEPING the Blender light (direction, colour, falloff) -> the result is checked and
what improves goes back into the Blender lights.

Per-view object lists come from assets/concept/darkroom_acts.py VISIBLE (layout from 기획_마스터 2장).

usage: python darkroom_blender_i2i.py <3d folder> [name-filter ...] [--seed N]
"""
import ast
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 501
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

here = os.path.dirname(os.path.abspath(__file__))
tree = ast.parse(open(os.path.join(here, "darkroom_acts.py"), encoding="utf-8").read())
VISIBLE = next(ast.literal_eval(n.value) for n in tree.body
               if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "VISIBLE")
ACTS = next(ast.literal_eval(n.value) for n in tree.body
            if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "ACTS")
FIXT = next(ast.literal_eval(n.value) for n in tree.body
            if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "FIX")
# The first pass (try1/) kept the layout but threw the dark Blender light away and lit everything evenly: the light
# is now also spelled out per act (darkroom_acts ACTS/FIX = 기획_마스터 6장), and the frame is called low-key.
LIT = os.path.join(here, "darkroom_blender", "lit")
W, H = 2048, 1152
CINE = [("h3_cinematic_v2.safetensors", 0.5)]

EDIT = (
    "Image 1 is a lit 3D blockout render of a room: the light in it is final and must be kept exactly: the same "
    "light sources, direction, colour, brightness, falloff, shadows and haze; dark areas stay dark. Repaint only the "
    "surfaces: every plain box becomes the real object named below at the same place and size, with realistic "
    "materials and wear, as a finished frame of a high-quality first-person narrative mystery game, cinematic, "
    "subtle film grain. Same camera and perspective; no added doors, windows or lights. "
)
CONTEXT = (
    "The room: the back darkroom-workroom of the late mother's closed photo studio on the ground floor of an old "
    "Korean shop-house; the father lives upstairs; the son sleeps and works here. Lived in, not a ruin: faded pale "
    "grey walls, the enlarger corner matte black, black-and-white checker linoleum. The planning wall is a "
    "photographer's wall of his own black-and-white prints pinned in rows by date, no string. "
)
END = " Nobody in the frame. No text, captions or watermarks."
# render file -> VISIBLE key
VIEWS = {
    "view_act0_opening_door_act0": "act0_opening_door",
    "view_act1_planning_wall_act1": "act1_planning_wall",
    "view_act2_wet_side_act2": "act2_wet_side",
    "view_act3_enlarger_act3a": "act3_enlarger",
    "view_act3_bulb_room_act3b": "act3_bulb_room",
    "view_act4_safe_act4": "act4_safe",
}

out = os.path.join(here, "darkroom_blender")
log = []
for f, key in VIEWS.items():
    if wanted and not any(w in f for w in wanted):
        continue
    ref = c.upload(os.path.join(LIT, f + ".png"))
    visible = VISIBLE[key].replace("red string", "pen marks").replace("with red string", "")
    light = ACTS[key][1] + FIXT.get(key, "")
    prompt = (EDIT + visible + " " + light + " Low-key frame: keep the darkness of Image 1, most of the frame in "
              "shadow, only the named light sources lit, no ceiling lamps or extra fill. " + CONTEXT + END)
    name = f.replace("view_", "")
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, ref_images=[ref], loras=CINE,
                                  prefix=f"darkroom_blender/{name}"), out, f"{name}_s{seed}")
    log.append({"name": name, "seed": seed, "sec": sec, "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("name", "sec")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
