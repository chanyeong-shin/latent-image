# Dev (2026-12-01): reads a CamTrace log and lists where the eye does something odd while a moment takes the camera:
#   jump    - the view turns more than JUMP degrees between two samples (0.05 s) without the body being moved
#   detour  - between two resting views the eye swings off the way from one to the other by more than DETOUR degrees
# usage: python camtrace_check.py Temp/camtrace_full.tsv
import csv, math, sys

JUMP, DETOUR, REST = 12.0, 25.0, 0.6

def v(s): return [float(x) for x in s.split(",")]
def ang(a, b):
    d = sum(x * y for x, y in zip(a, b)); na = math.sqrt(sum(x * x for x in a)); nb = math.sqrt(sum(x * x for x in b))
    return math.degrees(math.acos(max(-1, min(1, d / (na * nb + 1e-9)))))
def dist(a, b): return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8"), delimiter="\t"))
for r in rows: r["p"] = v(r["pos"]); r["f"] = v(r["fwd"]); r["t"] = float(r["t"])
out = []
# jumps (a body move of more than 0.3 m in one sample is the scripted player stepping to a thing: not counted)
for a, b in zip(rows, rows[1:]):
    if b["t"] - a["t"] > 0.2: continue
    if dist(a["p"], b["p"]) > 0.3 and a["shot"] == "0" and b["shot"] == "0": continue
    g = ang(a["f"], b["f"])
    if g > JUMP: out.append((b["t"], b["step"], "jump", "%.0f deg (shot %s->%s, hit %s)" % (g, a["shot"], b["shot"], b["hit"])))
# detours: split at resting samples
seg = []
def close(seg):
    if len(seg) < 3: return
    A, B = seg[0]["f"], seg[-1]["f"]; ab = ang(A, B)
    worst, at = 0, None
    for r in seg:
        e = ang(r["f"], A) + ang(r["f"], B) - ab
        if e > worst: worst, at = e, r
    if worst > DETOUR and any(r["shot"] == "1" for r in seg):
        out.append((at["t"], at["step"], "detour", "%.0f deg off the way (%.1f s move, start hit -> %s -> end %s)" % (worst, seg[-1]["t"] - seg[0]["t"], at["hit"], seg[-1]["hit"])))
for a, b in zip(rows, rows[1:]):
    moving = ang(a["f"], b["f"]) > REST and not (dist(a["p"], b["p"]) > 0.3 and a["shot"] == "0" and b["shot"] == "0")
    if moving:
        if not seg: seg = [a]
        seg.append(b)
    elif seg:
        close(seg); seg = []
close(seg)
out.sort()
for t, step, kind, msg in out: print("%7.2f  %-8s %-6s %s" % (t, step, kind, msg))
print("total", len(out), "jumps", sum(1 for o in out if o[2] == "jump"), "detours", sum(1 for o in out if o[2] == "detour"))
