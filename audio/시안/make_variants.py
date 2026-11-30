"""효과음 시안 (2026-11-30): 소리마다 성격이 다른 6가지를 만들어 검토 페이지(mockup-review)에 올린다.

1 지금 게임에 들어간 것 / 2 가깝고 건조하게 / 3 넓게 울리는 지하실 / 4 묵직하고 낮게 /
5 낡고 거칠게 / 6 멀고 먹먹하게.
2·3은 make_sfx.py의 방 울림(rv, rv_loop)을 바꿔 다시 합성하고, 4~6은 다시 합성한 소리에 처리를 더한다.
비교가 공평하도록 모든 시안의 평균 크기(RMS)를 지금 것에 맞추고 피크를 -1 dBFS로 막는다.

실행: python make_variants.py   -> snd/*.mp3, data.json   (그다음 build_page.py)
"""
import json
import os
import subprocess
import sys
import wave
import zlib

import numpy as np
from scipy.signal import resample

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(H))
import make_sfx as M  # noqa: E402

SR = M.SR
SND = os.path.join(H, "snd")
TMP = os.path.join(H, "_tmp")
os.makedirs(SND, exist_ok=True)
os.makedirs(TMP, exist_ok=True)
FRAMES = os.path.join(H, "..", "..", "docs", "design_review", "research", "시안_프레임")

SKIP = {"cough", "cough_double", "voice_murmur_low", "voice_murmur_soft", "whisper_bed_loop"}

ORIG_RV, ORIG_RVL = M.rv, M.rv_loop

ALTS = [
    (1, "지금 게임에 들어간 것", "지금 유니티에 연결된 파일 그대로입니다. 작은 지하실 울림이 살짝 묻어 있어요."),
    (2, "가깝고 건조하게", "방 울림을 거의 빼서 귀 바로 앞에서 나는 소리처럼. 또렷하고 작게 느껴집니다."),
    (3, "넓게 울리는 지하실", "콘크리트 지하실의 울림을 길고 크게. 소리가 끝난 뒤에도 방에 남습니다."),
    (4, "묵직하고 낮게", "음을 낮추고 느리게 해서 크고 무거운 물건처럼. 저음을 조금 키웠습니다."),
    (5, "낡고 거칠게", "소리를 살짝 찌그러뜨리고 쇳가루 같은 잡음을 섞어 오래된 물건처럼."),
    (6, "멀고 먹먹하게", "높은 소리를 깎고 울림을 더해 문 너머나 기억 속에서 들리는 것처럼."),
]

GROUPS = [("a", "프롤로그·계단"), ("b", "문·불·환풍기"), ("c", "카메라 찾기·되감기"), ("d", "약 타기"),
          ("e", "릴·탱크·타이머"), ("f", "라이트박스"), ("g", "확대기·초점"), ("h", "트레이·인화"),
          ("i", "건조 줄·큰 불"), ("j", "엔딩"), ("k", "취함·고치기"), ("l", "취함·고치기")]


def synth(fn, name, loop, mode):
    """mode: 'base' | 'dry' | 'big' — 방 울림만 바꿔 다시 합성"""
    if mode == "dry":
        M.rv = lambda x, wet=0.14, rt=0.45: ORIG_RV(x, wet=0.015, rt=0.25)
        M.rv_loop = lambda x, wet=0.12, rt=0.45: ORIG_RVL(x, wet=0.015, rt=0.25)
    elif mode == "big":
        M.rv = lambda x, wet=0.14, rt=0.45: ORIG_RV(x, wet=min(0.55, wet * 3.2), rt=1.4)
        M.rv_loop = lambda x, wet=0.12, rt=0.45: ORIG_RVL(x, wet=min(0.5, wet * 3.2), rt=1.4)
    else:
        M.rv, M.rv_loop = ORIG_RV, ORIG_RVL
    M.rng = np.random.default_rng(zlib.crc32(name.encode()))
    try:
        x = np.asarray(fn(), dtype=float)
    finally:
        M.rv, M.rv_loop = ORIG_RV, ORIG_RVL
    if loop:
        return x - x.mean(0)
    return M.trim(M.hp(x, 30, 2))


def filt(x, lo, hi, loop):
    if loop:
        return M.cfilt(x, lo, hi)
    y = x
    if lo:
        y = M.hp(y, lo, 2)
    if hi:
        y = M.lp(y, hi, 3)
    return y


def low_heavy(x, loop):
    n = int(len(x) * 1.26)                                  # 약 4반음 낮게, 26% 느리게
    y = resample(x, n, axis=0)
    if loop:
        lowb = M.cfilt(y, 20, 220)
    else:
        lowb = M.lp(y, 220, 2)
    return y + 0.6 * lowb


