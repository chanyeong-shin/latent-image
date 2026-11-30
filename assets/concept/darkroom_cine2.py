"""Cinematic stills of the room (2026-11-22): several angles and film techniques on the SAME room.
Structure: assets/props/assemble_room.py --massing --only cine (layout boxes, real size, cinematic cameras, 2.39:1) ->
assets/concept/darkroom_cine2/structure/. Each render is the H3 reference and is repainted as a film frame.
Room look and light colours follow docs/기획/기획_마스터.md (2장 zones, 6장 light); the room look matches darkroom_acts.py.

usage: python darkroom_cine2.py <3d folder> [name-filter ...] [--seed N]
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 101
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

W, H = 2048, 864
here = os.path.dirname(os.path.abspath(__file__))
# Line drawings of the layout (Workbench render -> edges): the lit grey renders made the model copy their flat,
# even light. Lines give only the layout, so the light can be designed.
STRUCT = os.path.join(here, "darkroom_cine2", "structure_lines")
CINE = [("h3_cinematic_v2.safetensors", 0.6)]

EDIT = (
    "Image 1 is a black-and-white line drawing of a room layout seen through a film camera: wall corners, a door, a "
    "curtain, drying lines, a bulb, and outlined boxes for every piece of furniture and prop at its true size and "
    "place. Paint the finished film frame on exactly these lines: same camera, perspective, room size and "
    "placement; each outlined box becomes the real object named for that place. No extra doors or windows. "
)
FILM = (
    "Cinematography: a frame from a slow-burn Korean psychological thriller, 2.39:1 anamorphic, 35mm film. "
    "Low-key lighting from the one motivated practical source named below; high contrast with crushed blacks and "
    "negative fill; most of the frame sits in shadow and the light falls only where it is aimed; a thin rim light "
    "separates shapes from the dark; haze in the air shows the beam; warm and cold light against each other; "
    "foreground, middle ground and background in separate layers; film grain, halation, a restrained grade. "
)
# First try listed the whole room here and used the cinematic LoRA: every frame came out as the same frontal
# overview and the cameras were ignored (try1/). Now: short style facts only, what each camera sees, no LoRA.
CONTEXT = (
    "Background facts: the back darkroom-workroom of the late mother's closed photo studio in an old Korean "
    "shop-house; lived in, not a ruin; faded pale grey walls, matte black around the enlarger corner, pale ceiling "
    "with one leak stain, black-and-white checker linoleum. "
)
# Without the room list the boxes were traced too literally and stayed grey: say what every box becomes.
FINISH = (
    " Every outlined box must be painted as the real finished object with real materials and wear: the small dark "
    "wooden desk with drawers and a cassette recorder, tapes and a camera on it, brown cardboard boxes, the "
    "stainless-steel sink counter with trays, tongs and brown bottles, the wooden bench and chrome enlarger, the "
    "worn fabric armchair, the camp cot with an olive canvas bed, the wooden crate with paper notices and a small "
    "black dial safe, the grey steel flat-file cabinet with a chain, the tall rolled cloud-painted backdrop and the "
    "umbrella studio light. The planning wall is covered edge to edge with real black-and-white surveillance "
    "photographs of one man, a street map with red string and hand-written notes, never blank cards; the drying "
    "lines carry real prints and film strips."
)
END = " No person, no hands, no text, captions or watermarks."

SHOTS = {
    "cine1_worms_eye_chair": "Technique: worm's-eye view from the floor. The old wooden chair fills the centre "
        "foreground seen from below, legs and seat underside large; beyond it the grey steel door with keypad on the "
        "far wall, the tall enlarger and the sink on the left, the planning wall high on the right, the ceiling and "
        "drying lines above. Light: act 1, only the red safelight (#D92B2B), red rim light on the chair, deep shadow.",
    "cine2_top_down_chair": "Technique: overhead shot looking straight down from the ceiling. The lone wooden chair "
        "small in the centre in a tight circle of light, the bare bulb glowing at the top, the long sink counter "
        "running diagonally along the left, the desk and boxes at the upper right, a drying line cutting "
        "diagonally across. Light: act 3, only the bare bulb (#FFF4E0), hard pool, black edges.",
    "cine3_long_lens_door": "Technique: telephoto close framing, compressed and shallow focus. The grey steel door "
        "fills the centre of the frame with its keypad and handle sharp, the black blackout curtain at the left, "
        "a sliver of the planning wall at the right edge, the corner of the desk and boxes blurred in the lower "
        "right foreground. Light: opening, darkness; only the green keypad digits and the red 'in use' lamp glow.",
    "cine4_dutch_private_corner": "Technique: Dutch angle, the whole frame tilted. The planning wall and the small "
        "sealed window on the left, the worn armchair in the centre, the camp cot low behind it, the tall rolled "
        "backdrop and studio light at the right, the shelf with framed photos in the corner. Light: dim dark green "
        "(#1E5B3A), uneasy.",
    "cine5_through_enlarger": "Technique: foreground framing. The chrome column and head of the enlarger, very "
        "close and out of focus, fill the right third; through the rest of the frame the planning wall and sealed "
        "window on the left wall and the wooden chair and the desk in the middle of the room. Light: act 2, amber "
        "safelight (#E88A24), honey highlights on chrome.",
    "cine6_silhouette_door": "Technique: low-angle backlit silhouette. The steel door in the centre stands slightly "
        "open and cold teal dawn light (#6BA8B8) pours through the gap into haze; the wooden chair in the centre "
        "foreground and the drying lines are black silhouettes; the curtain at the left of the door, the planning "
        "wall at the right. Light: act 4 ending.",
    "cine7_high_diagonal_safe": "Technique: high angle from a ceiling corner looking diagonally down across the "
        "room. The planning wall edge close on the left; in the middle distance the mother's studio corner: rolled "
        "backdrop, umbrella studio light, large-format camera, the chained flat-file cabinet and the small black safe "
        "on a crate; the long sink counter along the right; the chair in the lower centre. Light: act 4, warm bare "
        "bulb against cold teal shadows.",
    "cine8_symmetry_door": "Technique: centred one-point perspective, symmetrical. The steel door small at the far "
        "end on the centre line, the curtain beside it, the bare bulb and the drying lines on the centre line, the "
        "planning wall on the right wall, a tall dark studio light silhouette at the near left, boxes and the desk "
        "at the near right. Light: act 1 red safelight (#D92B2B) and the red 'in use' lamp, crushed blacks.",
}

out = os.path.join(here, "darkroom_cine2")
os.makedirs(out, exist_ok=True)
log = []
for name, shot in SHOTS.items():
    if wanted and not any(w in name for w in wanted):
        continue
    ref = c.upload(os.path.join(STRUCT, f"view_{name}_lit.png"))
    prompt = EDIT + FILM + shot + " " + CONTEXT + FINISH + END
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, ref_images=[ref], loras=CINE,
                                  prefix=f"darkroom_cine2/{name}"), out, f"{name}_s{seed}")
    log.append({"name": name, "seed": seed, "size": [W, H], "ref": f"structure/view_{name}_lit.png", "sec": sec,
                "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("name", "sec", "file")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
