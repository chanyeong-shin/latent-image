"""Compare H3 LoRAs on the same darkroom prompts and seed.

usage: python darkroom_lora_test.py <3d folder> [variant-filter ...] [--seed N]
Output: assets/concept/darkroom_lora/<scene>__<variant>_s<seed>.png and prompts.json
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from darkroom_cine import FILM, FRAME, LIGHT, SET, W, H  # noqa: E402

base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 31
wanted = [a for a in args if not a.startswith("--") and not a.isdigit()]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c  # noqa: E402

DOYUN = ("a young Korean man in his early twenties with short messy black hair and a tired pale face, wearing a "
         "plain dark grey hoodie")
PERSON_FRAME = (
    "Camera: medium close-up at eye level, 50mm anamorphic lens, very shallow depth of field. "
    f"In the right third of the frame sits {DOYUN}, slumped on the old wooden chair, just woken, staring "
    "toward the steel door off-screen left with a dazed, frightened expression; blurred hanging prints and "
    "film strips fill the out-of-focus foreground and background. "
)
CCTV = (
    "Grainy footage from a cheap ceiling security camera mounted high in a corner, wide-angle fisheye distortion, "
    "looking down at the whole room, with a timestamp overlay in the corner. "
    f"{DOYUN} sits slumped on the wooden chair in the middle of the room under the dim bare bulb, the rest of the "
    "room in murky darkness, a faint red safelight glow on the left wall. "
)

# scene -> prompt (lighting first, as in darkroom_cine)
SCENES = {
    "bulb": LIGHT["C2_bare_bulb"] + FRAME + SET + FILM,
    "dawn": LIGHT["C3_dawn_blades"] + FRAME + SET + FILM,
    "person": LIGHT["C1_red_safelight"] + PERSON_FRAME + SET + FILM,
}
# variant -> (loras, prompt prefix, scenes)
VARIANTS = {
    "none": ([], "", ["bulb", "dawn", "person"]),
    "cineV2": ([("h3_cinematic_v2.safetensors", 0.85)], "", ["bulb", "dawn", "person"]),
    "texture01": ([("h3_cinema_texture_v01.safetensors", 0.85)], "", ["bulb", "dawn", "person"]),
    "realism": ([("h3_realism_people.safetensors", 0.8)], "r34l1sm, ", ["bulb", "dawn", "person"]),
    "cineV2+realism": ([("h3_cinematic_v2.safetensors", 0.6), ("h3_realism_people.safetensors", 0.6)],
                       "r34l1sm, ", ["bulb", "dawn", "person"]),
}
VHS = {
    "vhs_none": ([], ""),
    "vhs_light": ([("h3_vh5tape.safetensors", 1.0)], "vh5tape, lightly worn VHS tape with slight analog noise. "),
    "vhs_medium": ([("h3_vh5tape.safetensors", 1.0)], "vh5tape, worn VHS tape recording with visible tape damage. "),
}

jobs = []
for v, (loras, pre, scenes) in VARIANTS.items():
    jobs += [(f"{s}__{v}", loras, pre + SCENES[s]) for s in scenes]
jobs += [(f"cctv__{v}", loras, pre + CCTV) for v, (loras, pre) in VHS.items()]

out = os.path.join(here, "darkroom_lora")
os.makedirs(out, exist_ok=True)
log = []
for name, loras, prompt in jobs:
    if wanted and not any(w in name for w in wanted):
        continue
    w, h = (2240, 1680) if name.startswith("cctv") else (W, H)  # CCTV in 4:3
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=w, height=h, prefix=f"darkroom_lora/{name}", loras=loras),
                       out, f"{name.replace('+', '_')}_s{seed}")
    log.append({"name": name, "seed": seed, "size": [w, h], "loras": loras, "sec": sec,
                "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("name", "sec", "file")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
