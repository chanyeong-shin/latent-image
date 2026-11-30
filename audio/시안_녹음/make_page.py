"""녹음 후보 -> 검토 페이지 data.json + snd/*.mp3
1번은 지금 게임 소리(합성), 2~5번은 Freesound CC0 녹음. 앞 무음을 자르고 길이를 맞춘 뒤
평균 크기(RMS)를 1번에 맞추고 피크를 -1 dBFS로 막는다(크기 때문에 고르는 일이 없게).
실행: python make_page.py -> data.json, snd/   (그다음 build_page.py data.json --out dist)
"""
import json
import os
import subprocess

import numpy as np

from queries import Q

H = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(H, "raw")
SND = os.path.join(H, "snd")
os.makedirs(SND, exist_ok=True)
SFX = os.path.join(H, "..", "sfx")
OLD = json.load(open(os.path.join(H, "..", "시안", "data.json"), encoding="utf-8"))
CAND = json.load(open(os.path.join(H, "candidates.json"), encoding="utf-8"))
SR = 48000
LOOPS = {n for n in Q if n.endswith("_loop") or n.startswith("breath_loop")}

EXTRA = {  # 지난 페이지에서 뺐던 것(기침은 사람 소리지만 말이 아니라 이번에 넣음)
    "cough": ("[콜록] 한 번", "쓰는 곳: k-05 l-04 h-01\n파일: cough.wav", "k-05"),
    "cough_double": ("[콜록, 콜록]", "쓰는 곳: d-02\n파일: cough_double.wav", "d-02"),
}


def load(path):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def active_rms(x):
    fr = 1024
    n = len(x) // fr
    if n < 1:
        return float(np.sqrt(np.mean(x ** 2)) + 1e-9)
    e = np.sqrt(np.mean(x[: n * fr].reshape(n, fr) ** 2, axis=1))
    top = e[e >= np.max(e) * 0.1]
    return float(np.sqrt(np.mean(top ** 2)) + 1e-9)


def trim(x, maxdur, loop):
    a = np.abs(x)
    th = np.max(a) * 0.03
    idx = np.nonzero(a > th)[0]
    if len(idx):
        x = x[max(0, idx[0] - int(0.01 * SR)):]
    n = int(maxdur * SR)
    if len(x) > n:
        x = x[:n]
        f = int(min(0.4, maxdur * 0.15) * SR)
        x[-f:] *= np.linspace(1, 0, f)
    if loop:  # 반복 재생 때 이음매가 덜 튀게 앞뒤를 아주 짧게 페이드
        f = int(0.03 * SR)
        x[:f] *= np.linspace(0, 1, f)
        x[-f:] *= np.linspace(1, 0, f)
    return x


def save(x, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-b:a", "128k", dst], input=x.astype(np.float32).tobytes(), check=True)


def player(fn, loop):
    return (f'<audio controls preload="none"{" loop" if loop else ""} src="snd/{fn}" '
            f'style="width:100%;max-width:520px"></audio>')


items_old = {it["id"]: it for it in OLD["items"]}
order = [it["id"] for it in OLD["items"]]
for k in EXTRA:
    if k not in order:
        order.insert(order.index("bottle_cap") + 1 if k == "cough" else order.index("cough") + 1, k)

items = []
for name in order:
    if name not in Q:
        continue
    loop = name in LOOPS
    maxdur = min(Q[name][1], 20 if loop else Q[name][1])
    cur = load(os.path.join(SFX, name + ".wav"))
    ref = active_rms(cur)
    save(cur, os.path.join(SND, f"{name}_1.mp3"))
    alts = [{"n": 1, "name": "지금 게임 소리 (합성)", "desc": "지금 들어간 소리. 코드로 만든 합성음입니다. 비교용.",
             "html": player(f"{name}_1.mp3", loop)}]
    for i, c in enumerate(CAND.get(name, []), 2):
        x = trim(load(os.path.join(RAW, c["file"])), maxdur, loop)
        x = x * (ref / active_rms(x))
        pk = np.max(np.abs(x))
        if pk > 0.89:
            x *= 0.89 / pk
        fn = f"{name}_{i}.mp3"
        save(x, os.path.join(SND, fn))
        rt = f", 별점 {c['rating']}" if c.get("rating") else ""
        cut = f" (앞 {maxdur:g}초만)" if c["dur"] > maxdur + 0.05 else ""
        alts.append({"n": i, "name": f"녹음: {c['title']}",
                     "desc": f"올린 사람 {c['user']} · 원본 {c['dur']:.1f}초{cut} · 내려받기 {c['dl']}회{rt} · CC0(자유 사용)\n"
                             f"찾은 말: {c['q']}",
                     "html": player(fn, loop) + f'<div style="font-size:13px;margin-top:4px"><a href="{c["page"]}" '
                             f'target="_blank" rel="noopener">Freesound에서 원본 보기</a></div>'})
    if name in items_old:
        o = items_old[name]
        it = {k: o[k] for k in ("id", "group", "title", "text", "images") if k in o}
    else:
        t, tx, st = EXTRA[name]
        fr = os.path.join(H, "..", "..", "docs", "design_review", "research", "시안_프레임", st)
        fs = sorted(f for f in os.listdir(fr) if f.startswith("alt") and f.endswith(".jpg")) if os.path.isdir(fr) else []
        it = {"id": name, "group": items_old["bottle_cap"]["group"], "title": t, "text": tx,
              "images": [{"src": os.path.join(fr, fs[len(fs) // 2]), "caption": f"{st} 시안 화면"}] if fs else []}
    it["rules"] = ["2~5번은 Freesound의 CC0 녹음(누구나 출처 없이 써도 됨)", "크기는 1번에 맞춰 두었고, 게임 안 크기는 따로 조절함",
                   "고른 녹음은 원본을 받아 길이·울림을 장면에 맞게 다듬어 넣음"]
    it["alts"] = alts
    items.append(it)
    print(name, len(alts), flush=True)

data = {"id": "jamsang-sfx-recorded", "title": "잠상 효과음: 실제 녹음 후보",
        "intro": "지금 효과음은 전부 코드로 만든 합성음이라, 무료로 쓸 수 있는(CC0) 실제 녹음을 Freesound에서 찾아 왔습니다.\n"
                 "소리마다 1번이 지금 게임 소리, 2~5번이 녹음 후보예요. 마음에 드는 번호를 고르고, 다 별로면 코멘트에 원하는 느낌을 적어 주세요(다시 찾아 옵니다).\n"
                 "목소리(웅얼거림·속삭임)는 글로만 쓰기로 해서 뺐고, 기침은 이번에 넣었습니다.",
        "items": items}
json.dump(data, open(os.path.join(H, "data.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(items), "items", sum(len(i["alts"]) for i in items), "alts")
