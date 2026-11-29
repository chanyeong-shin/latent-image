"""고른 라디오(2026-11-30: 3번 프랑스어 낭독, 옛 라디오 처리)를 게임 파일로. 위층에서 들리게 1.4 kHz 위를 더 깎고
크기를 예전 합성 라디오에 맞춘다 -> unity/Assets/Resources/Audio/radio_upstairs_loop.wav (반복, 이음매는 make_radio에서 처리)"""
import os, subprocess
import numpy as np
from scipy.signal import butter, sosfiltfilt
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000
x = np.load(os.path.join(H, "raw_radio", "radio_3.npy")).astype(np.float64)
x = sosfiltfilt(butter(4, 1400, "low", fs=SR, output="sos"), x)
r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(H, "..", "sfx", "radio_upstairs_loop.wav"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
ref = np.frombuffer(r.stdout, np.float32)
x *= np.sqrt(np.mean(ref ** 2)) / np.sqrt(np.mean(x ** 2))
x *= min(1.0, 0.89 / np.max(np.abs(x)))
dst = os.path.join(H, "..", "..", "unity", "Assets", "Resources", "Audio", "radio_upstairs_loop.wav")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", dst], input=x.astype(np.float32).tobytes(), check=True)
print(dst, f"{len(x)/SR:.1f}s")
