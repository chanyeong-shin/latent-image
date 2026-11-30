"""방에 깔리는 일상 소음 후보 (2026-11-30, 사용자: "방에서 일상적인 소음이 계속 들리면 ... 엄마 대사 때 확 조용해지고").
Freesound CC0 후보를 30초 반복(끝 1초 교차 페이드)으로 다듬고 크기를 -30 dBFS RMS로 맞춘다 -> snd/room_amb_loop_<n>.mp3, data.json 항목.
게임: Flow3.Loops가 문을 닫은 뒤 내내 room_amb_loop를 0.3으로 깔고, 엄마 줄 동안 0.25초에 꺼졌다 1.2초 뒤 돌아온다."""
import json, os, subprocess
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000
cand = json.load(open(os.path.join(H, "candidates.json"), encoding="utf-8"))["room_amb_loop"]


def load(path, ss, t):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(ss), "-t", str(t), "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)


def loop(x, c=1.0):
    c = int(c * SR); w = np.linspace(0, 1, c)
    return np.concatenate([x[-c:] * (1 - w) + x[:c] * w, x[c:-c]])


out = {}
for i, c in enumerate(cand, 1):
    t = min(31.0, c["dur"] - 0.2); ss = max(0.0, min(8.0, c["dur"] - t - 0.1))
    x = loop(load(os.path.join(H, "raw", c["file"]), ss, t))
    x *= 10 ** (-30 / 20) / (np.sqrt(np.mean(x ** 2)) + 1e-9)
    x *= min(1.0, 0.89 / np.max(np.abs(x)))
    np.save(os.path.join(H, "raw", f"amb_{i}.npy"), x.astype(np.float32))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "128k", os.path.join(H, "snd", f"room_amb_loop_{i}.mp3")],
                   input=x.astype(np.float32).tobytes(), check=True)
    out[i] = c
    print(i, c["title"], f"{len(x)/SR:.1f}s")

KO = {"Livingroom at night": "밤의 거실", "room tone fridge apartment kitchen2 farther": "아파트 부엌 냉장고(멀리)", "Abandoned Basement Drone": "버려진 지하실의 웅웅거림",
      "Large Refrigerator compressor hum 1": "큰 냉장고 압축기 소리", "amb_garden_night.wav": "밤 마당(창 밖)", "room tone apartment small room quiet +distant drips and traffic haze.flac": "작은 방의 정적 + 먼 물방울·차 소리",
      "room tone floor -1 house tram vibration door": "집 지하층의 정적(먼 전차 울림, 문 소리)", "ambience, basement, Pravdi st. 24, Moscow": "아파트 지하실 공기",
      "basement.wav": "지하실", "waterthrupipes.aiff": "벽 속 배관을 지나는 물", "boiler03.wav": "보일러 도는 소리", "water, tap, dripping.WAV": "싱크대 수도꼭지 물방울"}
d = json.load(open(os.path.join(H, "data.json"), encoding="utf-8"))
d["items"] = [it for it in d["items"] if it["id"] != "room_amb_loop"]
alts = []
for i, c in out.items():
    alts.append({"n": i, "name": "녹음: " + KO.get(c["title"], c["title"]),
                 "desc": f"원본 '{c['title']}' · 올린 사람 {c['user']} · 원본 {c['dur']:.0f}초 중 30초 반복 · CC0(자유 사용)",
                 "html": f'<audio controls preload="none" loop src="snd/room_amb_loop_{i}.mp3" style="width:100%;max-width:520px"></audio>'
                         f'<div style="font-size:13px;margin-top:4px"><a href="{c["page"]}" target="_blank" rel="noopener">Freesound에서 원본 보기</a></div>'})
first = d["items"][0]
d["items"].insert(0, {"id": "room_amb_loop", "group": first["group"], "title": "방에 늘 깔리는 일상 소음(새로 넣음)",
                      "text": "쓰는 곳: 문을 닫은 뒤 엔딩 전까지 내내, 아주 작게.\n엄마 대사가 나올 때만 확 조용해졌다가(0.25초) 말이 끝나고 1.2초 뒤 천천히 돌아온다. 환풍기 소리도 같이 꺼진다.",
                      "images": first.get("images", []),
                      "rules": ["Freesound CC0 녹음", "페이지에서는 크기를 같게 맞춤. 게임에서는 더 작게 깐다"], "alts": alts})
json.dump(d, open(os.path.join(H, "data.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("items", len(d["items"]))
