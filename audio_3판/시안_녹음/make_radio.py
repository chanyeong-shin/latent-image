"""위층 라디오 2차 후보 (2026-11-30, 사용자 코멘트 "옛날 팟캐스트 느낌의 음성 없나? 외국어로").
CC0 옛 외국어 방송 녹음이 거의 없어, 퍼블릭 도메인 낭독(LibriVox)과 Freesound CC0 라디오 녹음을 옛 라디오 소리로 다듬는다:
대역 300~3400 Hz, 살짝 찌그러짐, 60 Hz 웅웅거림과 지직거림, 아주 느린 음높이 흔들림. 30초 반복(끝 1초 교차 페이드).
게임에 넣을 때는 '위층에서 먹먹하게'를 위해 높은 소리를 더 깎는다(apply 단계).
실행: python make_radio.py -> snd/radio_upstairs_loop_<n>.mp3, radio.json
"""
import json
import os
import subprocess

import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, "raw_radio")
SND = os.path.join(H, "snd")
SR = 48000
SRC = [  # (n, file, start s, seconds, name, desc, src_url, license)
    (2, "de.mp3", 40, 30, "독일어 낭독 (옛 라디오 처리)", "푸시킨 단편 독일어 낭독. 남자 목소리가 차분히 읽는다.",
     "https://archive.org/details/ausgewahlte_erzahlungen_puschkin_1505_librivox", "퍼블릭 도메인(LibriVox)"),
    (3, "fr.mp3", 25, 30, "프랑스어 낭독 (옛 라디오 처리)", "라퐁텐 우화 프랑스어 낭독.",
     "https://archive.org/details/fables_lafontaine_02_librivox", "퍼블릭 도메인(LibriVox)"),
    (4, "fs436431.mp3", 0, 18, "독일 라디오 방송 목소리", "실제 독일 라디오의 진행자 목소리(짧아서 18초 반복).",
     "https://freesound.org/s/436431/", "CC0"),
    (5, "fs451098.mp3", 20, 30, "아랍어 확성기·라디오 목소리", "모로코 시장의 라디오·확성기 말소리. 거리 소리가 조금 섞임.",
     "https://freesound.org/s/451098/", "CC0"),
    (6, "fs423446.mp3", 0, 15.5, "공장에서 틀어 둔 옛 라디오", "스리랑카 재봉 공장의 낡은 라디오(음악과 말이 섞임, 15초 반복).",
     "https://freesound.org/s/423446/", "CC0"),
]


def load(path, ss, t):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(ss), "-t", str(t), "-i", path, "-ac", "1", "-ar", str(SR),
                        "-af", "highpass=f=300,lowpass=f=3400,highpass=f=300,lowpass=f=3400", "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def oldify(x, seed):
    rng = np.random.default_rng(seed)
    x = x / (np.max(np.abs(x)) + 1e-9)
    x = np.tanh(x * 1.8) / np.tanh(1.8)                       # 낡은 앰프의 찌그러짐
    t = np.arange(len(x)) / SR
    hum = 0.012 * np.sin(2 * np.pi * 60 * t) + 0.006 * np.sin(2 * np.pi * 120 * t)
    hiss = rng.normal(0, 0.01, len(x))
    crackle = np.zeros(len(x)); idx = rng.integers(0, len(x), int(len(x) / SR * 6)); crackle[idx] = rng.normal(0, 0.25, len(idx))
    y = x * 0.8 + hum + hiss + np.convolve(crackle, np.hanning(24), "same")
    return y.astype(np.float32)


def loopify(x, c=1.0):
    c = int(c * SR)
    w = np.linspace(0, 1, c)
    return np.concatenate([x[-c:] * (1 - w) + x[:c] * w, x[c:-c]]).astype(np.float32)


def save(x, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "128k", dst],
                   input=x.astype(np.float32).tobytes(), check=True)


ref = None
out = {}
for n, f, ss, t, name, desc, url, lic in SRC:
    x = loopify(oldify(load(os.path.join(R, f), ss, t), n))
    rms = float(np.sqrt(np.mean(x ** 2)))
    x = x * (0.08 / rms)                                         # 페이지에서 같은 크기로
    x *= min(1.0, 0.89 / np.max(np.abs(x)))
    save(x, os.path.join(SND, f"radio_upstairs_loop_{n}.mp3"))
    np.save(os.path.join(R, f"radio_{n}.npy"), x)
    out[n] = {"name": name, "desc": desc, "url": url, "license": lic, "seconds": round(len(x) / SR, 1)}
    print(n, name, out[n]["seconds"])
json.dump(out, open(os.path.join(H, "radio.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
