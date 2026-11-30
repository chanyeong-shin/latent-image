"""Cinematic stills of the room, third approach (2026-11-22).
darkroom_cine2 traced the layout (grey renders, then line drawings): the layout held but the frames stayed evenly
lit room tours, and listing every object put objects outside their zone. Like darkroom_puzzles (which reads as
film), each shot here is written as a film shot that shows only one or two zones of docs/기획/기획_마스터.md 2장, so the
room cannot contradict itself, with one motivated light per act from 6장.

usage: python darkroom_cine3.py <3d folder> [name-filter ...] [--seed N]
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 131
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

W, H = 2048, 864
CINE = [("h3_cinematic_v2.safetensors", 0.85)]
FILM = (
    "A frame from a slow-burn Korean psychological thriller film. Cinematography: 2.39:1 anamorphic, shot on 35mm, "
    "low-key lighting from one motivated practical source, high contrast with deep crushed blacks and negative "
    "fill, a thin rim light separating shapes from the dark, light haze catching the beam, foreground, middle "
    "ground and background in separate layers, film grain, halation, a restrained colour grade. "
)
SET = ("Inside the back darkroom of a closed neighbourhood photo studio on the ground floor of an old Korean "
       "shop-house; faded pale grey walls, black-and-white checker linoleum; lived in, not a ruin. ")
END = (" Nobody in the frame: no person, no face, no body, no silhouette of a person. No text, captions or "
       "watermarks; any writing is small and illegible.")

SHOTS = {
    "R1_worms_eye_chair": "Worm's-eye shot, 18mm, camera on the floor behind an old plain wooden chair that looms "
        "over the frame; above it a bare bulb hangs dark on its cord; beyond, a heavy grey steel door with a keypad "
        "and a black blackout curtain. Light: act 1, a single red safelight off-frame left (#D92B2B) carving a red "
        "rim along the chair's back and legs, the ceiling and corners black.",
    "R2_top_down_chair": "Straight-down overhead shot, 24mm: a lone old wooden chair in the middle of a black-and-"
        "white checker floor inside a tight hard circle of light, its shadow pooled under it; at the frame edges "
        "the dark corner of a stainless sink and of a wooden desk. Light: act 3, only the bare bulb directly above "
        "(#FFF4E0), everything outside the circle falls to black.",
    "R3_telephoto_door": "Telephoto shot, 135mm, compressed and shallow: a heavy grey steel door without glass fills "
        "the frame, a small black timer-lock box bolted on it, a numeric keypad glowing green beside it, a small "
        "red 'in use' lamp above; the edge of a black curtain soft in the foreground. Light: opening, near darkness, "
        "only the green and red glows rake the scratched steel.",
    "R4_dutch_private_corner": "Dutch angle, frame tilted about 12 degrees, 28mm: a private corner: a worn armchair "
        "with a blanket, a folding camp cot with a sleeping bag, a low shelf kept like a shrine with a framed "
        "school photo and a burnt-down candle, a mirror on the wall covered with black cloth and silver tape. Light: "
        "act 3 opening, a dim dark-green safelight (#1E5B3A), sickly and unreal, deep green-black shadows.",
    "R5_through_enlarger": "Foreground framing, 35mm: the chrome column and lamp head of a photographic enlarger "
        "very close and out of focus fill the left third; through the gap, across the room, a wall of pinned black-"
        "and-white surveillance photos with a street map and red string above a small wooden desk with a cassette "
        "recorder, a lone wooden chair in the middle ground. Light: act 2, warm amber safelight (#E88A24) glinting on "
        "the chrome, the far wall half lit, the rest dark.",
    "R6_silhouette_door": "Low-angle backlit silhouette, 32mm: a heavy steel door stands a hand's width open and cold "
        "teal dawn light (#6BA8B8) pours through the gap into the haze, raking across the checker floor; an old "
        "wooden chair and two drying lines with hanging prints stand black against the beam. Light: act 4 ending, "
        "the door gap is the only source.",
    "R7_high_angle_safe": "High angle from a ceiling corner, 24mm, looking down on the mother's old studio corner: a "
        "wooden large-format camera with bellows on a wooden tripod, a white umbrella studio light, a tall rolled "
        "painted-cloud backdrop, a grey steel flat-file cabinet wrapped in a chain, and on a wooden crate with "
        "pasted paper notices a small old black dial safe, the focus. Light: act 4, a warm bare bulb (#FFF4E0) from "
        "the right against cold teal (#6BA8B8) shadows.",
    "R8_symmetry_drying_lines": "Centred one-point perspective, 40mm: two drying lines with black-and-white prints "
        "and film strips on wooden clothespins recede in perfect symmetry toward a heavy steel door at the end of "
        "the room, a bare bulb on the centre line. Light: act 1, red safelight (#D92B2B) from both sides, the "
        "prints backlit and translucent, the door in shadow with its small red 'in use' lamp.",
}

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "darkroom_cine3")
os.makedirs(out, exist_ok=True)
log = []
for name, shot in SHOTS.items():
    if wanted and not any(w in name for w in wanted):
        continue
    prompt = FILM + shot + " " + SET + END
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, loras=CINE, prefix=f"darkroom_cine3/{name}"),
                       out, f"{name}_s{seed}")
    log.append({"name": name, "seed": seed, "sec": sec, "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("name", "sec")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
