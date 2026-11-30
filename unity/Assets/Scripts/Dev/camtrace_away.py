# Dev (2026-12-01): "봤다가 돌아오는" — in each camera move, does the gaze turn AWAY from where it ends up looking and
# then come back? For every sample the angle between the gaze and the end point (end place + end gaze * its hit
# distance) is taken; the move is flagged when that angle rises more than AWAY degrees above its lowest so far.
# usage: python camtrace_away.py trace.tsv [trace2.tsv ...]
import csv, math, sys

AWAY, REST = 15.0, 0.6
def v(s): return [float(x) for x in s.split(",")]
def sub(a, b): return [x - y for x, y in zip(a, b)]
def ang(a, b):
    d = sum(x * y for x, y in zip(a, b)); na = math.sqrt(sum(x * x for x in a)); nb = math.sqrt(sum(x * x for x in b))
    return math.degrees(math.acos(max(-1, min(1, d / (na * nb + 1e-9)))))
def dist(a, b): return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

for path in sys.argv[1:]:
    rows = list(csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"))
    for r in rows:
        r["p"] = v(r["pos"]); r["f"] = v(r["fwd"]); r["t"] = float(r["t"])
        h = r["hit"]; r["d"] = float(h.split("@")[1]) if "@" in h else 1.5
    found = []
    def check(seg):
        if len(seg) < 3 or not any(r["shot"] == "1" for r in seg): return
        e = seg[-1]; L = [p + f * e["d"] for p, f in zip(e["p"], e["f"])]
        low, worst, at = 999, 0, None
        for r in seg:
            a = ang(r["f"], sub(L, r["p"]))
            low = min(low, a)
            if a - low > worst: worst, at = a - low, r
        if worst > AWAY: found.append((at["t"], at["step"], worst, seg[-1]["t"] - seg[0]["t"], at["hit"], e["hit"]))
    seg = []
    for a, b in zip(rows, rows[1:]):
        tele = dist(a["p"], b["p"]) > 0.3 and a["shot"] == "0" and b["shot"] == "0"
        if ang(a["f"], b["f"]) > REST and not tele and b["t"] - a["t"] < 0.2:
            if not seg: seg = [a]
            seg.append(b)
        elif seg: check(seg); seg = []
    check(seg)
    print("==", path, "moves that look away and come back:", len(found))
    for t, step, w, s, h, eh in found: print("  %7.2f %-8s away %3.0f deg  (%.1f s move, mid %s -> end %s)" % (t, step, w, s, h, eh))
