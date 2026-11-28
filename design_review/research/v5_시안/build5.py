import json, os, re, sys, glob, shutil
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = r"C:/Users/scysc/Desktop/게임개발실습기말과제/game-dev-practice-final/design_review"
OUTD = os.path.join(REPO, "v5"); V4IMG = os.path.join(REPO, "v4", "img")
IMG = os.path.join(OUTD, "img"); os.makedirs(IMG, exist_ok=True)
if not os.path.exists(os.path.join(OUTD, "fx")): shutil.copytree(os.path.join(REPO, "v4", "fx"), os.path.join(OUTD, "fx"))
beats = json.load(open(os.path.join(HERE, "beats5.json"), encoding="utf-8"))
byid = {b["id"]: b for b in beats}
for f in sorted(glob.glob(os.path.join(HERE, "r5_*.json"))):
    try: RD = json.load(open(f, encoding="utf-8"))
    except Exception as ex: print("bad r5 file", f, ex); continue
    for bid, r in RD.items():
        if bid not in byid: print("unknown beat", bid, f); continue
        b = byid[bid]
        r["alts"] = sorted(r.get("alts", []), key=lambda a: a.get("n", 0))
        for a in r["alts"]: a["rnd"] = 2
        b["r2"] = r
        for k in ("title", "problem", "analysis", "principles"):
            if r.get(k): b[k] = r[k]
seen = set(); missing = []; used = set()

def save(src, dst):
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src): return
    im = Image.open(src).convert("RGB")
    if im.width > 1280: im = im.resize((1280, round(1280 * im.height / im.width)))
    tmp = dst + ".%d.tmp.jpg" % os.getpid(); im.save(tmp, quality=80); os.replace(tmp, dst)

def need(bid, s):
    """make sure the image a timeline refers to exists in v5/img"""
    if not s or s in ("black", "white"): return
    if s.startswith("prop:"):
        p = s[5:].split(":"); name = (f"{p[0]}_{p[1]}" if len(p) > 1 else f"{bid}_{p[0]}")
        dst = os.path.join(IMG, name + ".jpg"); used.add(name + ".jpg")
        g = os.path.join(HERE, "gen", name + ".png"); v4 = os.path.join(V4IMG, name + ".jpg")
        if os.path.exists(g): save(g, dst)
        elif os.path.exists(v4):
            if not os.path.exists(dst): shutil.copyfile(v4, dst)
        elif not os.path.exists(dst): missing.append(("img", bid, s))
    elif s.startswith("now:"):
        n = s[4:].replace(".png", ""); dst = os.path.join(IMG, "c_" + n + ".jpg"); used.add("c_" + n + ".jpg")
        c = os.path.join(HERE, "clean", n + ".jpg"); v4 = os.path.join(V4IMG, "c_" + n + ".jpg")
        if os.path.exists(c): save(c, dst)
        elif os.path.exists(v4):
            if not os.path.exists(dst): shutil.copyfile(v4, dst)
        elif not os.path.exists(dst): missing.append(("now", bid, s))

for b in beats:
    b.setdefault("lines", []); b.setdefault("nowFrames", []); b.setdefault("problem", "")
    r = b.get("r2")
    if not r: b["r2"] = {"alts": [], "removed": "(아직 시안을 쓰는 중이에요)"}; continue
    for a in r["alts"]:
        for l in a.get("lines", []):
            if l["key"] in seen: print("dup key", l["key"])
            seen.add(l["key"])
        keys = {l["key"] for l in a.get("lines", [])}
        for e in a.get("tl", []):
            if e.get("op") in ("img", "pic"): need(b["id"], str(e.get("src", "")))
            if e.get("op") == "shadow" and not os.path.exists(os.path.join(OUTD, "fx", "mem", e.get("src", "") + ".png")): missing.append(("shadow", b["id"], a["n"], e.get("src")))
            if e.get("op") == "sfx" and not os.path.exists(os.path.join(OUTD, "fx", "sfx", e.get("name", "") + ".wav")): missing.append(("sfx", b["id"], a["n"], e.get("name")))
            if e.get("key") and e["key"] not in keys: missing.append(("key", b["id"], a["n"], e["key"]))
for f in os.listdir(IMG):
    if f not in used and ".tmp" not in f: os.remove(os.path.join(IMG, f))
data = "const BEATS=" + json.dumps(beats, ensure_ascii=False).replace("<", "\\u003c") + ";\nconst OVERVIEW=[];"
html = open(os.path.join(HERE, "page_template5.html"), encoding="utf-8").read().replace("/*DATA*/", data).replace("/*FX*/", open(os.path.join(HERE, "fx_engine5.js"), encoding="utf-8").read())
open(os.path.join(OUTD, "index.html"), "w", encoding="utf-8").write(html)
tmp = os.path.join(OUTD, "_p.tmp%d.html" % os.getpid()); open(tmp, "w", encoding="utf-8").write('<meta charset="utf-8">' + html); os.replace(tmp, os.path.join(OUTD, "_p.html"))
na = [len(b["r2"]["alts"]) for b in beats]
print("beats", len(beats), "with alts", sum(1 for n in na if n), "alts", sum(na), "under5", [b["id"] for b, n in zip(beats, na) if 0 < n < 5], "images", len(used), "lines", len(seen), "missing", len(missing))
for m in missing[:40]: print(" ", m)
