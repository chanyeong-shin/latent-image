# 방 3판 만들기 스크립트 (2026-11-29)

옛 방(`blender_work/room_layout.blend`, 레포 밖 513MB)에서 3판 방을 다시 만드는 순서다. 블렌더 5.3 헤드리스로 돈다.
한글 경로에서 블렌더가 파일을 못 여는 일을 피하려고 `run.sh` 가 스크립트를 `%TEMP%\claude\roomwork\scripts` 로 복사해 거기서 돌린다.

## 순서

```
cp ../../../../blender_work/room_layout.blend  %TEMP%/claude/roomwork/room_src.blend    # 원본 사본 (원본은 건드리지 않는다)
sh run.sh 01_remove.py      # A. 옛 소품 지우기            → roomA.blend, removed.json
sh run.sh 03_build.py       # B·C. 모델 고치기, 새 소품, 종이 → roomB.blend, papers_list.txt
sh run.sh 04_export.py      # D. glb 내보내기              → room_layout_3.glb, nodes_3.json
python make_table.py        #    노드표·종이 목록          → ../3판_노드표.md, ../3판_종이_목록.txt
sh render_all.sh            # E. 확인 렌더                 → out/R*.jpg
python make_sheets.py       #    묶음 그림                 → docs/design_review/research/방_3판/
```

마지막에 손으로 복사한다: `roomB.blend` → `assets/models/room/room_3판_v1.blend`, `room_layout_3.glb` → `unity/Assets/Room/room_layout_3판.glb`.

## 파일

| 파일 | 하는 일 |
| --- | --- |
| `lib3.py` | 재질, 도형 쌓기(`MB`: 상자·원통·속 빈 원통·평면·굽은 라벨·고리), 종이 평면, 렌더 설정 |
| `01_remove.py` | 지울 목록(X01~X15 + 사용자 결정)과 지우기 |
| `02_analyze.py` | 통짜 생성 모델의 치수 재기(읽기만). B 단계 숫자의 근거 |
| `fix_generated.py` | 도면함 다시 만들기, 싱크대 날개판·다리, 라이트박스 유백 판, 확대기 방향·크기·부품, 책상 서랍 분리 |
| `props_a.py` | 카메라·천·필름 통, 현상 탱크·릴, 이젤, 계량 실린더, 약병, 트레이·집게, 호박색 필터, 전구 줄 |
| `props_b.py` | 환풍기·덮개, 스위치, 차단기함, 문 빗장, 액자 |
| `papers.py` | 종이·사진·필름 평면과 목록 쓰기 |
| `03_build.py` | 위 함수들을 불러 방에 놓는다(자리 숫자는 여기) |
| `04_export.py` | NAV(길찾기) 묶음을 빼고 GLB 로 내보냄, 노드 정보 저장 |
| `look.py` | 아무 .blend 나 시점을 정해 렌더(방 안 / 따로 / 가까이, `hidden`·`red`·`noceil`) |
| `t.py` | 시험: 함수 몇 개만 돌려 `tmp_test.blend` 로 저장 (`fix_generated.open_pose` = 움직이는 부품을 연 자세) |
| `sheet.py`, `make_sheets.py`, `make_table.py` | 묶음 그림과 표(보통 파이썬 + PIL) |

## 규칙

- 치수는 cm 로 쓰고 `MB.obj()` 에서 m 로 바꾼다. 소품은 앞 = 로컬 -Y, 위 = +Z, 원점 = 바닥 가운데(벽에 붙는 것은 벽면 가운데).
- 움직이는 부품은 `<id>__<부품>` 이름의 자식이고 원점이 경첩·축이다. 움직임은 custom property `motion` 과 `3판_노드표.md` 에 적었다.
- 이름 끝이 `__hidden` 이면 게임을 시작할 때 꺼 두는 것(glb 안에서는 보이는 상태).
- 이번에 만든 것에는 custom property `gen3 = 1` 이 붙는다.

## F 단계: 다듬기 (v2, 2026-11-29)

손으로 만든 소품이 장난감처럼 보여 면을 늘리고 모서리를 깎고 낡은 질감을 구워 넣었다. v1 은 그대로 두고 따로 저장한다.

```
sh run.sh 05_polish.py roomB.blend roomC.blend     # 다듬기 (roomB = room_3판_v1 과 같은 파일). 묶음 id 를 뒤에 주면 그것만
sh run.sh 06_export_v2.py                          # roomC.blend → room_layout_3_v2.glb, v1 과 이름·부모·원점 견줌
sh run.sh verify_glb.py room_layout_3_v2.glb       # 다시 불러 확인
sh run.sh polish_look.py roomB.blend PB            # 전 렌더 (큰 불 _w / 붉은 안전등 _r)
sh run.sh polish_look.py roomC.blend PA            # 후 렌더
python make_polish_sheets.py                       # docs/design_review/research/방_3판/다듬기_전후_NN.jpg, 방_전체_v2.jpg
```

손으로 복사: `roomC.blend` → `assets/models/room/room_3판_v2.blend`, `room_layout_3_v2.glb` → `assets/models/room/room_layout_3판_v2.glb` (유니티 쪽 교체는 따로).

| 파일 | 하는 일 |
| --- | --- |
| `polish_lib.py` | 낡은 질감 노드 묶음 `POL_WEAR`(노이즈 얼룩·틈 때·모서리 닳음·녹·먼지·흘러내린 자국·긁힘·가죽결·나뭇결), 재질 사전 `PRESETS`, 모서리 베벨, 굽기(Cycles CPU, 색 / 거칠기·금속 / 노멀), 구운 재질 `pol_<묶음>` |
| `polish_geo.py` | 병·뚜껑·실린더를 72각으로 다시 돌려 만들기(속벽·입술·나사산), 차단기 레버, 카메라 디테일 |
| `05_polish.py` | 묶음 표(G): 어떤 노드를 한 장(256~1024)에 굽는지, 같은 모양(병 3개·트레이 4개 등)은 한 번 구워 나눠 씀 |
| `06_export_v2.py`, `polish_look.py`, `make_polish_sheets.py` | 내보내기·확인 렌더·묶음 그림 |

- 종이 재질 칸(T08_label/tape, T09, T10, N13 …)과 `g3_glow_dot`, `P10_tip_N`, `P11_marks`, 액체 재질은 굽지 않고 그대로 둔다. 구운 면의 UV 만 새로 편다.
- 크기가 바뀐 것: 병의 테이프 칸(5.1~5.5 x 1.9 → 6.6 x 3.8cm, 조색액 병은 6.6 x 3.2), 차단기 레버(길이 2.6 → 3.0cm).
