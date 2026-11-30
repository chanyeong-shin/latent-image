"""엄마 대사 연출 시안 (2026-11-30). 사용자: "엄마 대사가 그냥 나온다. 앞뒤 대사와 딜레이를 주고 조명 연출을 주고 싶음"
이미 고른 시안(a-04 시안 2, i-01 시안 1의 한 장 길, j-02 시안 5)의 타임라인을 바탕으로, 엄마 줄마다
앞 사이(P)·뒤 사이(Q)를 벌리고 조명 신호를 넣은 변주를 만든다. 엔진·페이지는 v5 것을 그대로 쓴다.
실행: python build_mom.py -> docs/design_review/v7_mom/index.html (+ img, fx)
"""
import copy, glob, json, os, shutil, sys
sys.stdout.reconfigure(encoding="utf-8")
H = os.path.dirname(os.path.abspath(__file__))
V5S = os.path.join(H, "..", "v5_시안")
V5 = os.path.join(H, "..", "..", "v5")
OUT = os.path.join(H, "..", "..", "v7_mom")
os.makedirs(os.path.join(OUT, "img"), exist_ok=True)

R = {}
for f in glob.glob(os.path.join(V5S, "r5_*.json")):
    R.update(json.load(open(f, encoding="utf-8")))
BE = {b["id"]: b for b in json.load(open(os.path.join(V5S, "beats5.json"), encoding="utf-8"))}

BASE = {  # 단계: (고른 시안 번호, 자를 시각 또는 None, 엄마 줄이 가리키는 곳 x/y)
    "a-04": (2, None, (50, 43)),
    "i-01": (1, 19.6, (51, 50)),
    "j-02": (5, 22.6, (50, 48)),
}
STYLES = [
    (1, "지금 그대로", "비교용. 엄마 줄이 앞 줄 바로 뒤에 뜨고, 끝나면 곧바로 다음으로 넘어간다."),
    (2, "불빛이 가라앉고 그 자리만 남는다",
     "엄마 줄 앞에서 1.4초 동안 방이 반쯤 어두워지고, 엄마가 말하는 물건(사진) 둘레에만 따뜻한 빛이 남는다. 말이 끝나도 1.2초는 그대로 두었다가 방이 돌아온다."),
    (3, "등이 두 번 깜빡인 뒤 조용해진다",
     "카메라 찾기(c-01)에서 이미 쓰는 신호를 엄마 줄마다 쓴다. 등이 틱, 틱 두 번 깜빡이고 1초쯤 멈춘 뒤 엄마 줄. 말하는 동안 빛이 살짝 따뜻해진다."),
    (4, "둘레가 닫히고 색이 빠진다",
     "엄마 줄 앞에서 화면 가장자리가 어둡게 좁혀 오고 색이 빠져 소리가 먼 것처럼. 엄마 줄은 띠 없이 글만. 말이 끝나고 1.4초 뒤에야 색과 둘레가 돌아온다."),
    (5, "따뜻한 빛이 한 번 지나간다",
     "엄마 줄이 뜰 때 그날의 햇빛 같은 누런 빛이 화면을 왼쪽에서 오른쪽으로 한 번 쓸고 지나간다. 지나간 뒤 1.3초의 빈 사이."),
]


def last(tl, op, key, default, t):
    v = default
    for e in tl:
        if e.get("op") == op and key in e and e["t"] <= t:
            v = e[key]
    return v


def shift(tl, t_from, dt, skip=()):
    for e in tl:
        if e["t"] >= t_from - 1e-6 and id(e) not in skip:
            e["t"] = round(e["t"] + dt, 3)


