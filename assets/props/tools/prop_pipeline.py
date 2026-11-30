"""Props: text -> front reference (H3) -> back/side views (H3 edit with the front as reference) -> background
removal (BiRefNet) -> common-scale framing -> Pixal3D multi-view + source paint -> GLB, all through ComfyUI.

usage: python prop_pipeline.py <objects.py> <out root> [ID ...] [--seed N] [--force STEP]
  objects.py defines OBJECTS = [{"id", "name", "desc", "faces"?, "seed"?}, ...]
  Each object goes to <out root>/<ID>/ and every finished step is skipped on re-run (resumable).
  STEP: views | cut | frame | mesh   (re-do that step and everything after it)
"""
import importlib.util
import json
import os
import sys
import time
import traceback

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comfy_api as c  # noqa: E402
from PIL import Image  # noqa: E402

SHEET = (
    "Orthographic turnaround reference sheet for 3D modelling of one object, four views of the very same object "
    "side by side in one row, evenly spaced with wide empty gaps between them, all at exactly the same scale, same "
    "camera height and resting on the same ground line, no perspective. {desc} "
    "These are strict elevation drawings like an engineering blueprint rendered photorealistically: the camera "
    "is exactly level with the middle height of the object and never looks down, so every horizontal top "
    "surface is seen exactly edge-on as a thin line and is not visible. "
    "From left to right: view 1, front elevation, the front of the object facing the camera squarely; view 2, "
    "side elevation, a pure profile where only the narrow side is visible and the front points to the left edge "
    "of the image; view 3, back elevation, the back facing the camera squarely; view 4, the other side "
    "elevation, a pure profile with the front pointing to the right edge of the image. No three-quarter views. "
    "Identical shape, materials, colours and wear in all four views. "
    "Plain flat light-grey seamless background, soft even shadowless studio light, true colours, sharp focus, "
    "realistic worn materials. No labels, no text, no arrows, no people, no other objects."
)
ORDER = ["front", "sideR", "back", "sideL"]
# ComfyUI Pixal3D roles: "left" is the camera at azimuth 90 on +x, i.e. the side at the right edge of the front.
ROLE = {"front": "front", "back": "back", "sideR": "left", "sideL": "right"}
STEPS = ["views", "cut", "frame", "mesh"]
SIZE = 1024
FILL = 0.9  # rig framing: the widest view spans about 1/1.1 of the frame  # largest extent of the object relative to the square frame


def bg_graph(name, prefix):
    return {
        "img": {"class_type": "LoadImage", "inputs": {"image": name}},
        "bgm": {"class_type": "LoadBackgroundRemovalModel", "inputs": {"bg_removal_name": "birefnet.safetensors"}},
        "rm": {"class_type": "RemoveBackground", "inputs": {"bg_removal_model": ["bgm", 0], "image": ["img", 0]}},
        "inv": {"class_type": "InvertMask", "inputs": {"mask": ["rm", 0]}},
        "join": {"class_type": "JoinImageWithAlpha", "inputs": {"image": ["img", 0], "alpha": ["inv", 0]}},
        "save": {"class_type": "SaveImage", "inputs": {"images": ["join", 0], "filename_prefix": prefix}},
    }


