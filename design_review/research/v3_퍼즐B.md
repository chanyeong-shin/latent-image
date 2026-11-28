# v3 퍼즐 B — 핀홀 · 증거 보드1 · 확대기 · 테이프 고도화 변형 20개

작성 2026-11-28. 공통 브리프(`scratchpad/v3/brief.md`) 기준. 같은 내용 JSON: `scratchpad/v3/puzB.json`(frames 포함).

읽은 것: `MiniPuzzles.cs`(Pinhole·Board1·Enlarger·Tape), `GameFlow.cs` Steps, `MemoryScene.cs`(A-3, A-4, B-4, B-5, V48), `puzzles.json`, 캡처 `audit/A` 62~81번, 기존 조사 `01_퍼즐조작.md`·`02_암실실제절차.md`·`00_교차검증과_종합.md`. 아래 변형은 01의 '방향 A/C' 표를 퍼즐별 구체안으로 펼친 것이고, 02의 고증 지적(확대기 조리개, 4.76, 접합 면)을 반영했다.

규칙 점검: 모든 변형은 화면 설명 글 없음, 사각 패널 없음(지금 패널을 지우는 쪽), 새 3D 모델 없음. 새로 필요한 건 각 변형의 '새로 필요' 줄에 텍스처·클립 단위로 적었다.


---

## 핀홀 상자 · 주름 속 열쇠 · 도면함

> **문제** — 버튼 두 번 누르면 끝나잖아. 핀홀로 왜 주름 속을 봐야 하는지도, 거꾸로 보이는 게 왜 중요한지도 모르겠다.

### 지금 상태 진단 (캡처 확인)

- `63_panel_pinhole.png`: 화면 오른쪽 위에 나무 사각 패널(간유리 + 황동 손잡이 2개)이 뜬다. 사용자 규칙 '사각 테두리 금지'에 걸린다.
- 같은 화면에서 상자 뒷면 3D 간유리는 바로 선 상, 패널 안은 거꾸로 선 상이라 둘이 서로 다르다.
- ◀ ▶ 를 두 번 누르면 끝(코드 `Pinhole.Tick`, 90°씩 회전). '거꾸로 맺힌다'는 사실이 답이 아니라 장애물일 뿐이다.
- `64_click_F11_large_format_camera.png`: 대형 카메라는 누르기만 하면 '[주름 사이에서 작은 열쇠가 떨어진다]'. 주름을 찾는 행동이 없다.
- `66_use_F10_flat_file.png`: 도면함 열기는 열쇠 대기 한 번. 화면 가운데 네 모서리 괄호(조준 표시)가 사각 틀처럼 보인다.

### 조사에서 가져온 원칙

