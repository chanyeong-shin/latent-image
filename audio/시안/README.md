# 효과음 시안 검토 페이지

- 링크: https://claude.ai/artifact/7DFeAK3Z7SYZ1BkbFXk4Sx (mockup-review, 저장은 db `review/current`)
- 만든 날: 2026-11-30. 소리 70개 × 시안 6개 = 420개(mp3, `snd/`).
- 시안: 1 지금 게임 / 2 가깝고 건조 / 3 넓게 울리는 지하실 / 4 묵직하고 낮게 / 5 낡고 거칠게 / 6 멀고 먹먹하게. 크기(RMS)는 1번에 맞춤.
- 빠진 것: cough, cough_double, voice_murmur_low, voice_murmur_soft, whisper_bed_loop (목소리는 글로만).
- 다시 만들기: `python make_variants.py` → `python <skills>/mockup-review/scripts/build_page.py data.json --out dist` → `dist/snd`에 `snd` 복사 → 같은 링크로 게시(파일 255개 제한이라 두 번에 나눔).
- 저장 읽기: 사용자가 "저장했어" 하면 db를 읽어 `feedback/round_01.json`으로 두고 `read_save.py`.