def split_sheet(path, n=4):
    """Find the n objects in a cut-out turnaround sheet by alpha column runs; fall back to equal slices."""
    im = Image.open(path).convert("RGBA")
    a = im.split()[3].point(lambda v: 255 if v > 24 else 0)
    w, h = im.size
    px = a.load()
    filled = [any(px[x, y] for y in range(0, h, 2)) for x in range(w)]
    runs, x = [], 0
    while x < w:
        if filled[x]:
            x0 = x
            while x < w and filled[x]:
                x += 1
            runs.append([x0, x])
        x += 1
    merged = []
    for r in runs:  # close tiny gaps inside one object (between chair legs, say)
        if merged and r[0] - merged[-1][1] < w * 0.012:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    merged = [r for r in merged if r[1] - r[0] > w * 0.02]
    if len(merged) > n:
        merged = sorted(sorted(merged, key=lambda r: r[1] - r[0], reverse=True)[:n])
    if len(merged) != n:
        merged = [[i * w // n, (i + 1) * w // n] for i in range(n)]
    pad = int(w * 0.004)
    return [im.crop((max(0, x0 - pad), 0, min(w, x1 + pad), h)) for x0, x1 in merged]


def side_error(ims, W, D, H):
    """How far the two side cut-outs are from the expected D/H aspect (relative error, worst side).
    Without a size, compare against the narrower of front/back widths instead (sides should not be wider)."""
    def ratio(im):
        b = im.split()[3].point(lambda v: 255 if v > 24 else 0).getbbox()
        return (b[2] - b[0]) / max(1, b[3] - b[1]) if b else 99.0
    r = [ratio(im) for im in ims]
    if H:
        exp = D / H
        return round(max(abs(r[1] - exp), abs(r[3] - exp)) / max(exp, 0.15), 3)
    return 0.0


def frame_views(cut_paths, out_dir):
    """Scale every view by one factor (heights match: same object height in every orthographic view), centre it."""
    ims = {k: Image.open(p).convert("RGBA") for k, p in cut_paths.items()}
    boxes = {}
    for k, im in ims.items():
        a = im.split()[3].point(lambda v: 255 if v > 24 else 0)
        boxes[k] = a.getbbox()
        if boxes[k] is None:
            raise RuntimeError(f"empty cut-out: {k}")
    h_ref = sum(b[3] - b[1] for b in boxes.values()) / len(boxes)
    norm_w = max((b[2] - b[0]) * h_ref / (b[3] - b[1]) for b in boxes.values())
    target_h = SIZE * FILL * h_ref / max(h_ref, norm_w)
    out = {}
    for k, im in ims.items():
        b = boxes[k]
        crop = im.crop(b)
        s = target_h / (b[3] - b[1])
        crop = crop.resize((max(1, round(crop.width * s)), max(1, round(crop.height * s))), Image.LANCZOS)
        canvas = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        canvas.paste(crop, ((SIZE - crop.width) // 2, (SIZE - crop.height) // 2), crop)
        p = os.path.join(out_dir, f"view_{k}.png")
        canvas.save(p)
        out[k] = p
    return out


def process(obj, root, seed, force):
    oid = obj["id"]
    d = os.path.join(root, oid)
    os.makedirs(d, exist_ok=True)
    redo = set(STEPS[STEPS.index(force):]) if force else set()
    t0 = time.time()
    seed = obj.get("seed", seed)
    log = {"id": oid, "name": obj["name"], "seed": seed}

    # 1+2. turnaround sheet -> background removal -> four cut-outs, checked against the real size (W, D, H cm):
    # a true side view is about D/H wide; a 3/4 view comes out much wider. Retry with new seeds, then fall back
    # to front+back only (Pixal3D takes any subset of views).
    cut = {k: os.path.join(d, f"cut_{k}.png") for k in ORDER}
    meta_path = os.path.join(d, "views.json")
    if "views" in redo or "cut" in redo or not all(os.path.exists(p) for p in cut.values()) or not os.path.exists(meta_path):
        W, D, H = obj.get("size", (0, 0, 0))
        best = None
        for attempt in range(3):
            s_seed = seed + 1000 * attempt
            prompt = SHEET.format(desc=obj["desc"] + (f" Real size: {W} cm wide, {D} cm deep, {H} cm high." if H else ""))
            saved, _ = c.run(c.h3_graph(prompt, seed=s_seed, width=4096, height=1024, prefix=f"assets/props/{oid}_sheet"), d, f"sheet_{attempt}")
            sheet = saved[0]
            saved, _ = c.run(bg_graph(c.upload(sheet), f"assets/props/{oid}_sheetcut"), d, f"sheet_cut_{attempt}")
            ims = split_sheet(saved[0])
            score = side_error(ims, W, D, H)
            log.setdefault("attempts", []).append({"seed": s_seed, "side_error": score})
            if best is None or score < best[0]:
                best = (score, ims, s_seed, prompt)
            if score <= 0.25:
                break
        score, ims, s_seed, prompt = best
        for k, im in zip(ORDER, ims):
            im.save(cut[k])
        use = ORDER if score <= 0.3 else ["front", "back"]
        json.dump({"seed": s_seed, "side_error": score, "use": use, "prompt": prompt}, open(meta_path, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        redo |= {"frame", "mesh"}
    meta = json.load(open(meta_path, encoding="utf-8"))
    log.update({"views_used": meta["use"], "side_error": meta["side_error"]})

    # 3. framing (all four, so the scale is shared even when only some are used)
    views = {k: os.path.join(d, f"view_{k}.png") for k in ORDER}
    if "frame" in redo or not all(os.path.exists(p) for p in views.values()):
        frame_views(cut, d)
        redo.add("mesh")

    # 4. Pixal3D
    glb = os.path.join(d, f"{oid}.glb")
    if "mesh" in redo or not os.path.exists(glb):
        names = {ROLE[k]: c.upload(views[k]) for k in meta["use"]}
        saved, sec = c.run(c.pixal3d_mv_graph(names, seed=seed, prefix=f"assets/props/{oid}", faces=obj.get("faces", 60000)),
                           d, oid, keep_names=True)
        for p in saved:
            os.replace(p, os.path.join(d, f"{oid}_raw.glb" if "_raw" in os.path.basename(p) else f"{oid}.glb"))
        log["mesh_sec"] = sec
        c.free()
    log["sec"] = round(time.time() - t0, 1)
    return log


def main():
    a = sys.argv[1:]
    spec = importlib.util.spec_from_file_location("objects", a[0])
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    root = a[1]
    seed = int(a[a.index("--seed") + 1]) if "--seed" in a else 7
    force = a[a.index("--force") + 1] if "--force" in a else None
    vals = {a[i + 1] for i, x in enumerate(a) if x in ("--seed", "--force") and i + 1 < len(a)}
    wanted = [x for x in a[2:] if not x.startswith("--") and x not in vals]
    os.makedirs(root, exist_ok=True)
    logpath = os.path.join(root, "pipeline_log.jsonl")
    for obj in mod.OBJECTS:
        if wanted and obj["id"] not in wanted:
            continue
        try:
            log = process(obj, root, seed, force)
            log["ok"] = True
        except Exception as e:  # keep going overnight; the log says what failed
            log = {"id": obj["id"], "ok": False, "error": f"{type(e).__name__}: {e}"[:1500],
                   "trace": traceback.format_exc()[-1500:]}
            try:
                c.free()
            except Exception:
                pass
        print(json.dumps({k: log.get(k) for k in ("id", "ok", "sec", "error")}, ensure_ascii=False), flush=True)
        with open(logpath, "a", encoding="utf-8") as f:
            f.write(json.dumps(log, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
