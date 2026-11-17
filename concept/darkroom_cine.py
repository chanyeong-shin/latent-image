"""Darkroom concept, round 3: stronger lighting contrast and a film look.

Why the earlier round looked alike: the set bible named every lamp (safelight, bulb, window leak, keypad glow) in
every prompt, so each scheme was mixed back toward the same safelight look, and deep focus at 9.5 MP read like a
sharp still photograph. Here the lighting leads the prompt, the set names fixtures only as objects (on/off is
decided by the lighting block), the lens is shallow with haze and foreground blur, and an H3 cinematic LoRA can be
switched on.

usage: python darkroom_cine.py <3d folder> [name-filter ...] [--seed N] [--lora 0.85] [--both]
  --both  render every job with and without the LoRA (for comparison)
"""
import json
import os
import sys

W, H = 3136, 1344  # 2.33:1, about 4.2 MP: closer to what a video-frame LoRA was trained on
LORA = "h3_cinematic_v2.safetensors"

# Layout only. Lamps are named as fixtures; whether they are lit is said by the lighting block.
SET = (
    "The place is the back darkroom of a long-closed photo studio in a derelict building, secretly used as a "
    "young man's hideout: matte black walls peeling to grey concrete, stained checker linoleum floor. Left wall: a "
    "steel sink counter with developing trays and brown chemical bottles, with a darkroom safelight fixture above "
    "it. Far wall: a heavy light-tight steel door with a numeric keypad. Right wall: a planning wall of "
    "surveillance photographs, a street map and a calendar linked by red string, above a small desk with a "
    "cassette recorder; a window there is sealed with black cloth and tape. Two drying lines cross the room at "
    "head height, hung with curling black-and-white prints and film strips. In the centre an old wooden chair "
    "faces the door, with a bare bulb on a long cord above it. "
)
FILM = (
    "Shot on 35mm motion picture film with an anamorphic lens: shallow depth of field, oval bokeh, horizontal lens "
    "flare streaks from bright sources, soft halation, visible film grain, light haze in the air catching the "
    "light, crushed but rich blacks, a strong cinematic colour grade. A frame from a slow-burn psychological "
    "thriller, moody and claustrophobic. No text, captions or watermarks."
)
FRAME = (
    "Camera: low and close behind the out-of-focus top rail of a drying line, from the near right corner, "
    "35mm anamorphic lens at eye level, focus on the wooden chair in the middle of the room, the far door soft. "
)

# Each scheme states what is ON, what is OFF, the colour of the shadows and the grade, so they cannot blend.
LIGHT = {
    "C1_red_safelight": (
        "Lighting: only the darkroom safelight is on. The whole frame is lit in deep saturated crimson red from "
        "one small source high on the left wall, falling off into pure black; the bulb is off, the window is "
        "fully dark, there is no white, blue or warm light at all. Red rim light on the chair and the hanging "
        "prints, red glints on wet trays. Monochrome red-and-black grade. "
    ),
    "C2_bare_bulb": (
        "Lighting: only the bare bulb above the chair is on, hard warm-white top light, like an interrogation "
        "scene. A tight hot circle of light on the chair and the floor, everything beyond two metres drops into "
        "black; the safelight is off and the window is dark. Deep eye-socket shadows, hard cord shadow on the "
        "floor. Warm amber-and-black grade with high contrast. "
    ),
    "C3_dawn_blades": (
        "Lighting: every lamp is off. Cold early-morning daylight cuts in through rips in the black window cloth "
        "as three sharp volumetric blue beams through thick haze, slashing across the hanging prints and landing "
        "on the chair; the rest of the room is dim blue darkness. Desaturated cold steel-blue and teal grade, "
        "melancholic. "
    ),
    "C4_flashlight": (
        "Lighting: total darkness; the only light is a single handheld flashlight beam coming from behind the "
        "camera, a hard white cone visible in heavy dust, a bright oval hotspot on the chair, black everywhere "
        "outside the beam except a tiny green glow of the keypad on the far door. Horror-film grade, cold and "
        "neutral. "
    ),
    "C5_enlarger": (
        "Lighting: only the photographic enlarger on the left counter is on, throwing a sharp cold white "
        "rectangle of light down onto its easel and a hard spill across the room, which carves the chair and "
        "the hanging prints out of darkness in silhouette and sidelight. Cold white against black, with a faint "
        "red ember of the safelight in the far corner. Noir grade. "
    ),
    "C6_red_vs_blue": (
        "Lighting: two opposing colours: the red safelight on the left wall and cold blue light leaking from the "
        "sealed window on the right wall, meeting on the chair in the middle so its left side is red and its "
        "right side is blue, with deep shadow between them; the bulb is off. Neo-noir red-and-blue grade. "
    ),
}

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    base = sys.argv[1]
    args = sys.argv[2:]
    opt = lambda k, d: type(d)(args[args.index(k) + 1]) if k in args else d
    seed, lora_w = opt("--seed", 31), opt("--lora", 0.85)
    both = "--both" in args
    flag_vals = {args[i + 1] for i, a in enumerate(args[:-1]) if a in ("--seed", "--lora")}
    wanted = [a for a in args if not a.startswith("--") and a not in flag_vals]
    sys.path.insert(0, os.path.join(base, "runtime", "tools"))
    import comfy_api as c

    jobs = {k: v + FRAME + SET + FILM for k, v in LIGHT.items()}
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "darkroom_cine")
    os.makedirs(out, exist_ok=True)
    log = []
    variants = [0.0, lora_w] if both else [lora_w]
    for name, prompt in jobs.items():
        if wanted and not any(w in name for w in wanted):
            continue
        for w in variants:
            tag = f"{name}_lora{int(round(w * 100)):03d}"
            loras = [(LORA, w)] if w > 0 else []
            saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, prefix=f"darkroom_cine/{tag}", loras=loras),
                               out, f"{tag}_s{seed}")
            log.append({"name": tag, "seed": seed, "size": [W, H], "lora": [LORA, w] if w else None, "sec": sec,
                        "file": os.path.basename(saved[0]), "prompt": prompt})
            print(json.dumps({k: log[-1][k] for k in ("name", "seed", "sec", "file")}, ensure_ascii=False), flush=True)
    c.free()
    path = os.path.join(out, "prompts.json")
    prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
    json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
