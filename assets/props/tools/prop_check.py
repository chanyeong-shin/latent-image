"""Render every finished prop and build check sheets.

usage: python prop_check.py <props root> [ID ...]
For each <root>/<ID>/<ID>.glb: renders into <ID>/render/, then <ID>/check.jpg
(row 1: framed source views front/sideR/back/sideL, row 2: the matching flat renders, plus the beauty render).
Run with the ComfyUI python (PIL); Blender runs through the unimate venv.
"""
import os
import shutil
import subprocess
import tempfile
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
here = os.path.dirname(os.path.abspath(__file__))
root = sys.argv[1]
wanted = sys.argv[2:]
blender_py = os.path.normpath(os.path.join(here, "..", "..", "..", "data", "extensions", "unimate-local", "venv", "Scripts", "python.exe"))
font = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 26)
T = 384


def tile(path, bg=(0, 0, 0)):
    im = Image.open(path).convert("RGBA")
    base = Image.new("RGBA", im.size, bg + (255,))
    base.alpha_composite(im)
    return base.convert("RGB").resize((T, T), Image.LANCZOS)


for oid in sorted(os.listdir(root)):
    d = os.path.join(root, oid)
    glb = os.path.join(d, f"{oid}.glb")
    if (wanted and oid not in wanted) or not os.path.isfile(glb):
        continue
    rd = os.path.join(d, "render")
    os.makedirs(rd, exist_ok=True)
    # Blender reads the GLB through a relative path and writes into an ASCII temp folder (Korean path safety).
    # Blender often crashes on exit after finishing, so success is judged by the files, not the exit code.
    tmp = tempfile.mkdtemp(prefix="propr_")
    r = subprocess.run([blender_py, os.path.join(here, "render_prop.py"), f"{oid}.glb", os.path.join(tmp, oid)],
                       cwd=d, capture_output=True, text=True, errors="replace")
    for f in os.listdir(tmp):
        shutil.move(os.path.join(tmp, f), os.path.join(rd, f))
    shutil.rmtree(tmp, ignore_errors=True)
    if not os.path.exists(os.path.join(rd, f"{oid}_beauty.png")):
        print("render failed", oid, r.stdout[-800:], r.stderr[-800:], flush=True)
        continue
    sheet = Image.new("RGB", (T * 5, T * 2 + 40), (24, 24, 24))
    dr = ImageDraw.Draw(sheet)
    dr.text((8, 6), oid, fill=(255, 220, 90), font=font)
    for i, (src, ren) in enumerate((("front", "front"), ("sideR", "left"), ("back", "back"), ("sideL", "right"))):
        sheet.paste(tile(os.path.join(d, f"view_{src}.png")), (i * T, 40))
        sheet.paste(tile(os.path.join(rd, f"{oid}_{ren}.png")), (i * T, 40 + T))
    beauty = Image.open(os.path.join(rd, f"{oid}_beauty.png")).convert("RGB").resize((T, T), Image.LANCZOS)
    sheet.paste(beauty, (4 * T, 40 + T // 2))
    sheet.save(os.path.join(d, "check.jpg"), quality=88)
    print("checked", oid, flush=True)
