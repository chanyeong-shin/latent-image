# 소품 3D 모델 (1차, 2026-11-18)

> 2026-11-21: 목록 기준은 개정된 `docs/기획/오브젝트_목록.md`. `C02_noodle_cup`, `C08_burner`는 새 시나리오에서 빠졌고, 새로 만들 것(P06 깨진 액자, P23~P26, C02 에너지바, C08 술병, C09 앞치마)은 아직 없다.

48종 전부 생성 완료. 목록·설명·배치는 `../../오브젝트_목록.md`, 만드는 법은 `../../방_제작_계획.md` 4장.

![전체](_contact_sheet.jpg)

- 파일: `<ID>.glb` (Git LFS). Pixal3D 결과 그대로라 크기는 정규화돼 있고 정면은 -Y. 실제 크기로 맞추는 건 `assets/props/assemble_room.py`가 함
- 검수: `sheets/<ID>.jpg` — 윗줄은 원본 4방향 그림, 아랫줄은 모델을 같은 방향에서 렌더한 것, 오른쪽은 비스듬히 본 렌더
- 사용 장수: 4장 = 앞·옆·뒤·옆, 2장 = 시트의 옆면이 치수와 안 맞아(3/4 시점 등) 앞·뒤만 씀
- 옆면 오차: 옆면 그림의 가로/세로 비가 실제 깊이/높이와 얼마나 다른지 (0.3 이하면 4장 사용)
- 면 수는 감면 전 상한(6만 면 기준)이다. 배치가 정해지면 `docs/기획/방_제작_계획.md` 5장 기준으로 줄인다
- 다시 만드는 법: `assets/props/tools/prop_pipeline.py assets/props/objects.py <작업폴더> <ID> --seed N` (ComfyUI 실행 중이어야 함), 검수 `assets/props/tools/prop_check.py`

