"""Layout guides for the generated puzzle panel art (2026-11-24, user: "생성 이미지로 패널").
Each guide is a flat drawing: every shape stands where a control of the panel will be hit-tested in Unity, so the
i2i art keeps the controls where the code expects them. The same normalized rects go into MiniPuzzles (PanelArt).
Writes assets/concept/panel_art_2026-11-24/_guides/<name>.png and layout.json.
usage: python assets/concept/panel_art_guides.py
"""
import json
import os

from PIL import Image, ImageDraw

here = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(here, "panel_art_2026-11-24", "_guides")
os.makedirs(OUT, exist_ok=True)

BG_WOOD = (92, 70, 52)
METAL = (58, 58, 60)
BRASS = (170, 135, 70)
GLASS = (150, 160, 150)
PAPER = (226, 218, 198)
CORK = (150, 112, 72)
AMBER = (150, 80, 25)
DARK = (25, 25, 27)

# name: (size, background, [(id, kind, (x0, y0, x1, y1), colour)])   rects as fractions of the image
L = {
    "rewind": ((1024, 1024), METAL, [
        ("counter", "rect", (0.12, 0.10, 0.40, 0.26), DARK),        # frame counter window
        ("release", "ellipse", (0.62, 0.10, 0.82, 0.30), (160, 160, 165)),   # rewind release button
        ("crank", "ellipse", (0.22, 0.38, 0.78, 0.94), (110, 110, 115)),     # the rewind knob, crank folds out
    ]),
    "pinhole": ((1024, 1024), BG_WOOD, [
        ("glass", "rect", (0.16, 0.10, 0.84, 0.70), GLASS),          # ground glass screen
        ("left", "ellipse", (0.12, 0.76, 0.34, 0.96), BRASS),        # brass knob, turn left
        ("right", "ellipse", (0.66, 0.76, 0.88, 0.96), BRASS),       # brass knob, turn right
    ]),
    "enlarger": ((1024, 1024), (40, 40, 42), [
        ("easel", "rect", (0.10, 0.05, 0.90, 0.47), PAPER),          # the projected print on the easel
        ("fstops", "rect", (0.06, 0.54, 0.94, 0.70), METAL),         # lens barrel, aperture ring with f-stops
        ("focus", "rect", (0.06, 0.78, 0.94, 0.92), (80, 80, 84)),   # the focus knob rail
    ]),
    "tape": ((1024, 1024), (70, 66, 62), [
        ("window", "rect", (0.12, 0.08, 0.88, 0.46), DARK),          # cassette window, two reels
        ("speed", "rect", (0.10, 0.54, 0.90, 0.68), METAL),          # three-position speed switch
        ("play", "rect", (0.32, 0.76, 0.68, 0.92), (200, 200, 195)), # piano key PLAY
    ]),
    "mix": ((1536, 1024), BG_WOOD, [
        ("bottle0", "rect", (0.04, 0.12, 0.16, 0.62), AMBER),        # developer
        ("bottle1", "rect", (0.18, 0.12, 0.30, 0.62), AMBER),        # stop bath
        ("bottle2", "rect", (0.32, 0.12, 0.44, 0.62), AMBER),        # fixer
        ("bottle3", "rect", (0.46, 0.22, 0.56, 0.62), (120, 150, 170)),  # water
        ("cylinder", "rect", (0.70, 0.04, 0.82, 0.90), GLASS),       # graduated cylinder
        ("controls", "rect", (0.04, 0.70, 0.62, 0.95), PAPER),       # a work card with stock / water marks
    ]),
    "board1": ((1536, 1024), CORK, [
        ("photos", "rect", (0.03, 0.06, 0.52, 0.86), CORK),          # area where six prints are pinned
        ("card", "rect", (0.56, 0.04, 0.97, 0.96), PAPER),           # the timetable card with four slots
    ]),
    "board2": ((1536, 1024), CORK, [
        ("cards", "rect", (0.03, 0.06, 0.97, 0.46), CORK),           # seven cards pinned in a row
        ("string", "rect", (0.03, 0.62, 0.97, 0.66), (170, 30, 30)), # red string timeline
        ("slots", "rect", (0.03, 0.54, 0.97, 0.94), (120, 90, 60)),  # seven empty slots along the string
    ]),
}

layout = {}
for name, (size, bg, shapes) in L.items():
    im = Image.new("RGB", size, bg)
    d = ImageDraw.Draw(im)
    w, h = size
    for sid, kind, (x0, y0, x1, y1), col in shapes:
        box = (x0 * w, y0 * h, x1 * w, y1 * h)
        (d.ellipse if kind == "ellipse" else d.rectangle)(box, fill=col)
    if name == "mix":   # the cylinder's marks
        for i in range(1, 20):
            y = (0.90 - 0.86 * i / 20) * h
            d.line((0.70 * w, y, (0.70 + (0.05 if i % 5 == 0 else 0.03)) * w, y), fill=(60, 60, 60), width=3)
    if name == "board1":
        for k in range(6):   # six photo spots
            x0 = 0.05 + (k % 3) * 0.155; y0 = 0.10 + (k // 3) * 0.38
            d.rectangle((x0 * w, y0 * h, (x0 + 0.14) * w, (y0 + 0.3) * h), fill=(235, 230, 220))
        for s in range(4):   # four slots on the card
            y0 = 0.10 + s * 0.215
            d.rectangle((0.80 * w, y0 * h, 0.94 * w, (y0 + 0.17) * h), fill=(200, 190, 170))
            d.line((0.60 * w, (y0 + 0.085) * h, 0.77 * w, (y0 + 0.085) * h), fill=(60, 50, 40), width=6)
    if name == "board2":
        for k in range(7):
            x0 = 0.035 + k * 0.135
            d.rectangle((x0 * w, 0.08 * h, (x0 + 0.12) * w, 0.40 * h), fill=(235, 230, 220))
            d.rectangle((x0 * w, 0.70 * h, (x0 + 0.12) * w, 0.92 * h), fill=(110, 82, 55))
    im.save(os.path.join(OUT, name + ".png"))
    layout[name] = {"size": size, "shapes": {sid: [x0, y0, x1, y1] for sid, _, (x0, y0, x1, y1), _ in shapes}}
json.dump(layout, open(os.path.join(OUT, "layout.json"), "w"), indent=1)
print("guides:", ", ".join(L))
