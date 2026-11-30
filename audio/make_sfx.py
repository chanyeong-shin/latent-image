"""3판 「잠상 : 닫힌 방의 기억」 효과음 합성 (2026-11-29).
docs/기획/적용_계획_2026-11-29.md 2-4절의 새 소리 27종(S01~S27)과 docs/기획/확정_연출_체크리스트.md의 [소리] 표기를 파일로 만든다.
이전 방법(assets/concept/memory_sounds.py: numpy 절차 합성, 내려받기 없음)을 그대로 잇되 48 kHz, 방 울림, 변주를 더했다.

실행:  python make_sfx.py            -> sfx/*.wav, stats.json, 목록.md
       python check_sfx.py           -> 확인/*.jpg (파형 + 스펙트로그램)
형식: 48 kHz 16 bit WAV. 한 번 나는 소리는 모노, 루프·분위기음 일부는 스테레오. 피크 -3 dBFS 이하.
난수 씨앗이 고정이라 다시 돌리면 같은 파일이 나온다.
"""
import json
import os
import wave
import zlib
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, "sfx")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(29)


# ---------------------------------------------------------------- 기본 도구
def T(sec):
    return np.arange(int(SR * sec)) / SR


def N(n):
    return rng.standard_normal(int(n))


def bp(x, lo, hi, o=3):
    return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)


def lp(x, f, o=3):
    return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x, axis=0)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x, axis=0)


def modal(dur, modes, att=0.0008):
    """감쇠 사인 합. modes = [(주파수, 크기, 감쇠 시간 상수 초)]"""
    t = T(dur)
    y = np.zeros(len(t))
    for f, a, d in modes:
        y += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 2 * np.pi)) * np.exp(-t / d)
    na = max(2, int(att * SR))
    y[:na] *= np.linspace(0, 1, na)
    nd = max(2, int(min(0.02, dur * 0.2) * SR))                              # 잘린 끝에서 '딱' 하지 않게
    y[-nd:] *= np.linspace(1, 0, nd)
    return y


def nb(dur, lo, hi, decay, o=2):
    """띠 거른 잡음의 짧은 터짐"""
    t = T(dur)
    return bp(N(len(t)), lo, hi, o) * np.exp(-t / decay)


def put(buf, seg, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    m = min(len(seg), len(buf) - i)
    buf[i:i + m] += g * seg[:m]


def cput(buf, seg, t, g=1.0):
    """루프용: 끝을 넘으면 앞으로 돌려 넣는다"""
    i = int(t * SR) % len(buf)
    idx = (i + np.arange(len(seg))) % len(buf)
    np.add.at(buf, idx, g * seg)


def fade(x, a=0.0, d=0.0):
    x = x.copy()
    na, nd = int(a * SR), int(d * SR)
    if na > 1:
        x[:na] = (x[:na].T * np.linspace(0, 1, na)).T
    if nd > 1:
        x[-nd:] = (x[-nd:].T * np.linspace(1, 0, nd) ** 2).T
    return x


def hump(n, skew=1.0, p=1.0):
    """0 -> 1 -> 0 봉우리. skew < 1 이면 앞쪽이 빠르다"""
    u = np.linspace(0, 1, int(n)) ** skew
    return np.sin(np.pi * u) ** p


def pnoise(n, lo, hi, so=4, seed=None):
    """주기 잡음(길이 n으로 이음매 없이 반복됨). 주파수 영역에서 띠 모양을 만든다"""
    r = rng if seed is None else np.random.default_rng(seed)
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = 1e-6
    mag = 1 / np.sqrt(1 + (lo / f) ** so) / np.sqrt(1 + (f / hi) ** so)
    X = mag * np.exp(1j * r.uniform(0, 2 * np.pi, len(f)))
    X[0] = 0
    x = np.fft.irfft(X, n)
    return x / (x.std() + 1e-12)


def cfilt(x, lo, hi, so=4):
    """루프용 순환 필터(이음매를 깨지 않음)"""
    n = len(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = 1e-6
    mag = 1 / np.sqrt(1 + (lo / f) ** so) / np.sqrt(1 + (f / hi) ** so)
    return np.fft.irfft(np.fft.rfft(x, axis=0).T * mag, n).T


_ir = {}


def room_ir(rt):
    """콘크리트 지하실: 초기 반사 몇 개 + 짧고 어두운 꼬리"""
    if rt not in _ir:
        r = np.random.default_rng(1234)
        n = int(rt * 1.4 * SR)
        t = np.arange(n) / SR
        ir = r.standard_normal(n) * np.exp(-6.9 * t / rt)
        ir = bp(ir, 180, 4200)
        ir[:int(0.006 * SR)] = 0
        ir /= np.sqrt((ir ** 2).sum())
        for ms, g in ((7, .5), (12.5, -.38), (19, .3), (27, -.22), (36, .16)):
            ir[int(ms / 1000 * SR)] += g
        _ir[rt] = ir
    return _ir[rt]


def rv(x, wet=0.14, rt=0.45):
    ir = room_ir(rt)
    x = fade(x, 0, 0.012)
    y = np.zeros(len(x) + len(ir))
    y[:len(x)] = x
    c = fftconvolve(x, ir)
    y[:len(c)] += wet * c[:len(y)]
    return y


def rv_loop(x, wet=0.12, rt=0.45):
    """루프용 순환 잔향"""
    ir = room_ir(rt)
    n = len(x)
    k = np.zeros(n)
    np.add.at(k, np.arange(len(ir)) % n, ir)
    K = np.fft.rfft(k)
    if x.ndim == 1:
        return x + wet * np.fft.irfft(np.fft.rfft(x) * K, n)
    return x + wet * np.stack([np.fft.irfft(np.fft.rfft(x[:, c]) * K, n) for c in range(x.shape[1])], 1)


def pulses(dur, f_fn, jit=0.08, ajit=0.3):
    """붙었다 미끄러지는(끼익) 소리의 원천: 간격이 흔들리는 임펄스 열"""
    n = int(dur * SR)
    imp = np.zeros(n)
    pos = 0.0
    while pos < dur:
        imp[int(pos * SR)] += 1 + ajit * rng.standard_normal()
        pos += max(0.0004, (1 / f_fn(pos / dur)) * (1 + jit * rng.standard_normal()))
    return imp


def creak(dur, f_fn, res, jit=0.08, kd=0.03):
    imp = pulses(dur, f_fn, jit)
    return fftconvolve(imp, modal(kd, res, att=0.0002))[:len(imp)]


def ratchet(times, kernel_fn, total, amps=None):
    x = np.zeros(int(total * SR))
    for i, tm in enumerate(times):
        put(x, kernel_fn(), tm, 1.0 if amps is None else amps[i])
    return x


def tick_k(f=3200, d=0.004, body=900, bd=0.012, nz=0.5):
    def k():
        j = rng.uniform(0.95, 1.05)
        return modal(0.06, [(f * j, 1, d), (f * 1.62 * j, .5, d * .7), (body * j, .6, bd)]) + nz * nb(0.06, f * .6, f * 2.2, d * .6)
    return k


def bubbles(dur, count, flo, fhi, t0=0.0, t1=None, g=1.0):
    x = np.zeros(int(dur * SR))
    t1 = dur if t1 is None else t1
    for _ in range(count):
        f = np.exp(rng.uniform(np.log(flo), np.log(fhi)))
        d = rng.uniform(0.008, 0.03)
        tt = T(d * 5)
        seg = np.sin(2 * np.pi * f * (1 + 0.25 * tt / tt[-1]) * tt) * np.exp(-tt / d)
        seg[:24] *= np.linspace(0, 1, 24)
        put(x, seg, rng.uniform(t0, max(t0 + 0.01, t1 - d * 5)), g * rng.uniform(0.3, 1))
    return x


# ---------------------------------------------------------------- 문·빗장·노크·발소리
DOOR = [(212, .30, .55), (437, .2, .4), (911, .12, .26), (1630, .06, .16)]


def s_door_slam():                      # 쾅
    t = T(1.4)
    thump = np.sin(2 * np.pi * (72 * np.exp(-t * 3) + 38) * t) * np.exp(-t / 0.17)
    x = thump + modal(1.4, DOOR) + 0.55 * nb(1.4, 200, 3200, 0.02)
    put(x, modal(0.2, [(1250, .25, .03), (2300, .15, .02), (180, .3, .05)]) + .2 * nb(.2, 1500, 5000, .006), 0.045)   # 걸쇠
    put(x, modal(0.2, [(640, .08, .05), (980, .06, .04)]), 0.16)                                                     # 문틀 떨림
    return rv(x, 0.30, 0.7)


def s_door_thud():                      # 툭: 제 무게로 닫혀 오다 문틀에 닿고 멈춤
    t = T(0.5)
    x = np.sin(2 * np.pi * (95 * np.exp(-t * 8) + 60) * t) * np.exp(-t / 0.05)
    x += 0.35 * lp(nb(0.5, 150, 900, 0.015), 1200) + 0.12 * modal(0.5, [(212, 1, .12), (437, .5, .08)])
    return rv(x, 0.16, 0.45)


def bolt_clunk(g=1.0):
    return g * (modal(0.5, [(88, .7, .05), (180, 1, .09), (420, .6, .07), (950, .45, .05), (1700, .3, .035), (2600, .2, .025)])
                + 0.5 * nb(0.5, 600, 5000, 0.008)) + 0.25 * modal(0.5, DOOR[:2])


def s_bolt_lock():                      # 철컥: 빗장을 밀어 넣는 긁힘 + 걸리는 쇳소리
    x = np.zeros(int(0.9 * SR))
    scr = bp(N(int(.13 * SR)), 1400, 5200) * hump(int(.13 * SR), .7) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 55 * T(.13))))
    put(x, scr, 0.0, 0.28)
    put(x, modal(.1, [(1900, .5, .012), (3100, .3, .008)]), 0.0, 0.5)
    put(x, bolt_clunk(), 0.135)
    put(x, modal(.2, [(1250, .3, .03), (2050, .2, .02)]), 0.2, 0.3)       # 튕겨 한 번 더
    return rv(x, 0.22, 0.55)


