"""2026-11-28 the B-3 memory as a video with its sound, for the user (who plays remotely).
Frames and the sound log come from the game (unity Scripts/Dev/MemoryCapture.cs: Time.captureFramerate 30); the sound
track is rebuilt here from the same clips at the logged times: one-shots (muffled ones low-passed like the game's
1400 Hz filter) and the fan loop under the logged muffle level (cutoff 22 kHz -> 650 Hz, volume 1 -> 0.45).
usage: python assets/concept/memory_b3_video.py <capture dir> <out.mp4>"""
import os
import subprocess
import sys
import wave
import numpy as np

cap, out = sys.argv[1], sys.argv[2]
SR, FPS = 44100, 30
AUD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "unity", "Assets", "Resources", "Audio")


def load(name):
    with wave.open(os.path.join(AUD, name + ".wav")) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32767


def lp_block(x, fc, state):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    s = state
    for i, v in enumerate(x):
        s = (1 - a) * v + a * s
        y[i] = s
    return y, s


frames = sorted(f for f in os.listdir(cap) if f.startswith("f") and f.endswith(".png"))
dur = len(frames) / FPS
n = int(dur * SR) + SR
mix = np.zeros(n, np.float32)
log = [l.split("\t") for l in open(os.path.join(cap, "sounds.txt"), encoding="utf-8").read().splitlines() if l]
muffle = [(0.0, 0.0)] + [(float(t), float(v)) for t, nm, v, m, r in log if nm == "muffle"]

# the fan, block by block under the muffle level of that moment
room = load("roomtone")
loop = np.tile(room, n // len(room) + 1)[:n]
B = 441
st = 0.0
mi = 0
for b0 in range(0, n, B):
    t = b0 / SR
    while mi + 1 < len(muffle) and muffle[mi + 1][0] <= t:
        mi += 1
    m = muffle[mi][1]
    fc = 22000 + (650 - 22000) * np.sqrt(m)
    blk, st = lp_block(loop[b0:b0 + B], min(fc, 20000), st)
    mix[b0:b0 + B] += blk * 0.55 * (1 + (0.45 - 1) * m)

for t, nm, v, m, r in log:
    if nm in ("muffle", "roomtone"):
        continue
    x = load(nm) * float(v)
    if m == "1":
        x, _ = lp_block(x, 1400, 0.0)
    i = int(float(t) * SR)
    mix[i:i + len(x)] += x[:max(0, n - i)]

mix = np.clip(mix, -1, 1)
wav = os.path.join(cap, "track.wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
# the editor's game view is wider than 16:9: crop the middle 16:9, 1280x720
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(cap, "f%04d.png"), "-i", wav,
                "-vf", "crop=ih*16/9:ih,scale=1280:720", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                "-c:a", "aac", "-b:a", "160k", "-shortest", out], check=True)
print(out, f"{dur:.1f}s")