| ID | 이름 | 크기 cm (W×D×H) | 사용 장수 | 옆면 오차 | MB | 메모 | 검수 |
|---|---|---|---|---|---|---|---|
| F01_chair | 의자 (깨어나는 자리) | 45×45×85 | 4장 | 0.01 | 4.1 |  | [보기](sheets/F01_chair.jpg) |
| F02_desk | 작업 책상 (계획 벽 아래) | 120×60×75 | 4장 | 0.01 | 4.7 |  | [보기](sheets/F02_desk.jpg) |
| F03_sink_counter | 현상 싱크대 (젖은 쪽) | 200×70×90 | 4장 | 0.06 | 5.7 |  | [보기](sheets/F03_sink_counter.jpg) |
| F04_enlarger_bench | 확대기 작업대 (마른 쪽) | 140×65×90 | 4장 | 0.01 | 5.2 |  | [보기](sheets/F04_enlarger_bench.jpg) |
| F05_enlarger | 확대기 | 45×60×110 | 4장 | 0.29 | 6.6 |  | [보기](sheets/F05_enlarger.jpg) |
| F06_camp_cot | 간이침대와 침낭 | 190×70×45 | 4장 | 0.30 | 5.6 | 시트가 긴 면을 옆면으로 그림. 4장을 90° 돌려 다시 만듦 | [보기](sheets/F06_camp_cot.jpg) |
| F07_armchair | 낡은 안락의자 | 80×80×90 | 4장 | 0.16 | 5.6 |  | [보기](sheets/F07_armchair.jpg) |
| F08_low_shelf | 작은 선반 (개인 구석) | 60×30×60 | 4장 | 0.05 | 3.7 |  | [보기](sheets/F08_low_shelf.jpg) |
| F09_crate | 나무 궤짝 (금고 받침) | 50×40×40 | 4장 | 0.23 | 4.4 |  | [보기](sheets/F09_crate.jpg) |
| F10_flat_file | 도면함 (사슬로 잠김) | 110×80×75 | 2장 | 0.35 | 6.9 |  | [보기](sheets/F10_flat_file.jpg) |
| F11_large_format_camera | 대형 카메라와 삼각대 | 60×70×160 | 2장 | 1.31 | 6.0 | 옆면이 3/4 시점이라 앞·뒤만 씀. 형태는 괜찮음 | [보기](sheets/F11_large_format_camera.jpg) |
| F12_studio_light | 사진관 조명 (우산) | 90×90×180 | 4장 | 0.05 | 5.6 |  | [보기](sheets/F12_studio_light.jpg) |
| F13_backdrop_roll | 말아 둔 배경지 | 40×40×220 | 4장 | 0.12 | 3.0 |  | [보기](sheets/F13_backdrop_roll.jpg) |
| F14_safelight | 안전등 | 25×15×25 | 4장 | 0.25 | 4.4 |  | [보기](sheets/F14_safelight.jpg) |
| F15_in_use_lamp | '사용 중' 경고등 | 30×12×12 | 4장 | 0.05 | 2.9 | 등보다 상자에 가까움. 다시 만들 후보 | [보기](sheets/F15_in_use_lamp.jpg) |
| F16_covered_mirror | 검은 천으로 덮은 거울 | 50×5×70 | 4장 | 0.17 | 3.2 |  | [보기](sheets/F16_covered_mirror.jpg) |
| F17_bucket | 그을린 양동이 | 30×30×30 | 4장 | 0.07 | 5.1 |  | [보기](sheets/F17_bucket.jpg) |
| F18_folding_chair | 접이식 철제 의자 | 45×45×80 | 4장 | 0.17 | 4.7 |  | [보기](sheets/F18_folding_chair.jpg) |
| P01_safe | 금고 | 35×30×30 | 4장 | 0.20 | 4.4 |  | [보기](sheets/P01_safe.jpg) |
| P02_cassette | 카세트테이프 | 10×1.2×6.4 | 2장 | 0.52 | 3.6 |  | [보기](sheets/P02_cassette.jpg) |
| P03_cassette_recorder | 휴대용 카세트 녹음기 | 25×6×15 | 4장 | 0.14 | 4.1 |  | [보기](sheets/P03_cassette_recorder.jpg) |
| P04_key | 작은 황동 열쇠 | 6×0.5×2.5 | 4장 | 0.07 | 3.3 |  | [보기](sheets/P04_key.jpg) |
| P05_lighter | 라이터 | 2.5×1.2×8 | 4장 | 0.13 | 2.7 |  | [보기](sheets/P05_lighter.jpg) |
| P06_photo_frame | 졸업사진 액자 | 18×3×24 | 2장 | 2.50 | 2.1 | 얇은 물체라 옆면 비율 검사가 의미 없음. 앞·뒤만 씀 | [보기](sheets/P06_photo_frame.jpg) |
| P07_dev_tray | 현상 트레이 | 30×40×6 | 4장 | 0.07 | 2.8 |  | [보기](sheets/P07_dev_tray.jpg) |
| P08_chem_bottle | 갈색 약품병 | 10×10×24 | 4장 | 0.04 | 2.9 |  | [보기](sheets/P08_chem_bottle.jpg) |
| P09_timer | 현상 타이머 | 20×12×22 | 4장 | 0.08 | 3.8 |  | [보기](sheets/P09_timer.jpg) |
| P10_tongs | 트레이 집게 | 3×2×20 | 4장 | 0.09 | 2.7 |  | [보기](sheets/P10_tongs.jpg) |
| P11_graduate | 계량 실린더 | 9×9×26 | 4장 | 0.16 | 2.1 |  | [보기](sheets/P11_graduate.jpg) |
| P12_dev_tank | 필름 현상 탱크 | 10×10×13 | 4장 | 0.17 | 4.4 |  | [보기](sheets/P12_dev_tank.jpg) |
| P13_paper_safe | 인화지 보관함 | 32×28×12 | 2장 | 0.39 | 3.2 |  | [보기](sheets/P13_paper_safe.jpg) |
| P14_light_box | 라이트박스 | 40×30×8 | 4장 | 0.17 | 2.4 |  | [보기](sheets/P14_light_box.jpg) |
| P15_easel | 인화 이젤 | 40×35×5 | 2장 | 0.60 | 4.0 | 얇은 판으로 단순하게 나옴 | [보기](sheets/P15_easel.jpg) |
| P16_loupe | 루페 | 5×5×6 | 4장 | 0.08 | 2.7 |  | [보기](sheets/P16_loupe.jpg) |
| P17_paper_cutter | 재단기 | 40×35×10 | 2장 | 0.71 | 3.0 |  | [보기](sheets/P17_paper_cutter.jpg) |
| P18_film_camera | 망원 렌즈 필름 카메라 | 15×30×12 | 4장 | 0.29 | 4.5 |  | [보기](sheets/P18_film_camera.jpg) |
| P19_pill_bottle | 처방 약병 | 4×4×8 | 4장 | 0.12 | 2.1 |  | [보기](sheets/P19_pill_bottle.jpg) |
| P20_notebook | 노출 기록 노트 | 15×2×21 | 2장 | 0.60 | 2.1 |  | [보기](sheets/P20_notebook.jpg) |
| P21_candle | 타다 남은 초 | 6×6×7 | 4장 | 0.03 | 2.9 |  | [보기](sheets/P21_candle.jpg) |
| P22_negative_sleeves | 네거티브 보관 파일 | 25×3×30 | 2장 | 4.13 | 3.3 | 얇은 물체. 앞·뒤만 씀 | [보기](sheets/P22_negative_sleeves.jpg) |
| C01_box_closed | 골판지 상자 | 40×30×30 | 4장 | 0.16 | 2.2 |  | [보기](sheets/C01_box_closed.jpg) |
| C02_noodle_cup | 컵라면 용기 | 10×10×10 | 4장 | 0.21 | 2.6 |  | [보기](sheets/C02_noodle_cup.jpg) |
| C03_water_bottle | 생수병 | 7×7×24 | 4장 | 0.05 | 2.8 |  | [보기](sheets/C03_water_bottle.jpg) |
| C04_chem_jug | 약품 대형 용기 | 20×12×30 | 2장 | 0.53 | 2.7 |  | [보기](sheets/C04_chem_jug.jpg) |
| C05_paper_box | 인화지 상자 | 30×25×5 | 2장 | 0.58 | 2.5 |  | [보기](sheets/C05_paper_box.jpg) |
| C06_mug | 머그컵 | 9×12×10 | 2장 | 0.30 | 2.1 |  | [보기](sheets/C06_mug.jpg) |
| C07_ashtray | 재떨이 | 12×12×4 | 4장 | 0.08 | 3.5 |  | [보기](sheets/C07_ashtray.jpg) |
| C08_burner | 휴대용 버너 | 34×27×11 | 2장 | 0.40 | 4.2 |  | [보기](sheets/C08_burner.jpg) |
