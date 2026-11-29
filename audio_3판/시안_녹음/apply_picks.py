"""검토 페이지에서 고른 효과음을 게임 파일로 만든다 (2026-11-30).
- 저장: feedback/review/current.json (mockup-review). 1번(지금 합성음)을 고른 소리는 그대로 둔다.
- 녹음: raw/의 Freesound HQ 미리듣기를 페이지와 같은 방법(앞 무음 자르기, 길이, 크기를 지금 합성음에 맞춤)으로 다듬고
  48 kHz 16 bit 모노 WAV로 unity/Assets/Resources/Audio/<게임 이름>.wav 에 쓴다. 크기를 맞췄으므로 게임의 음량 값은 그대로.
- 반복 소리(_loop)는 끝 0.6초를 처음에 겹쳐(교차 페이드) 이음매가 튀지 않게 한다.
- 둘을 고른 소리(tank_lid_open)는 겹쳐 섞는다(mockup-review: 여러 개 = 섞기).
실행: python apply_picks.py  -> 바꾼 목록 applied.json
"""
import json
import os
import subprocess

import numpy as np

from queries import Q

H = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(H, "raw")
SFX = os.path.join(H, "..", "sfx")
AUD = os.path.join(H, "..", "..", "unity", "Assets", "Resources", "Audio")
SR = 48000
GAME_NAME = {"door_slam": "door_slam_3", "shutter": "shutter_3", "steps_above": "steps_above_3", "tinnitus": "tinnitus_3"}
LOOPS = {n for n in Q if n.endswith("_loop") or n.startswith("breath_loop")}
SKIP = {"radio_upstairs_loop"}   # 사용자 코멘트: 옛날 팟캐스트 같은 외국어 음성으로 다시 찾기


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


def trim(x, maxdur):
    a = np.abs(x)
    idx = np.nonzero(a > np.max(a) * 0.03)[0]
    if len(idx):
        x = x[max(0, idx[0] - int(0.01 * SR)):]
    n = int(maxdur * SR)
    if len(x) > n:
        x = x[:n].copy()
        f = int(min(0.4, maxdur * 0.15) * SR)
        x[-f:] *= np.linspace(1, 0, f)
    # 끝의 긴 무음 정리
    a = np.abs(x)
    idx = np.nonzero(a > np.max(a) * 0.01)[0]
    if len(idx):
        x = x[: min(len(x), idx[-1] + int(0.15 * SR))]
    return x


def make_loop(x, cross=0.6):
    c = int(cross * SR)
    if len(x) < 3 * c:
        c = len(x) // 4
    head, body, tail = x[:c], x[c:len(x) - c], x[len(x) - c:]
    w = np.linspace(0, 1, c)
    return np.concatenate([tail * (1 - w) + head * w, body]).astype(np.float32)


def write_wav(x, dst):
    x = np.clip(x, -1, 1)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-c:a", "pcm_s16le", dst], input=x.astype(np.float32).tobytes(), check=True)


def main():
    fb = json.load(open(os.path.join(H, "feedback", "review", "current.json"), encoding="utf-8"))
    cand = json.load(open(os.path.join(H, "candidates.json"), encoding="utf-8"))
    done = {}
    for it in fb["items"]:
        name = it["id"]
        picks = [a["n"] for a in it["alts"] if a.get("picked")]
        if name in SKIP or not picks or picks == [1]:
            continue
        loop = name in LOOPS
        maxdur = min(Q[name][1], 20 if loop else Q[name][1])
        ref = active_rms(load(os.path.join(SFX, name + ".wav")))
        parts = []
        for n in picks:
            if n == 1:
                parts.append(load(os.path.join(SFX, name + ".wav")))
                continue
            c = cand[name][n - 2]          # 페이지 번호 n = 후보 순서 + 2
            x = trim(load(os.path.join(RAW, c["file"])), maxdur)
            parts.append(x)
        L = max(len(p) for p in parts)
        x = sum(np.pad(p / active_rms(p), (0, L - len(p))) for p in parts) / len(parts)
        if loop:
            x = make_loop(x)
        x = x * ref / active_rms(x)
        pk = np.max(np.abs(x))
        if pk > 0.89:
            x *= 0.89 / pk
        game = GAME_NAME.get(name, name)
        write_wav(x, os.path.join(AUD, game + ".wav"))
        done[game] = {"picked": picks, "from": [cand[name][n - 2]["page"] if n > 1 else "합성" for n in picks],
                      "titles": [cand[name][n - 2]["title"] if n > 1 else "지금 합성음" for n in picks],
                      "seconds": round(len(x) / SR, 2), "loop": loop}
        print(game, picks, f"{len(x) / SR:.2f}s")
    json.dump(done, open(os.path.join(H, "applied.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(done), "files")


if __name__ == "__main__":
    main()