def s_bolt_rattle():                    # 덜그럭: 눌러도 안 열림(헐겁게 두세 번)
    x = np.zeros(int(0.7 * SR))
    for tm, g in ((0.0, .8), (0.11, 1), (0.25, .55)):
        put(x, modal(.2, [(180, .5, .04), (950 * rng.uniform(.95, 1.05), .6, .03), (1700, .5, .02), (2600, .3, .015)])
            + .4 * nb(.2, 1200, 5000, .006), tm, g)
    return rv(x, 0.18, 0.5)


def hinge(dur, lo=55, hi=120):
    w = lp(N(int(dur * SR)), 3, 1)
    w = w / (np.abs(w).max() + 1e-9)
    f = lambda u: lo + (hi - lo) * (0.5 + 0.5 * w[min(len(w) - 1, int(u * len(w)))]) * (0.6 + 0.4 * u)
    c = creak(dur, f, [(410, 1, .012), (880, .7, .009), (1650, .5, .006), (2600, .3, .004)], jit=0.12)
    return c * hump(len(c), .8, .7)


def s_door_open_heavy():                # 무거운 철문이 열리는 소리: 손잡이 걸쇠 + 경첩
    x = np.zeros(int(2.0 * SR))
    put(x, bolt_clunk(.7), 0.0)
    put(x, hinge(1.35), 0.28, 0.3)
    put(x, lp(N(int(1.3 * SR)), 180) * hump(int(1.3 * SR)) * 2.5, 0.3, 0.12)     # 무게가 움직이는 낮은 울림
    return rv(x, 0.24, 0.65)


def s_door_unlock_open():               # 엔딩: 빗장이 풀리고 문이 열린다(철컥 + 짧은 경첩)
    x = np.zeros(int(1.9 * SR))
    scr = bp(N(int(.16 * SR)), 1200, 4800) * hump(int(.16 * SR), 1.3)
    put(x, scr, 0.0, 0.25)
    put(x, bolt_clunk(), 0.17)
    put(x, hinge(0.95, 50, 105), 0.62, 0.26)
    return rv(x, 0.26, 0.7)


def knock_hit(g=1.0):
    j = rng.uniform(0.96, 1.04)
    k = (modal(0.4, [(105 * j, 1, .055), (188 * j, .7, .05), (212, .22, .22), (437, .1, .15)])
         + 0.5 * nb(0.4, 280, 1500, 0.007))
    return g * lp(k, 2400)


def s_knock3():                         # 똑, 똑, 똑: 철문 너머 주먹(저역 중심 세 번)
    x = np.zeros(int(1.5 * SR))
    for tm, g in ((0.0, .9), (0.37, 1.0), (0.78, .8)):
        put(x, knock_hit(g), tm)
    return rv(x, 0.26, 0.6)


def s_knock2():                         # 똑, 똑
    x = np.zeros(int(1.1 * SR))
    for tm, g in ((0.0, 1.0), (0.44, .82)):
        put(x, knock_hit(g), tm)
    return rv(x, 0.26, 0.6)


def step(f0=95, scuff=0.5, toe=0.5):
    j = rng.uniform(0.9, 1.1)
    t = T(0.3)
    heel = np.sin(2 * np.pi * (f0 * j * (1 + 0.6 * np.exp(-t * 30))) * t) * np.exp(-t / 0.045)
    x = heel + scuff * nb(0.3, 300, 2600, rng.uniform(.015, .03)) + 0.15 * modal(.3, [(310 * j, 1, .03)])
    put(x, 0.6 * nb(0.2, 500, 3500, 0.012) + 0.4 * modal(.2, [(150 * j, 1, .03)]), rng.uniform(.06, .085), toe)
    return x


def walk(times, gains, total, **kw):
    x = np.zeros(int(total * SR))
    for tm, g in zip(times, gains):
        put(x, step(**kw), tm + rng.uniform(-.02, .02), g)
    return x


def s_steps_stairs_down():              # 문 밖 계단을 내려오는 발소리(다가옴)
    tm = np.cumsum([0.1, .56, .52, .5, .5, .47, .46, .5])
    x = walk(tm, np.linspace(.3, 1, 8), 4.4)
    return lp(rv(x, 0.32, 0.7), 2200)


def s_steps_stairs_up():                # 계단을 올라가는 발소리(멀어짐)
    tm = np.cumsum([0.1, .5, .5, .52, .52, .55, .56, .58])
    x = walk(tm, np.linspace(1, .22, 8), 4.6)
    return lp(rv(x, 0.34, 0.7), 2000)


def s_steps_self():                     # 도윤이 계단을 내려감(가까움, 프롤로그 끝)
    tm = np.cumsum([0.08, .6, .58, .6, .57, .6])
    return rv(walk(tm, [.85, 1, .9, 1, .88, .95], 3.6, scuff=.7), 0.2, 0.55)


def s_steps_above():                    # 천장 너머 발소리(먹먹)
    tm = np.cumsum([0.1, .66, .64, .68])
    x = walk(tm, [1, .95, .9, .8], 2.9, f0=62, scuff=.15, toe=.3)
    return lp(rv(x, 0.2, 0.5), 420)


# ---------------------------------------------------------------- 스위치·차단기·등·환풍기
def s_switch_click():                   # 딸깍(환풍기·안전등 스위치 공용)
    x = np.zeros(int(0.2 * SR))
    put(x, modal(.08, [(2500, 1, .004), (4200, .6, .003), (700, .5, .01)]) + .5 * nb(.08, 1500, 7000, .002), 0, .7)
    put(x, modal(.1, [(1900, 1, .006), (3300, .5, .004), (520, .7, .014)]) + .5 * nb(.1, 1200, 6000, .003), 0.028)
    return rv(x, 0.08, 0.35)


def s_pull_cord():                      # 전구 줄 당김: 구슬 줄 긁힘 + 딸깍 + 줄 놓임
    x = np.zeros(int(0.6 * SR))
    tm = np.cumsum(rng.uniform(.008, .016, 9))
    put(x, ratchet(tm, tick_k(4800, .002, 1500, .004, .3), .2, rng.uniform(.3, .7, 9)), 0, .35)
    put(x, modal(.2, [(1750, 1, .02), (2900, .6, .012), (620, .7, .02), (4300, .3, .008)]) + .5 * nb(.2, 1500, 6000, .003), .15)
    tm = np.cumsum(rng.uniform(.01, .02, 6))
    put(x, ratchet(tm, tick_k(5200, .002, 1700, .004, .3), .2, rng.uniform(.2, .5, 6)), .23, .3)
    return rv(x, 0.1, 0.4)


def s_breaker_trip():                   # 탁: 차단기가 떨어짐(용수철이 튕김)
    x = (modal(.3, [(160, .8, .03), (900, 1, .018), (2100, .7, .012), (3400, .4, .008)]) + .9 * nb(.3, 1500, 6500, .004))
    put(x, modal(.1, [(1300, 1, .01), (2600, .5, .006)]), 0.022, .35)
    return rv(x, 0.16, 0.45)


def s_breaker_on():                     # 딸깍·탁: 차단기를 올림(걸리기 전 저항 + 걸림)
    x = np.zeros(int(0.45 * SR))
    put(x, modal(.1, [(1500, 1, .008), (2800, .5, .005)]) + .4 * nb(.1, 1200, 5000, .004), 0, .35)
    put(x, bp(N(int(.06 * SR)), 900, 3000) * hump(int(.06 * SR)), .012, .08)
    put(x, modal(.3, [(140, .9, .035), (780, 1, .02), (1850, .7, .014), (3100, .4, .009)]) + .8 * nb(.3, 1300, 6000, .004), .075)
    return rv(x, 0.16, 0.45)


def s_lamp_buzz_on():                   # 지잉: 낡은 표지등이 두 번 깜박이다 켜짐
    t = T(1.6)
    saw = sum(np.sin(2 * np.pi * 100 * k * t) / k for k in range(1, 24))
    buzz = bp(saw, 150, 5000, 1) + 0.25 * bp(N(len(t)), 2500, 7000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 100 * t)))
    e = np.zeros(len(t))
    for a, b, g in ((.02, .1, .7), (.24, .36, .85), (.52, 1.6, 1)):
        e[int(a * SR):int(b * SR)] = g
    e = lp(e, 60, 1)
    e[int(.52 * SR):] *= np.exp(-(t[int(.52 * SR):] - .52) / 0.45) * .8 + .2
    x = buzz * e
    for tm in (.02, .24, .52):
        put(x, modal(.05, [(3200, 1, .003), (5100, .5, .002)]) + nb(.05, 2000, 8000, .002), tm, 2.5)
    return fade(rv(x, 0.08, 0.4), 0, .35)


def s_lamp_tick():                      # 틱: 등이 잠깐 켜졌다 꺼지는 릴레이
    return rv(modal(.08, [(4200, 1, .003), (2950, .7, .004), (1100, .4, .008)]) + .6 * nb(.08, 2000, 8000, .002), .08, .35)


