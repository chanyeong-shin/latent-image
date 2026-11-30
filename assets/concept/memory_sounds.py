"""2026-11-28 the game's first sounds, synthesised here (no downloads, so no licence question for the public repo).
Stand-ins that can be swapped later for CC0 recordings (조사_기억장면_연출구현 3-2) with the user's OK.
Levels: peaks around -6 dBFS, the ear ringing much lower (about -20 dBFS peak, 조사 함정 4).
Out: unity/Assets/Resources/Audio/*.wav (44.1 kHz mono 16-bit)"""
import os
import wave
import numpy as np

SR = 44100
H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, "..", "..", "unity", "Assets", "Resources", "Audio")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)


def t(sec):
    return np.arange(int(SR * sec)) / SR


def save(name, x, peak_db=-6.0):
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (peak_db / 20)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    print(name, f"{len(x) / SR:.2f}s")


def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x):
        s = (1 - a) * v + a * s; y[i] = s
    return y


def bandpass(x, lo, hi):
    return onepole_lp(x, hi) - onepole_lp(x, lo)


def env(n, a, d):
    e = np.ones(n)
    na, nd = int(a * SR), int(d * SR)
    e[:na] = np.linspace(0, 1, na)
    e[-nd:] = np.linspace(1, 0, nd) ** 2
    return e


# ear ringing: a thin high tone with a slow beat, rising over 0.4 s, 2.6 s long
tt = t(2.6)
ring = np.sin(2 * np.pi * 6150 * tt) + 0.35 * np.sin(2 * np.pi * 6190 * tt) + 0.08 * np.sin(2 * np.pi * 3075 * tt)
save("tinnitus", ring * env(len(tt), 0.45, 1.2), peak_db=-20)

# film camera shutter: curtain release click, a short whir, the second curtain click (about 60 ms apart)
def click(sec, f, decay):
    tt = t(sec)
    n = rng.normal(0, 1, len(tt))
    return (bandpass(n, f * 0.5, f * 1.6) + 0.6 * np.sin(2 * np.pi * f * 0.7 * tt)) * np.exp(-tt / decay)

sh = np.zeros(int(SR * 0.25))
c1 = click(0.05, 3200, 0.006); sh[:len(c1)] += c1
whir = bandpass(rng.normal(0, 1, int(SR * 0.05)), 900, 2600) * 0.25
sh[int(SR * 0.008):int(SR * 0.008) + len(whir)] += whir
c2 = click(0.08, 2200, 0.012); o = int(SR * 0.062); sh[o:o + len(c2)] += c2 * 1.2
save("shutter", sh, -5)

# pouring liquid: filtered noise with a bubbly wobble, 0.7 s
tt = t(0.7)
n = bandpass(rng.normal(0, 1, len(tt)), 300, 2400)
wob = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * (9 + 3 * np.sin(2 * np.pi * 1.3 * tt)) * tt))
save("pour", n * wob * env(len(tt), 0.06, 0.25), -10)

# small glass 'ting': inharmonic partials decaying
tt = t(1.4)
g = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt / d) for f, a, d in [(2637, 1, 0.5), (4105, 0.5, 0.3), (6290, 0.3, 0.18), (7950, 0.15, 0.1)])
g[:40] *= np.linspace(0, 1, 40)
save("glass_ting", g, -12)

# paper brushing / folding away: a short band-passed swish
tt = t(0.32)
p = bandpass(rng.normal(0, 1, len(tt)), 1500, 7000) * np.sin(np.pi * tt / tt[-1]) ** 1.5
save("paper", p, -12)

# safelight relay tick
tt = t(0.03)
save("tick", click(0.03, 4200, 0.003), -14)

# room tone: exhaust fan hum and air, a 6 s loop (the ends cross-faded so it loops cleanly)
L = 6.0; tt = t(L + 0.5)
air = onepole_lp(rng.normal(0, 1, len(tt)), 380) * 3
hum = 0.25 * np.sin(2 * np.pi * 50 * tt) + 0.12 * np.sin(2 * np.pi * 100 * tt) + 0.06 * np.sin(2 * np.pi * 150 * tt)
blade = 1 + 0.15 * np.sin(2 * np.pi * 23 * tt)
x = (air + hum) * blade
n0 = int(SR * L); xf = int(SR * 0.5)
loop = x[:n0].copy()
fade = np.linspace(0, 1, xf)
loop[:xf] = loop[:xf] * fade + x[n0:n0 + xf] * (1 - fade)
save("roomtone", loop, -18)

# steel door slam (for the opening: 다듬기 2번, with the screen shake): low thump and a metal ring
tt = t(1.6)
thump = np.sin(2 * np.pi * (70 * np.exp(-tt * 3) + 38) * tt) * np.exp(-tt / 0.18)
ringm = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt / d) for f, a, d in [(212, 0.3, 0.6), (437, 0.2, 0.45), (911, 0.12, 0.3), (1630, 0.06, 0.2)])
hit = bandpass(rng.normal(0, 1, len(tt)), 200, 3000) * np.exp(-tt / 0.02)
save("door_slam", thump + ringm + 0.5 * hit, -3)

