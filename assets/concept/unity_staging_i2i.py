"""Unity play captures -> cinematic target frames (2026-11-23, user: "if you worry about the staging, use image
generation well"). The Unity frame keeps camera, layout and light colour; i2i finishes it as a film-lit game frame.
The result is the TARGET for that moment: compare side by side and change the Unity lights / camera / props to match
(not copied blindly: structure follows 기획_마스터, images get doors and objects wrong).

usage: python unity_staging_i2i.py <3d folder> [id-filter ...] [--seed N]
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 811
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

here = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(here, "..", "..", "unity", "Assets", "Screenshots")
# id: (capture, what happens, light)
SCENES = {
    "opening_dark": ("game/g1_opening.png",
                     "Opening: the closed darkroom in near total darkness just after the steel door was shut; only a "
                     "glowing green timer dial on the sink and a keypad LED; drying lines with hanging prints as faint shapes.",
                     "near darkness, small green and red glows, deep blacks"),
    "act1_room": ("game/g2_act1_date.png",
                  "Act 1: the darkroom under the red safelight; chair under the bare bulb in the middle, sink counter with "
                  "trays on the right, planning wall and drying lines.",
                  "single red safelight (#D92B2B) high on the right wall, hard falloff, thin haze"),
    "act1_door_handle": ("game/g3_door_event.png",
                         "Act 1 event: someone on the other side slowly turns the handle of the closed steel door; tension, "
                         "seen from inside the dark room; the handle is the brightest point.",
                         "red safelight spill from the side, a thin cold line of light under the door"),
    "act2_print_rising": ("game/g5_print_surfacing_v2.png",
                          "Act 2: in the developer tray an image slowly surfaces on the photographic paper under the liquid: "
                          "a man's back sitting still before a memorial portrait, a bottle in his hand (no face).",
                          "warm amber safelight (#E88A24) pooled on the tray, the rest of the room falls to black"),
    "act3_projection": ("game/g6_projection_act4.png",
                        "Act 3: the enlarger projects a spliced old family photograph large on the dark wall; cracks of the "
                        "taped film visible as lines across the projected image; faces in the projection unreadable, soft.",
                        "the projection itself is the key light, dim green ambience, dust in the beam"),
    "act4_dawn_door": ("game/g9_dawn.png",
                       "Act 4: the timer lock has released; the steel door stands ajar and cold dawn light cuts in across "
                       "the floor; quiet and final.",
                       "cold teal dawn (#6BA8B8) through the gap, a warm bulb accent behind the viewer"),
    "carry_filter": ("carry/c5_filter_to_safelight.png",
                     "Holding a stack of safelight filters in hand, about to swap the filter of the red safelight on the wall.",
                     "red safelight is the key, drying lines with prints overhead"),
    "act1_tank_key": ("carry/c2_tank_open-1.png",
                      "Close view: on the lid of a black film developing tank lies a small brass key, just found.",
                      "red safelight, the key catching a highlight"),
}
EDIT = ("Image 1 is a frame from a first-person narrative mystery game made in Unity: keep its camera position, "
        "framing, room layout, objects and light colour. Finish it as a frame of a high-quality cinematic game with film "
        "lighting (motivated practical lights, deep shadows, readable subject, subtle haze, filmic contrast, photoreal "
        "materials). Remove any on-screen text, labels, dots or UI. The moment: ")
END = (" A darkroom in the late mother's closed photo studio, lived in, not a ruin. Never show a face; no people in the "
       "room unless stated (only the player's hands may appear when holding something). No text or watermarks.")
W, H = 2048, 1024
CINE = [("h3_cinematic_v2.safetensors", 0.6)]

out = os.path.join(here, "unity_staging")
os.makedirs(out, exist_ok=True)
log = []
for sid, (cap, what, light) in SCENES.items():
    if wanted and not any(w in sid for w in wanted):
        continue
    src = os.path.join(SHOTS, cap)
    prompt = EDIT + what + " Light: " + light + "." + END
    ref = c.upload(src)
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, ref_images=[ref], loras=CINE,
                                  prefix=f"unity_staging/{sid}"), out, f"{sid}_s{seed}")
    log.append({"id": sid, "src": cap, "seed": seed, "sec": sec, "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({"id": sid, "sec": sec}, ensure_ascii=False), flush=True)
c.free()
json.dump(log, open(os.path.join(out, "prompts.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