def fan_core(n, f, lvl, seed):
    """f, lvl: 길이 n 배열(전원 주파수, 세기). 모터 웅 + 날개 바람"""
    ph = 2 * np.pi * np.cumsum(f) / SR
    hum = np.sin(ph) + .45 * np.sin(2 * ph + .7) + .2 * np.sin(3 * ph + 1.9) + .08 * np.sin(6 * ph)
    r = np.random.default_rng(seed)
    air = lp(r.standard_normal(n), 420) * 4 + bp(r.standard_normal(n), 1200, 3200, 2) * .12
    blade = 1 + 0.16 * np.sin(0.46 * ph)
    return (0.5 * hum + air * blade) * lvl


def s_fan_start():                      # 고친 뒤 켜짐: 웅 하고 올라감
    n = int(2.8 * SR)
    t = np.arange(n) / SR
    u = 1 - np.exp(-t / 0.45)
    x = fan_core(n, 50 * u, u ** 1.5, 5)
    put(x, modal(.1, [(140, 1, .03), (900, .4, .01)]), 0.0, .5)          # 모터가 걸리는 툭
    return fade(rv(x, 0.12, 0.45)[:n], 0.005, 0.7)


def s_fan_rattle_stop():                # 덜덜덜덜 -> 느려져 멎음 (b-04: 2초쯤 덜덜거리다 멈춤)
    n = int(3.1 * SR)
    t = np.arange(n) / SR
    run = np.clip(t / 0.18, 0, 1) * np.where(t < 2.0, 1, np.clip(1 - (t - 2.0) / 0.85, 0, 1) ** 1.4)
    strain = 0.72 + 0.07 * np.sin(2 * np.pi * 1.7 * t) + 0.05 * np.sin(2 * np.pi * 4.3 * t + 1)
    x = fan_core(n, 50 * strain * run, run ** 1.2, 6) * 0.8
    pos, iv = 0.07, 0.085
    grille = [620, 1150, 1840, 2700, 3900]
    while pos < 2.9:
        k = rng.integers(0, 3)
        fs = [grille[k] * rng.uniform(.96, 1.04), grille[k + 1] * rng.uniform(.96, 1.04), grille[k + 2] * rng.uniform(.96, 1.04)]
        hit = modal(.12, [(fs[0], 1, rng.uniform(.01, .025)), (fs[1], .7, .012), (fs[2], .4, .008), (230, .8, .02)]) + .7 * nb(.12, 700, 5200, .006)
        g = rng.uniform(0.35, 1.0) * (1 if pos < 2.0 else max(.25, 1 - (pos - 2.0) / 1.0))
        put(x, hit, pos, 2.2 * g)
        if rng.uniform() < 0.25:
            put(x, hit, pos + rng.uniform(.018, .03), 1.1 * g)             # 헐거운 망이 두 번 튐
        gap = iv * rng.uniform(0.62, 1.4)
        if pos > 2.0:
            iv *= 1.3
        pos += gap
    return rv(x, 0.14, 0.45)


def s_fan_loop():                       # 웅— 고르게 도는 환풍기(8초 루프, 스테레오)
    n = 8 * SR
    t = np.arange(n) / SR
    hum = np.sin(2 * np.pi * 50 * t) + .45 * np.sin(2 * np.pi * 100 * t + .7) + .2 * np.sin(2 * np.pi * 150 * t + 1.9) + .08 * np.sin(2 * np.pi * 300 * t)
    blade = 1 + 0.13 * np.sin(2 * np.pi * 23 * t) + 0.04 * np.sin(2 * np.pi * 0.25 * t)
    com = pnoise(n, 30, 420, seed=11) * 1.5
    ch = []
    for s in (12, 13):
        air = com + pnoise(n, 30, 420, seed=s) * 1.1 + pnoise(n, 1200, 3800, 2, seed=s + 10) * .16
        ch.append((0.5 * hum + air * blade))
    return rv_loop(np.stack(ch, 1), 0.1, 0.45)


# ---------------------------------------------------------------- 서랍·열쇠·탱크·병
def s_drawer_locked():                  # 덜컥: 잠긴 서랍을 당김
    x = np.zeros(int(0.5 * SR))
    for tm, g in ((0, 1), (0.075, .55)):
        put(x, modal(.25, [(175, 1, .04), (335, .7, .03), (620, .4, .02), (2200, .25, .012), (3150, .15, .009)])
            + .5 * nb(.25, 400, 3500, .006), tm, g)
    return rv(x, 0.14, 0.4)


def s_drawer_open():                    # 드르륵: 나무 서랍이 끌려 나옴
    n = int(0.75 * SR)
    t = np.arange(n) / SR
    rub = bp(N(n), 120, 900, 4) * (0.55 + 0.45 * np.abs(lp(N(n), 45, 1)) * 12).clip(0, 2) * hump(n, .6, .6)
    gr = fftconvolve(pulses(.75, lambda u: 38 + 25 * np.sin(np.pi * u), .25), modal(.03, [(260, 1, .01), (540, .6, .007), (1200, .3, .004)]))[:n]
    x = rub + 0.35 * gr * hump(n, .6, .6)
    put(x, modal(.2, [(150, 1, .04), (300, .6, .03), (700, .3, .015)]) + .4 * nb(.2, 300, 2500, .006), 0.68, 1.6)   # 끝에 닿는 턱
    return rv(x, 0.14, 0.4)


def s_key_pickup():                     # 짤랑: 탱크 안의 열쇠를 집음
    x = np.zeros(int(0.8 * SR))
    for tm in (0, .045, .09, .17, .3):
        f = rng.uniform(3400, 5200)
        put(x, modal(.5, [(f, 1, rng.uniform(.05, .12)), (f * 1.47, .6, .05), (f * 2.09, .35, .03), (f * .52, .3, .03)]) + .3 * nb(.5, 3000, 9000, .003),
            tm, rng.uniform(.4, 1))
    put(x, modal(.2, [(520, 1, .03), (870, .6, .02)]), 0.0, .5)             # 탱크 벽에 닿는 속 빈 소리
    return rv(x, 0.12, 0.4)


def s_key_unlock():                     # 열쇠를 꽂고 돌림
    x = np.zeros(int(0.75 * SR))
    tm = np.cumsum(rng.uniform(.012, .026, 7))
    put(x, ratchet(tm, tick_k(3800, .003, 1400, .005, .4), .25, rng.uniform(.3, .7, 7)), 0, .5)
    put(x, modal(.1, [(1600, 1, .01), (2900, .5, .006)]), .2, .4)
    put(x, bp(N(int(.12 * SR)), 1500, 4500) * hump(int(.12 * SR)), .34, .1)
    put(x, modal(.2, [(240, .8, .03), (1150, 1, .02), (2400, .6, .012), (3700, .3, .008)]) + .6 * nb(.2, 1200, 6000, .004), .46)
    return rv(x, 0.12, 0.4)


def s_tank_lid_open():                  # 끼익: 탱크 뚜껑을 돌려 엶
    c = creak(0.5, lambda u: 420 + 380 * u + 60 * np.sin(18 * u), [(1300, 1, .004), (2100, .7, .003), (3300, .4, .002), (640, .5, .006)], jit=.05)
    x = np.zeros(int(0.75 * SR))
    put(x, c * hump(len(c), .8, .6), 0, .5)
    put(x, modal(.2, [(520, 1, .03), (880, .7, .025), (1900, .3, .01)]) + .4 * nb(.2, 600, 4000, .005), .52)        # 뚜껑이 빠지는 속 빈 '폭'
    return rv(x, 0.12, 0.4)


def s_tank_lid_lock():                  # 철컥: 탱크 뚜껑이 잠김
    x = np.zeros(int(0.55 * SR))
    put(x, bp(N(int(.11 * SR)), 900, 3800) * hump(int(.11 * SR), .7) * (.6 + .4 * np.abs(np.sin(2 * np.pi * 70 * T(.11)))), 0, .22)
    put(x, modal(.3, [(310, .7, .03), (540, 1, .035), (890, .7, .025), (2150, .4, .012), (3400, .2, .008)]) + .6 * nb(.3, 900, 5000, .005), .115)
    return rv(x, 0.12, 0.4)


def s_bottle_cap():                     # 딸깍: 약병 뚜껑
    x = modal(.25, [(480, .8, .035), (760, .5, .03), (2700, 1, .006), (4100, .5, .004)]) + .6 * nb(.25, 1500, 7000, .003)
    put(x, modal(.1, [(2300, 1, .006), (640, .5, .02)]), .03, .4)
    return rv(x, 0.1, 0.4)


# ---------------------------------------------------------------- 카메라
def s_shutter():                        # 찰칵: 거울 올라감 + 막 두 번
    x = np.zeros(int(0.4 * SR))
    put(x, modal(.1, [(310, .8, .012), (3200, 1, .005), (5100, .5, .004), (1450, .6, .008)]) + nb(.1, 1600, 8000, .004), 0)
    put(x, bp(N(int(.055 * SR)), 900, 2800) * hump(int(.055 * SR)), .008, .22)
    put(x, modal(.15, [(240, .9, .016), (2200, 1, .01), (3900, .5, .006), (980, .6, .012)]) + nb(.15, 1100, 6500, .007), .064, 1.15)
    put(x, modal(.2, [(1700, 1, .035), (2550, .4, .02)]), .075, .12)        # 용수철 여운
    return rv(x, 0.1, 0.4)


def s_rewind_button():                  # 딸깍: 밑바닥 되감기 단추
    x = modal(.1, [(3100, 1, .004), (4700, .5, .003), (1250, .5, .008)]) + .5 * nb(.1, 2000, 8000, .002)
    put(x, modal(.08, [(2400, 1, .004), (900, .4, .008)]), .035, .45)
    return rv(x, 0.08, 0.35)