# 2026-11-28 B-1 (the father's night): a picture frame's glass breaking, a calendar page torn, a bottle knocking
tt = t(1.3)
shards = np.zeros(len(tt))
hitn = bandpass(rng.normal(0, 1, len(tt)), 1800, 9000) * np.exp(-tt / 0.05)
shards += hitn
for k in range(26):                                   # small pieces falling and tinkling
    o = int(SR * (0.03 + rng.uniform(0, 0.9) ** 1.6))
    f = rng.uniform(2500, 7500); d = rng.uniform(0.02, 0.09); a = rng.uniform(0.15, 0.5) * np.exp(-o / SR * 2)
    n = int(SR * d * 5)
    seg = a * np.sin(2 * np.pi * f * np.arange(n) / SR) * np.exp(-np.arange(n) / SR / d)
    shards[o:o + n] += seg[:len(shards) - o]
shards += 0.6 * np.sin(2 * np.pi * 90 * tt) * np.exp(-tt / 0.04)   # the frame's wood hitting the floor
save("glass_break", shards, -4)

tt = t(0.55)
tear = bandpass(rng.normal(0, 1, len(tt)), 700, 6000)
crackle = (rng.uniform(0, 1, len(tt)) > 0.985) * rng.normal(0, 3, len(tt))
save("paper_tear", (tear * 0.6 + bandpass(crackle, 900, 5000)) * env(len(tt), 0.02, 0.15), -9)

tt = t(0.9)
save("bottle", sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt / d) for f, a, d in [(1180, 1, 0.25), (2930, 0.4, 0.12), (520, 0.5, 0.15)])
     + 0.4 * bandpass(rng.normal(0, 1, len(tt)), 400, 3000) * np.exp(-tt / 0.01), -10)

# 2026-11-28 father event (흐름_재설계 6장): footsteps above and down the stairs, three knocks on the steel door, the
# lever caught by the timer lock, a photo pushed in under the door, steps going away
def step(len_s, f0, scuff):
    tt = t(len_s)
    th = np.sin(2 * np.pi * (f0 * (1 + 0.6 * np.exp(-tt * 30))) * tt) * np.exp(-tt / 0.05)
    sc = bandpass(rng.normal(0, 1, len(tt)), 300, 2500) * np.exp(-tt / 0.03) * scuff
    return th + sc


def walk(times, gains, f0, scuff, total, lp=None):
    x = np.zeros(int(SR * total))
    for tm, gn in zip(times, gains):
        s = step(0.35, f0 * rng.uniform(0.9, 1.1), scuff) * gn
        i = int(tm * SR); x[i:i + len(s)] += s[:len(x) - i]
    return onepole_lp(x, lp) if lp else x


save("steps_above", walk([0.1, 0.75, 1.4, 2.05], [1, 1, 0.9, 0.8], 70, 0.15, 2.6, lp=500), -14)          # through the ceiling
save("steps_stairs", walk([0.1, 0.62, 1.12, 1.6, 2.06, 2.5, 2.92], [0.35, 0.45, 0.55, 0.68, 0.8, 0.92, 1], 95, 0.5, 3.4), -8)
save("steps_away", walk([0.1, 0.55, 1.02, 1.5, 1.98, 2.5], [1, 0.85, 0.7, 0.55, 0.4, 0.28], 95, 0.5, 3.0), -11)
tt = t(0.25)
k1 = (np.sin(2 * np.pi * 140 * tt) * np.exp(-tt / 0.04) + 0.5 * np.sin(2 * np.pi * 610 * tt) * np.exp(-tt / 0.06)
      + 0.3 * bandpass(rng.normal(0, 1, len(tt)), 800, 4000) * np.exp(-tt / 0.008))
kn = np.zeros(int(SR * 1.3))
for tm in (0.05, 0.42, 0.79):
    i = int(tm * SR); kn[i:i + len(k1)] += k1
save("knock", kn, -5)
tt = t(0.9)
rattle = bandpass(rng.normal(0, 1, len(tt)), 1500, 6000) * (np.abs(np.sin(2 * np.pi * 18 * tt)) ** 4) * np.exp(-tt / 0.3) * 0.4
clunk = np.zeros(len(tt)); i = int(0.42 * SR)
cl = (np.sin(2 * np.pi * 180 * t(0.3)) * np.exp(-t(0.3) / 0.05) + 0.6 * np.sin(2 * np.pi * 1250 * t(0.3)) * np.exp(-t(0.3) / 0.04))
clunk[i:i + len(cl)] += cl
save("lever_lock", rattle + clunk, -6)
tt = t(1.3)
slide = bandpass(rng.normal(0, 1, len(tt)), 900, 5000) * (0.5 + 0.5 * np.sin(np.pi * tt / tt[-1])) * env(len(tt), 0.08, 0.3)
save("paper_slide", slide, -12)