- 핀홀·카메라 옵스큐라의 상은 위아래와 좌우가 모두 뒤집힌다. 반투명 막을 뒤에서 보면 좌우는 바로 서고 위아래만 거꾸로 남는다. ([Wikipedia, Camera obscura](https://en.wikipedia.org/wiki/Camera_obscura))
- 상자를 밀고 당기거나 겨누는 방향을 바꿔 선명한 상을 찾는다. 상은 어둡고, 눈이 어둠에 익을 때까지 기다려야 보인다. ([Photoworks / George Eastman Museum](https://photoworks.org.uk/learn/how-to/make-a-camera-obscura))
- 대형 카메라는 간유리에 거꾸로 맺힌 상을 보고 주름(벨로우즈)을 늘였다 줄여 초점을 맞춘다. 거꾸로 보는 것이 정상 작업이다. ([Wikipedia, View camera](https://en.wikipedia.org/wiki/View_camera))
- 주름의 빛샘(바늘구멍)은 어두운 방에서 안에 불을 넣고, 머리를 움직이며 주름 모서리를 보면 찾는다. 대개 접힌 모서리 끝에 생긴다. ([Vintage Camera Hut](https://www.vintagecamerahut.com/blogs/vintage-camera-hut-blog/how-to-check-folding-camera-bellows-for-light-leaks))
- 보조 도구(The Room 2의 접안렌즈)는 '들고 움직이는' 순간에만 숨은 기호를 보여 준다. 패널이 아니라 손에 든 물건이 창이다. ([Pocket Gamer, The Room 2](https://www.pocketgamer.com/the-room-2/how-to-solve-the-room-2-chapter-1-walkthrough-and-puzzle-guide))

### 변형 5개

#### pinhole-1 상자 들고 겨누기

패널을 없애고 핀홀 상자를 손에 든다. 마우스로 몸을 돌리면 상자 뒷면 간유리(지금 있는 3D RenderTexture)에 방이 위아래 뒤집혀 비친다. 대형 카메라 쪽으로 겨누고 1.5초 멈추면 주름 사이에서 작은 황동빛 점이 0.4초 간격으로 깜빡이고, 상자를 내리면 그 점이 실제 주름 셋째 칸에 남아 있다.

- 진행: 책상 위 핀홀 상자를 집는다(손에 든 상태, 화면 아래쪽 가운데에 상자 뒷면이 크게 보임) → 몸을 돌리면 간유리 속 방이 거꾸로 흘러간다. 창 대신 구석의 대형 카메라 쪽에서 상이 가장 밝다 → 주름이 간유리 가운데 오면 반짝이는 점 하나 → 상자를 내리면 실제 주름에 같은 빛이 0.8초 남는다 → 눌러서 열쇠
- 쓰는 리소스: P26_diy_camera_kit 모델·뒷면 간유리 RenderTexture(MiniPuzzles.Pinhole.Begin 그대로); F11_large_format_camera 모델; 효과음 glass_ting.wav(반짝임), paper.wav; A-3 대사(주름 속은 아무도 안 봐)
- 새로 필요: 없음(들고 있기 카메라 오프셋·조준 판정 코드만)
- 비용: 하 · 1~1.5일
- 장면:
  - **들기** (2.5초, 바탕 `63_panel_pinhole_done.png`): 상자를 집으면 화면 아래 가운데에 상자 뒷면이 손에 들린 채 보인다. 간유리에는 책상과 벽이 위아래 뒤집혀 흐릿하게(밝기 약 40%) 비친다.
  - **겨누기** (3.0초, 바탕 `64_click_F11_large_format_camera.png`): 몸을 돌려 남쪽 구석을 겨누면 간유리 속에 거꾸로 선 대형 카메라가 들어온다. 가운데 오면 밝기가 40%→70%로 오르고, 주름 셋째 칸에서 황동빛 점이 0.4초마다 깜빡인다.
  - **열쇠** (2.5초, 바탕 `64_click_F11_large_format_camera.png`): 상자를 내리면 실제 주름 셋째 칸 틈에 같은 빛이 0.8초 남았다 사라진다. 그 틈을 누르면 작은 열쇠가 바닥으로 '팅' 떨어진다. / 자막 「주름 속.. 아무도 안 본다고 했지.」
- 근거: [Wikipedia, Camera obscura (상은 위아래·좌우가 뒤집힘, 반투명 막 뒤에서 보면 위아래만)](https://en.wikipedia.org/wiki/Camera_obscura); [Photoworks, Make a camera obscura (상자를 밀고 당겨 선명하게)](https://photoworks.org.uk/learn/how-to/make-a-camera-obscura); [Wikipedia, View camera (간유리에 거꾸로 맺힘·초점 천·루페)](https://en.wikipedia.org/wiki/View_camera); [Pocket Gamer, The Room 2 Chapter 1 walkthrough (접안렌즈로 어둠 속 기호 찾기)](https://www.pocketgamer.com/the-room-2/how-to-solve-the-room-2-chapter-1-walkthrough-and-puzzle-guide)

#### pinhole-2 빛샘 시험(어둠 속 주름)

실제 주름 빛샘 검사처럼, 엄마가 '주름에 구멍 났나 볼 땐 불 끄고 안에 불을 넣어'라고 하던 기억을 따른다. 안전등을 끄면 방이 3초에 걸쳐 거의 검게(밝기 8%) 되고, 핀홀 상자 안의 작은 등(상자 위 손잡이 아래 전구)을 대형 카메라 렌즈판 자리에 대면 주름 모서리 4곳에서 바늘구멍 빛이 새고, 한 칸만 빛이 막혀 열쇠 모양 그림자가 진다.

- 진행: 기억: 엄마 목소리 '구멍 났나 볼 땐.. 불 끄고 안에 불 넣어 봐' → 안전등을 끈다 → 방이 어두워지고 2초 뒤 눈이 익듯 윤곽이 살짝 돌아온다 → 핀홀 상자를 대형 카메라 앞에 댄다 → 주름 모서리에 빛점 4개, 한 칸에만 검은 열쇠 그림자 → 그 칸을 누른다
- 쓰는 리소스: F14_safelight 켜기/끄기(이미 있는 플래그); F11 주름 머티리얼에 발광 점 4개(셰이더 수정); P26 상자; 효과음 tick.wav(스위치), glass_ting.wav
- 새로 필요: 주름 발광 마스크 텍스처 1장(점 4개 + 열쇠 실루엣)
- 비용: 중 · 2일
- 장면:
  - **불 끄기** (2.5초, 바탕 `64_click_F11_large_format_camera.png`): 안전등 스위치를 내리면 호박색 빛이 3초에 걸쳐 꺼지고 방은 밝기 8%까지 어두워진다. 2초 뒤 대형 카메라 윤곽만 희미하게 남는다. / 자막 「구멍 났나 볼 땐.. 불 끄고 안에 불 넣어 봐.」
  - **빛샘** (3.0초, 바탕 `64_click_F11_large_format_camera.png`): 핀홀 상자를 렌즈판 앞에 대면 주름 속이 안에서 밝아진다. 접힌 모서리 끝 4곳에 바늘구멍 빛이 새고, 셋째 칸 한가운데만 빛이 막혀 열쇠 모양 그림자가 진다.
- 근거: [Vintage Camera Hut, How to check folding camera bellows for light leaks (손전등 시험)](https://www.vintagecamerahut.com/blogs/vintage-camera-hut-blog/how-to-check-folding-camera-bellows-for-light-leaks); [Wikipedia, Bellows (photography)](https://en.wikipedia.org/wiki/Bellows_(photography)); [George Eastman Museum, How to turn a room into a camera obscura (PDF)](https://www.eastman.org/sites/default/files/2020_GEM-CameraObscura_HowTo.pdf); [Pocket Gamer, The Room 2 Chapter 1 walkthrough (접안렌즈로 어둠 속 기호 찾기)](https://www.pocketgamer.com/the-room-2/how-to-solve-the-room-2-chapter-1-walkthrough-and-puzzle-guide)

#### pinhole-3 한 장 찍어 현상하기

핀홀 상자는 '보는' 도구가 아니라 '찍는' 카메라다. 안전등 아래에서 인화지 한 장을 상자 안에 넣고, 대형 카메라 앞 조명대 등을 켠 채 손가락 덮개를 열어 엄마 목소리 '하나.. 둘..'에 맞춰 8까지 센다. 2막 트레이(이미 채운 현상·정지·정착)에 차례로 담그면 흑백이 뒤집힌 네거 인화지가 떠오르고, 주름 사이 열쇠만 하얗게 빛난다.

- 진행: 상자를 열고 인화지 한 장을 붙인다(상자 뚜껑 '딸깍') → 대형 카메라를 겨누고 덮개를 연다. 누르고 있는 동안 엄마 목소리가 하나·둘…을 센다. 4 이하에서 떼면 거의 하얀 종이, 12 넘기면 시커먼 종이 → 현상 트레이에 넣으면 20초에 걸쳐 상이 떠오르고, 반전된 상 속 열쇠가 하얀 점으로 남는다
- 쓰는 리소스: P26 상자; P07 트레이 4개와 떠오름 셰이더(58_shot_print_rising에서 쓰는 것); 집게 P10; shutter.wav, pour.wav, paper.wav
- 새로 필요: 네거 인화 이미지 1장(대형 카메라 쪽을 핀홀로 찍은 흑백 반전, i2i로 제작)
- 비용: 중 · 2~2.5일
- 장면:
  - **노출** (3.0초, 바탕 `64_click_F11_large_format_camera.png`): 대형 카메라 앞에서 핀홀 상자 덮개를 연다. 화면 가장자리가 6% 어두워지고 엄마 목소리가 1초 간격으로 '하나.. 둘..'을 센다. 8에서 손을 뗀다. / 자막 「엄마  하나.. 둘.. 셋..」
  - **현상** (3.0초, 바탕 `58_shot_print_rising.png`): 현상 트레이 속 인화지에 20초에 걸쳐 흑백이 뒤집힌 상이 떠오른다. 대형 카메라는 검은 바탕에 하얀 선으로, 주름 셋째 칸 열쇠는 작은 하얀 점으로 보인다.
- 근거: [George Eastman Museum, How to turn a room into a camera obscura (PDF)](https://www.eastman.org/sites/default/files/2020_GEM-CameraObscura_HowTo.pdf); [Wikipedia, Camera obscura (상은 위아래·좌우가 뒤집힘, 반투명 막 뒤에서 보면 위아래만)](https://en.wikipedia.org/wiki/Camera_obscura); [itch.io, Hiding in the Darkroom (네거를 확대기에 넣고 노광 → 트레이 현상)](https://jrap.itch.io/hididng-in-the-darkroom); [Photoworks, Make a camera obscura (상자를 밀고 당겨 선명하게)](https://photoworks.org.uk/learn/how-to/make-a-camera-obscura)

#### pinhole-4 기억 그림자를 간유리에 겹치기

A-3(검은 화면 목소리) 뒤, 핀홀 상자 간유리에만 엄마의 종이 그림자가 남는다. 상자를 책상 위에서 좌우로 밀면(최대 30cm) 간유리 속 방과 엄마 그림자가 따로 움직이고, 그림자 손끝이 대형 카메라 주름에 정확히 닿는 위치(±2cm)에서 1초 멈추면 그림자가 손을 주름에 넣었다 빼는 컷이 재생되고 사라진다.

- 진행: A-3이 끝나면 핀홀 상자 간유리에 검은 종이 그림자가 거꾸로 서 있다 → 상자를 좌우로 민다. 방은 움직이고 그림자는 제자리라 둘이 겹쳐 간다 → 그림자 손끝이 주름에 닿으면 컷 2장(넣기→빼기, 각 1.2초) → 그림자가 1초에 걸쳐 흩어지고 → 실제 주름으로
- 쓰는 리소스: P26 간유리 RenderTexture; Memory 컷아웃(B5 cut1 엄마 실루엣 재사용 또는 B3 손 뻗는 컷); cutout.mat, paper.wav; A-3 대사
- 새로 필요: 엄마가 손을 뻗는 컷아웃 1장(기존 B 컷 i2i 수정)
- 비용: 중 · 2일
- 장면:
  - **그림자** (2.5초, 바탕 `63_panel_pinhole.png`): A-3 목소리가 끝나고 0.5초 뒤, 핀홀 상자 간유리에만 엄마의 검은 종이 그림자가 거꾸로 서 있다. 방은 아직 그림자와 어긋나 있다.
  - **겹침** (3.0초, 바탕 `63_panel_pinhole.png`): 상자를 오른쪽으로 18cm 밀면 거꾸로 맺힌 대형 카메라가 그림자 앞으로 온다. 손끝이 주름에 닿는 순간 간유리 밝기가 1.3배로 오르고 그림자가 손을 넣었다 빼는 컷이 1.2초씩 지나간다. / 자막 「엄마  엄마 비상금도 거기 있다?」
- 근거: [Wikipedia, Camera obscura (상은 위아래·좌우가 뒤집힘, 반투명 막 뒤에서 보면 위아래만)](https://en.wikipedia.org/wiki/Camera_obscura); [Wikipedia, View camera (간유리에 거꾸로 맺힘·초점 천·루페)](https://en.wikipedia.org/wiki/View_camera); [Pocket Gamer, The Room 2 Chapter 1 walkthrough (접안렌즈로 어둠 속 기호 찾기)](https://www.pocketgamer.com/the-room-2/how-to-solve-the-room-2-chapter-1-walkthrough-and-puzzle-guide)

#### pinhole-5 거꾸로 센 주름 ★ 추천

거꾸로 맺힌다는 사실이 답이 되게 한다. 상자를 대형 카메라에 겨누면(패널 없이 3D 간유리) 주름 12칸 중 위에서 셋째 칸에 엄마가 표시해 둔 하얀 분필 자국이 보인다. 하지만 간유리 상은 위아래가 뒤집혀 있으니 실제로는 아래에서 셋째 칸이다. 위에서 셋째를 누르면 '먼지뿐..', 아래에서 셋째를 누르면 열쇠가 떨어진다.

- 진행: 기억 A-3: '큰 카메라 주름 속은 아무도 안 봐' → 핀홀 상자 간유리로 대형 카메라를 본다. 거꾸로 선 카메라, 주름 한 칸에 하얀 분필 점 → 실제 카메라 앞으로 가서 주름을 센다. 틀린 칸: 손에 먼지, 혼잣말 '거꾸로 맺혔었지..' / 맞는 칸: 열쇠
- 쓰는 리소스: P26 간유리 RenderTexture(MiniPuzzles.Pinhole 재사용, 사각 패널만 제거); F11 주름 머티리얼에 분필 점 1개(데칼); F11 주름 칸별 클릭 영역 12개; paper.wav(먼지), glass_ting.wav(열쇠)
- 새로 필요: 분필 점 데칼 1장
- 비용: 하~중 · 1.5일
- 장면:
  - **간유리** (3.0초, 바탕 `63_panel_pinhole.png`): 상자를 구석으로 겨누면 간유리에 대형 카메라가 거꾸로 선다(다리가 위). 위에서 셋째 주름에 작은 하얀 분필 점이 있다. 간유리 밝기 70%.
  - **틀린 칸** (2.5초, 바탕 `64_click_F11_large_format_camera.png`): 실제 카메라에서 위에서 셋째 주름을 누르면 손끝에 먼지만 묻고 0.6초 '사각' 소리. 2초 뒤 혼잣말이 나온다. / 자막 「..거꾸로 맺혔었지.」
  - **열쇠** (2.5초, 바탕 `64_click_F11_large_format_camera.png`): 아래에서 셋째 칸(분필 점)을 누르면 주름이 살짝 벌어지고 작은 열쇠가 바닥으로 떨어진다(0.5초, '팅').
- 근거: [Wikipedia, Camera obscura (상은 위아래·좌우가 뒤집힘, 반투명 막 뒤에서 보면 위아래만)](https://en.wikipedia.org/wiki/Camera_obscura); [Wikipedia, View camera (간유리에 거꾸로 맺힘·초점 천·루페)](https://en.wikipedia.org/wiki/View_camera); [Gameranx, Escape Academy 'Where There's Smoke' walkthrough (뒤집힌 방·뒤집힌 글자)](https://gameranx.com/features/id/332238/article/escape-academy-how-to-complete-where-theres-smoke-walkthrough-pt-10/); [Vintage Camera Hut, How to check folding camera bellows for light leaks (손전등 시험)](https://www.vintagecamerahut.com/blogs/vintage-camera-hut-blog/how-to-check-folding-camera-bellows-for-light-leaks)

### 조사원 추천: pinhole-5 거꾸로 센 주름

'거꾸로 맺힌다'가 장식이 아니라 답이 된다(위에서 셋째 = 실제로는 아래에서 셋째). 패널을 지우고 이미 있는 3D 간유리만 쓰며, 새 것은 분필 점 데칼 하나. 틀린 칸의 혼잣말 '거꾸로 맺혔었지..'가 기억 A-3와 이어진다. 변형 1(들고 겨누기)의 조준 조작을 같이 쓰면 더 좋다.


---

## 증거 보드 1 · 감시 사진과 시간표

> **문제** — 사진을 네모 칸에 끌어 넣는 숙제 같다. 진짜 벽은 뒤에 비뚤게 있고, 다 맞혀도 뭘 깨달았는지 안 남는다.

### 지금 상태 진단 (캡처 확인)

- `68_panel_board1.png`: 진짜 계획 벽 위에 2D 코르크판 패널이 덮이고, 뒤로 진짜 벽이 비뚤게 비친다.
- 사진 6장이 모두 서류가방 든 노인이라 '장소'를 가리는 단서가 약하다. 시간표에 손으로 그린 빈 네모 4칸 = 박스 UI.
- 틀리면 '어딘가 안 맞아..'만 뜨고 틀린 칸은 비워진다(코드 `Board1.Tick`).
- `68_panel_board1_done.png`: 다 맞혀도 패널이 닫히며 엉뚱한 사진 벽을 비추고 자막 '[빨간 동그라미. 매일 같은 시간, 같은 자리]'만 남는다. 깨달음이 화면에 남지 않는다.

### 조사에서 가져온 원칙

- 수사 게임의 코르크판은 단서를 붉은 실로 잇는 것 자체가 조작이다. 판은 결론을 대신 내리지 않고, 실의 색·두께로만 관계를 보여 준다. ([Shadows of Doubt DevBlog #4](https://colepowered.com/?p=33958))
- 추리 퍼즐은 하나씩 즉시 정답을 알려 주지 말고 묶어서 확인한다(오브라 딘은 세 개씩). 찍어 맞히기를 막는다. ([Return of the Obra Dinn](https://en.wikipedia.org/wiki/Return_of_the_Obra_Dinn))
- 장면에서 단어를 모아 문장 빈칸을 채우는 방식은, 플레이어가 '본 것'을 '말'로 바꾸게 한다. ([The Case of the Golden Idol](https://en.wikipedia.org/wiki/The_Case_of_the_Golden_Idol))
- 실제 감시 일지는 24시간제 시각, 본 사실과 추측의 구분, 사진 파일 번호 대조, 놓친 시간(공백)까지 적는다. ([TN PI Study Guide 6.1](https://open-exam-prep.com/study-guides/tn-private-investigator/surveillance-strategy-equipment/stationary-surveillance))
- 사진가는 밀착 인화지를 루페로 보고 고른 컷에 색 연필(그리스 펜슬)로 동그라미를 친다. 앞뒤 컷이 시간의 흐름을 보여 준다. ([Wikipedia, Contact print / Magnum](https://www.magnumphotos.com/theory-and-practice/magnum-photographers-contact-sheets-the-images-behind-the-image/))

### 변형 5개

#### board1-1 밀착 인화지에 빨간 동그라미

사진 6장 대신, 라이트박스 위 밀착 인화지(36컷, 이미 빨간 동그라미가 있는 그 소품)를 쓴다. 루페를 컷 위로 끌면 그 컷만 2.5배로 커지고, 시계·버스 번호·편의점 간판이 읽힌다. 시간표 4줄과 같은 시각이 찍힌 컷에 그리스 펜슬로 동그라미를 치면(4개), 같은 시각 컷이 날짜만 바꿔 7번 반복된다는 게 한눈에 드러난다.

- 진행: 라이트박스에 밀착 인화지가 깔려 있다. 루페를 집어 컷 위로 끈다 → 루페 속 컷: 정류장 시계 07:52, 편의점 시계 19:30… 시간표에 있는 시각이면 동그라미 → 4개를 치면 같은 줄의 다른 날 컷 6개에 동그라미가 연필 자국처럼 0.15초 간격으로 따라 그려진다 → '7일 — 같은 시간'
- 쓰는 리소스: P14_light_box 위 밀착 인화지(70_click_P14_light_box에 보이는 것); surv_1~6 이미지; D13_timetable 종이; paper.wav(펜슬)
- 새로 필요: 밀착 인화지 텍스처 1장(36컷, surv 컷 재배치 + 시계·간판 디테일 i2i)
- 비용: 중 · 2일
- 장면:
  - **루페** (3.0초, 바탕 `70_click_P14_light_box.png`): 라이트박스 위 밀착 인화지. 루페(둥근 확대경)를 끈 자리만 2.5배로 커져, 버스 정류장 컷 안의 시계가 07:52로 읽힌다.
  - **동그라미** (3.0초, 바탕 `70_click_P14_light_box.png`): 시간표 4줄에 맞는 컷 4개에 빨간 그리스 펜슬 동그라미. 마지막 하나를 그리면 같은 줄 다른 날 컷 6개에 동그라미가 0.15초 간격으로 따라 그려진다. / 자막 「..매일. 같은 시간이었어.」
- 근거: [Wikipedia, Contact print (밀착 인화지는 루페로 고른다)](https://en.wikipedia.org/wiki/Contact_print); [Magnum Photos, Contact sheets: the images behind the image](https://www.magnumphotos.com/theory-and-practice/magnum-photographers-contact-sheets-the-images-behind-the-image/); [Open Exam Prep, TN Private Investigator 6.1 Stationary Surveillance (감시 일지에 들어갈 것)](https://open-exam-prep.com/study-guides/tn-private-investigator/surveillance-strategy-equipment/stationary-surveillance); [Wikipedia, Return of the Obra Dinn (세 개씩 묶어 확인)](https://en.wikipedia.org/wiki/Return_of_the_Obra_Dinn)

#### board1-2 붉은 실로 잇기(진짜 벽 위) ★ 추천

2D 패널을 없애고 진짜 계획 벽을 정면으로 본 채 조작한다. 시간표 줄 옆 압정을 잡고 끌면 붉은 실이 풀려 나오고, 사진의 압정에 걸면 '탁'. 네 줄을 다 걸 때까지 맞는지 알려 주지 않는다. 다 걸면 맞은 실은 팽팽해지고 틀린 실은 늘어져 처진다(개수로만 알려 주는 오브라 딘 방식). 전부 맞으면 실 4개가 0.3초 간격으로 팽팽해지며 판 아래로 '매일 같은 시간' 메모가 미끄러진다.

- 진행: 계획 벽 앞에서 시간표 '07:52 정류장 버스' 옆 압정을 잡는다 → 실을 끌어 정류장 사진 압정에 건다. 4줄 모두 같은 방법 → 넷 다 걸면 확인: 틀린 실 1~2개가 처진다 → 그 실만 다시 / 다 맞으면 실이 팽팽해지고 빨간 동그라미
- 쓰는 리소스: R10_planning_board 실제 벽 모델(사진·종이 그대로); surv_1~6; 붉은 실(LineRenderer, 패널 그림의 붉은 실 색); paper.wav, tick.wav(압정)
- 새로 필요: 없음
- 비용: 중 · 2일
- 장면:
  - **잇는 중** (3.0초, 바탕 `68_panel_board1.png`): 진짜 벽을 정면으로 본다(패널 없음). '07:52 정류장 버스' 압정에서 붉은 실이 커서를 따라 늘어나 정류장 사진 쪽으로 간다.
  - **확인** (3.0초, 바탕 `68_panel_board1.png`): 네 줄을 다 걸었다. 셋은 팽팽, 하나는 처져 아래로 활처럼 늘어진다. 글은 없다.
  - **팽팽** (2.5초, 바탕 `68_panel_board1.png`): 처진 실을 고쳐 걸면 네 실이 0.3초 간격으로 '팅' 팽팽해지고, 사진 4장에 빨간 동그라미가 그려진다. / 자막 「..매일 같은 시간, 같은 자리.」
- 근거: [ColePowered, Shadows of Doubt DevBlog #4: Case Folders & Cork Boards](https://colepowered.com/?p=33958); [Wikipedia, Return of the Obra Dinn (세 개씩 묶어 확인)](https://en.wikipedia.org/wiki/Return_of_the_Obra_Dinn); [Open Exam Prep, TN Private Investigator 6.1 Stationary Surveillance (감시 일지에 들어갈 것)](https://open-exam-prep.com/study-guides/tn-private-investigator/surveillance-strategy-equipment/stationary-surveillance); [Magnum Photos, Contact sheets: the images behind the image](https://www.magnumphotos.com/theory-and-practice/magnum-photographers-contact-sheets-the-images-behind-the-image/)

#### board1-3 내 일지의 빈칸

시간표가 완성된 표가 아니라 아들이 쓰다 만 감시 일지다: '07:52 [    ]에서 버스', '19:30 [    ]에서 [    ]'. 사진 속 정류장 표지판, 편의점 간판, 손에 든 술병을 누르면 그 낱말이 일지 아래 연필 글씨로 모인다(최대 8개). 빈칸에 낱말을 넣고, 한 줄이 다 맞으면 연필이 볼펜으로 덧써지며 굳는다. 2개 이상 틀리면 아무 일도 없고, 1개만 틀리면 그 줄 끝에 물음표가 하나 생긴다.

- 진행: 사진 속 물건(표지판·간판·병)을 누르면 낱말이 일지 아래로 모인다 → 낱말을 빈칸에 놓는다 → 줄이 맞으면 볼펜으로 덧써짐 → 넷 다 굳으면 '매일 같은 시간' 문장이 마지막 줄에 써진다
- 쓰는 리소스: surv_1~6; D13_timetable 종이 텍스처; Fonts(손글씨); paper.wav
- 새로 필요: 없음(사진 속 클릭 영역 좌표만)
- 비용: 중 · 2일
- 장면:
  - **낱말 모으기** (3.0초, 바탕 `68_panel_board1.png`): 사진 속 편의점 간판을 누르면 '편의점'이 연필 글씨로 일지 아래 줄에 써진다(0.4초). 이미 '정류장', '술병'이 모여 있다.
  - **굳음** (2.5초, 바탕 `68_panel_board1.png`): 네 줄을 다 채우면 연필 글씨가 0.2초씩 볼펜으로 덧써지고, 마지막 줄에 '매일, 같은 시간'이 아들 글씨로 써진다.
- 근거: [Wikipedia, The Case of the Golden Idol (단어 모아 빈칸 채우기)](https://en.wikipedia.org/wiki/The_Case_of_the_Golden_Idol); [Open Exam Prep, TN Private Investigator 6.1 Stationary Surveillance (감시 일지에 들어갈 것)](https://open-exam-prep.com/study-guides/tn-private-investigator/surveillance-strategy-equipment/stationary-surveillance); [Wikipedia, Her Story (말로 검색해 영상 찾기)](https://en.wikipedia.org/wiki/Her_Story_(video_game))

#### board1-4 라이트박스에 겹쳐 보기

날짜가 다른 같은 시각 사진 두 장을 라이트박스에 겹쳐 올리면(투명한 네거처럼 비침), 아버지가 같은 자리 같은 자세로 정확히 겹친다. 시간표 한 줄마다 두 장을 골라 겹치고, 겹치면 실루엣 오차가 0이 되어 하나의 진한 사람이 된다. 다른 시각끼리 겹치면 유령처럼 두 사람이 어긋나 보인다. 퍼즐을 풀며 '내가 얼마나 집요하게 봤는지'를 깨닫게 하는 방식.

- 진행: 보드에서 사진 두 장을 떼어 라이트박스로 가져간다 → 겹쳐 올리면 빛이 비쳐 두 상이 겹친다. 어긋나면 흐린 두 사람 → 정확히 겹치면 한 사람으로 진해지고, 사진 아래 연필 날짜 두 개가 보인다 → 4쌍 다 하면 '7일 — 같은 시간'
- 쓰는 리소스: P14_light_box(밝은 면); surv 사진 텍스처(반투명 곱하기 블렌드); paper_slide.wav
- 새로 필요: 같은 장소 다른 날 사진 4장(surv i2i 변형)
- 비용: 중 · 2일
- 장면:
  - **어긋남** (2.5초, 바탕 `70_click_P14_light_box.png`): 다른 시각 사진 두 장을 겹치면 두 사람이 유령처럼 반쯤 비쳐 어긋난다(투명도 50%).
  - **겹침** (2.5초, 바탕 `70_click_P14_light_box.png`): 같은 시각(07:52) 다른 날 두 장을 겹치면 인물이 정확히 겹쳐 진한 한 사람이 되고, 아래 연필 날짜 'D-13', 'D-12'가 비친다. / 자막 「..한 번도 안 바뀌었어.」
- 근거: [Wikipedia, Contact print (밀착 인화지는 루페로 고른다)](https://en.wikipedia.org/wiki/Contact_print); [Wikipedia, Blow Out (1981) — 사진 컷을 이어 붙이고 녹음과 맞춰 총성을 찾음](https://en.wikipedia.org/wiki/Blow_Out); [Open Exam Prep, TN Private Investigator 6.1 Stationary Surveillance (감시 일지에 들어갈 것)](https://open-exam-prep.com/study-guides/tn-private-investigator/surveillance-strategy-equipment/stationary-surveillance)

#### board1-5 그림자 길이로 시간 세우기(건조줄)

사진에는 시계가 없다. 대신 해 그림자의 길이·방향, 가로등 켜짐이 시간을 말한다. 사진 6장을 건조줄 집게에 아침→저녁 순으로 건다: 07:40 긴 그림자 서쪽, 08:30 조금 짧게, 19:30 가로등. 시각이 없는 2장(낮 12시 무렵 그림자 거의 없음)은 시간표에 없는 '빈 시간'이라 줄 끝에 남는다. 다 걸면 시간표 종이가 집게 위에 겹쳐 걸린다.

- 진행: 보드에서 사진을 떼어 건조줄로 간다 → 그림자가 긴 것부터(아침) 왼쪽 집게에 건다. 저녁 가로등 사진은 오른쪽 → 순서가 맞으면 집게가 차례로 '딸깍' 조이고 시간표 종이가 그 위에 걸린다. 틀리면 사진이 집게에서 미끄러져 0.5초 흔들림
- 쓰는 리소스: R09_drying_line_0 건조줄·집게; surv_1~6; paper_slide.wav, tick.wav
- 새로 필요: 그림자·가로등이 분명한 사진 2~3장 i2i 보정
- 비용: 중 · 2일
- 장면:
  - **걸기** (3.0초, 바탕 `58_shot_print_rising.png`): 건조줄에 사진 4장이 걸렸다. 왼쪽부터 그림자가 길게 서쪽으로 → 점점 짧게 → 맨 오른쪽은 가로등이 켜진 저녁.
  - **완성** (2.5초, 바탕 `58_shot_print_rising.png`): 여섯째 집게에 마지막 사진을 걸면 집게가 0.2초 간격으로 조이고, 시간표 종이가 줄 위에 함께 걸린다. / 자막 「해가 같은 데서 뜨듯이.. 아빠도.」
- 근거: [Open Exam Prep, TN Private Investigator 6.1 Stationary Surveillance (감시 일지에 들어갈 것)](https://open-exam-prep.com/study-guides/tn-private-investigator/surveillance-strategy-equipment/stationary-surveillance); [Wikipedia, Telling Lies (영상 앞뒤로 훑기)](https://en.wikipedia.org/wiki/Telling_Lies_(video_game)); [ColePowered, Shadows of Doubt DevBlog #4: Case Folders & Cork Boards](https://colepowered.com/?p=33958)

### 조사원 추천: board1-2 붉은 실로 잇기(진짜 벽 위)

2D 패널을 없애고 진짜 벽 위에서 한다(박스 UI 규칙 해결). 붉은 실은 수사 게임의 표준 동작이고, 네 줄을 다 건 뒤 '처진 실'로 틀린 개수만 보여 주는 묶음 확인은 찍어 맞히기를 막는다. 새 에셋 없음. 마지막에 사진에 빨간 동그라미가 그려져 '매일 같은 시간'이 화면에 남는다.


---

## 확대기 · 잘린 필름 조각

> **문제** — 사진 하는 사람이 보면 틀렸다. 확대기 조리개를 조여도 필름에 흐리게 찍힌 뒤쪽은 안 살아난다. 그리고 숫자 버튼 누르기다.

### 지금 상태 진단 (캡처 확인)

- `75_panel_enlarger.png`: 오른쪽 회색 사각 패널(흐린 사진, f 숫자 6칸, 초점 막대).
- 원리 오류: 확대기 조리개를 조여도 필름에 이미 흐리게 찍힌 뒤쪽은 선명해지지 않는다(02_암실실제절차 5장, Ilford). 지금 코드 `Enlarger.DofMin`은 f/11에서만 흐림 0.
- 기억 A-4 대사 '뒤까지 보려면.. 조여. 11까지.'가 틀린 원리를 가르치고, 혼잣말 '11까지.. 조이라고 했지.'가 답을 그대로 말한다.
- `75_panel_enlarger_done.png`: 다 맞히면 패널만 사라지고 이젤 위 빛은 그대로. 영수증을 '읽은' 순간이 화면에 없다.

### 조사에서 가져온 원칙

- 확대기는 렌즈를 활짝 연 채 머리 높이로 크기를 정하고, 포커스 파인더를 이젤 가운데에 놓고 필름 입자에 초점을 맞춘다. 그 다음 f8쯤으로 조이며 딸깍 수를 센다(가장자리 선명도·고른 밝기), 노광은 약 10초. ([ILFORD, Making your first print](https://www.ilfordphoto.com/wp/wp-content/uploads/2017/04/Making-your-first-print.pdf))
- 머리를 올리면 상이 커지고, 크기를 바꾸면 초점을 다시 맞춰야 한다. 이젤 날은 상을 잘라 흰 테두리를 남긴다. ([Wikipedia, Enlarger](https://en.wikipedia.org/wiki/Enlarger))
- 그레인 포커서는 거울과 확대 렌즈로 입자를 크게 보여 준다. 입자가 또렷해지는 순간이 초점이다. ([LensNotes / LegacyPro](https://lensnotes.com/?p=521))
- 영화 「욕망(Blowup)」은 사진을 키우고 또 키워, 굵어지는 입자 사이에서 덤불 속 형체를 찾는다. 키우면 보이지만 너무 키우면 입자가 삼킨다. ([Wikipedia, Blowup](https://en.wikipedia.org/wiki/Blowup))
- 하얗게 날아간 곳은 구멍 뚫은 판지로 몇 초 더 빛을 줘(버닝) 디테일을 살린다. 도구는 계속 움직여야 테두리가 안 남는다. ([35mmc, Dodge, Burn and Other Heresies](https://www.35mmc.com/04/05/2020/dodge-burn-and-other-heresies-darkroom-technique-part-5-by-sroyon-mukherjee))

### 변형 5개

#### enlarger-1 머리 올리고 입자에 초점(Blow-Up) ★ 추천

조리개 버튼 대신 확대기 머리 높이와 초점 노브를 쓴다. 잘린 필름 조각은 아주 작아서 영수증 글씨가 점처럼 보인다. 머리를 올리면 상이 커지지만 흐려지고(크기를 바꾸면 초점을 다시), 그레인 포커서를 이젤에 놓고 들여다보며(화면 가운데 둥근 빛 원 안) 노브를 돌려 입자를 또렷하게 한다. 너무 높이 올리면(4배 이상) 입자가 글씨를 삼켜 못 읽는다. 2.5~3배 사이에서 입자가 서면 '서도윤'이 읽힌다.

- 진행: 기억 A-4 새 대사: '작은 건.. 키워서 봐. 입자에 맞춰' → 높이 손잡이를 끌어 머리를 올린다 → 이젤 위 상이 커지고 흐려진다 → 이젤 위 그레인 포커서를 들여다보고 노브를 돌린다 → 둥근 시야 속 입자가 서면, 시야를 영수증 위로 옮겨 이름을 읽는다
- 쓰는 리소스: F05_enlarger 모델·이젤·빔 라이트(Enlarger.Begin 그대로); table_0~5 흐림 단계 이미지(초점 단계로 재사용); tick.wav(높이 잠금); A-4 대사 수정
- 새로 필요: 입자(그레인) 오버레이 텍스처 1장, 영수증 확대 크롭 1장(table_0에서 자름)
- 비용: 중 · 2일
- 장면:
  - **머리 올리기** (2.5초, 바탕 `74_click_F05_enlarger.png`): 높이 손잡이를 끌면 확대기 머리가 기둥을 따라 12cm 올라가고, 이젤 위 빛 사각형이 1배→2.6배로 커지며 흐려진다(패널 없음).
  - **포커서** (3.0초, 바탕 `75_panel_enlarger.png`): 그레인 포커서를 들여다보면 화면 가운데 지름 45%의 둥근 빛 원만 남고 나머지는 92% 어두워진다. 노브를 돌리면 원 안의 입자가 흐림→또렷으로 서고, 영수증 글씨가 입자 사이로 읽힌다.
  - **너무 크게** (2.5초, 바탕 `75_panel_enlarger.png`): 4배 넘게 올리면 원 안이 굵은 입자 덩어리로 바뀌어 글씨가 사라진다(블로우업처럼). 다시 내리면 2.5~3배에서 돌아온다. / 자막 「너무 키우면.. 입자만 남아.」
- 근거: [ILFORD, Making your first black & white print (PDF: 개방에서 포커스 파인더로 입자에 초점 → f8로 조이며 딸깍 수 세기, 노광 약 10초, 필름 가장자리 번호로 방향 확인)](https://www.ilfordphoto.com/wp/wp-content/uploads/2017/04/Making-your-first-print.pdf); [Wikipedia, Enlarger (머리를 올리면 커지고, 크기를 바꾸면 초점을 다시; 이젤 날로 자름)](https://en.wikipedia.org/wiki/Enlarger); [LensNotes, What is a focus finder? (그레인 포커서)](https://lensnotes.com/?p=521); [Freestyle, LegacyPro Focuser 10x instructions (PDF)](https://www.freestylephoto.com/static/pdf/product_pdf/legacypro/Legacypro_Focuser_10x_INSTRUCTIONS_2024.pdf); [Wikipedia, Blowup (1966) — 키울수록 입자가 굵어져 덤불 속 형체가 보임](https://en.wikipedia.org/wiki/Blowup)

#### enlarger-2 하얗게 날아간 곳 태워 넣기

영수증과 메모는 창 빛에 하얗게 날아간 자리에 있다. 네거엔 정보가 있지만 보통 노광(10초)에선 인화지에 안 나온다. 첫 장을 노광해 현상하면 그 자리가 하얗다. 둘째 장에서 10초 기본 노광 뒤, 구멍 뚫은 판지를 영수증 위에서 작은 원을 그리며 5초 더 준다. 현상 트레이에서 영수증 글씨가 떠오른다. 판지를 멈추면 둥근 자국, 10초 넘게 주면 그 자리가 까맣게 탄다.

- 진행: 확대기 타이머를 눌러 10초 노광 → 현상 → 식탁 뒤쪽이 하얗게 날아가 있다 → 새 인화지. 10초 노광 뒤, 판지 구멍을 영수증 자리 위에서 원을 그리며 움직인다(마우스 원 그리기) 5초 → 현상 트레이에서 영수증 글씨가 20초에 걸쳐 떠오른다
- 쓰는 리소스: F05 확대기·빔 라이트; P09_timer; P07 트레이·떠오름 셰이더; table_0 이미지(밝기 마스크로 날림 표현); pour.wav, tick.wav
- 새로 필요: 판지(구멍 뚫린 검은 카드) 손 소품 1개(평면 쿼드+텍스처)
- 비용: 중~상 · 3일
- 장면:
  - **첫 장** (2.5초, 바탕 `58_shot_print_rising.png`): 첫 인화지를 현상하면 식탁 앞 컵은 나오지만 뒤쪽 영수증 자리는 종이 흰색 그대로다(하얗게 날아감).
  - **태워 넣기** (3.0초, 바탕 `74_click_F05_enlarger.png`): 확대기 빛 아래, 검은 판지의 동전만 한 구멍으로 빛줄기가 영수증 자리에만 떨어진다. 판지는 지름 3cm 원을 그리며 5초 움직인다. / 자막 「엄마  하얀 데는.. 더 줘. 멈추지 말고.」
  - **떠오름** (2.5초, 바탕 `58_shot_print_rising.png`): 둘째 장을 현상하면 20초에 걸쳐 영수증 글씨 '환자 서도윤'이 회색으로 떠오른다.
- 근거: [35mmc, Dodge, Burn and Other Heresies (구멍 뚫은 판지로 밝은 곳 태워 넣기, +5초)](https://www.35mmc.com/04/05/2020/dodge-burn-and-other-heresies-darkroom-technique-part-5-by-sroyon-mukherjee); [ILFORD, Making your first black & white print (PDF: 개방에서 포커스 파인더로 입자에 초점 → f8로 조이며 딸깍 수 세기, 노광 약 10초, 필름 가장자리 번호로 방향 확인)](https://www.ilfordphoto.com/wp/wp-content/uploads/2017/04/Making-your-first-print.pdf); [itch.io, Hiding in the Darkroom (네거를 확대기에 넣고 노광 → 트레이 현상)](https://jrap.itch.io/hididng-in-the-darkroom)

#### enlarger-3 조각을 바로 끼우기(가장자리 번호)

잘린 필름 조각 3개를 네거 캐리어에 순서대로 넣는다. 각 조각 가장자리에 필름 번호(13·14·14A)가 있고, 이젤에 그 번호가 바로 읽히게 투영되면 방향이 맞은 것이다(일포드: 번호가 바로 보이면 바른 방향). 뒤집어 넣으면 영수증 글씨가 거울 글씨로, 거꾸로 넣으면 위아래가 뒤집혀 보인다. 세 조각이 번호 순서로 이어지면 잘려 나갔던 식탁 전체가 이어진다.

- 진행: 확대기 캐리어를 연다. 조각 3개가 손에 있다 → 조각을 넣고 이젤을 본다. 번호가 거울 글씨면 뒤집고, 거꾸로면 돌린다 → 13-14-14A 순서로 이어지면 식탁이 한 장으로 이어지고 영수증이 읽힌다
- 쓰는 리소스: FILM_cut_pieces; F05 확대기·이젤 빛(Glowing 쿼드); table_0 이미지를 3조각으로 나눠 사용; paper_slide.wav
- 새로 필요: 필름 가장자리 번호 줄 텍스처 1장
- 비용: 하~중 · 1.5일
- 장면:
  - **거울 글씨** (2.5초, 바탕 `74_click_F05_enlarger.png`): 조각을 뒤집어 넣으면 이젤 위 가장자리 번호 '14A'가 거울 글씨로, 영수증 글씨도 좌우가 뒤집혀 보인다.
  - **이어짐** (3.0초, 바탕 `74_click_F05_enlarger.png`): 세 조각을 13·14·14A 순으로 바로 넣으면 이젤 위에서 잘린 경계 2줄이 맞물리고, 식탁 전체와 영수증이 한 장으로 읽힌다. / 자막 「..잘라 버린 데 있었구나.」
- 근거: [ILFORD, Making your first black & white print (PDF: 개방에서 포커스 파인더로 입자에 초점 → f8로 조이며 딸깍 수 세기, 노광 약 10초, 필름 가장자리 번호로 방향 확인)](https://www.ilfordphoto.com/wp/wp-content/uploads/2017/04/Making-your-first-print.pdf); [Wikipedia, Enlarger (머리를 올리면 커지고, 크기를 바꾸면 초점을 다시; 이젤 날로 자름)](https://en.wikipedia.org/wiki/Enlarger); [Wikipedia, Blow Out (1981) — 사진 컷을 이어 붙이고 녹음과 맞춰 총성을 찾음](https://en.wikipedia.org/wiki/Blow_Out)

#### enlarger-4 이젤 날 벌리기

아들이 예전에 이젤 날(인화지를 누르고 상을 자르는 금속 날 4개)을 바짝 좁혀 아버지 얼굴만 인화했었다. 이젤 날 4개를 하나씩 바깥으로 끌어 벌리면, 이젤 위 빛 사각형이 넓어지며 잘려 나갔던 식탁 뒤쪽이 드러난다. 오른쪽 날을 끝까지 벌린 순간(이동 6cm) 영수증이 빛 안에 들어온다. 초점은 맞아 있고, '보지 않으려고 잘랐던 바깥'을 손으로 다시 여는 행동이 곧 퍼즐.

- 진행: 이젤 위 빛 사각형이 좁다(아버지 얼굴만) → 날 4개를 차례로 끌어 벌린다. 날마다 '드르륵' 2cm씩 → 오른쪽 날을 끝까지 벌리면 영수증과 메모가 빛 안에 들어온다
- 쓰는 리소스: F05 이젤(74 캡처의 흰 금속 이젤); Glowing 쿼드 UV 자르기; table_0 이미지; tick.wav
- 새로 필요: 없음
- 비용: 하 · 1일
- 장면:
  - **좁은 틀** (2.5초, 바탕 `74_click_F05_enlarger.png`): 이젤 날이 바짝 좁혀져 빛 사각형이 9×6cm, 그 안엔 식탁 앞 컵 하나만 보인다.
  - **벌림** (3.0초, 바탕 `74_click_F05_enlarger.png`): 날 4개를 벌리면 빛 사각형이 24×16cm로 넓어지고, 오른쪽 끝에서 깨진 컵과 병원 영수증이 빛 안에 들어온다. / 자막 「내가.. 잘라 냈던 데.」
- 근거: [Wikipedia, Enlarger (머리를 올리면 커지고, 크기를 바꾸면 초점을 다시; 이젤 날로 자름)](https://en.wikipedia.org/wiki/Enlarger); [ILFORD, Making your first black & white print (PDF: 개방에서 포커스 파인더로 입자에 초점 → f8로 조이며 딸깍 수 세기, 노광 약 10초, 필름 가장자리 번호로 방향 확인)](https://www.ilfordphoto.com/wp/wp-content/uploads/2017/04/Making-your-first-print.pdf); [Wikipedia, Blowup (1966) — 키울수록 입자가 굵어져 덤불 속 형체가 보임](https://en.wikipedia.org/wiki/Blowup)

#### enlarger-5 대비 필터 갈아 끼우기

영수증은 어두운 그늘 속 회색 위 회색 글씨라 보통 대비(필터 2)에선 안 보인다. 확대기 필터 서랍에 멀티그레이드 필터(0~5, 손으로 번호 쓴 얇은 판)를 바꿔 끼우면 이젤 위 상의 대비가 바뀐다. 4번에서 글씨가 검게 선다. 5번은 너무 딱딱해 그늘이 검게 뭉개진다. 일포드 문서대로 4번 이상은 노광을 2배로(타이머 10→20초).

- 진행: 확대기 머리 옆 필터 서랍을 연다 → 얇은 필터를 바꿔 끼운다(0→5). 이젤 위 상이 바로 바뀐다 → 4번에서 영수증 글씨가 서면 타이머를 20초로 돌려 노광
- 쓰는 리소스: F05 확대기; table_0~5(대비 단계로 재해석); P09_timer; tick.wav
- 새로 필요: 대비 단계 이미지 3장(table_0 대비 조정만), 필터 판 텍스처 1장
- 비용: 하~중 · 1.5일
- 장면:
  - **필터 2** (2.5초, 바탕 `74_click_F05_enlarger.png`): 필터 2(보통). 이젤 위 상은 회색이 고르고, 그늘 속 영수증은 회색 덩어리다.
  - **필터 4** (3.0초, 바탕 `74_click_F05_enlarger.png`): 필터 4로 바꾸면 이젤 위 상의 검정이 진해지고, 그늘 속 영수증 글씨 '서도윤'이 검게 선다.
- 근거: [ILFORD, Making your first black & white print (PDF: 개방에서 포커스 파인더로 입자에 초점 → f8로 조이며 딸깍 수 세기, 노광 약 10초, 필름 가장자리 번호로 방향 확인)](https://www.ilfordphoto.com/wp/wp-content/uploads/2017/04/Making-your-first-print.pdf); [Wikipedia, Enlarger (머리를 올리면 커지고, 크기를 바꾸면 초점을 다시; 이젤 날로 자름)](https://en.wikipedia.org/wiki/Enlarger); [35mmc, Dodge, Burn and Other Heresies (구멍 뚫은 판지로 밝은 곳 태워 넣기, +5초)](https://www.35mmc.com/04/05/2020/dodge-burn-and-other-heresies-darkroom-technique-part-5-by-sroyon-mukherjee)

### 조사원 추천: enlarger-1 머리 올리고 입자에 초점(Blow-Up)

틀린 원리(조리개=심도)를 실제 확대 공정(머리 높이→다시 초점→그레인 포커서)으로 바꾼다. 지금 코드의 초점 막대와 흐림 단계 이미지를 그대로 쓰고, 조리개 버튼만 높이 손잡이로 바꾼다. '너무 키우면 입자만 남는다'(Blowup)가 맞는 구간을 만들어 퍼즐이 된다. A-4 대사는 '작은 건.. 키워서 봐. 입자에 맞춰'로 고친다. 그 다음 Ilford대로 f8까지 딸깍 세기는 연출로만 넣어도 된다.


---

## 카세트 ④ · 접합과 속도

> **문제** — 엄마가 기억에서 '비스듬히 자르고 붙이면'이라고 하는데, 정작 나는 키트를 대기만 한다. 속도는 세 개 중 찍기.

### 지금 상태 진단 (캡처 확인)

- `78_use_P02_cassette_3.png`: 접합 키트를 카세트 ④에 대면 끝. B-5에서 엄마가 '비스듬히 자르고.. 붙이면..' 하는 손동작을 플레이어는 하지 않는다.
- `81_panel_tape.png`: 오른쪽 회색 사각 패널(카세트 창, 2.4/4.8/9.5, ▶). 표준은 4.76(1⅞ ips)이고 반속·배속은 2.38/9.53.
- 기억 V48 '카세트는 4.8.'이 답을 그대로 말해 퍼즐이 없다. 틀리면 '[딸깍, 테이프를 되감는다]'.
- `81_panel_tape_done.png`: 맞혀도 자막 '[긴 침묵]→[얕은 한숨 소리]→[딸깍, 테이프가 끝난다]'. 들어야 할 '한 문장' 보상이 없다.

### 조사에서 가져온 원칙

- 실제 접합: 끝을 블록 홈에 눕히고 45° 홈을 따라 면도날을 한 번 긋고, 두 끝을 맞대고 접합 테이프 약 1인치를 붙여 문질러 기포를 뺀다. 조각엔 진행 방향 화살표를 표시한다. ([Home & Studio Recording 1984](https://www.muzines.co.uk/articles/tape-editing-techniques/2840))
- 카세트용 접합 블록은 카세트 폭 홈에 45°·90° 자르기 가이드가 있다. ([Tape Op](https://tapeop.com/reviews/gear/108/cassette-tape-splicing-block))
- 카세트 표준 속도는 47.625 mm/s = 4.76 cm/s. 받아쓰기 기계는 절반(2.38), 일부 멀티트랙은 두 배(9.53). ([Wikipedia, Cassette tape](https://en.wikipedia.org/wiki/Cassette_tape))
- 재생 속도를 바꾸면 음높이도 함께 바뀐다(배리스피드). ([Wikipedia, Varispeed](https://en.wikipedia.org/wiki/Varispeed))
- 영화 「컨버세이션」은 테이프를 걸러 합쳐 한 문장을 건지고, 강세 하나로 뜻이 뒤집힌다. 테이프 퍼즐의 보상은 '들리는 한 문장'이다. ([Wikipedia, The Conversation](https://en.wikipedia.org/wiki/The_Conversation))

### 변형 5개

#### tape-1 사선으로 자르고 뒷면에 붙이기 ★ 추천

B-5에서 엄마가 하던 손동작을 그대로 한다. 끊긴 두 끝을 접합 블록 홈에 눌러 넣고, 면도날을 45° 홈을 따라 한 번 긋고(드래그 방향이 홈과 30° 이상 어긋나면 비뚤게 잘림), 반짝이는 뒷면이 위로 오게 뒤집은 뒤 접합 테이프를 붙여 3번 문지른다. 재생하면 속도 스위치 라벨은 2.38/4.76/9.53. 90°로 자르면 이음매에서 '툭', 앞면(산화막)에 붙이면 그 1초가 뚝 끊긴다.

- 진행: B-5: '비스듬히 자르고.. 붙이면.. 또 나와' → 카세트 ④를 접합 키트에 대면 블록이 화면 아래에 놓인다(손 높이). 끝 두 개를 홈에 넣고, 칼을 45° 홈을 따라 긋는다 → 테이프를 뒤집고(뒷면 반짝임) 접합 테이프를 붙여 문지른다(문지를 때마다 기포가 1/3씩 사라짐) → 녹음기, 4.76에서 상담 한 문장
- 쓰는 리소스: P24_cassette_splicer, P02_cassette_3; B-5 컷아웃·대사(그대로); paper_tear.wav(자르기), paper.wav(문지르기); panel_tape 그림(스위치 라벨만 2.38/4.76/9.53으로)
- 새로 필요: 접합 블록 위 테이프 클로즈업 텍스처 1장(갈색 테이프 두 끝, 45° 홈)
- 비용: 중 · 2~2.5일
- 장면:
  - **자르기** (3.0초, 바탕 `78_use_P02_cassette_3.png`): 접합 블록 홈에 갈색 테이프 두 끝이 겹쳐 있다. 면도날이 45° 홈을 따라 0.5초에 한 번 지나가고 '사각'. / 자막 「엄마  비스듬히 자르고..」
  - **붙이기** (3.0초, 바탕 `78_use_P02_cassette_3.png`): 두 끝이 사선으로 맞대어졌다. 반짝이는 뒷면 위에 투명 접합 테이프가 붙고, 손가락이 3번 문지를 때마다 기포가 줄어든다.
  - **재생** (3.0초, 바탕 `81_panel_tape_done.png`): 녹음기에 넣고 4.76에서 재생. 이음매를 지나는 순간 소리가 끊기지 않고, 상담사 목소리 다음 3초 침묵 끝에 아들의 한 마디가 들린다. 녹음기 레벨등이 주황으로 숨 쉬듯 깜빡인다. / 자막 「도윤  ..아빠가 무서운 게 아니라, 내가 아빠처럼 될까 봐요.」
- 근거: [Home & Studio Recording 1984, Tape Editing Techniques (릴 흔들어 찾기·연필 표시·45° 자르기·조각에 방향 화살표)](https://www.muzines.co.uk/articles/tape-editing-techniques/2840); [Tape Op, Cassette tape splicing block (카세트 폭 홈, 45°·90° 가이드)](https://tapeop.com/reviews/gear/108/cassette-tape-splicing-block); [Home Studio Basics, How to repair your broken cassette tape (껍데기 열기·압착 패드 방향)](https://homestudiobasics.com/how-to-repair-your-broken-cassette-tape/); [Wikipedia, Cassette tape (47.625 mm/s = 4.76 cm/s, 받아쓰기 반속 2.38, 멀티트랙 배속 9.53)](https://en.wikipedia.org/wiki/Cassette_tape)

#### tape-2 속도 노브를 돌려 목소리 찾기

세 버튼 대신 녹음기 옆 속도 노브를 돌린다(2.38~9.53 연속). 돌리는 동안 테이프 소리의 음높이가 미끄러지듯 바뀌어, 느리면 낮게 늘어지고 빠르면 다람쥐 목소리. 노브 눈금 4.76 자리에 엄마 손때(닳은 금색 점)가 있고 '딸깍' 홈이 있다. 4.76±0.1에서 1.5초 머물면 사람 목소리가 된다. 기억 V48 대사는 '카세트는 4.8'이 아니라 '사람 목소리가 나올 때까지.. 천천히'로 바꾼다.

- 진행: 녹음기에 카세트 ④를 넣고 재생 → 노브를 돌린다. 음높이가 연속으로 오르내린다(AudioSource.pitch 0.5~2.0) → 손때 묻은 눈금에서 '딸깍', 목소리가 자연스러워지면 상담 한 문장
- 쓰는 리소스: P03_cassette_recorder; panel_tape 그림(노브 부분만); 상담 음성(합성 또는 YuE2 없이 효과음 수준); tick.wav
- 새로 필요: 노브 눈금 텍스처 1장, 상담 목소리 클립 1개(짧은 녹음)
- 비용: 중 · 1.5~2일
- 장면:
  - **다람쥐** (2.5초, 바탕 `80_click_P03_cassette_recorder.png`): 노브를 9쪽으로 돌리면 테이프 소리가 두 배 빠르고 한 옥타브 높게 재잘거린다. 릴이 빠르게 돈다. / 자막 「[빠르게 재잘거리는 목소리]」
  - **손때** (3.0초, 바탕 `80_click_P03_cassette_recorder.png`): 노브를 4.76으로 돌리면 '딸깍' 홈에 걸리고, 그 눈금 옆 금색이 닳아 있다. 1.5초 뒤 목소리가 사람 목소리로 내려앉는다. / 자막 「상담사  그날 사진 이야기를 조금만 더 해 볼까요?」
- 근거: [Wikipedia, Varispeed (속도를 바꾸면 음높이도 같이 바뀜)](https://en.wikipedia.org/wiki/Varispeed); [Wikipedia, Cassette tape (47.625 mm/s = 4.76 cm/s, 받아쓰기 반속 2.38, 멀티트랙 배속 9.53)](https://en.wikipedia.org/wiki/Cassette_tape); [UHS, Blair Witch Vol.1 hint (피치 레버 4번째·거꾸로 재생)](https://www.uhs-hints.com/uhsweb/hints/blair1/823)

#### tape-3 릴을 손으로 흔들어 끊긴 자리 찾기

카세트 ④는 한 군데가 아니라 두 군데가 끊겼고, 그 사이 짧은 조각(약 3초 분량)이 따로 있다. 녹음기 일시정지 상태에서 릴을 손가락으로 앞뒤로 흔들면(마우스 좌우 끌기) 헤드에 닿은 소리가 느리게 늘어져 들리고, 말이 갑자기 끊기는 자리에 연필로 표시한다. 그 자리에 조각을 넣어 이으면 끊겼던 문장이 이어진다.

- 진행: 녹음기에 넣고 일시정지. 릴을 손으로 앞뒤로 흔든다 → 느리게 늘어진 목소리가 '..그날 나는..' 하다 뚝 끊기는 지점을 찾아 연필 표시 → 그 자리에 짧은 조각을 이어 붙이면 문장이 이어진다
- 쓰는 리소스: P03 녹음기, panel_tape_hubL/R(돌아가는 허브 그림); P24 접합 키트; tick.wav, paper.wav
- 새로 필요: 스크럽용 상담 음성 1클립
- 비용: 중 · 2일
- 장면:
  - **흔들기** (3.0초, 바탕 `80_click_P03_cassette_recorder.png`): 녹음기 창 앞에서 손가락이 오른쪽 릴을 앞뒤로 1/4바퀴씩 흔든다. 소리는 0.3배 속도로 늘어져 '그..날..' 하다 뚝 끊긴다. / 자막 「[늘어진 목소리 — 그.. 날..]」
  - **표시** (2.5초, 바탕 `78_use_P02_cassette_3.png`): 끊긴 자리 테이프 뒷면에 흰 연필로 짧은 줄이 그어진다.
- 근거: [Home & Studio Recording 1984, Tape Editing Techniques (릴 흔들어 찾기·연필 표시·45° 자르기·조각에 방향 화살표)](https://www.muzines.co.uk/articles/tape-editing-techniques/2840); [Wikipedia, Telling Lies (영상 앞뒤로 훑기)](https://en.wikipedia.org/wiki/Telling_Lies_(video_game)); [Wikipedia, Blow Out (1981) — 사진 컷을 이어 붙이고 녹음과 맞춰 총성을 찾음](https://en.wikipedia.org/wiki/Blow_Out)

#### tape-4 조각의 방향 화살표

끊어진 조각은 앞뒤를 바꿔 붙일 수 있다. 엄마가 테이프 조각 뒷면에 흰 연필로 진행 방향 화살표를 그려 두었다(실제 편집자 습관). 화살표를 무시하고 이으면 그 3초가 거꾸로 재생돼 알아들을 수 없는 소리가 된다. 화살표가 녹음기 테이프 진행 방향(왼→오)을 향하게 놓아야 한다. 틀려도 다시 떼어 붙이면 된다.

- 진행: 조각을 집는다. 뒷면에 작은 흰 화살표 → 블록에 놓을 때 화살표가 왼쪽→오른쪽을 향하게 돌린다 → 재생: 틀리면 거꾸로 감긴 듯한 소리 3초 / 맞으면 문장 이어짐
- 쓰는 리소스: P24 접합 키트, P02_cassette_3; B-5 대사; paper.wav, tick.wav
- 새로 필요: 역재생 음성 1클립(같은 클립 뒤집기)
- 비용: 하~중 · 1.5일
- 장면:
  - **화살표** (2.5초, 바탕 `78_use_P02_cassette_3.png`): 테이프 조각 뒷면에 흰 연필 화살표 '→'. 지금은 오른쪽→왼쪽을 향해 놓여 있다.
  - **거꾸로** (2.5초, 바탕 `81_panel_tape_done.png`): 화살표 반대로 붙이고 재생하면 그 3초만 거꾸로 감긴 소리. 혼잣말이 2초 뒤 나온다. / 자막 「..화살표. 엄마는 꼭 그려 뒀어.」
- 근거: [Home & Studio Recording 1984, Tape Editing Techniques (릴 흔들어 찾기·연필 표시·45° 자르기·조각에 방향 화살표)](https://www.muzines.co.uk/articles/tape-editing-techniques/2840); [UHS, Blair Witch Vol.1 hint (피치 레버 4번째·거꾸로 재생)](https://www.uhs-hints.com/uhsweb/hints/blair1/823); [Wikipedia, The Conversation (1974) — 테이프를 걸러 합쳐 한 문장을 건짐, 강세 하나로 뜻이 바뀜](https://en.wikipedia.org/wiki/The_Conversation)

#### tape-5 카운터 312로 감기

이어 붙인 테이프는 45분짜리인데, 들어야 할 곳은 한 군데다. 카세트 ④ 라벨에 엄마 글씨로 '312'가 적혀 있다. 녹음기 카운터(000~999)를 보며 빨리감기·되감기 버튼을 눌러 312에 맞춘다. 빨리감기 중엔 다람쥐 소리가 새고, 312 근처(±5)에서 재생하면 상담 문장. 지나치면 되감기. 속도는 4.76 고정.

- 진행: 카세트 ④ 라벨: 엄마 글씨 '④ 상담실 — 312' → 녹음기 위 숫자 바퀴 카운터를 보며 ▶▶ / ◀◀ 을 누른다 → 312에서 재생 → 상담 한 문장
- 쓰는 리소스: P03 녹음기(위쪽 버튼 줄 모델 그대로); cassette_4.png 라벨 그림; tick.wav
- 새로 필요: 카운터 숫자 바퀴 텍스처 1장
- 비용: 하 · 1일
- 장면:
  - **라벨** (2.5초, 바탕 `78_use_P02_cassette_3.png`): 카세트 ④ 라벨 구석에 엄마 연필 글씨 '312'.
  - **카운터** (3.0초, 바탕 `81_panel_tape_done.png`): 녹음기 위 숫자 바퀴 카운터가 298→312로 돈다. 312에서 재생을 누르면 상담 문장.
- 근거: [Wikipedia, Telling Lies (영상 앞뒤로 훑기)](https://en.wikipedia.org/wiki/Telling_Lies_(video_game)); [Wikipedia, Her Story (말로 검색해 영상 찾기)](https://en.wikipedia.org/wiki/Her_Story_(video_game)); [Wikipedia, Cassette tape (47.625 mm/s = 4.76 cm/s, 받아쓰기 반속 2.38, 멀티트랙 배속 9.53)](https://en.wikipedia.org/wiki/Cassette_tape)

### 조사원 추천: tape-1 사선으로 자르고 뒷면에 붙이기

기억 B-5의 손동작(비스듬히 자르고 붙이기)을 플레이어가 그대로 하게 되어 '기억 → 행동' 흐름이 맞는다. 실제 실수(90° 툭 소리, 앞면에 붙여 끊김)가 세계 안 피드백이 된다. 속도는 스위치 라벨을 2.38/4.76/9.53으로 고치고, V48 대사는 답을 말하지 않게 '느리면.. 아빠 목소리 같고, 빠르면.. 다람쥐야.'로 바꾼다. 보상으로 상담 한 문장(제안 대사, 작가 확정 필요)을 들려준다.


---

## 출처 목록

열어서 읽은 곳(WebFetch 또는 받은 PDF를 pdftotext로 읽음):

1. [핀홀] [Wikipedia, View camera](https://en.wikipedia.org/wiki/View_camera)
2. [핀홀] [Wikipedia, Camera obscura](https://en.wikipedia.org/wiki/Camera_obscura)
3. [핀홀] [George Eastman Museum, How to turn a room into a camera obscura (PDF)](https://www.eastman.org/sites/default/files/2020_GEM-CameraObscura_HowTo.pdf)
4. [핀홀] [Photoworks, Make a camera obscura](https://photoworks.org.uk/learn/how-to/make-a-camera-obscura)
5. [핀홀] [Wikipedia, Bellows (photography)](https://en.wikipedia.org/wiki/Bellows_(photography))
6. [핀홀] [Vintage Camera Hut, How to check folding camera bellows for light leaks](https://www.vintagecamerahut.com/blogs/vintage-camera-hut-blog/how-to-check-folding-camera-bellows-for-light-leaks)
7. [핀홀] [Pocket Gamer, The Room 2 Chapter 1 walkthrough](https://www.pocketgamer.com/the-room-2/how-to-solve-the-room-2-chapter-1-walkthrough-and-puzzle-guide)
8. [핀홀] [Gameranx, Escape Academy 'Where There's Smoke' walkthrough](https://gameranx.com/features/id/332238/article/escape-academy-how-to-complete-where-theres-smoke-walkthrough-pt-10/)
9. [보드1] [ColePowered, Shadows of Doubt DevBlog #4](https://colepowered.com/?p=33958)
10. [보드1] [Wikipedia, The Case of the Golden Idol](https://en.wikipedia.org/wiki/The_Case_of_the_Golden_Idol)
11. [보드1] [Wikipedia, Return of the Obra Dinn](https://en.wikipedia.org/wiki/Return_of_the_Obra_Dinn)
12. [보드1·테이프] [Wikipedia, Telling Lies](https://en.wikipedia.org/wiki/Telling_Lies_(video_game))
13. [보드1·테이프] [Wikipedia, Her Story (검색 방식만 확인, 날짜·5개 제한은 문서에 없음)](https://en.wikipedia.org/wiki/Her_Story_(video_game))
14. [보드1] [Wikipedia, Contact print](https://en.wikipedia.org/wiki/Contact_print)
15. [보드1] [Magnum Photos, Contact sheets: the images behind the image](https://www.magnumphotos.com/theory-and-practice/magnum-photographers-contact-sheets-the-images-behind-the-image/)
16. [보드1] [Open Exam Prep, TN Private Investigator 6.1 Stationary Surveillance](https://open-exam-prep.com/study-guides/tn-private-investigator/surveillance-strategy-equipment/stationary-surveillance)
17. [확대기] [Wikipedia, Blowup](https://en.wikipedia.org/wiki/Blowup)
18. [확대기] [Wikipedia, Enlarger](https://en.wikipedia.org/wiki/Enlarger)
19. [확대기] [ILFORD, Making your first black & white print (PDF)](https://www.ilfordphoto.com/wp/wp-content/uploads/2017/04/Making-your-first-print.pdf)
20. [확대기] [LensNotes, What is a focus finder?](https://lensnotes.com/?p=521)
21. [확대기] [Freestyle, LegacyPro Focuser 10x instructions (PDF)](https://www.freestylephoto.com/static/pdf/product_pdf/legacypro/Legacypro_Focuser_10x_INSTRUCTIONS_2024.pdf)
22. [확대기] [35mmc, Dodge, Burn and Other Heresies](https://www.35mmc.com/04/05/2020/dodge-burn-and-other-heresies-darkroom-technique-part-5-by-sroyon-mukherjee)
23. [확대기] [itch.io, Hiding in the Darkroom](https://jrap.itch.io/hididng-in-the-darkroom)
24. [테이프] [Wikipedia, The Conversation](https://en.wikipedia.org/wiki/The_Conversation)
25. [테이프] [Wikipedia, Blow Out](https://en.wikipedia.org/wiki/Blow_Out)
26. [테이프] [Tape Op, Cassette tape splicing block](https://tapeop.com/reviews/gear/108/cassette-tape-splicing-block)
27. [테이프] [Home & Studio Recording 1984, Tape Editing Techniques](https://www.muzines.co.uk/articles/tape-editing-techniques/2840)
28. [테이프] [UHS, Blair Witch Vol.1 hint](https://www.uhs-hints.com/uhsweb/hints/blair1/823)
29. [테이프] [Wikipedia, Cassette tape](https://en.wikipedia.org/wiki/Cassette_tape)
30. [테이프] [Wikipedia, Varispeed](https://en.wikipedia.org/wiki/Varispeed)
31. [테이프] [Home Studio Basics, How to repair your broken cassette tape](https://homestudiobasics.com/how-to-repair-your-broken-cassette-tape/)

퍼즐별 열어 읽은 수: 핀홀 8, 보드1 8(Telling Lies·Her Story 포함), 확대기 7, 테이프 10(Telling Lies·Her Story 공유 포함). 중복 빼고 31곳.

열지 못함 [미확인] — 검색 결과 요약만 봄, 본문에서 근거로 쓰지 않음:

- godisageek.com Escape Academy walkthrough — 403 → 같은 내용을 Gameranx에서 읽음
- photrio.com 'How to check bellows for light leaks' 등 포럼 — 403 → Vintage Camera Hut로 대체
- largeformatphotography.info 포럼 아카이브 — 403
- lommen9.home.xs4all.nl bellows — 연결 거부
- ehow.com bellows repair — 404
- pcgamer.com 'Explore the varied, story-driven puzzles of Photographs' — 본문이 안 실림, 근거로 안 씀

열지 못한 곳 6곳(대체 출처로 메움).


## 확인 못 한 것·주의

- tape-1 마지막 장면의 아들 대사(‘..아빠가 무서운 게 아니라, 내가 아빠처럼 될까 봐요.’)는 시안용 제안이다. 대본 확정 필요.
- pinhole-3(핀홀로 찍기)는 실제 실내 핀홀 노출이 30분~2시간이라 '8까지 세기'는 게임식 압축이다(02 문서 9장).
- board1-1, board1-5는 사진에 시계·그림자 디테일이 필요해 i2i 보정 몇 장이 든다.
- 시안 이미지는 아직 만들지 않았다. JSON의 frames.prompt가 i2i 지시문이다.