def s_rewind_crank():                   # 사각, 사각: 손잡이 한 바퀴(두 번 긁힘)
    n = int(0.62 * SR)
    x = np.zeros(n)
    for tm in (0, .3):
        m = int(.26 * SR)
        put(x, bp(N(m), 2200, 7500) * hump(m, .6, 1.2) * (.7 + .3 * np.abs(lp(N(m), 120, 1)) * 20).clip(0, 2), tm, .5)
        tk = tm + np.cumsum(rng.uniform(.018, .026, 10))
        put(x, ratchet(tk - tm, tick_k(4300, .002, 1700, .004, .3), .3, rng.uniform(.25, .6, 10)), tm, .5)
    return rv(x, 0.08, 0.35)


def s_rewind_done():                    # 틱: 필름 끝이 빠져 손잡이가 헛돎
    x = modal(.15, [(3600, 1, .004), (2100, .7, .006), (760, .4, .012)]) + .5 * nb(.15, 2000, 8000, .002)
    put(x, bp(N(int(.07 * SR)), 2500, 8000) * hump(int(.07 * SR), .5), .02, .25)       # 필름 꼬리가 스침
    return rv(x, 0.08, 0.35)


def s_rewind_stuck():                   # 끼익: 단추를 안 누르고 돌려 걸림(팽팽해짐)
    c = creak(0.55, lambda u: 520 + 900 * u ** 1.6, [(1900, 1, .003), (2900, .8, .0025), (4300, .4, .002), (900, .4, .005)], jit=.035)
    return rv(c * hump(len(c), 1.4, .8), 0.08, 0.35)


def tear(dur, lo, hi, dens, jerk=25, rise=1.0):
    n = int(dur * SR)
    u = np.linspace(0, 1, n)
    j = np.abs(lp(N(n), jerk, 1))
    j = (j / (j.mean() + 1e-9)).clip(0, 3)
    base = bp(N(n), lo, hi)
    hi_part = hp(base, (lo * hi) ** .5)
    cr = bp((rng.uniform(0, 1, n) > 1 - dens) * N(n) * 6, lo * 1.2, hi)
    x = (base * (1 - .6 * u * rise) + hi_part * 1.4 * u * rise) * j * .7 + cr * (.6 + .8 * j)
    return x * (np.clip(u / .04, 0, 1) * np.clip((1 - u) / .12, 0, 1) ** .7)


def s_film_rip_in_camera():             # 찌직: 카메라 안에서 필름 구멍이 뜯김
    x = np.zeros(int(0.5 * SR))
    put(x, lp(tear(.16, 1500, 9000, .03, 60), 7000), 0)
    put(x, lp(tear(.2, 1300, 8000, .04, 60), 6500), .19, 1.1)
    put(x, modal(.1, [(2700, 1, .006), (1300, .6, .01)]), .385, .5)
    return rv(x, 0.08, 0.35)


def s_camera_back_open():               # 카메라 뒤 뚜껑: 걸쇠 + 속 빈 '툭' + 경첩
    x = np.zeros(int(0.55 * SR))
    put(x, modal(.1, [(2900, 1, .005), (4400, .5, .003), (1200, .5, .008)]) + .5 * nb(.1, 2000, 8000, .002), 0, .7)
    put(x, modal(.25, [(380, 1, .03), (720, .7, .025), (1650, .4, .012)]) + .4 * nb(.25, 500, 3500, .006), .085)
    c = creak(.18, lambda u: 260 + 200 * u, [(1500, 1, .004), (2600, .5, .003)], .1)
    put(x, c * hump(len(c)), .16, .06)
    return rv(x, 0.08, 0.35)


def s_film_tear():                      # 필름이 찢어지는 소리(질긴 플라스틱: 늘어나다 '딱')
    x = np.zeros(int(0.75 * SR))
    st = creak(.22, lambda u: 700 + 1100 * u, [(2400, 1, .003), (3800, .7, .002), (5600, .4, .0015)], .06)
    put(x, st * hump(len(st), 1.5), 0, .1)
    put(x, tear(.4, 1600, 10000, .035, 40, 1.2), .17)
    put(x, modal(.1, [(3100, 1, .008), (5200, .6, .005), (1400, .5, .012)]) + nb(.1, 2000, 9000, .004), .56, 1.4)
    return rv(x, 0.12, 0.4)


def s_photo_tear():                     # 사진(두꺼운 인화지)이 찢어짐
    return rv(tear(1.0, 500, 6500, .02, 14, .9), 0.12, 0.4)


# ---------------------------------------------------------------- 릴·타이머·약·트레이
def s_reel_wind():                      # 드륵: 릴에 필름을 한 번 감음
    tm = np.cumsum(np.r_[0.0, rng.uniform(.022, .034, 8)])
    x = ratchet(tm, tick_k(2300, .005, 820, .012, .5), .4, np.linspace(.7, 1, 9) * rng.uniform(.8, 1, 9))
    return rv(x, 0.1, 0.4)


def s_reel_kink():                      # 끽: 급하게 감아 필름이 꺾임
    c = creak(.2, lambda u: 1500 + 900 * u, [(2600, 1, .003), (3900, .8, .002), (5600, .4, .0015)], .03)
    x = c * hump(len(c), .6, .7)
    put(x, modal(.08, [(2900, 1, .006), (4700, .5, .004)]) + .5 * nb(.08, 2500, 9000, .003), .17, 6)
    return rv(x, 0.1, 0.4)


def s_reel_end():                       # 드륵.. 탁: 끝까지 감김
    tm = np.cumsum(np.r_[0.0, rng.uniform(.024, .04, 7)])
    x = np.zeros(int(0.9 * SR))
    put(x, ratchet(tm, tick_k(2300, .005, 820, .012, .5), .35, rng.uniform(.6, .9, 8)), 0)
    put(x, modal(.25, [(410, .8, .03), (1250, 1, .02), (2500, .6, .012)]) + .7 * nb(.25, 900, 6000, .005), .5, 1.6)
    return rv(x, 0.1, 0.4)


def s_film_pull():                      # 사르륵: 필름을 통에서 뽑아냄
    n = int(0.7 * SR)
    x = bp(N(n), 2800, 9500) * hump(n, .7, .8) * (.75 + .25 * np.sin(2 * np.pi * 31 * np.arange(n) / SR + 3 * np.sin(2 * np.pi * 2.3 * np.arange(n) / SR)))
    x += 0.3 * bp(N(n), 700, 2200) * hump(n, .7)
    return rv(x, 0.08, 0.35)


def s_timer_wind():                     # 드르륵: 타이머 태엽을 돌림
    iv = np.concatenate([np.linspace(.03, .017, 14), np.linspace(.017, .03, 12)]) * rng.uniform(.9, 1.1, 26)
    tm = np.cumsum(np.r_[0.0, iv])
    x = ratchet(tm, tick_k(3300, .004, 1150, .01, .4), .85, rng.uniform(.6, 1, 27))
    x += 0.05 * fftconvolve(x, modal(.3, [(2350, 1, .1), (4700, .4, .06)]))[:len(x)]        # 종에 옮는 떨림
    return rv(x, 0.1, 0.4)


def s_timer_tick_loop():                # 째깍, 째깍 (4초 루프: 0.25초마다 째/깍 번갈아)
    n = 4 * SR
    x = np.zeros(n)
    a, b = tick_k(3400, .0035, 1250, .01, .35), tick_k(2500, .0045, 880, .013, .35)
    for i in range(16):
        cput(x, (a if i % 2 == 0 else b)(), i * .25 + 0.01, (1 if i % 2 == 0 else .8) * rng.uniform(.9, 1))
    return rv_loop(x, 0.1, 0.4)


def s_timer_bell():                     # 땡: 타이머 종
    f = 2350
    x = modal(1.8, [(f, 1, .42), (f * 2.0, .45, .28), (f * 2.76, .5, .2), (f * 5.4, .22, .08), (f * 1.003, .5, .5)], att=.0004)
    put(x, modal(.05, [(1100, 1, .004), (5200, .6, .002)]) + .5 * nb(.05, 2000, 9000, .002), 0, 1.0)
    return rv(x, 0.14, 0.45)


def liquid(dur, lo, hi, bed, nbub, glug=0.0, f_rise=None):
    n = int(dur * SR)
    t = np.arange(n) / SR
    w = np.abs(lp(N(n), 14, 1))
    w = .5 + .5 * (w / (w.mean() + 1e-9)).clip(0, 2.5)
    x = bed * bp(N(n), lo, hi) * w + bubbles(dur, nbub, lo * .9, hi * .6)
    if glug:
        g = np.abs(lp(N(n), 7, 1))
        x += glug * lp(N(n), 380) * 6 * (g / (g.mean() + 1e-9)).clip(0, 3)
    if f_rise:                                                               # 통이 차오르며 울림이 높아짐
        u = t / dur
        x = x * .6 + (bp(x, f_rise[0], f_rise[0] * 2) * (1 - u) + bp(x, f_rise[1], f_rise[1] * 2) * u) * 2
    return x


def s_pour_in():                        # 쪼르륵: 약을 탱크에 붓는다
    x = liquid(2.0, 450, 5000, .22, 220, f_rise=(420, 950))
    x = fade(x, .07, .3)
    x = np.r_[x, bubbles(.35, 4, 900, 2200) * .5]
    return rv(x, 0.12, 0.4)


def s_pour_out():                       # 쏴아: 약을 따라 낸다(싱크대)
    x = liquid(1.9, 300, 4500, .5, 110, glug=.4)
    x = fade(x, .05, .5)
    x = np.r_[x, bubbles(.5, 5, 700, 1800) * .35]
    return rv(x, 0.16, 0.45)


def slosh(dur=0.8):
    n = int(dur * SR)
    x = bp(N(n), 160, 1100, 4) * hump(n, .55, 1.6) * 1.2
    sp = bp(N(n), 1800, 5500) * np.roll(hump(n, .5, 3), int(.08 * n)) * .2
    return x + sp + bubbles(dur, 14, 300, 1500, dur * .2, dur * .8) * .5


