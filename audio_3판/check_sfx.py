"""audio_3판/sfx 의 소리마다 파형 + 스펙트로그램을 그려 확인/sheet_*.jpg 로, 루프 이음매를 확인/loops.jpg 로 저장한다."""
import glob
import json
import os
import wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, "확인")
os.makedirs(OUT, exist_ok=True)
for f in glob.glob(os.path.join(OUT, "*.jpg")):
    os.remove(f)
stats = json.load(open(os.path.join(H, "stats.json"), encoding="utf-8"))


def load(name):
    w = wave.open(os.path.join(H, "sfx", name + ".wav"))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32767
    if w.getnchannels() == 2:
        x = x.reshape(-1, 2)
    return x, w.getframerate()


PER = 6
for s0 in range(0, len(stats), PER):
    part = stats[s0:s0 + PER]
    fig, ax = plt.subplots(4, 3, figsize=(18, 11), gridspec_kw=dict(height_ratios=[1, 1.6, 1, 1.6]))
    for a in ax.ravel():
        a.axis("off")
    for k, st in enumerate(part):
        x, sr = load(st["name"])
        m = x if x.ndim == 1 else x.mean(1)
        r, c = (k // 3) * 2, k % 3
        t = np.arange(len(m)) / sr
        a = ax[r][c]
        a.axis("on")
        if x.ndim == 2:
            a.plot(t, x[:, 0], lw=.4, color="#1f77b4")
            a.plot(t, x[:, 1], lw=.4, color="#d62728", alpha=.6)
        else:
            a.plot(t, m, lw=.4, color="#1f77b4")
        a.set_xlim(0, t[-1])
        a.set_ylim(-max(.02, np.abs(x).max()) * 1.1, max(.02, np.abs(x).max()) * 1.1)
        a.set_title(f"{st['name']}  {st['dur']}s  peak {st['peak']} dB  rms {st['rms']} dB" + ("  LOOP" if st["loop"] else ""), fontsize=10)
        a.tick_params(labelsize=7)
        b = ax[r + 1][c]
        b.axis("on")
        nfft = 256 if len(m) < sr * .35 else (512 if len(m) < sr * 1.5 else 1024)
        b.specgram(m + 1e-9 * np.random.randn(len(m)), NFFT=nfft, Fs=sr, noverlap=nfft * 3 // 4, cmap="magma", vmin=-125, vmax=-45)
        b.set_ylim(0, 10000)
        b.set_xlim(0, t[-1])
        b.tick_params(labelsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, f"sheet_{s0 // PER + 1:02d}.jpg"), dpi=80, pil_kwargs=dict(quality=82))
    plt.close(fig)

loops = [s for s in stats if s["loop"]]
fig, ax = plt.subplots(len(loops), 2, figsize=(16, 2.2 * len(loops)))
for k, st in enumerate(loops):
    x, sr = load(st["name"])
    m = x if x.ndim == 1 else x.mean(1)
    w = int(.06 * sr)
    j = np.r_[m[-w:], m[:w]]                       # 끝 60 ms + 처음 60 ms: 가운데가 이음매
    ax[k][0].plot((np.arange(2 * w) - w) / sr * 1000, j, lw=.6)
    ax[k][0].axvline(0, color="r", lw=.6)
    ax[k][0].set_title(f"{st['name']}  seam: end|start (ms)  step x{st['seam_step']}  rough x{st['seam_click']}", fontsize=9)
    w2 = int(1.0 * sr)
    j2 = np.r_[m[-w2:], m[:w2]]
    ax[k][1].specgram(j2, NFFT=1024, Fs=sr, noverlap=768, cmap="magma", vmin=-125, vmax=-45)
    ax[k][1].axvline(1.0, color="c", lw=.6)
    ax[k][1].set_ylim(0, 8000)
    ax[k][1].set_title("last 1 s | first 1 s", fontsize=9)
    for a in ax[k]:
        a.tick_params(labelsize=7)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "loops.jpg"), dpi=80, pil_kwargs=dict(quality=82))
print("sheets:", (len(stats) + PER - 1) // PER, "loops:", len(loops))