def restage(tl, style, pos):
    tl = sorted(copy.deepcopy(tl), key=lambda e: e["t"])
    if style == 1:
        return tl
    moms = [e for e in tl if e.get("op") == "sub" and e.get("who") == "엄마"]
    for m in moms:
        t0 = m["t"]
        P, Q = {2: (1.4, 1.2), 3: (1.7, 0.9), 4: (1.3, 1.4), 5: (0.9, 1.3)}[style]
        L0 = last(tl, "light", "v", 1, t0 - 0.01)
        add = []
        shift(tl, t0, P)
        end = m["t"] + m.get("d", 2)
        shift(tl, end, Q, skip={id(m)})
        if style == 2:
            add += [{"t": t0, "op": "note", "text": f"{t0:.1f}초 앞 줄이 사라지고 {P}초의 사이: 방이 가라앉고 엄마가 말하는 자리만 따뜻하게 남는다 → 엄마 줄 → {Q}초 뒤에 방이 돌아온다"},
                    {"t": t0, "op": "light", "v": round(L0 * 0.5, 2), "d": P},
                    {"t": t0 + 0.4, "op": "glow", "x": pos[0], "y": pos[1], "r": 17, "color": "#ffd9a0", "a": 0.5, "d": P - 0.4 + m.get("d", 2) + Q * 0.6},
                    {"t": end + Q * 0.3, "op": "light", "v": L0, "d": Q}]
        elif style == 3:
            dim = round(L0 * 0.45, 2)
            add += [{"t": t0, "op": "note", "text": f"{t0:.1f}초 [틱, 틱] 등이 두 번 깜빡인다 → 1초 멈춤 → 엄마 줄(빛이 살짝 따뜻해짐) → {Q}초 뒤 다음으로"},
                    {"t": t0, "op": "sfx", "name": "tick", "v": 0.35}, {"t": t0, "op": "light", "v": dim, "d": 0.07},
                    {"t": t0 + 0.16, "op": "light", "v": L0, "d": 0.07},
                    {"t": t0 + 0.42, "op": "sfx", "name": "tick", "v": 0.35}, {"t": t0 + 0.42, "op": "light", "v": dim, "d": 0.07},
                    {"t": t0 + 0.6, "op": "light", "v": round(L0 * 0.8, 2), "d": 0.5},
                    {"t": t0 + P - 0.3, "op": "box", "x": 0, "y": 0, "w": 100, "h": 100, "color": "#ffb060", "blend": "soft-light", "a": 0.55, "d": m.get("d", 2) + 0.3 + Q * 0.7, "f": 0.5},
                    {"t": end + Q * 0.4, "op": "light", "v": L0, "d": 0.6}]
        elif style == 4:
            V0 = last(tl, "vig", "v", 0.25, t0 - 0.01); S0 = last(tl, "sat", "v", 1, t0 - 0.01)
            m["bare"] = True
            add += [{"t": t0, "op": "note", "text": f"{t0:.1f}초 화면 둘레가 좁혀 오고 색이 빠진다(소리도 멀어진다) → 엄마 줄은 글만 → 말이 끝나고 {Q}초 뒤에 돌아온다"},
                    {"t": t0, "op": "vig", "v": 0.9, "d": P - 0.2}, {"t": t0, "op": "sat", "v": 0.3, "d": P - 0.2},
                    {"t": t0, "op": "light", "v": round(L0 * 0.8, 2), "d": P - 0.2},
                    {"t": end + Q * 0.45, "op": "vig", "v": V0, "d": 0.9}, {"t": end + Q * 0.45, "op": "sat", "v": S0, "d": 0.9},
                    {"t": end + Q * 0.45, "op": "light", "v": L0, "d": 0.9}]
        elif style == 5:
            D = m.get("d", 2) + 0.9
            add += [{"t": t0, "op": "note", "text": f"{t0:.1f}초 {P}초의 사이 뒤, 누런 빛이 왼쪽에서 오른쪽으로 한 번 쓸고 지나가는 동안 엄마 줄 → 빛이 다 지나가고 {Q}초의 빈 사이"},
                    {"t": t0 + P - 0.4, "op": "box", "x": -45, "x2": 110, "y": -10, "w": 38, "h": 120, "m": D, "color": "#ffd08a", "blend": "screen", "blur": 46, "a": 0.42, "d": D, "f": 0.5, "ui": False}]
        tl += add
        tl.sort(key=lambda e: e["t"])
    return tl


def imgname(s):
    if s.startswith("prop:"):
        p = s[5:].split(":"); return f"{p[0]}_{p[1]}.jpg"
    if s.startswith("now:"):
        return "c_" + s[4:].replace(".png", "") + ".jpg"
    return None