def s_tray_slosh():                     # 찰랑: 트레이를 한 번 기울임
    x = slosh(.85)
    put(x, modal(.1, [(210, 1, .02), (480, .5, .015)]), .02, .4)            # 트레이 바닥이 판에 닿음
    return rv(x, 0.12, 0.4)


def s_tray_slosh_loop():                # 찰랑, 찰랑 (3.2초 루프, 좌우 번갈아)
    n = int(3.2 * SR)
    ch = np.zeros((n, 2))
    for i in range(4):
        s = slosh(.78) * rng.uniform(.85, 1)
        pan = .3 if i % 2 == 0 else .7
        tmp = np.zeros(n)
        cput(tmp, s, i * .8 + .02)
        ch[:, 0] += tmp * np.cos(pan * np.pi / 2)
        ch[:, 1] += tmp * np.sin(pan * np.pi / 2)
    return rv_loop(ch, 0.12, 0.4)


def s_tongs():                          # 집게: 트레이 가장자리에 닿고 물이 떨어짐
    x = np.zeros(int(0.6 * SR))
    for tm, g in ((0, 1), (.06, .6)):
        j = rng.uniform(.95, 1.05)
        put(x, modal(.1, [(1100 * j, 1, .012), (2300 * j, .7, .008), (3900 * j, .4, .005), (420, .5, .015)]) + .4 * nb(.1, 1500, 7000, .003), tm, g)
    put(x, bubbles(.3, 3, 900, 2400), .2, .35)
    return rv(x, 0.1, 0.4)


def s_filter_slot():                    # 달칵: 안전등에 호박색 필터를 끼움
    x = np.zeros(int(0.4 * SR))
    put(x, bp(N(int(.07 * SR)), 1500, 6000) * hump(int(.07 * SR)), 0, .12)
    put(x, modal(.15, [(680, .8, .02), (1750, 1, .012), (3300, .6, .008), (5200, .3, .005)]) + .5 * nb(.15, 1500, 7000, .003), .07)
    put(x, modal(.15, [(540, .8, .025), (1400, 1, .014), (2700, .5, .008)]) + .4 * nb(.15, 1200, 6000, .003), .135, .7)
    return rv(x, 0.1, 0.4)


def s_film_carrier():                   # 철컥: 필름 틀을 확대기에 끼움
    x = np.zeros(int(0.5 * SR))
    put(x, bp(N(int(.14 * SR)), 1100, 4500) * hump(int(.14 * SR), 1.2) * (.6 + .4 * np.abs(np.sin(2 * np.pi * 48 * T(.14)))), 0, .2)
    put(x, modal(.3, [(260, .9, .035), (640, 1, .03), (1500, .7, .016), (2900, .4, .01), (4300, .2, .006)]) + .6 * nb(.3, 900, 5500, .005), .15)
    return rv(x, 0.12, 0.4)


def s_focus_turn():                     # 초점 손잡이를 돌리는 소리(짧게, 돌릴 때마다)
    n = int(0.32 * SR)
    g = fftconvolve(pulses(.32, lambda u: 85 + 30 * np.sin(np.pi * u), .15), modal(.02, [(1500, 1, .004), (2700, .6, .003), (620, .5, .006)]))[:n]
    x = (g * .5 + bp(N(n), 900, 3500) * .5) * hump(n, .8, .8)
    return rv(x, 0.08, 0.35)


def s_focus_click():                    # 딸깍: 초점 확정
    x = modal(.1, [(2100, 1, .006), (3500, .6, .004), (780, .6, .012)]) + .5 * nb(.1, 1500, 7000, .003)
    put(x, modal(.1, [(1650, 1, .008), (560, .6, .016)]) + .3 * nb(.1, 1200, 5000, .003), .04, .8)
    return rv(x, 0.08, 0.35)


def s_enlarger_on():                    # 탁: 확대기 불(굵은 스위치 + 변압기 웅)
    t = T(0.7)
    x = 0.16 * (np.sin(2 * np.pi * 100 * t) + .5 * np.sin(2 * np.pi * 200 * t) + .25 * np.sin(2 * np.pi * 300 * t)) * np.exp(-t / .16)
    put(x, modal(.2, [(190, .9, .03), (860, 1, .018), (1950, .7, .012), (3200, .4, .008)]) + .8 * nb(.2, 1200, 6000, .004), 0)
    return rv(x, 0.12, 0.4)


def s_lightbox_ting():                  # 팅: 필름 집게가 라이트박스 유리에 닿음
    x = modal(.9, [(2637, 1, .3), (4105, .5, .18), (6290, .3, .1), (7950, .15, .06)], att=.0005) + .25 * nb(.9, 2500, 9000, .003)
    return rv(x, 0.1, 0.4)


# ---------------------------------------------------------------- 종이·먼지·화면
def rustle(dur, lo, hi, bursts, crk=.012):
    n = int(dur * SR)
    e = np.zeros(n)
    for _ in range(bursts):
        m = int(rng.uniform(.05, .22) * SR)
        i = rng.integers(0, max(1, n - m))
        e[i:i + m] += hump(m, rng.uniform(.4, 1), 1.5)[:n - i] * rng.uniform(.4, 1)
    x = bp(N(n), lo, hi) * e + bp((rng.uniform(0, 1, n) > 1 - crk) * N(n) * 5, lo * 1.5, hi) * (e + .05)
    return x


def s_newspaper():                      # 신문 종이가 펼쳐짐
    return fade(rv(rustle(1.3, 700, 8500, 9), 0.1, 0.4), .005, .1)


def s_paper_rustle():                   # 사락: 벽의 종이로 다가감·쪽지를 넘김
    n = int(.36 * SR)
    x = bp(N(n), 1500, 8000) * hump(n, .6, 1.5) + bp((rng.uniform(0, 1, n) > .99) * N(n) * 4, 2000, 8000) * hump(n)
    return rv(x, 0.08, 0.35)


def s_dust_fall():                      # 먼지망을 털자 먼지가 쏟아짐
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for tm in (0, .22):                                                      # 망을 두 번 턴다
        put(x, modal(.2, [(240, 1, .03), (1150, .5, .02), (2700, .25, .01)]) + .8 * nb(.2, 300, 3000, .012), tm, .9)
    e = np.exp(-np.clip(t - .05, 0, 9) / .45) * np.clip(t / .05, 0, 1)
    x += bp(N(n), 1800, 7500) * e * .22
    grit = bp((rng.uniform(0, 1, n) > 1 - .012 * e) * np.abs(N(n)) * 6, 1200, 6000)
    x += grit * .22
    return rv(x, 0.12, 0.4)


def s_ui_blip():                        # 띡: 설정 음량 조절
    t = T(.06)
    x = np.sin(2 * np.pi * 1250 * t) * np.exp(-t / .012) + .3 * np.sin(2 * np.pi * 2500 * t) * np.exp(-t / .006)
    x[:48] *= np.linspace(0, 1, 48)
    return x + .25 * nb(.06, 2000, 7000, .002)


# ---------------------------------------------------------------- 위층(프롤로그)·라디오
def s_dinner():                         # 수저가 그릇에 닿는다
    x = np.zeros(int(1.5 * SR))
    for tm, g in ((0, .8), (.42, 1), (.55, .5), (1.02, .7)):
        f = rng.uniform(1900, 2600)
        put(x, modal(.5, [(f, 1, rng.uniform(.05, .11)), (f * 1.58, .6, .05), (f * 2.41, .4, .03), (f * 3.3, .2, .02), (640, .3, .02)], att=.0004)
            + .3 * nb(.5, 2500, 9000, .002), tm, g)
    return rv(x, 0.16, 0.4)


def s_glass_down():                     # 잔을 내려놓는 소리(나무 상 위)
    x = (modal(.6, [(150, 1, .04), (290, .5, .03), (1180, .5, .12), (2930, .25, .07), (4650, .1, .04)]) + .5 * nb(.6, 300, 3000, .008))
    return rv(x, 0.16, 0.4)


def s_chair_drag():                     # 의자 끄는 소리
    n = int(0.8 * SR)
    w = lp(N(n), 6, 1)
    w = w / np.abs(w).max()
    c = creak(.8, lambda u: 75 + 35 * w[min(n - 1, int(u * n))] + 25 * u, [(240, 1, .012), (610, .8, .008), (1350, .5, .005), (2300, .25, .003)], .22)
    x = (c * 1.1 + bp(N(n), 250, 1800, 4) * .7) * hump(n, .5, .6)
    put(x, modal(.2, [(130, 1, .04), (310, .5, .03)]) + .3 * nb(.2, 300, 2000, .008), .74, 1.5)
    return rv(x, 0.2, 0.45)


def note(buf, f, t0, dur, g, vib=0.0, harm=(1, .4, .2)):
    t = T(dur)
    ph = 2 * np.pi * f * t + (vib * np.sin(2 * np.pi * 5.2 * t) if vib else 0)
    y = sum(a * np.sin(k * ph) for k, a in enumerate(harm, 1))
    y *= np.clip(t / .03, 0, 1) * np.exp(-t / (dur * .45))
    cput(buf, y, t0, g)


