"""Every beat of 기획_마스터 (3장 scene list + room endings of 5장), 2026-11-22.
Blender: assets/props/assemble_room.py --light ACT --beats ACT renders each beat from a camera on the room side of its
target with a readability key light on the target -> assets/concept/darkroom_beats/blender/. This script finishes each
render with i2i, keeping camera, layout and light; scene texts from assets/concept/darkroom_puzzles.py SCENES.

usage: python darkroom_beats_i2i.py <3d folder> [id-filter ...] [--seed N]
"""
import ast
import glob
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 701
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

here = os.path.dirname(os.path.abspath(__file__))
tree = ast.parse(open(os.path.join(here, "darkroom_puzzles.py"), encoding="utf-8").read())
SCENES = next(ast.literal_eval(n.value) for n in tree.body
              if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "SCENES")
SCENES = {k: v[1] for k, v in SCENES.items()}
SCENES.update({
    "END-B_burn_plan": "Ending B: a hand drops the folded plan notes from the planning wall into the fire-blackened tin "
                       "bucket and lights them with a red plastic lighter; small flames, ash rising.",
    "END-C_belongings_desk": "Ending C: on the small wooden desk the telephoto film camera, the home-made pinhole camera, "
                             "an ID card and the orange pill bottle laid out squarely side by side, hands just leaving them.",
})
LIGHT = {"A0": "near darkness, green keypad and red lamp glow", "A1": "red safelight (#D92B2B)",
         "A2": "warm amber safelight (#E88A24)", "A3-1": "dim dark green with the white enlarger light",
         "A3-2": "dim dark green with the white enlarger light", "A3-3": "dim dark green",
         "A3-4": "dim dark green", "A3-5": "the bare bulb (#FFF4E0)", "A3-6": "the bare bulb (#FFF4E0)",
         "A4": "cold teal (#6BA8B8) with a warm bulb accent", "END": "cold teal dawn (#6BA8B8) with a warm bulb accent"}
EDIT = (
    "Image 1 is a lit 3D render of a game scene: keep its camera, composition, objects and placement, and keep its "
    "light (sources, colour, direction, falloff, haze). The object lit by the key light is the puzzle target and must "
    "stay the clearest, brightest thing in the frame. Finish it as a frame of a high-quality first-person narrative "
    "mystery game with cinematic film lighting, refine materials, add the small action of the beat: "
)
END = (" Darkroom of the late mother's closed photo studio; lived in, not a ruin. Never a face or a body; only the "
       "young man's hands may enter the frame. No text, captions or watermarks.")
NO_HANDS = {"A1-7_door_handle", "A1-1_hook_floor", "A1-2_planning_wall", "A4-5_door_unlocked", "A3-6B_project_wall"}
SRC = os.path.join(here, "darkroom_beats", "blender")
W, H = 2048, 1152
CINE = [("h3_cinematic_v2.safetensors", 0.6)]

out = os.path.join(here, "darkroom_beats")
log = []
for f in sorted(glob.glob(os.path.join(SRC, "view_beat_*.png"))):
    bid = os.path.basename(f)[len("view_beat_"):].rsplit("_act", 1)[0]
    if wanted and not any(w in bid for w in wanted):
        continue
    light = next(v for k, v in LIGHT.items() if bid.startswith(k))
    end = END
    if bid in NO_HANDS:
        end = END.replace("only the young man's hands may enter the frame", "no hands, nobody in the frame")
    prompt = EDIT + SCENES[bid] + " Light: " + light + "." + end
    ref = c.upload(f)
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, ref_images=[ref], loras=CINE,
                                  prefix=f"darkroom_beats/{bid}"), out, f"{bid}_s{seed}")
    log.append({"id": bid, "seed": seed, "sec": sec, "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("id", "sec")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
