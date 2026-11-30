"""Ending stills shown after the room (2026-11-23 review: endings were captions only).
usage: python ending_cards.py <3d folder> [--seed N]  -> unity/Assets/Resources/Story/ending_*.png"""
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 905
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

here = os.path.dirname(os.path.abspath(__file__))
dst = os.path.join(here, "..", "..", "unity", "Assets", "Resources", "Story")
STYLE = (" Photoreal cinematic still, first-person point of view, 35mm film grain, motivated practical light, deep "
         "shadows, quiet and restrained. Korean old shop-house interior. No people visible, no faces, no text.")
CARDS = {
    "ending_B_knock": "Upstairs of an old Korean two-storey shop-house at dawn: a narrow dim corridor with worn linoleum, "
                      "a closed plain wooden bedroom door with a brass knob at the end, cold blue dawn light from a small "
                      "frosted window, one hand-raised fist just entering the bottom of the frame about to knock, "
                      "nothing else.",
    "ending_C_dawn": "Stepping out of the steel door of a closed photo studio at street level into an empty narrow alley "
                     "at blue dawn: wet asphalt, shuttered shop fronts, a faint teal sky, long cold shadows, the alley "
                     "opening ahead, seen from the doorway, empty hands not visible.",
    "ending_A_empty": "The darkroom of a closed photo studio seen from its steel door, empty and still after everything: "
                      "a single wooden chair under a bare bulb that is off, drying lines with a few prints, cold grey "
                      "light from the open door behind the viewer, dust in the air.",
}
out = os.path.join(here, "ending_cards")
os.makedirs(out, exist_ok=True)
for name, text in CARDS.items():
    saved, sec = c.run(c.h3_graph(text + STYLE, seed=seed, width=2048, height=1152,
                                  loras=[("h3_cinematic_v2.safetensors", 0.6)], prefix=f"ending_cards/{name}"),
                       out, f"{name}_s{seed}")
    shutil.copy(saved[0], os.path.join(dst, name + ".png"))
    print(name, sec, flush=True)
c.free()