def s_radio_loop():                     # 위층의 먹먹한 라디오(8초 루프): 옛 가요풍 3박자, 천장 너머
    n = 8 * SR
    x = np.zeros(n)
    beat = 8 / 12
    A = 220.0
    chords = [(A / 2, [A, A * 1.189, A * 1.498]), (146.83 / 2 * 2, [293.66, 349.23, 440]), (164.81 / 2, [329.63, 415.3, 493.88]), (A / 2, [A, 261.63, 329.63])]
    mel = [(659.26, 2), (587.33, 1), (698.46, 2), (659.26, 1), (830.6, 1.5), (659.26, 1.5), (880, 1), (659.26, 2)]
    for b, (root, ch) in enumerate(chords):
        t0 = b * 3 * beat
        note(x, root, t0, beat * 1.4, 1.0, harm=(1, .5, .25, .1))
        for k in (1, 2):
            for f in ch:
                note(x, f, t0 + k * beat, beat * .7, .22)
    tm = 0.0
    for f, d in mel:
        note(x, f, tm * beat, d * beat * 1.2, .5, vib=.35, harm=(1, .5, .3, .15))
        tm += d
    x = np.tanh(cfilt(x, 250, 3000, 2) * 1.5)                                # 작은 스피커
    x = x + 0.03 * pnoise(n, 800, 3500, 2, seed=21)                          # 잡음
    x = cfilt(x, 60, 430, 4) + 0.06 * cfilt(x, 500, 1500, 2)                 # 바닥을 거쳐 내려옴
    return rv_loop(x, 0.2, 0.5)


# ---------------------------------------------------------------- 몸: 숨·기침·귀·목소리 대용
def s_breath_out():                     # 숨을 내쉰다(한 번)
    n = int(1.5 * SR)
    e = hump(n, .45, 1.3)
    x = bp(N(n), 350, 2000, 4) * e + .2 * bp(N(n), 2400, 4500, 2) * e ** 2 + .6 * bp(N(n), 700, 1100, 4) * e
    return rv(x, 0.06, 0.35)


