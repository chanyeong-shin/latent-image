"""Gimmick staging (2026-11-22): key beats of 기획_마스터 3장 placed in the Blender room with the new objects
(3d/work/props_v2) and the per-act light rigs (assets/props/assemble_room.py --only stage_* --light ACT), then i2i to
finish the frame while keeping the Blender camera, layout and light. Improvements found here go back into the rigs.
Scene texts come from assets/concept/darkroom_puzzles.py SCENES.

usage: python darkroom_stage_i2i.py <3d folder> [name-filter ...] [--seed N]
"""
import ast
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 601
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

here = os.path.dirname(os.path.abspath(__file__))
tree = ast.parse(open(os.path.join(here, "darkroom_puzzles.py"), encoding="utf-8").read())
SCENES = next(ast.literal_eval(n.value) for n in tree.body
              if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "SCENES")
SRC = os.path.join(here, "darkroom_stage", "blender")
W, H = 2048, 1152
CINE = [("h3_cinematic_v2.safetensors", 0.6)]
EDIT = (
    "Image 1 is a lit 3D render of a game scene: keep its camera, composition, objects and placement, and keep its "
    "light exactly (sources, colour, direction, falloff, haze; dark areas stay dark). Finish it as a frame of a "
    "high-quality first-person narrative mystery game with cinematic film lighting: refine materials and wear, add "
    "the small action of the beat described below. "
)
END = (" Darkroom of the late mother's closed photo studio; lived in, not a ruin. Never a face or a body; only the "
       "young man's hands may enter the frame. No text, captions or watermarks.")
# render -> (puzzle scene id, act light reminder)
STAGES = {
    "view_stage_a0_timer_lock_act0": ("A0-1_timer_lock", "Light: near darkness, only green keypad digits and a red lamp glow."),
    "view_stage_a1_door_handle_act1": ("A1-7_door_handle", "Light: red safelight (#D92B2B) and the red 'in use' lamp only."),
    "view_stage_a2_tray_act2": ("A2-3_crop_reveal", "Light: warm amber safelight (#E88A24) only."),
    "view_stage_a3_enlarger_act3a": ("A3-2_aperture_focus", "Light: dim dark green (#1E5B3A) and the white enlarger beam."),
    "view_stage_a3_pull_cord_act3b": ("A3-5_pull_cord", "Light: the bare bulb (#FFF4E0) only, haze."),
    "view_stage_a4_safe_act4": ("A4-3_safe_dial", "Light: cold teal (#6BA8B8) with a warm bulb accent."),
}

out = os.path.join(here, "darkroom_stage")
log = []
for f, (sid, light) in STAGES.items():
    if wanted and not any(w in f for w in wanted):
        continue
    ref = c.upload(os.path.join(SRC, f + ".png"))
    end = END
    if sid == "A1-7_door_handle":  # master 3장: the handle turns by itself from outside; v1 i2i added a hand
        end = END.replace("only the young man's hands may enter the frame", "no hands at all, nobody inside; the handle moves by itself")
    prompt = EDIT + SCENES[sid][1] + " " + light + end
    name = f.replace("view_", "")
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, ref_images=[ref], loras=CINE,
                                  prefix=f"darkroom_stage/{name}"), out, f"{name}_s{seed}")
    log.append({"name": name, "scene": sid, "seed": seed, "sec": sec, "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("name", "sec")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
