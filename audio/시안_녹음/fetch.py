"""Freesound에서 CC0 녹음 후보를 찾아 미리듣기(HQ mp3)를 받는다.
실행: python fetch.py [이름,이름]  -> raw/<이름>__<id>.mp3, candidates.json
검색 결과 순서(관련도)대로 검색어끼리 번갈아 4개를 고른다. 요청 사이 1초 쉰다.
"""
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

from queries import Q, BAD, BAD_ALL, REDO

H = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(H, "raw")
os.makedirs(RAW, exist_ok=True)
CJ = os.path.join(H, "candidates.json")
UA = {"User-Agent": "Mozilla/5.0 (game-class sfx search)"}
PER = 4


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def search(q, maxdur):
    f = f'license:"Creative Commons 0" duration:[0.3 TO {maxdur}]'
    url = "https://freesound.org/search/?" + urllib.parse.urlencode({"q": q, "f": f})
    h = get(url).decode("utf-8", "replace")
    time.sleep(1)
    out = []
    for blk in h.split('class="bw-search__result"')[1:]:
        g = lambda k: (re.search(k + r'="([^"]*)"', blk) or [None, ""])[1]
        sid = g("data-sound-id")
        if not sid:
            continue
        rt = re.search(r'Average rating of ([0-9.]+)', blk)
        out.append({"id": int(sid), "user": html.unescape(g("data-username")), "title": html.unescape(g("data-title")),
                    "dur": float(g("data-duration") or 0), "dl": int(g("data-num-downloads") or 0),
                    "rating": float(rt[1]) if rt else None, "q": q,
                    "mp3": g("data-mp3").replace("-lq.mp3", "-hq.mp3"),
                    "page": f"https://freesound.org/people/{html.unescape(g('data-username'))}/sounds/{sid}/"})
    return out


def main():
    names = sys.argv[1].split(",") if len(sys.argv) > 1 else list(Q)
    cand = json.load(open(CJ, encoding="utf-8")) if os.path.exists(CJ) else {}
    if len(sys.argv) > 1 and sys.argv[1] == "redo":
        names = REDO
        for n in REDO:
            cand.pop(n, None)
    for name in names:
        if name in cand and len(cand[name]) >= PER:
            continue
        qs, maxdur = Q[name]
        lists = []
        for q in qs:
            try:
                lists.append(search(q, maxdur))
            except Exception as e:  # noqa: BLE001
                print(name, q, "search fail", e, flush=True)
                lists.append([])
        bad = BAD_ALL + BAD.get(name, [])
        lists = [[c for c in L if not any(b in c["title"].lower() for b in bad)] for L in lists]
        picked, seen = [], set()
        for i in range(20):
            for L in lists:
                if i < len(L) and L[i]["id"] not in seen and len(picked) < PER:
                    seen.add(L[i]["id"])
                    picked.append(L[i])
        for c in picked:
            fn = os.path.join(RAW, f"{name}__{c['id']}.mp3")
            if not os.path.exists(fn):
                try:
                    open(fn, "wb").write(get(c["mp3"]))
                except Exception as e:  # noqa: BLE001
                    print(name, c["id"], "dl fail", e, flush=True)
                    continue
            c["file"] = os.path.basename(fn)
        cand[name] = [c for c in picked if c.get("file")]
        json.dump(cand, open(CJ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(name, len(cand[name]), [c["title"][:30] for c in cand[name]], flush=True)


if __name__ == "__main__":
    main()