def breath_loop(period, cycles, depth, rough=0.0, seed=0):
    n = int(period * cycles * SR)
    t = np.arange(n) / SR
    ph = (t % period) / period
    amp = 1 - 0.12 * ((t // period) % 2)
    ein = np.where(ph < .38, np.sin(np.pi * ph / .38).clip(0) ** 1.6, 0) * amp
    u = np.clip((ph - .44) / .5, 0, 1)
    eout = np.sin(np.pi * u ** .6) ** 1.3 * amp
    x = (pnoise(n, 900, 3600, 8, seed=seed + 1) * ein * .55
         + pnoise(n, 320, 1900, 8, seed=seed + 2) * eout
         + pnoise(n, 650, 1200, 10, seed=seed + 3) * eout * .6
         + pnoise(n, 1500, 2600, 10, seed=seed + 4) * ein * .4)
    if rough:                                                                # 떨리는 숨(취함 3)
        k = round(9 * period * cycles) / (period * cycles)
        x *= 1 + rough * np.sin(2 * np.pi * k * t) * (ein + eout)
        x += rough * .5 * pnoise(n, 90, 260, 4, seed=seed + 5) * eout
    return x * depth


def s_breath_1():
    return breath_loop(4.0, 2, 1.0, 0, 100)


def s_breath_2():
    return breath_loop(3.0, 2, 1.0, 0.12, 200)


def s_breath_3():
    return breath_loop(2.2, 2, 1.0, 0.35, 300)


def cough_one(g=1.0, dur=0.3):
    n = int(dur * SR)
    t = np.arange(n) / SR
    e = np.clip(t / .006, 0, 1) * (np.exp(-t / .07) * .8 + .2 * np.exp(-t / .2)) * np.clip((dur - t) / .05, 0, 1)
    voiced = fftconvolve(pulses(dur, lambda u: 150 - 60 * u, .3, .5), modal(.02, [(620, 1, .004), (1150, .6, .003), (2500, .3, .002)]))[:n]
    x = bp(N(n), 400, 950) + .7 * bp(N(n), 1100, 2300) + .3 * bp(N(n), 2500, 4200) + .15 * voiced
    return g * x * e


def s_cough():                          # 콜록
    return rv(cough_one(), 0.14, 0.4)


def s_cough_double():                   # 콜록, 콜록
    x = np.zeros(int(.85 * SR))
    put(x, cough_one(1, .3), 0)
    put(x, cough_one(.8, .26), .36)
    return rv(x, 0.14, 0.4)


def s_tinnitus():                       # 귀가 울린다(한 번: 올라왔다 사라짐)
    t = T(3.2)
    x = np.sin(2 * np.pi * 6150 * t) + .35 * np.sin(2 * np.pi * 6190 * t) + .08 * np.sin(2 * np.pi * 3075 * t)
    return x * np.clip(t / .5, 0, 1) * np.clip((3.2 - t) / 1.4, 0, 1) ** 2


def s_tinnitus_loop():                  # 귀 울림(6초 루프, 취함 값에 음량을 묶음)
    t = np.arange(6 * SR) / SR
    x = np.sin(2 * np.pi * 6150 * t) + .35 * np.sin(2 * np.pi * 6190 * t) + .08 * np.sin(2 * np.pi * 3075 * t)
    return x * (1 + .1 * np.sin(2 * np.pi * .5 * t))


def s_ear_muffle():                     # 귀가 먹먹하게 울린다: 낮은 압력 + 가는 울림
    n = int(3.4 * SR)
    t = np.arange(n) / SR
    e = np.clip(t / .7, 0, 1) * np.clip((3.4 - t) / 1.5, 0, 1) ** 1.5
    x = lp(N(n), 110, 4) * 9 + .6 * np.sin(2 * np.pi * 58 * t + 2 * np.sin(2 * np.pi * .7 * t))
    return (x + .05 * np.sin(2 * np.pi * 6150 * t)) * e


def murmur(dur, f0, syl, seed, cut=650):
    """알아들을 수 없는 웅얼거림(목소리 대용): 성대 펄스 + 움직이는 포먼트 + 음절 박자, 그 뒤 먹먹하게"""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    cont = f0 * (1.12 - .25 * t / dur + .06 * np.sin(2 * np.pi * 1.3 * t))
    imp = np.zeros(n)
    pos = 0.0
    while pos < dur:
        imp[int(pos * SR)] = 1
        pos += 1 / cont[int(pos * SR)] * (1 + .02 * r.standard_normal())
    src = lp(imp, 900, 1) * 30
    env = np.zeros(n)
    pos = 0.03
    while pos < dur - .1:
        m = int(r.uniform(.6, 1.0) / syl * SR)
        i = int(pos * SR)
        env[i:i + m] += hump(m, .6, 1.2)[:n - i] * r.uniform(.5, 1)
        pos += r.uniform(.85, 1.25) / syl
    k1 = modal(.02, [(r.uniform(400, 700), 1, .004), (r.uniform(1000, 1400), .5, .003)])
    k2 = modal(.02, [(r.uniform(280, 420), 1, .004), (r.uniform(1700, 2200), .4, .003)])
    mixv = .5 + .5 * np.sin(2 * np.pi * syl * .5 * t)
    v = fftconvolve(src, k1)[:n] * mixv + fftconvolve(src, k2)[:n] * (1 - mixv)
    v = (v + .05 * N(n) * np.abs(v).mean()) * env
    return lp(v, cut, 4)


def s_voice_low():                      # 아버지 말 대용(프롤로그 셋째 마디가 뭉개지는 자리)
    return rv(murmur(1.9, 108, 4.6, 41), 0.2, 0.45)


def s_voice_soft():                     # 엄마 말 대용(기억 속 먹먹한 웅얼거림)
    return rv(murmur(1.7, 205, 4.2, 42, cut=900), 0.2, 0.45)


def s_whisper_loop():                   # 환청 바탕(등 뒤 속삭임, 8초 루프 스테레오)
    n = 8 * SR
    ch = []
    for s in (51, 52):
        r = np.random.default_rng(s)
        x = np.zeros(n)
        for lo, hi, g in ((500, 900, 1), (1400, 2300, .8), (2800, 4200, .5), (4500, 7000, .3)):
            env = np.zeros(n)
            pos = r.uniform(0, .3)
            while pos < 8:
                m = int(r.uniform(.09, .24) * SR)
                cput(env, hump(m, .6, 1.3) * r.uniform(.2, 1), pos)
                pos += r.uniform(.14, .34) if r.uniform() > .15 else r.uniform(.5, 1.0)
            x += pnoise(n, lo, hi, 6, seed=s * 10 + int(lo)) * env * g
        ch.append(x)
    ch = np.stack(ch, 1)
    ch = ch * np.array([1.0, .75]) + ch[:, ::-1] * np.array([.15, .15])
    return rv_loop(ch, 0.25, 0.5)


# ---------------------------------------------------------------- 목록
# (파일, 함수, 피크 dBFS, 루프, 번호, 단계, 쓰임, 권장 음량, 등급, 메모)
G1, G2, G3 = "쓸 만함", "아쉬움", "교체 권장"
REG = [
    ("radio_upstairs_loop", s_radio_loop, -14, True, "S01", "a-03 a-05 b-01 j-06", "위층의 먹먹한 라디오(이어짐). 문이 닫히면 뚝 끊는다(파일 없이 정지)", 0.35, G2, "선율이 단순한 합성음. 아주 작게 깔 때만"),
    ("dinner_spoon_bowl", s_dinner, -10, False, "S02", "a-03", "[수저가 그릇에 닿는다]", 0.5, G2, ""),
    ("glass_down", s_glass_down, -8, False, "S02", "a-03", "[잔을 내려놓는 소리]", 0.6, G1, ""),
    ("chair_drag", s_chair_drag, -8, False, "S03", "a-03", "의자 끄는 소리(17.4초, 자막 없음)", 0.6, G2, ""),
    ("breath_out", s_breath_out, -14, False, "S04", "a-05", "[숨을 내쉰다]", 0.6, G2, ""),
    ("breath_loop_1", s_breath_1, -20, True, "S04", "k-01 e-02", "숨소리 취함 1(4초 주기)", 0.35, G2, "잡음으로 만든 숨이라 가까이 들으면 바람 같다"),
    ("breath_loop_2", s_breath_2, -17, True, "S04", "k-01 l-04", "숨소리 취함 2(3초 주기)", 0.5, G2, ""),
    ("breath_loop_3", s_breath_3, -14, True, "S04", "k-01 k-03", "숨소리 취함 3(2.2초 주기, 떨림)", 0.65, G2, ""),
    ("door_thud", s_door_thud, -12, False, "S05", "b-01", "[툭] 문이 제 무게로 닫혀 오다 멈춤", 0.6, G1, ""),
    ("lamp_buzz_on", s_lamp_buzz_on, -12, False, "S06", "b-02", "'사용 중' 등이 두 번 깜박이고 켜지는 지잉", 0.5, G1, "깜박임 0.02·0.24·0.52초. 화면의 숨 두 번과 길이를 맞춰야 함"),
    ("lamp_tick", s_lamp_tick, -14, False, "S06", "b-03", "[틱] 등이 0.3초 켜졌다 꺼짐", 0.6, G1, ""),
    ("switch_click", s_switch_click, -10, False, "S07", "b-03 b-04 e-01 i-01 k-05", "[딸깍] 스위치 공용", 0.7, G1, ""),
    ("pull_cord", s_pull_cord, -10, False, "S07", "i-01", "전구 줄 당김", 0.7, G1, ""),
    ("fan_rattle_stop", s_fan_rattle_stop, -6, False, "S08", "b-04", "[덜덜덜덜] 2초 -> 느려져 멎음(2.0~2.9초)", 0.8, G2, "2.0초에 breaker_trip을 겹친다"),
    ("breaker_trip", s_breaker_trip, -6, False, "S09", "b-04", "[탁] 차단기 떨어짐", 0.8, G1, ""),
    ("breaker_on", s_breaker_on, -6, False, "S09", "k-05", "[탁] 차단기 '환'을 올림", 0.8, G1, ""),
    ("fan_start", s_fan_start, -12, False, "S10", "k-05", "고친 뒤 켜짐: 웅 하고 올라감", 0.6, G1, "1.3초쯤 fan_loop를 0.8초 페이드 인으로 겹치고 이 소리는 끝까지 둔다"),
    ("fan_loop", s_fan_loop, -16, True, "S10", "k-05 이후", "[웅—] 고르게 도는 환풍기(이어짐)", 0.45, G1, "스테레오"),
    ("drawer_locked", s_drawer_locked, -7, False, "S11", "c-01", "[덜컥] 잠긴 서랍", 0.8, G1, ""),
    ("drawer_open", s_drawer_open, -9, False, "S11", "c-01", "[드르륵] 서랍 열림", 0.7, G2, ""),
    ("key_pickup", s_key_pickup, -12, False, "S11", "c-01", "탱크 안 열쇠를 집음(짤랑)", 0.6, G2, ""),
    ("key_unlock", s_key_unlock, -9, False, "S11", "c-01", "[철컥] 열쇠를 꽂고 돌림(뒤에 drawer_open)", 0.7, G1, ""),
    ("tank_lid_open", s_tank_lid_open, -10, False, "S12", "c-01", "[끼익] 탱크 뚜껑을 돌려 엶", 0.6, G2, ""),
    ("tank_lid_lock", s_tank_lid_lock, -8, False, "S12", "e-01", "[철컥] 탱크 뚜껑 잠김", 0.7, G1, ""),
    ("rewind_button", s_rewind_button, -13, False, "S13", "c-03", "[딸깍] 되감기 단추", 0.7, G1, ""),
    ("rewind_crank", s_rewind_crank, -13, False, "S13", "c-03", "[사각, 사각] 손잡이 한 바퀴", 0.6, G2, "바퀴마다 한 번 재생"),
    ("rewind_done", s_rewind_done, -13, False, "S13", "c-03", "[틱] 다 감김", 0.7, G1, ""),
    ("rewind_stuck", s_rewind_stuck, -11, False, "S13", "c-03", "[끼익] 단추 없이 돌려 걸림", 0.6, G2, ""),
    ("film_rip_in_camera", s_film_rip_in_camera, -9, False, "S13", "c-03", "[찌직] 카메라 안에서 필름이 뜯김", 0.7, G2, ""),
    ("camera_back_open", s_camera_back_open, -10, False, "S13", "c-03 뒤", "카메라 뒤 뚜껑 열림", 0.7, G1, ""),
    ("bottle_cap", s_bottle_cap, -11, False, "S14", "d-02 e-02", "[딸깍] 병 뚜껑", 0.7, G1, ""),
    ("cough", s_cough, -8, False, "S15", "k-05 l-04 h-01", "[콜록] 한 번", 0.6, G3, "사람 기침으로 들리기 어렵다(잡음 터짐)"),
    ("cough_double", s_cough_double, -8, False, "S15", "d-02", "[콜록, 콜록]", 0.6, G3, "위와 같음"),
    ("reel_wind", s_reel_wind, -11, False, "S16", "e-01", "[드륵] 릴 감기 한 번", 0.7, G1, ""),
    ("reel_kink", s_reel_kink, -10, False, "S16", "e-01", "[끽] 급하게 감아 꺾임", 0.6, G2, ""),
    ("reel_end", s_reel_end, -9, False, "S16", "e-01", "[드륵.. 탁] 끝까지 감김", 0.7, G1, ""),
    ("film_pull", s_film_pull, -14, False, "S16", "e-01", "[사르륵] 필름을 뽑음", 0.6, G2, ""),
    ("timer_wind", s_timer_wind, -9, False, "S17", "e-02", "[드르륵] 타이머를 돌림", 0.7, G1, ""),
    ("timer_tick_loop", s_timer_tick_loop, -14, True, "S17", "e-02", "[째깍, 째깍] 이어짐(4초 루프)", 0.5, G1, ""),
    ("timer_bell", s_timer_bell, -6, False, "S17", "e-02", "[땡] 타이머 종", 0.8, G1, ""),
    ("pour_in", s_pour_in, -10, False, "S18", "e-02 d-02", "[쪼르륵] 약을 붓는다", 0.6, G2, "물방울 소리가 전자음처럼 들릴 수 있음"),
    ("pour_out", s_pour_out, -9, False, "S18", "e-02", "[쏴아] 약을 따라 낸다", 0.6, G2, ""),
    ("filter_slot", s_filter_slot, -10, False, "S19", "g-02", "[달칵] 호박색 필터를 끼움", 0.7, G1, ""),
    ("film_carrier", s_film_carrier, -8, False, "S19", "g-02", "[철컥] 필름을 확대기에 끼움", 0.7, G1, ""),
    ("focus_turn", s_focus_turn, -16, False, "S19", "g-02", "초점 손잡이를 돌리는 소리(돌릴 때마다 짧게)", 0.5, G2, ""),
    ("focus_click", s_focus_click, -11, False, "S19", "g-02", "[딸깍] 초점 확정", 0.7, G1, ""),
    ("enlarger_on", s_enlarger_on, -8, False, "S19", "g-02 h-02", "[탁] 확대기 불", 0.7, G1, ""),
    ("tray_slosh", s_tray_slosh, -12, False, "S20", "h-01", "[찰랑] 한 번", 0.6, G2, ""),
    ("tray_slosh_loop", s_tray_slosh_loop, -14, True, "S20", "h-02 h-03", "[찰랑, 찰랑] 흔드는 동안(3.2초 루프, 0.8초마다)", 0.5, G2, "스테레오. 흔드는 속도에 음량만 묶기"),
    ("tongs", s_tongs, -12, False, "S20", "h-01", "집게가 트레이에 닿음", 0.6, G1, ""),
    ("film_tear", s_film_tear, -6, False, "S21", "h-02 k-04", "[필름이 찢어지는 소리]", 0.8, G2, ""),
    ("photo_tear", s_photo_tear, -6, False, "S21", "j-01", "[사진이 찢어진다]", 0.8, G2, ""),
    ("dust_fall", s_dust_fall, -10, False, "S22", "k-05", "[먼지가 쏟아진다] (뒤에 cough)", 0.6, G2, ""),
    ("ui_blip", s_ui_blip, -16, False, "S23", "a-02", "음량 조절 띡", 0.6, G1, ""),
    ("door_unlock_open", s_door_unlock_open, -5, False, "S24", "j-02 j-03 j-06", "[철컥] 엔딩: 빗장이 풀리고 문이 열림", 0.8, G2, "경첩 끼익이 인공적일 수 있음. 앞 0.6초만 써도 됨"),
    ("voice_murmur_low", s_voice_low, -12, False, "S25", "a-03", "아버지 셋째 마디가 뭉개지는 자리의 웅얼거림(글만 쓰기로 했으므로 선택)", 0.5, G3, "말소리가 아니라 웅웅거림. 안 써도 됨"),
    ("voice_murmur_soft", s_voice_soft, -14, False, "S26", "a-04 c-01 등", "엄마 목소리 자리의 먹먹한 웅얼거림(선택)", 0.4, G3, "결정은 '글만'. 실제 대사 음성은 만들지 않았다"),
    ("whisper_bed_loop", s_whisper_loop, -20, True, "S27", "k-03 k-04 h-03", "환청 바탕(등 뒤 속삭임, 8초 루프)", 0.3, G3, "스테레오(오른쪽이 작음 -> 좌우를 바꿔 쓰지 말 것: 왼쪽이 큼). 쉿쉿거리는 잡음에 가깝다"),
    ("bolt_lock", s_bolt_lock, -5, False, "-", "b-02", "[철컥] 빗장을 잠금", 0.9, G1, "지금의 lever_lock 대신"),
    ("bolt_rattle", s_bolt_rattle, -9, False, "-", "h-03", "기척이 있는 동안 빗장을 눌러도 덜그럭", 0.7, G1, ""),
    ("door_slam", s_door_slam, -3, False, "-", "b-01", "쾅: 철문을 닫음(라디오 뚝)", 1.0, G1, "지금의 door_slam 대신"),
    ("door_open_heavy", s_door_open_heavy, -6, False, "-", "a-05", "[무거운 철문이 열리는 소리]", 0.8, G2, "경첩 끼익이 인공적일 수 있음"),
    ("knock3", s_knock3, -6, False, "-", "h-03", "[똑, 똑, 똑] 철문 너머 노크", 0.9, G1, "Sfx.PlayAt으로 문 위치에서"),
    ("knock2", s_knock2, -6, False, "-", "h-03", "[똑, 똑]", 0.9, G1, ""),
    ("steps_stairs_down", s_steps_stairs_down, -9, False, "-", "h-03", "발소리가 내려온다(문 밖, 다가옴)", 0.8, G2, ""),
    ("steps_stairs_up", s_steps_stairs_up, -9, False, "-", "h-03 j-03 j-06", "발소리가 계단을 올라간다(멀어짐). j-03은 4초 뒤 멎음과 맞음", 0.8, G2, ""),
    ("steps_stairs_self", s_steps_self, -9, False, "-", "a-03 끝", "도윤이 계단을 내려감(가까움)", 0.7, G2, ""),
    ("steps_above", s_steps_above, -12, False, "-", "h-03 앞", "천장 너머 발소리", 0.7, G1, ""),
    ("shutter", s_shutter, -5, False, "-", "a-04 j-02", "[찰칵]", 0.9, G1, "지금의 shutter 대신"),
    ("lightbox_ting", s_lightbox_ting, -14, False, "-", "f-01", "[팅] 필름을 라이트박스에 올림", 0.6, G1, ""),
    ("newspaper", s_newspaper, -12, False, "-", "j-03", "신문 종이가 나옴", 0.6, G2, ""),
    ("paper_rustle", s_paper_rustle, -14, False, "-", "l-02 d-03", "[사락] 종이로 다가감", 0.6, G1, ""),
    ("tinnitus", s_tinnitus, -20, False, "-", "l-04 h-02", "[귀가 울린다] 한 번", 0.8, G1, "순음이라 원래 인공적이어도 되는 소리"),
    ("tinnitus_loop", s_tinnitus_loop, -22, True, "-", "k-01 k-04", "귀 울림(이어짐, 취함 값에 음량을 묶음)", 0.6, G1, ""),
    ("ear_muffle", s_ear_muffle, -14, False, "-", "k-01 a-03", "[귀가 먹먹하게 울린다]", 0.7, G1, "작은 스피커에서는 저역이 안 들릴 수 있음"),
]


def trim(x, thr_db=-55.0):
    a = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
    thr = a.max() * 10 ** (thr_db / 20)
    idx = np.nonzero(a > thr)[0]
    i0 = max(0, idx[0] - int(.001 * SR))
    i1 = min(len(x), idx[-1] + int(.02 * SR))
    y = x[i0:i1].copy()
    na, nd = int(.001 * SR), int(.015 * SR)
    r_in, r_out = np.linspace(0, 1, na), np.linspace(1, 0, nd)
    if y.ndim == 2:
        r_in, r_out = r_in[:, None], r_out[:, None]
    y[:na] *= r_in
    y[-nd:] *= r_out
    return y


def db(v):
    return 20 * np.log10(max(v, 1e-9))


def main():
    global rng
    stats = []
    for name, fn, peak, loop, sid, steps, use, vol, grade, memo in REG:
        rng = np.random.default_rng(zlib.crc32(name.encode()))               # 소리마다 씨앗 고정
        x = np.asarray(fn(), dtype=float)
        if loop:
            x = x - x.mean(0)
        else:
            x = trim(hp(x, 30, 2))                                           # 직류·초저역 제거 뒤 앞뒤 무음 정리
        x = x / np.abs(x).max() * 10 ** (peak / 20)
        q = np.round(x * 32767).astype(np.int16)
        with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
            w.setnchannels(1 if q.ndim == 1 else 2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(q.tobytes())
        f = q.astype(float) / 32767
        m = f if f.ndim == 1 else f.mean(1)
        st = dict(name=name, dur=round(len(f) / SR, 2), ch=1 if f.ndim == 1 else 2, peak=round(db(np.abs(f).max()), 1),
                  rms=round(db(np.sqrt((f ** 2).mean())), 1), loop=loop)
        if loop:
            d = np.abs(np.diff(m))
            w2 = int(.002 * SR)
            st["seam_step"] = round(abs(m[0] - m[-1]) / (np.sqrt((d ** 2).mean()) + 1e-12), 2)      # 이음매 단차 / 보통의 표본 간 차
            wrap = np.r_[m[-w2:], m[:w2]]                                                            # 이음매 앞뒤 2 ms
            rough = lambda v: np.sqrt((np.diff(v, 2) ** 2).mean())
            ref = np.median([rough(m[i:i + 2 * w2]) for i in np.random.default_rng(0).integers(0, len(m) - 2 * w2, 400)])
            st["seam_click"] = round(rough(wrap) / (ref + 1e-12), 2)                                 # 이음매의 거칠기 / 다른 곳의 보통 거칠기
        stats.append(st)
        print(f"{name:22s} {st['dur']:5.2f}s ch{st['ch']} peak {st['peak']:6.1f} rms {st['rms']:6.1f}" + (f"  seam {st['seam_step']} / {st['seam_click']}" if loop else ""))
    json.dump(stats, open(os.path.join(H, "stats.json"), "w", encoding="utf-8"), indent=1)

    L = ["# 3판 효과음 목록 (audio/sfx)", "",
         "- 만든 날: 2026-11-29. `make_sfx.py`로 전부 합성(numpy/scipy, 내려받은 파일 없음). 다시 만들기: `python make_sfx.py` 뒤 `python check_sfx.py`.",
         "- 형식: 48 kHz 16 bit WAV, 모노(표에 '스테레오'라 적힌 것만 2채널), 피크 -3 dBFS 이하, 앞뒤 무음 정리. 방 울림은 짧은 콘크리트 지하실 잔향을 파일에 입혔다.",
         "- 유니티에는 아직 넣지 않았다(`unity/` 밖). 넣을 때는 `Resources/Audio/`에 같은 이름으로 복사하면 `Sfx.Play(\"이름\")`으로 불린다. 이름이 같은 `door_slam`, `shutter`, `tinnitus`는 옛 파일을 덮어쓴다.",
         "- 권장 음량은 `Sfx.Play`의 volume 값(0~1) 기준의 출발점이다. 파일 피크가 소리 크기 순서대로 이미 다르다.",
         "- 등급: **쓸 만함** = 합성 티가 덜 남 / **아쉬움** = 쓰되 귀로 확인 필요 / **교체 권장** = 녹음 음원으로 바꾸는 편이 좋음. 등급은 파형·스펙트로그램만 보고 매긴 예상이다(직접 듣지 못함).",
         "- 확인 그림: `확인/sheet_*.jpg`(소리마다 파형 + 스펙트로그램), `확인/loops.jpg`(루프 이음매).", "",
         "| 번호 | 파일 | 단계 | 쓰임 | 길이(초) | 루프 | 피크 dBFS | RMS dBFS | 루프 이음매(단차 배수 / 거칠기 배수) | 권장 음량 | 등급 | 메모 |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for (name, fn, peak, loop, sid, steps, use, vol, grade, memo), st in zip(REG, stats):
        seam = f"{st['seam_step']} / {st['seam_click']}" if loop else "-"
        L.append(f"| {sid} | `{name}.wav` | {steps} | {use} | {st['dur']} | {'루프' if loop else '-'}{' (스테레오)' if st['ch'] == 2 else ''} | {st['peak']} | {st['rms']} | {seam} | {vol} | {grade} | {memo} |")
    L += ["", "## 등급별", ""]
    for g in (G1, G2, G3):
        names = [r[0] for r in REG if r[8] == g]
        L.append(f"- **{g}** ({len(names)}): " + ", ".join(names))
    L += ["", "## 27종 대응", "",
          "- S01~S24: 위 표의 번호 칸. '-'는 27종 밖이지만 3판 흐름에서 쓰는 소리(문·빗장·노크·발소리·찰칵·귀 울림 등)를 48 kHz로 새로 만든 것.",
          "- S25(아버지 목소리)·S26(엄마 목소리): 사용자 결정이 '글만'이라 대사 음성은 만들지 않았다. 대신 알아들을 수 없는 웅얼거림 두 개(`voice_murmur_low`, `voice_murmur_soft`)를 선택용으로 두었다.",
          "- S27(환청 바탕): `whisper_bed_loop`. 글만 쓰면 필요 없다.",
          "- '라디오 뚝'은 파일이 아니라 `radio_upstairs_loop`를 `door_slam`과 같은 순간에 끊는 것으로 한다.",
          "- 루프 '이음매 단차 배수'는 끝 표본과 첫 표본의 차를 그 소리의 보통 표본 간 차(RMS)로 나눈 값이다. '거칠기 배수'는 이음매 앞뒤 2 ms의 꺾임(2차 차분)을 소리의 다른 곳 400군데의 중앙값으로 나눈 값이다. 둘 다 3 이하면 이음매가 평소 파형 변화와 구별되지 않는다(딱 소리가 안 난다).", ""]
    open(os.path.join(H, "목록.md"), "w", encoding="utf-8").write("\n".join(L))
    print(len(REG), "sounds")


if __name__ == "__main__":
    main()