def worn(x, loop, name):
    r = np.random.default_rng(zlib.crc32((name + "w").encode()))
    pk = np.abs(x).max() + 1e-12
    y = np.tanh(3.2 * x / pk) * pk                          # 찌그러짐
    env = np.abs(x) if x.ndim == 1 else np.abs(x).mean(1)
    k = max(1, int(0.01 * SR))
    env = np.convolve(env, np.ones(k) / k, mode="same")
    g = r.standard_normal(len(env))
    g = M.cfilt(g, 2500, 9000) if loop else M.bp(g, 2500, 9000, 2)
    cr = (r.random(len(env)) < 0.0012) * r.standard_normal(len(env)) * 3.0   # 탁탁 튀는 알갱이
    grit = (0.35 * g + cr) * env
    if y.ndim == 2:
        grit = grit[:, None]
    y = y + 0.5 * grit
    return filt(y, 120, 7000, loop)


def muffled(x, loop):
    y = filt(x, 60, 900, loop)
    y = M.rv_loop(y, wet=0.35, rt=1.1) if loop else M.rv(y, wet=0.4, rt=1.1)
    return y


def level(x, ref_rms):
    rms = np.sqrt((x ** 2).mean()) + 1e-12
    y = x * (ref_rms / rms)
    pk = np.abs(y).max()
    lim = 10 ** (-1 / 20)
    if pk > lim:
        y = y * (lim / pk)
    return y


def save_mp3(x, path, loop):
    q = np.round(np.clip(x, -1, 1) * 32767).astype(np.int16)
    tmp = os.path.join(TMP, "t.wav")
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1 if q.ndim == 1 else 2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(q.tobytes())
    br = "128k" if q.ndim == 2 else "96k"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-ar", "44100", "-b:a", br, path], check=True)


def read_wav(path):
    with wave.open(path) as w:
        ch = w.getnchannels()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32767
    return a.reshape(-1, ch) if ch == 2 else a


def frame_for(steps):
    for st in steps.replace("뒤", "").replace("이후", "").split():
        d = os.path.join(FRAMES, st)
        if os.path.isdir(d):
            fs = sorted(f for f in os.listdir(d) if f.startswith("alt") and f.endswith(".jpg"))
            if fs:
                return os.path.join(d, fs[len(fs) // 2]), st
    return None, None


def main():
    only = set(sys.argv[1:])
    items = []
    for name, fn, peak, loop, sid, steps, use, vol, grade, memo in M.REG:
        if name in SKIP or (only and name not in only):
            continue
        cur = read_wav(os.path.join(H, "..", "sfx", name + ".wav"))
        ref = np.sqrt((cur ** 2).mean())
        dry = synth(fn, name, loop, "dry")
        big = synth(fn, name, loop, "big")
        base = synth(fn, name, loop, "base")
        outs = {1: cur, 2: dry, 3: big, 4: low_heavy(base, loop), 5: worn(base, loop, name), 6: muffled(base, loop)}
        for n, x in outs.items():
            x = np.asarray(x, dtype=float)
            if not loop:
                x = M.fade(x, 0, 0.01)
            save_mp3(level(x, ref), os.path.join(SND, f"{name}_{n}.mp3"), loop)
        lp = " loop" if loop else ""
        alts = []
        for n, an, ad in ALTS:
            alts.append({"n": n, "name": an, "desc": ad + (" (이어지는 소리라 반복 재생됩니다)" if loop else ""),
                         "html": f'<audio controls preload="none"{lp} src="snd/{name}_{n}.mp3" style="width:100%;max-width:520px"></audio>'})
        img, st = frame_for(steps)
        g = steps.split()[0][0]
        it = {"id": name, "group": dict(GROUPS).get(g, "기타"), "title": use,
              "text": f"쓰는 곳: {steps}\n파일: {name}.wav  ·  {'반복되는 소리' if loop else '한 번 나는 소리'}" + (f"\n메모: {memo}" if memo else ""),
              "alts": alts}
        if img:
            it["images"] = [{"src": img, "caption": f"{st} 시안 화면 (이 소리가 나는 장면)"}]
        items.append(it)
        print(name, flush=True)
    order = {g: i for i, (g, _) in enumerate(GROUPS)}
    items.sort(key=lambda it: min(order.get(s[0], 99) for s in [it["text"].split("쓰는 곳: ")[1].split()[0]]))
    data = {
        "id": "jamsang-sfx",
        "title": "잠상 효과음 시안",
        "intro": "소리마다 성격이 다른 시안 6개입니다. 들어 보고 마음에 드는 것을 고르세요. 여러 개를 고르면 섞으라는 뜻으로 읽습니다.\n"
                 "어느 것도 아니면 고르지 말고 코멘트에 원하는 느낌을 적어 주세요(예: '더 짧게', '쇠 소리 말고 나무').\n"
                 "전부 계산으로 만든 소리라 녹음한 소리보다 인공적일 수 있습니다. 크기는 시안끼리 맞춰 두었습니다.",
        "items": items,
    }
    for it in items:
        it["rules"] = ["목소리는 글로만 쓰기로 정함(기침·웅얼거림·속삭임은 이 페이지에 없음)", "크기는 시안끼리 같게 맞춰 두었고, 게임 안 크기는 따로 조절함"]
    json.dump(data, open(os.path.join(H, "data.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(items), "items")


if __name__ == "__main__":
    main()
