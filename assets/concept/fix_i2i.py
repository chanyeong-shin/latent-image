"""Target frames for the scenes that failed the 2026-11-24 audit (user: reproduce the COMPOSITION, do not feed the
failed capture itself). Input = the albedo composition guide of the same camera (flat material colours, no lighting),
so the layout carries over but the broken lighting does not. Several prompt approaches per scene:
  plan  - the plan document's own wording for the moment (기획_마스터)
  read  - readability first: what the player must see and tell apart, how light should reveal it
  film  - cinematographer language: key / fill / rim, motivated practicals, falloff, contrast ratio
  mood  - the act's colour and atmosphere pushed, same layout
Outputs assets/concept/fix_2026-11-24/<scene>/<approach>_s<seed>.png and a sheet with the guide + capture.

usage: python assets/concept/fix_i2i.py <3d folder> scenes.json [scene ...] [--seeds 2] [--out folder]
scenes.json: {scene: {"guide": path, "capture": path, "plan": "...", "read": "...", "film": "...", "mood": "..."}}
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
base = sys.argv[1]
spec = json.load(open(sys.argv[2], encoding="utf-8"))
args = sys.argv[3:]
seeds = int(args[args.index("--seeds") + 1]) if "--seeds" in args else 2
out_name = args[args.index("--out") + 1] if "--out" in args else "fix_2026-11-24"
wanted = [a for a in args if not a.startswith("--") and a not in (str(seeds), out_name)]
sys.path.insert(0, os.path.join(base, "runtime", "tools"))
import comfy_api as c  # noqa: E402

here = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(here, out_name)   # --out title_2026-11-24 for the title screen drafts
LEAD = ("Image 1 is a flat, unlit layout render (albedo only) of a frame from a first-person narrative mystery game. "
        "Keep EXACTLY its camera position, framing, perspective, room layout, object shapes and positions. Render it as a "
        "finished, lit, photoreal cinematic game frame. Remove all on-screen text, labels, dots and UI. ")
TAIL = (" Setting: a darkroom in the late mother's closed photo studio on the ground floor, lived in, not a ruin. "
        "Never show a face; no people unless stated. No text or watermarks.")
if "--art" in args:   # 2026-11-24 puzzle panel art: a flat layout guide becomes a close-up of the physical object
    LEAD = ("Image 1 is a flat colour layout guide. Keep EXACTLY the position, size and outline of every shape in it; "
            "each shape becomes the physical part described below, in the same place. Render a photoreal, straight-on, "
            "flat-lit close-up of a real object filling the whole frame, like a product photo shot square to the "
            "surface, soft warm even light from the front, no perspective tilt, no room, no hands. ")
    TAIL = (" Worn, used, 1980s-90s darkroom equipment. Absolutely no letters, words or numbers anywhere unless "
            "stated; no logos, no watermarks, no UI.")
if "--free" in args:   # 2026-11-24 title references: the frame is the photograph's content, the prompt says what it becomes
    LEAD = ("Image 1 is a frame from a first-person mystery game: a darkroom in a closed photo studio at night. Use it "
            "as the content of the photograph described below, keeping its composition and objects. ")
    TAIL = (" Real analog photography, physically plausible, no digital overlays, no logos, no watermarks.")
if "--ui" in args:   # 2026-11-24 UI drafts: keep the scene, redesign the on-screen interface itself
    LEAD = ("Image 1 is a screenshot of a first-person narrative mystery game with its current, plain user interface. "
            "Keep the same camera, scene and lighting behind the interface. Redesign ONLY the on-screen interface as a "
            "polished, professional game UI mockup, at the same place on screen and for the same purpose. ")
    TAIL = (" Visual language of the whole game: analog photography and a darkroom (film strips, contact sheets, "
            "photo paper, grease-pencil marks, stamped metal plates, orange date imprint), muted and restrained, "
            "high legibility, generous spacing. Any text is short Korean or simple numerals; no logos, no watermarks.")


def sheet(scene, d, files):
    font = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 22)
    tiles = [(spec[scene]["capture"], "capture (failed)"), (spec[scene]["guide"], "layout guide")] + [(f, os.path.basename(f)) for f in files]
    W, H = 512, 288
    cols = 3
    rows = (len(tiles) + cols - 1) // cols
    im = Image.new("RGB", (cols * (W + 10) + 10, rows * (H + 36) + 10), (18, 18, 18))
    dr = ImageDraw.Draw(im)
    for i, (p, label) in enumerate(tiles):
        x, y = 10 + (i % cols) * (W + 10), 10 + (i // cols) * (H + 36)
        if os.path.exists(p):
            im.paste(Image.open(p).convert("RGB").resize((W, H)), (x, y + 30))
        dr.text((x, y + 2), label, fill=(255, 210, 120), font=font)
    im.save(os.path.join(d, "_sheet.jpg"), quality=85)


for scene, s in spec.items():
    if wanted and scene not in wanted:
        continue
    d = os.path.join(OUT, scene)
    os.makedirs(d, exist_ok=True)
    ref = c.upload(s["guide"])
    gw, gh = Image.open(s["guide"]).size
    w = 1920
    h = int(round(w * gh / gw / 16)) * 16
    made = []
    for ap in ("plan", "read", "film", "mood"):
        if ap not in s:
            continue
        for sd in range(1, seeds + 1):
            g = c.h3_graph(LEAD + s[ap] + TAIL, seed=700 + sd, width=w, height=h, ref_images=[ref], prefix=f"{out_name}/{scene}_{ap}")
            files, sec = c.run(g, d, f"{ap}_s{sd}")
            made += files
            print(scene, ap, sd, f"{sec}s", flush=True)
    sheet(scene, d, made)
c.free()
