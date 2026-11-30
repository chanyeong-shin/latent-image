"""Full playthrough storyboard images (2026-11-22): one cinematic in-game frame per step of docs/기획/기획_마스터.md, from
assets/props/gameplay_shots.py. Text-to-image first (the idea of each shot); the same shots are then set up in Blender
(assets/props/assemble_room.py --story ACT) because generated images get the room wrong.

usage: python darkroom_gameplay.py <3d folder> [id-filter ...] [--seed N]
Output: assets/concept/darkroom_gameplay/
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 801
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "props"))
import comfy_api as c
from gameplay_shots import SHOTS

W, H = 2048, 1152
CINE = [("h3_cinematic_v2.safetensors", 0.7)]
LIGHT = {"act0": "Light: near darkness, only small glows (green keypad, luminous timer, red lamp).",
         "act1": "Light: one red darkroom safelight (#D92B2B), deep red and black.",
         "act2": "Light: warm amber safelight (#E88A24), deep brown shadow.",
         "act3a": "Light: dim dark-green safelight (#1E5B3A), cold white enlarger beam where present.",
         "act3b": "Light: one bare bulb (#FFF4E0), plain warm white, hard shadows.",
         "act4": "Light: warm bare bulb against cold teal dawn (#6BA8B8)."}
FILM = ("A frame from a high-quality first-person narrative mystery video game with cinematic film lighting, 16:9, "
        "35mm look, film grain, low-key motivated light, the interactive object clearly the brightest and sharpest "
        "thing in frame. ")
SET = ("Setting: the back darkroom-workroom of the late mother's closed neighbourhood photo studio on the ground floor "
       "of an old Korean shop-house, faded pale grey walls, black-and-white checker floor, lived in, not a ruin. ")
END = (" Never a face or a body; only the young man's hands may enter the frame. No UI, no text, captions or "
       "watermarks; any writing is small and illegible.")

out = os.path.join(here, "darkroom_gameplay")
os.makedirs(out, exist_ok=True)
log = []
for sid, title, act, cam, st, text in SHOTS:
    if wanted and not any(w in sid for w in wanted):
        continue
    prompt = FILM + text + " " + LIGHT[act] + " " + SET + END
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, loras=CINE, prefix=f"darkroom_gameplay/{sid}"),
                       out, f"{sid}_s{seed}")
    log.append({"id": sid, "title": title, "seed": seed, "sec": sec, "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("id", "sec")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
