"""Lighting / staging concepts (2026-11-22), free of the layout: only to find beautiful light for the darkroom.
The chosen ones are then rebuilt as real lights in the Blender room (assets/props/assemble_room.py), not copied as pictures.
Includes red-safelight printing moments (user request).

usage: python darkroom_light.py <3d folder> [name-filter ...] [--seed N]
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
args = sys.argv[2:]
seed = int(args[args.index("--seed") + 1]) if "--seed" in args else 401
wanted = [a for a in args if not a.startswith("--") and a != str(seed)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c

W, H = 2048, 864
CINE = [("h3_cinematic_v2.safetensors", 0.85)]
FILM = ("A frame from an award-winning slow-burn Korean psychological thriller, masterful cinematography, 2.39:1 "
        "anamorphic, 35mm film grain, halation. ")
SET = ("Inside the darkroom-workroom of a closed old neighbourhood photo studio: a long stainless sink with developing "
       "trays, brown chemical bottles, a column enlarger on a wooden bench, black-and-white prints on drying lines, "
       "pale grey walls, black-and-white checker floor, an old wooden chair. ")
END = " Nobody in the frame. No text, captions or watermarks."

LOOKS = {
    "L01_red_print_surfacing": "Red safelight printing: from just above a developing tray, a black-and-white print "
        "surfacing in the developer under a single deep red safelight (#D92B2B); the red reflects in rippling liquid, "
        "the room behind dissolves into black-red darkness with faint shapes of hanging prints.",
    "L02_red_room_haze": "The whole room lit only by one red safelight high on the wall, thick haze turning the light "
        "into a visible red cone, the chair and drying lines as black silhouettes, crushed blacks, deep crimson glow.",
    "L03_red_drying_backlit": "Red backlight through a row of wet prints on a drying line: the prints glow translucent "
        "red with dark images inside them, drops of water falling and catching the light, black background.",
    "L04_enlarger_beam": "The enlarger is the only light: a hard cold white cone falls through dust onto the easel, a "
        "projected negative glowing; spill lights the underside of the enlarger head; everything else pure black.",
    "L05_amber_nostalgia": "Warm amber safelight (#E88A24) like candlelight, soft and sad, honey light pooling on a "
        "shelf of framed family photos and the old studio camera, long soft shadows, deep brown blacks.",
    "L06_green_dissociation": "A dim sickly dark-green light (#1E5B3A) from a filter, the room looking underwater and "
        "unreal, soft green fog, the chair floating in a pale green pool, edges lost in black.",
    "L07_bulb_interrogation": "A single bare bulb hanging over an empty wooden chair, hard warm-white top light "
        "(#FFF4E0) in a tight circle, the chair's shadow pooled under it, swinging cord shadow on the floor, the rest "
        "of the room black.",
    "L08_dawn_door_teal": "Cold teal dawn light (#6BA8B8) slicing through the gap of a heavy steel door into the haze, "
        "a long blade of light across the checker floor reaching the chair, the warm bulb dying behind, teal against "
        "amber.",
    "L09_red_and_white_split": "Split lighting: the left half of the room in deep red safelight, the right half cut "
        "by the cold white rectangle of the enlarger's projection on the wall, a hard boundary between the two colours "
        "through the haze.",
    "L10_timer_glow_dark": "Near-total darkness: only the luminous green hands of a darkroom timer and tiny green keypad "
        "digits glow; their faint light outlines the rim of a tray and the edge of the chair; deep black everywhere.",
    "L11_light_leak_strips": "Thin bright lines of daylight leaking around a window sealed with black cloth and tape, "
        "streaking through dust in the dark room onto hanging film strips, everything else black and red.",
    "L12_red_hands_tongs": "Close and intimate: red safelight on a stainless counter, bamboo tongs lifting a dripping "
        "print, red highlights on wet surfaces, a contact sheet beside the tray, falloff to black within a metre.",
}

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "darkroom_light")
os.makedirs(out, exist_ok=True)
log = []
for name, look in LOOKS.items():
    if wanted and not any(w in name for w in wanted):
        continue
    prompt = FILM + look + " " + SET + END
    saved, sec = c.run(c.h3_graph(prompt, seed=seed, width=W, height=H, loras=CINE, prefix=f"darkroom_light/{name}"),
                       out, f"{name}_s{seed}")
    log.append({"name": name, "seed": seed, "sec": sec, "file": os.path.basename(saved[0]), "prompt": prompt})
    print(json.dumps({k: log[-1][k] for k in ("name", "sec")}, ensure_ascii=False), flush=True)
c.free()
path = os.path.join(out, "prompts.json")
prev = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
json.dump(prev + log, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