beats, used_img, used_sfx, used_mem = [], set(), set(), set()
TITLE = {"a-04": "시작: 찰칵과 엄마 두 마디", "i-01": "사진을 걸었을 때: \"다 마르면 불 켜도 돼\"", "j-02": "희망 엔딩: 사진을 들어 볼 때 엄마 두 마디"}
for bid, (n, cut, pos) in BASE.items():
    a0 = [x for x in R[bid]["alts"] if x["n"] == n][0]
    tl0 = [e for e in a0["tl"] if e.get("op") != "note" and (cut is None or e["t"] < cut)]
    keys0 = {e["key"] for e in tl0 if e.get("key")}
    lines0 = [l for l in a0["lines"] if l["key"] in keys0]
    alts = []
    for sn, name, desc in STYLES:
        tl = restage(tl0, sn, pos)
        suf = f"~m{sn}"
        for e in tl:
            if e.get("key"): e["key"] += suf
            if e.get("op") in ("img", "pic"):
                nm = imgname(str(e.get("src", "")));  used_img.add(nm) if nm else None
            if e.get("op") == "sfx": used_sfx.add(e["name"])
            if e.get("op") == "shadow": used_mem.add(e["src"])
        lines = [dict(l, key=l["key"] + suf) for l in copy.deepcopy(lines0)]
        moms = [e for e in tl if e.get("op") == "sub" and e.get("who") == "엄마"]
        staging = [f"{e['t']:.1f}초 엄마: {next(l['text'] for l in lines if l['key'] == e['key'])}" for e in moms]
        alts.append({"n": sn, "name": name, "angle": desc, "sum": desc, "staging": staging, "puzzle": "", "cost": "하 · 0.3일" if sn > 1 else "-",
                     "code": "Flow3.cs(엄마 줄 앞뒤의 사이와 조명 신호를 한 곳에서), steps3.json", "lines": lines, "frames": [], "tl": tl, "rnd": 2})
    b = {k: BE[bid].get(k, "") for k in ("id", "seg", "owner", "type", "trigger", "do", "why", "old", "t")}
    b.update({"title": TITLE[bid], "seg": "엄마 대사", "fixed": "화면과 글은 이미 고른 시안 그대로. 이번에 고르는 것은 엄마 줄 앞뒤의 사이와 조명 연출뿐.",
              "problem": "지금은 엄마 대사가 앞 줄 바로 뒤에 그냥 뜬다. 엄마 말이 특별한 순간으로 느껴지게 앞뒤에 사이를 두고 빛으로 신호를 준다.",
              "lines": [], "nowFrames": [],
              "r2": {"alts": alts, "analysis": ["시안 1은 지금 게임과 같은 흐름(비교용). 2~5는 같은 화면·같은 글에 사이와 빛만 다르다.",
                                                 "한 가지를 고르면 엄마 줄이 나오는 다른 자리에도 같은 신호를 쓴다(이미 연출이 있는 카메라 찾기·약 타기 기억은 그대로 둔다).",
                                                 "취했을 때 끊기는 줄(\"다 마르면 큰 불—\")은 같은 신호가 시작되다 중간에 꺼지는 식으로 만든다."], "principles": []}})
    beats.append(b)

for nm in used_img:
    shutil.copyfile(os.path.join(V5, "img", nm), os.path.join(OUT, "img", nm))
for nm in used_sfx:
    os.makedirs(os.path.join(OUT, "fx", "sfx"), exist_ok=True)
    shutil.copyfile(os.path.join(V5, "fx", "sfx", nm + ".wav"), os.path.join(OUT, "fx", "sfx", nm + ".wav"))
for nm in used_mem:
    d = os.path.join(OUT, "fx", "mem", os.path.dirname(nm)); os.makedirs(d, exist_ok=True)
    shutil.copyfile(os.path.join(V5, "fx", "mem", nm + ".png"), os.path.join(OUT, "fx", "mem", nm + ".png"))
shutil.copyfile(os.path.join(V5, "fx", "pen.ttf"), os.path.join(OUT, "fx", "pen.ttf"))
data = "const BEATS=" + json.dumps(beats, ensure_ascii=False).replace("<", "\\u003c") + ";\nconst OVERVIEW=[];"
html = open(os.path.join(V5S, "page_template5.html"), encoding="utf-8").read().replace("/*DATA*/", data) \
    .replace("/*FX*/", open(os.path.join(V5S, "fx_engine5.js"), encoding="utf-8").read()).replace("<title>잠상 시안 3판</title>", "<title>잠상 엄마 대사 연출</title>")
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(html)
open(os.path.join(OUT, "_p.html"), "w", encoding="utf-8").write('<meta charset="utf-8">' + html)
print("beats", len(beats), "alts", sum(len(b["r2"]["alts"]) for b in beats), "img", sorted(used_img), "sfx", sorted(used_sfx), "mem", sorted(used_mem))
