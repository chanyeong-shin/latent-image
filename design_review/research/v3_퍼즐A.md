# v3 퍼즐 A: 잠금·되감기·희석·집게, 변형 20개 (2026-11-28)

> 공통 브리프 `scratchpad/v3/brief.md` 형식. 같은 내용의 JSON: `scratchpad/v3/puzA.json`(frames 포함).
> 지금 게임 파일(`MiniPuzzles.cs` Rewind·Mix, `GameFlow.cs` Steps·OnFlag·PrintEvent, `MemoryScene.cs` B-2·B-3, `puzzles.json`)과 자동 플레이 캡처 `unity/Assets/Screenshots/audit/A`를 직접 보고 진단했다.
> 기존 조사 `01_퍼즐조작.md`, `02_암실실제절차.md`와 겹치지 않게, 이번에는 **비슷한 행동을 하는 상용 게임 장면, 방탈출, 실제 설명서·공정 문서**를 새로 열었다. 새로 열어 읽은 곳은 31곳, 실패는 7곳이다(맨 아래 목록). 기존 조사 출처는 [기존 조사]로 표시했다.

## 한눈에

| 항목 | 추천 | 한 줄 |
|---|---|---|
| 문 잠금 절차 | **lock-2 문틈 빛샘 막기** | 새 모델 없이(앞치마는 이미 문 앞 바닥에 있다) 실제 암실 점검 절차를 그대로 행동으로 만든다. |
| 필름 되감기 | **rewind-2 뒤집어서 밑 단추** | 기억이 준 단서("밑에 단추")가 '카메라를 뒤집는' 한 동작이 되어, 들은 말을 손으로 알아내는 순간이 생긴다. |
| 약품 희석 | **mix-4 600까지 채우기 (1+9 고증안)** | 고증(현상 1+9)을 고치는 김에 퍼즐 규칙을 '원액은 엄마 연필 표시까지, 물은 언제나 600까지'로 바꾼다. |
| 집게·트레이 순서와 인화 | **tongs-1 인화지를 직접 옮기기** | 지금 빠져 있는 '내 손으로 사진을 건진다'를 채운다. |

---

## 문 잠금 절차 (`lock`)

> **문제:** 문 잠그는 게 클릭 네 번이야. 왜 그 순서인지도, 잠갔다는 무게도 없어.

### 지금 상태 진단 (캡처 `08_click_P25_inner_lock_timer.png` 등)

문 닫기 → 타이머 다이얼 → '사용 중' 등 → 안전등이 모두 클릭 한 번씩이다. 다이얼은 돌리지 않아도 눌리기만 하면 '[딸깍, 120분 타이머가 돌아간다]' 자막이 뜨고, 왼쪽 위 목표 줄이 순서를 다 불러 준다. 조준할 때 물건을 감싸는 ㄱ자 네 귀퉁이 표시는 사실상 사각 테두리다.

- 06·08·09·10 캡처: 네 행동이 모두 '조준 → 클릭 → 자막'이다. 손이 하는 일이 없다.
- 08: 다이얼이 화면에서 손톱만 하다. 120분을 '감는' 순간이 없어서 잠갔다는 무게가 안 생긴다.
- 06·07 왼쪽 위 목표 줄('정하기 전엔 못 나가게.. 문 잠그기')이 할 일을 그대로 적는다. 인트로 기억 A-0("문부터 닫아… '사용 중' 불 켜고.. 안전등은 맨 나중")이 이미 순서를 말해 주는데 그 기억이 쓰이지 않는다.
- 08·09: 물건을 ㄱ자 귀퉁이 네 개가 둘러싼다. 사용자 규칙(사각 테두리 금지)과 어긋난다.
- 11: 안전등을 켜면 방이 한 번에 빨갛게 드러난다. 어둠에서 빛으로 넘어가는 시간이 없다.

### 조사에서 가져온 원칙

- 실제 암실 점검: 문을 닫고 불을 다 끈 뒤 최소 5분 눈을 적응시키고, 문틈 빛샘을 찾아 검은 테이프·수건·문풍지로 막는다. ([Vermont Dept. of Health, Darkroom Conditions (2026.3)](https://www.healthvermont.gov/sites/default/files/document/env-rad-darkroom-conditions.pdf))
- 빨간색이 아닌 표시등·시계 불빛도 감광 재료를 흐리게 한다. 초록 타이머 바늘도 원래는 경계 대상이다. ([Vermont Dept. of Health, Darkroom Conditions (2026.3)](https://www.healthvermont.gov/sites/default/files/document/env-rad-darkroom-conditions.pdf))
- 어둠 적응: 원뿔세포 9~10분, 막대세포 30~45분. 빨간 빛은 어둠 적응을 깨지 않는다. ([Wikipedia, Adaptation (eye)](https://en.wikipedia.org/wiki/Adaptation_(eye)))
- 스프링 타이머는 다이얼을 시계 방향으로 돌려 태엽을 감고, 탈진기가 째깍이며 풀리다 끝에서 회로를 끊는다. ([EngineerFix, How to Install and Use an Intermatic Spring Wound Timer](https://engineerfix.com/how-to-install-and-use-an-intermatic-spring-wound-timer/))
- 타임 록은 번호를 알아도 시간이 다 될 때까지 열리지 않는다. 남이 억지로 열게 하지 못하도록 만든 장치다. ([Wikipedia, Time lock](https://en.wikipedia.org/wiki/Time_lock))
- 방탈출 도입은 짧을수록 좋다. 규칙 설명보다 게임 안의 신호로 배우게 하고, 혼자 남는 순간을 게임의 시작으로 쓴다. ([Room Escape Artist, Colder Starts (2022)](https://roomescapeartist.com/2022/09/04/colder-starts/))

### 변형 5개

#### lock-1 태엽 다이얼 120분

다이얼을 누르면 0.4초 만에 시점이 다이얼 앞 25cm로 다가간다. 패널은 없고 방 안 3D 그대로다. 초록 바늘을 잡아 시계 방향으로 끌면 10분 눈금마다 tick.wav가 한 번 나고, 120 눈금에 닿으면 lever_lock.wav '철컥'과 함께 바늘이 1초에 한 번 째깍이며 거꾸로 돌기 시작한다. 30 눈금을 못 넘기고 놓으면 태엽이 '찌르르' 풀려 0으로 돌아간다([제안]: 실제 스프링 타이머도 감은 만큼만 돈다).

**플레이어 순서**
1. 문을 닫으면 문 옆 둥근 다이얼의 초록 바늘만 희미하게 보인다
2. 다이얼을 누르면 얼굴이 다이얼 가까이 다가간다
3. 바늘을 잡고 시계 방향으로 120까지 끌어 감는다
4. 놓으면 '철컥', 이어서 째깍 소리가 이 막 내내 문 쪽에서 작게 들린다

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 다이얼 앞 | 1.5 | 다이얼 클릭 → 0.4초 동안 시점이 25cm 앞으로 다가감. 바늘은 0, 초록 야광 15% 밝기 | (없음) | `08_click_P25_inner_lock_timer.png` |
| 감는 중 | 2.5 | 바늘을 끌어 80 눈금. 10분마다 째깍 1번(8번), 초록빛 15%→35% | [드르르륵 — 태엽 감기는 소리] | `08_click_P25_inner_lock_timer.png` |
| 철컥 | 1.5 | 120에 닿음 → lever_lock '철컥' + 화면 0.08초 흔들림 → 1초에 한 번 째깍 | [철컥. 째깍.. 째깍..] | `08_click_P25_inner_lock_timer.png` |

- 쓰는 리소스: P25 다이얼 모델, 금고 다이얼 드래그·회전 코드(GameFlow OpenDial, panel_dial_disc 회전 방식), tick.wav, lever_lock.wav, LockDialGlow 조명
- 새로 필요: 다이얼 눈금 텍스처 1장(0~120 야광 숫자)
- 비용: 하 · 1일
- 근거: [EngineerFix, How to Install and Use an Intermatic Spring Wound Timer](https://engineerfix.com/how-to-install-and-use-an-intermatic-spring-wound-timer/); [Wikipedia, Time lock](https://en.wikipedia.org/wiki/Time_lock); [Kyle Switch Plates, Prevent darkroom disasters with illuminated light switches](https://kyleswitchplates.com/prevent-darkroom-disasters-with-illuminated-light-switches)

#### lock-2 문틈 빛샘 막기 ★추천

문이 닫히면 노출이 0으로 떨어져 6초 동안 거의 아무것도 안 보인다. 눈이 익으면서 문 밑 2cm 틈으로 계단 빛 한 줄과 문틀 위쪽의 가는 빛이 서서히 드러난다(노출 0→0.35). 그 빛 끝은 바닥의 구겨진 앞치마(C09)에 닿아 있다. 앞치마를 들어 문 밑에 대면 빛줄기가 끊기고 엄마 목소리가 들린다. "빛 새면.. 다 망가져." 그러면 다이얼의 초록 바늘만 남는다. 이 틈은 1-4에서 아빠 발 그림자가 지고 사진이 밀려 들어오는 바로 그 자리다.

**플레이어 순서**
1. '쾅' 문이 닫히고 화면이 깜깜해진다
2. 6초 동안 눈이 익으며 문 밑과 문틀 위로 가는 빛줄기가 차오른다
3. 빛이 닿아 있는 앞치마를 집어 문 밑에 댄다
4. 빛이 끊기고 엄마 목소리, 그다음 초록 바늘만 남은 어둠에서 다이얼로

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 눈이 익는다 | 6 | 닫힘 직후 노출 0 → 6초에 걸쳐 0.35. 문 밑 틈에 계단 빛 한 줄, 문틀 위에 가는 선 | [쾅] | `06_click_R04_door_handle.png` |
| 앞치마로 막기 | 2.5 | 앞치마를 문 밑에 댐 → 빛줄기 90% 사라짐, 한쪽 끝 3cm만 남았다가 0.5초 뒤 꺼짐 | 엄마: 빛 새면.. 다 망가져. | `06_click_R04_door_handle.png` |
| 초록 바늘만 | 2 | 완전한 어둠. 손잡이 위 다이얼의 초록 바늘 빛만 남음(LockDialGlow) | (없음) | `07_shot_opening.png` |

- 쓰는 리소스: R04 문, C09 구겨진 앞치마 모델(이미 문 앞 바닥에 있음), Act0_Darkness 조명, HDRP 노출 조절, A-0 대사, door_slam.wav
- 새로 필요: 문 밑 빛줄기용 스포트 조명 1개(에셋 아님)
- 비용: 하 · 1일
- 근거: [Vermont Dept. of Health, Darkroom Conditions (2026.3)](https://www.healthvermont.gov/sites/default/files/document/env-rad-darkroom-conditions.pdf); [Wikipedia, Adaptation (eye)](https://en.wikipedia.org/wiki/Adaptation_(eye)); [US Army MD0954, X-Ray Film Processing 출입구(단일 문 안쪽 잠금·경고등)](https://armymedical.tpub.com/MD0954/Diagram-of-typical-entrance-maze-X-Ray-Film-Processing-32.htm)

#### lock-3 엄마 말 순서대로

목표 줄에서 순서를 빼고, 인트로 기억 A-0의 엄마 말을 행동마다 한 줄씩 다시 들려준다. 순서를 어기면, 예를 들어 '사용 중' 등보다 안전등을 먼저 켜면, 안전등이 0.3초 켜졌다가 꺼진다. 그와 함께 귀울림(tinnitus.wav 1초)이 나고 그 자리의 엄마 말이 다시 들린다. "안전등은 맨 나중." 바르게 끝내면 네 줄이 이어져 A-0의 한 문장이 된다.

**플레이어 순서**
1. 문을 닫으면 엄마 목소리: "들어오면 문부터 닫아."
2. 다른 순서로 손대면 짧은 귀울림과 함께 다음 말이 다시 들린다
3. 말을 따라 잠금 → '사용 중' → 안전등
4. 마지막에 "..맨 나중." 끝말과 함께 방이 붉게 드러난다

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 먼저 켠 안전등 | 1.3 | 안전등을 먼저 누름 → 방 30% 밝기로 0.3초 → 꺼짐 → 귀울림 1초 | [지잉—] | `10_click_F14_safelight.png` |
| 엄마 말 | 2.4 | 다시 어둠. 엄마 목소리만 2.4초 | 엄마: '사용 중' 불 켜고.. 안전등은 맨 나중. | `07_shot_opening.png` |
| 제 순서 | 2 | '사용 중' → 안전등 순서로 켬 → 방이 1.3초에 걸쳐 붉게 차오름 | 엄마: ..맨 나중. | `11_shot_act1_start.png` |

- 쓰는 리소스: A-0 대사, tinnitus.wav, 기억 시작 깜빡임 연출(MemoryScene), GameFlow Steps 목표 문구
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [Room Escape Artist, Colder Starts (2022)](https://roomescapeartist.com/2022/09/04/colder-starts/); [Lock.me, Before removing the blindfold. Escape room intro – Part 2](https://lock.me/en/blog/before-removing-the-blindfold-escape-room-intro-part-2)

#### lock-4 스위치 판 하나, 불 셋

문 옆 벽에 엄마가 쓰던 스위치 판(토글 3개)을 둔다. 손잡이마다 마스킹테이프에 손글씨로 '방', '사용 중', '안전등'이 적혀 있지만 어둠에선 글씨가 안 읽힌다. 바깥 표시등에 연결된 '사용 중' 토글만 작은 빨간 점으로 빛난다. '방'(흰 불)을 올리면 0.2초 흰 섬광이 터지고 엄마 말 "빛 새면 다 망가져"가 들린 뒤 토글이 저절로 내려간다. '사용 중' 다음 '안전등'을 올리면 1막이 시작된다.

**플레이어 순서**
1. 잠금 뒤 문 옆 벽에 작은 빨간 점 하나가 보인다
2. 다가가면 토글 셋과 테이프 조각이 희미하게 보인다
3. 흰 불 토글을 올리면 섬광과 엄마 말, 토글이 내려간다
4. 빨간 점 토글 → 나머지 하나 순서로 올린다

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 빨간 점 | 2 | 문 옆 벽, 높이 1.3m에 토글 3개. 가운데 토글의 빨간 표시점만 보임 | (없음) | `07_shot_opening.png` |
| 흰 섬광 | 0.6 | '방' 토글 → 0.2초 흰 전등 섬광(방 전체 하얗게) → 0.4초 만에 다시 어둠 | 엄마: 빛 새면.. 다 망가져. | `07_shot_opening.png` |
| 제 순서 | 2 | '사용 중' 토글 → 문 위 표지가 빨갛게 켜짐 | [문 위 '사용 중' 등에 빨간 불이 켜진다] | `09_click_F15_in_use_lamp.png` |

- 쓰는 리소스: F15 사용 중 등, F14 안전등, Polish/docs 손글씨 글꼴(나눔펜), lever_lock.wav(토글 소리)
- 새로 필요: 스위치 판(큐브 3개 + 테이프 글씨 텍스처 1장)
- 비용: 중 · 1.5일
- 근거: [Kyle Switch Plates, Prevent darkroom disasters with illuminated light switches](https://kyleswitchplates.com/prevent-darkroom-disasters-with-illuminated-light-switches); [Vermont Dept. of Health, Darkroom Conditions (2026.3)](https://www.healthvermont.gov/sites/default/files/document/env-rad-darkroom-conditions.pdf); [Wikipedia, Five Nights at Freddy's (문·불 버튼, 제한된 전력)](https://en.wikipedia.org/wiki/Five_Nights_at_Freddy%27s_(video_game))

#### lock-5 잠금 시험, 손잡이가 덜컥

다이얼을 돌린 뒤 문 손잡이를 다시 잡으면 레버가 30도 내려가다 '덜컥' 막힌다(lever_lock.wav, 화면 0.1초 흔들림). 주인공이 혼잣말한다. "..이제 못 나가." 똑같은 소리와 흔들림이 1-4 아빠 장면에서 바깥 손잡이로 다시 나온다. 그래서 플레이어는 그 소리를 '내가 잠근 소리'로 알아듣는다. 타이머 째깍 소리는 1막 내내 문 쪽에서 작게(-24dB) 들리고, 4막에서 멈추면 잠금이 풀린 것이다.

**플레이어 순서**
1. 다이얼을 돌린다(지금처럼 한 번)
2. 손잡이를 누르면 반쯤 내려가다 덜컥 막힌다
3. 혼잣말 "..이제 못 나가."
4. 1-4에서 같은 덜컥이 문밖에서 들린다

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 손잡이 당김 | 1 | 잠금 후 손잡이 클릭 → 레버가 0.3초에 30도 내려감 | (없음) | `06_click_R04_door_handle.png` |
| 덜컥 | 1.2 | 30도에서 멈춤 → '덜컥' + 0.1초 흔들림 → 레버가 튕겨 올라옴 | ..이제 못 나가. | `06_click_R04_door_handle.png` |
| 1-4에서 다시 | 2 | 1-4: 문밖에서 같은 덜컥 소리. 플레이어 손이 아닌데 같은 레버가 움직임 | [덜컥 — 타이머 잠금에 걸리는 소리] | `26_shot_door_event.png` |

- 쓰는 리소스: R04 손잡이 회전, lever_lock.wav, tick.wav(반복), 26_shot_door_event 손잡이 연출
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [Wikipedia, Time lock](https://en.wikipedia.org/wiki/Time_lock); [Wikipedia, Five Nights at Freddy's (문·불 버튼, 제한된 전력)](https://en.wikipedia.org/wiki/Five_Nights_at_Freddy%27s_(video_game)); [Wikipedia, Amnesia: The Bunker (발전기 연료가 다하면 기지가 완전히 어두워짐)](https://en.wikipedia.org/wiki/Amnesia:_The_Bunker)

### 조사원 추천: lock-2

새 모델 없이(앞치마는 이미 문 앞 바닥에 있다) 실제 암실 점검 절차를 그대로 행동으로 만든다. '어둠에 눈이 익는 6초'가 0막의 분위기를 만들고, 막은 그 문틈은 1-4 아빠 발 그림자와 문 밑 사진이 들어오는 자리다. 플레이어가 직접 막았던 틈이 뚫리는 셈이라 그 장면이 훨씬 무서워진다. 순서 안내는 A-0 엄마 대사가 맡고 목표 줄은 줄일 수 있다.

---

## 필름 되감기 (`rewind`)

> **문제:** 까만 네모 판에 R 버튼이랑 손잡이 하나. 카메라를 만지는 느낌이 없고 엄마 말을 그대로 따라 하는 것뿐이야.

### 지금 상태 진단 (캡처 `18_panel_rewind.png` 등)

카메라를 누르면 화면 오른쪽에 검은 사각 패널(카운터 24, R 단추, 크랭크)이 뜬다. R이 윗면에 그려져 있지만 실제 되감기 단추는 밑판에 있다. 크랭크를 세 바퀴(1080°) 돌리면 끝나고, 끝을 손으로 느끼는 신호는 없다. 단추 없이 돌리면 '이대로 돌리면 끊어져..' 글만 뜬다.

- 17·18: 패널이 검은 사각형 그 자체다. 사각 테두리 금지 규칙에 걸린다.
- 18: 'R' 단추가 윗면 그림에 있다. 기억 B-2는 "밑에 단추"라고 말하는데 그림은 그 말과 다르다(실제 FM3A·P3·F-1 모두 밑판).
- 18_done: 세 바퀴를 채우면 패널이 그냥 닫힌다. 실제 끝 신호인 '저항이 가벼워짐·소리가 멎음'이 없다.
- B-2가 방법(단추 → 감기)을 그대로 말해 주고 퍼즐은 그 말을 따라 하는 것이다. 기억과 행동 사이에 '알아내는' 순간이 없다.
- 18: 카운터 '24'가 줄어드는 숫자 UI 역할을 한다. 엄마의 기억이 아니라 숫자가 끝을 알려 준다.

### 조사에서 가져온 원칙

- 되감기 단추는 밑판에 있고 한 번 누르면 된다(계속 누를 필요 없음). 크랭크는 화살표 방향으로 돌린다. ([Nikon FM3A 사용설명서 p.22 Rewinding the Film](https://www.manualslib.com/manual/594230/Nikon-Fm3a.html?page=22))
- 끝에서 저항이 풀려 가벼워지면 멈춘다. 리더가 감기 스풀에서 빠졌다는 뜻이다. ([Pentax P3 사용설명서 p.18 Unloading Film](https://www.manualslib.com/manual/3374242/Pentax-P3.html?page=18))
- 되감는 동안 밑판 단추가 함께 돌고, 감기는 소리가 멎으면 끝이다. ([Canon F-1 사용설명서 p.40 Film Rewinding](https://www.manualslib.com/manual/457652/Canon-F-1.html?page=40))
- 롤 끝에서는 감기 레버가 한 번 감는 도중에 갑자기 멈춘다. 이것이 '다 찍었다'는 첫 신호다. ([Pentax P3 사용설명서 p.18 Unloading Film](https://www.manualslib.com/manual/3374242/Pentax-P3.html?page=18))
- 다 감기 전에 뒷뚜껑을 열면 통 밖에 나와 있던 필름, 보통 마지막 몇 컷만 빛을 먹는다. ([UniquePhoto Q&A, 되감기 전에 뒷뚜껑을 열면 어느 컷이 타나](https://www.uniquephoto.com/community/qa/opened-the-back-of-my-film-camera-before-the-roll-was-fully-rewound-which-frames-are-likely-ruined))
- Crankin: 크랭크를 옛 영사기처럼 써서 앞으로 감으면 시간이 가고 뒤로 감으면 시간이 돌아간다. '필름 릴을 돌리는 느낌'이라는 평이 있다. ([Game Developer, (Literally) spinning a yarn in Crankin's Time Travel Adventure](https://www.gamedeveloper.com/playdate-launch/literally-spinning-a-yarn-in-time-bending-puzzler-crankin-s-time-travel-adventure))

### 변형 5개

#### rewind-1 저항이 풀리는 순간

패널을 없애고 책상 위 카메라를 시점 35cm 앞에 들고 윗면을 본다. 크랭크를 원 그리며 돌리면 처음 2.5바퀴는 크랭크가 커서보다 40% 늦게 따라온다(저항). 반 바퀴마다 '사각' 소리(paper_slide.wav, 피치 0.7)가 난다. 2.5바퀴째에 리더가 스풀에서 빠지면 저항이 0이 되어 크랭크가 반 바퀴 헛돌고, '틱' 한 번 뒤 소리가 멎는다. 숫자 카운터는 없다.

**플레이어 순서**
1. 카메라를 들면 윗면 크랭크가 가까이 보인다
2. 크랭크를 원 그리며 돌린다. 무겁게 따라오고 사각사각 소리
3. 갑자기 가벼워지며 헛돌고 '틱'
4. 손을 놓으면 뒷덮개 걸쇠가 풀린다

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 들고 보기 | 1.5 | 카메라 클릭 → 0.45초에 시점 35cm 앞. 검은 패널 없음 | (없음) | `17_click_P18_film_camera.png` |
| 뻑뻑하게 | 3 | 크랭크 2바퀴째. 커서보다 40% 늦게 따라옴, 반 바퀴마다 '사각' | [사각.. 사각..] | `17_click_P18_film_camera.png` |
| 툭, 가벼워짐 | 1.2 | 2.5바퀴 → 저항 0, 크랭크가 반 바퀴 헛돎 → '틱' → 소리 멎음 | [틱] | `17_click_P18_film_camera.png` |

- 쓰는 리소스: P18 카메라 모델, InspectController 들고 보기, Rewind 드래그 각도 코드, paper_slide.wav, tick.wav
- 새로 필요: 없음
- 비용: 하 · 1일
- 근거: [Nikon FM3A 사용설명서 p.22 Rewinding the Film](https://www.manualslib.com/manual/594230/Nikon-Fm3a.html?page=22); [Pentax P3 사용설명서 p.18 Unloading Film](https://www.manualslib.com/manual/3374242/Pentax-P3.html?page=18); [Canon F-1 사용설명서 p.40 Film Rewinding](https://www.manualslib.com/manual/457652/Canon-F-1.html?page=40)

#### rewind-2 뒤집어서 밑 단추 ★추천

카메라를 들면 윗면만 보인다. 크랭크부터 돌리면 2/3바퀴에서 걸려 '끼익' 소리가 나고(필름 구멍이 버팀) 주인공이 혼잣말한다. "..안 돌아가." 기억 B-2의 "밑에 단추"를 떠올려 카메라를 아래로 끌어 뒤집으면(드래그 180°, 0.6초) 밑판의 작은 은색 단추에 안전등 빛이 한 점 맺힌다. 누르면 '딸깍' 하고 들어간 채로 있다. 다시 뒤집어 감으면 단추가 같이 돌고, 2.5바퀴에서 '틱' 소리와 함께 가벼워진다.

**플레이어 순서**
1. 카메라를 들고 크랭크를 돌리면 걸린다
2. B-2의 "밑에 단추" → 카메라를 아래로 끌어 뒤집는다
3. 밑판에서 반짝이는 단추를 누른다
4. 다시 세워 크랭크를 감으면 끝에서 가벼워진다

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 걸림 | 1.5 | 크랭크 2/3바퀴 → 멈춤 + '끼익' 0.4초 | ..안 돌아가. | `17_click_P18_film_camera.png` |
| 뒤집기 | 2 | 아래로 드래그 → 0.6초에 180° 회전 → 밑판의 작은 은색 단추에 빨간 빛 한 점 | 엄마: 밑에 단추 누르고.. 감아. | `17_click_P18_film_camera.png` |
| 감기 | 3 | '딸깍' → 다시 세움 → 크랭크 2.5바퀴, 끝에서 '틱' 하고 가벼워짐 | [딸깍] | `17_click_P18_film_camera.png` |

- 쓰는 리소스: P18 카메라 모델, InspectController 회전, B-2 대사·컷, tick.wav, lever_lock.wav(딸깍), panel_rewind 그림 은퇴
- 새로 필요: 모델 밑판에 단추가 없으면 작은 원통 1개 + 반짝임
- 비용: 중 · 1.5일
- 근거: [Nikon FM3A 사용설명서 p.22 Rewinding the Film](https://www.manualslib.com/manual/594230/Nikon-Fm3a.html?page=22); [Canon F-1 사용설명서 p.40 Film Rewinding](https://www.manualslib.com/manual/457652/Canon-F-1.html?page=40); [Engadget, Assemble with Care (ustwo) 리뷰·디자이너 인터뷰](https://www.engadget.com/2019-09-19-assemble-with-care-apple-arcade-ustwo-games.html)

#### rewind-3 멈춘 감기 레버에서 시작

카메라를 들면 먼저 감기 레버에만 빛이 닿아 있다. 레버를 끌면 2/3 지점에서 '덜컥' 멈춘다(롤의 끝). 그 순간 안전등이 한 번 깜빡이고 B-2 첫 컷 "다 찍었으면.. 되감아야지."가 바로 이어진다. 기억이 목표 줄이 아니라 손이 막힌 순간에 터진다. 이후 되감기는 지금 규칙대로 한다.

**플레이어 순서**
1. 카메라를 들면 감기 레버만 빛난다
2. 레버를 끌면 중간에서 덜컥 멈춘다
3. 안전등 깜빡임 → 기억 B-2 컷1
4. 기억이 끝나면 되감기

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 레버 | 1.5 | 들고 보기 → 감기 레버 끝에만 빛 15% | (없음) | `17_click_P18_film_camera.png` |
| 덜컥 | 1 | 레버 2/3에서 멈춤 + 0.1초 흔들림 → 안전등 1회 깜빡임(최저 40%) | [덜컥] | `17_click_P18_film_camera.png` |
| 기억 | 1.4 | B-2 컷1: 엄마 종이 그림자가 아이에게 카메라를 건넴 | 엄마: 다 찍었으면.. 되감아야지. | `19_memory_b2_sharp_cut3.png` |

- 쓰는 리소스: P18 모델, B-2 컷1~3, MemoryScene 시작 깜빡임, lever_lock.wav
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [Pentax P3 사용설명서 p.18 Unloading Film](https://www.manualslib.com/manual/3374242/Pentax-P3.html?page=18); [Canon F-1 사용설명서 p.40 Film Rewinding](https://www.manualslib.com/manual/457652/Canon-F-1.html?page=40); [Kotaku, Hands-on with the Playdate (Crankin 크랭크)](https://kotaku.com/hands-on-with-the-playdate-the-game-portable-with-a-cr-1835197195)

#### rewind-4 감는 만큼 기억이 거꾸로

크랭크를 감는 동안 B-2의 종이 그림자가 책상 앞에 반투명(40%)으로 서서, 1바퀴마다 컷이 하나씩 거꾸로 넘어간다(컷3 → 컷2 → 컷1, 3바퀴). 손을 멈추면 그림자도 멈추고, 반대로 돌리면 크랭크가 헛돈다. 다 감기면 마지막 컷(엄마가 카메라를 건네는 손)이 0.8초 선명해졌다가 바닥 그림자부터 사라진다.

**플레이어 순서**
1. 단추를 누르고 감기 시작
2. 감을 때마다 기억 그림자가 한 컷씩 거꾸로 넘어간다
3. 멈추면 그림자도 멈춘다
4. 다 감으면 첫 장면에서 멈췄다가 사라진다

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 1바퀴 | 2 | 크랭크 1바퀴 → 책상 앞에 B-2 컷3 그림자가 40% 불투명도로 섬 | (없음) | `18_panel_rewind_done.png` |
| 2바퀴 | 2 | 2바퀴 → 컷2로 툭 바뀜(사진 넘기듯 0.08초) | (없음) | `18_panel_rewind_done.png` |
| 다 감김 | 1.6 | 3바퀴 → 컷1이 0.8초 선명 → 바닥 그림자부터 0.8초에 사라짐 | [틱] | `18_panel_rewind_done.png` |

- 쓰는 리소스: Memory/B2 cut1~3 sharp·blur, floor_shadow, MemoryScene 판 세우기, Rewind 각도 코드
- 새로 필요: 없음
- 비용: 중 · 1.5일
- 근거: [Game Developer, (Literally) spinning a yarn in Crankin's Time Travel Adventure](https://www.gamedeveloper.com/playdate-launch/literally-spinning-a-yarn-in-time-bending-puzzler-crankin-s-time-travel-adventure); [Kotaku, Hands-on with the Playdate (Crankin 크랭크)](https://kotaku.com/hands-on-with-the-playdate-the-game-portable-with-a-cr-1835197195); [[기존 조사] 01_퍼즐조작.md 2.7 Gorogoa·2.14 Edith Finch 항목](design_review/research/01_퍼즐조작.md)

#### rewind-5 뒷뚜껑을 먼저 열면

크랭크를 위로 당기면 뒷덮개가 열리는 걸쇠가 처음부터 만져진다. 다 감기 전에 열면 '쉭' 소리가 0.3초 나고 주인공이 "아..!" 하며 바로 닫는다. 통 밖에 나와 있던 마지막 3컷(오늘 찍은 아빠 사진 22~24번)이 빛을 먹는다. 진행은 막히지 않는다. 다만 나중 라이트박스·네거티브 장면에서 그 3컷이 검게 탄 칸으로 나오고, 그때 A-0 "빛 새면 다 망가져"가 다시 들린다.

**플레이어 순서**
1. 카메라를 들면 크랭크와 뒷덮개 걸쇠가 모두 만져진다
2. 먼저 열면 '쉭', 곧바로 닫힘
3. 되감기는 그대로 끝낼 수 있다
4. 나중에 탄 3컷이 남아 있다

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 덮개 열림 | 0.8 | 되감기 전 걸쇠 → 뒷덮개 1cm 열림, 안쪽 필름이 빨간 빛에 드러남 0.3초 | [쉭—] | `17_click_P18_film_camera.png` |
| 닫음 | 1 | 0.3초 뒤 탁 닫힘 → 혼잣말 | ..아. | `17_click_P18_film_camera.png` |
| 탄 세 컷 | 2.5 | 라이트박스 장면: 필름 띠 끝 3칸이 검게 타 있음 | 엄마: 빛 새면.. 다 망가져. | `100_shot_negatives.png` |

- 쓰는 리소스: P18 모델, Story/frame*_negative.png, A-0 대사, shutter.wav(쉭 대용)
- 새로 필요: 탄 네거티브 칸 텍스처 1장
- 비용: 중 · 1.5일
- 근거: [UniquePhoto Q&A, 되감기 전에 뒷뚜껑을 열면 어느 컷이 타나](https://www.uniquephoto.com/community/qa/opened-the-back-of-my-film-camera-before-the-roll-was-fully-rewound-which-frames-are-likely-ruined); [Canon F-1 사용설명서 p.40 Film Rewinding](https://www.manualslib.com/manual/457652/Canon-F-1.html?page=40); [Nikon FM3A 사용설명서 p.22 Rewinding the Film](https://www.manualslib.com/manual/594230/Nikon-Fm3a.html?page=22)

### 조사원 추천: rewind-2

기억이 준 단서("밑에 단추")가 '카메라를 뒤집는' 한 동작이 되어, 들은 말을 손으로 알아내는 순간이 생긴다. 지금 그림의 고증 오류(윗면 R)도 고친다. 패널을 없애고 기존 들고 보기(Inspect) 회전을 쓰므로 사각 박스도 사라진다. 끝 신호는 rewind-1의 '저항이 풀림'을 소리 하나(틱)만 빌려 붙이면 0.3일이면 된다.

---

## 약품 희석 (`mix`)

> **문제:** 병에 비율이 다 적혀 있고 + 버튼만 누르면 끝이야. 엄마 기억을 볼 이유가 없어.

### 지금 상태 진단 (캡처 `39_panel_mix.png` 등)

약품 원액 병을 누르면 사각 사진 패널(병 넷, 실린더, 종이 카드)이 뜬다. 병 라벨에 '현상 1:1 · 정지 1:19 · 정착 1:4'가 적혀 있고, 종이 카드의 −/+, '+5', '비우기', '붓기'를 눌러 칸 수를 맞춘다. 같은 패널을 세 번 되풀이한다(39·43·47). 현상 1:1은 인화지용으로는 실제와 다르다(Ilford 1+9).

- 39: 패널이 사진을 사각형으로 잘라 붙인 박스다. 종이 카드의 −/+ 와 '붓기' 글자는 조작법이 적힌 UI다.
- 39: 라벨에 비율이 다 적혀 있다. 기억 B-3("반반, 스무 칸에 한 칸, 다섯 칸에 한 칸")을 볼 이유가 없고, 혼잣말 힌트도 같은 말을 되풀이한다.
- 정지 1:19는 '+' 19번(또는 +5 세 번 + 4번)이다. 손으로 따르는 느낌이 아니라 세는 작업이다.
- 39_done·40: 자막 '[실린더에 현상액 1:1]'로 결과를 말로 알려 준다. 트레이 안의 액체는 색도 높이도 바뀌지 않는다.
- 고증: 인화지 현상액은 Multigrade 1+9가 표준이고, 1:1은 필름 현상액(D-76 1:1)에서나 쓴다(02 조사). 정지 1+19·정착 1+4는 맞다.

### 조사에서 가져온 원칙

- Ilford 순서: 원액을 먼저 섞는 그릇에 붓고, 실린더를 희석용 물로 헹궈 넣은 뒤, 나머지 물로 최종 부피를 맞추고 젓는다. 적은 양은 작은 실린더로 잰다. ([Ilford, Developers for the dish/tray processing of B&W papers (MULTIGRADE 1+9, 섞는 순서)](https://pages.physics.wisc.edu/instructional/phys109/yoshi/Photography_Lab/ILFORD_Info/ILFORD_BW_Paper_Developer.pdf))
- MULTIGRADE 현상액은 보통 1+9(더 묽게 1+14). 트레이는 절반 깊이까지 채운다. ([Ilford, Developers for the dish/tray processing of B&W papers (MULTIGRADE 1+9, 섞는 순서)](https://pages.physics.wisc.edu/instructional/phys109/yoshi/Photography_Lab/ILFORD_Info/ILFORD_BW_Paper_Developer.pdf))
- 그릇이 찰수록 남은 공기가 줄어 붓는 소리가 점점 높아진다(헬름홀츠 공명). ([Science Friday, The World's Sound: Why Does a Bottle Sing?](https://www.sciencefriday.com/segments/world-sound-bottle-sing/))
- 물통 퍼즐: 눈금 없는 그릇에서는 '가득'과 '빈' 상태만 믿을 수 있어서 따르는 순서가 곧 퍼즐이 된다. ([Wikipedia, Water pouring puzzle (다이하드 3 물통 퍼즐)](https://en.wikipedia.org/wiki/Water_pouring_puzzle))
- Potion Craft: 갈기·젓기·물 붓기 같은 손짓이 곧 지도 위의 이동이다. 물을 부으면 뒤로 간다. ([Inverse, Potion Craft (갈기·젓기·물 붓기로 지도 위를 움직임)](https://www.inverse.com/gaming/potion-craft-alchemy-simulator-leaving-game-pass-switch-playstation-release))
- 현상액이 너무 묽으면 상이 옅고 늦게 올라온다. ([[기존 조사 02-S34] Ilford, Common Processing Problems](https://www.ilfordphoto.com/common-film-processing-problems/))

### 변형 5개

#### mix-1 붓는 소리로 맞추기

패널 대신 실린더를 든 채 병을 누르고 있으면 병이 기울어 따라진다. 원액은 초당 약 1칸(걸쭉), 물은 초당 3칸 속도다. 수위가 오를수록 pour.wav 피치가 0.8에서 1.6으로 올라가고, 손을 떼면 바로 멈춘다. 실린더에 붙은 테이프에는 엄마가 그은 짧은 연필 선이 3개 있고, 라벨에는 이름만 있다. 넘치게 따르면 싱크대에 비우는 '쏴' 소리와 함께 처음부터 다시 한다.

**플레이어 순서**
1. 실린더를 들고 현상 병을 누르고 있으면 따라진다
2. 소리가 높아지는 걸 들으며 연필 선에서 손을 뗀다
3. 물병을 누르고 있으면 물이 차오른다
4. 트레이에 대면 붓는다

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 따르기 | 2 | 병을 누르고 있음 → 원액이 초당 1칸, 피치 0.8 | [쪼르르..] | `39_panel_mix_done.png` |
| 높아지는 소리 | 2.5 | 물 붓기 → 수위 상승, 피치 0.8→1.6. 연필 선 위로 1칸 넘음 | [쪼르르르↑] | `39_panel_mix_done.png` |
| 붓기 | 1.5 | 트레이에 기울임 → 트레이 절반 깊이까지 차오름 0.8초 | (없음) | `40_use_P07_dev_tray_0.png` |

- 쓰는 리소스: P11 실린더, C04 원액 병, C03 생수병, pour.wav(피치 조절), bottle_1~4.png 라벨(비율 글자 지움)
- 새로 필요: 실린더 연필 선 데칼 1장
- 비용: 중 · 1.5일
- 근거: [Science Friday, The World's Sound: Why Does a Bottle Sing?](https://www.sciencefriday.com/segments/world-sound-bottle-sing/); [Ilford, Developers for the dish/tray processing of B&W papers (MULTIGRADE 1+9, 섞는 순서)](https://pages.physics.wisc.edu/instructional/phys109/yoshi/Photography_Lab/ILFORD_Info/ILFORD_BW_Paper_Developer.pdf); [Inverse, Potion Craft (갈기·젓기·물 붓기로 지도 위를 움직임)](https://www.inverse.com/gaming/potion-craft-alchemy-simulator-leaving-game-pass-switch-playstation-release)

#### mix-2 시험 조각이 말해 준다

비율이 틀렸다는 자막 대신 종이가 알려 준다. 트레이에 부은 뒤 서랍 속 노광된 시험 띠 조각(test_strips 그림)을 담근다. 맞으면 6초에 상이 떠오르기 시작해 15초에 계단 같은 회색 다섯 칸이 또렷해진다. 너무 묽으면 20초가 지나도 옅은 회색에 머물고, 너무 진하면 3초 만에 시커멓게 뭉갠다. 틀린 트레이는 '쏴' 비우고 다시 섞는다.

**플레이어 순서**
1. 섞어서 트레이에 붓는다
2. 시험 띠 조각을 담근다
3. 상이 올라오는 빠르기와 진하기로 맞았는지 본다
4. 틀렸으면 비우고 다시

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 담금 | 1 | 시험 띠 조각(가로 12cm)을 현상 트레이에 담금 | (없음) | `40_use_P07_dev_tray_0.png` |
| 맞음 15초 | 2 | 6초부터 떠오름 → 15초에 회색 5단(옅음→짙음) 또렷 | (없음) | `40_use_P07_dev_tray_0.png` |
| 묽음 20초 | 2 | 1+19로 잘못 섞으면: 20초에도 5단 모두 옅은 회색 | ..너무 묽어. | `40_use_P07_dev_tray_0.png` |

- 쓰는 리소스: Story/puzzle/test_strips.png, P07 트레이 액체 높이, PrintEvent의 _Reveal 셰이더 값, pour.wav
- 새로 필요: 없음
- 비용: 중 · 1.5일
- 근거: [Ilford, Developers for the dish/tray processing of B&W papers (MULTIGRADE 1+9, 섞는 순서)](https://pages.physics.wisc.edu/instructional/phys109/yoshi/Photography_Lab/ILFORD_Info/ILFORD_BW_Paper_Developer.pdf); [[기존 조사 02-S34] Ilford, Common Processing Problems](https://www.ilfordphoto.com/common-film-processing-problems/); [[기존 조사 02-S1] Ilford, Making your first B&W print](https://www.ilfordphoto.com/wp/wp-content/uploads/2017/04/Making-your-first-print.pdf)

#### mix-3 수도꼭지와 트레이에서

패널 없이 방 안 세 자리를 오간다. ① 선반 병에서 실린더로 원액만 잰다. ② 실린더째 트레이에 붓는다. ③ 싱크대 수도꼭지를 누르고 있으면 물이 졸졸 나와 실린더를 헹군 물까지 트레이에 붓고, 트레이 안쪽 '절반 선' 얼룩까지 채운다. Ilford의 섞는 순서를 그대로 몸으로 하는 것이다. 수세 트레이는 꼭지 물만 받는다.

**플레이어 순서**
1. 선반에서 원액을 실린더에 잰다
2. 트레이에 원액부터 붓는다
3. 실린더를 들고 수도꼭지에서 물을 받아 헹궈 붓는다
4. 트레이 절반 선까지 물을 채운다

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 원액 먼저 | 1.5 | 실린더 원액을 빈 트레이에 → 바닥에 얕은 갈색 막 | (없음) | `40_use_P07_dev_tray_0.png` |
| 꼭지 물 | 2.5 | 꼭지를 누르는 동안 물 졸졸 → 실린더 채움(초당 4칸) | [졸졸졸] | `39_panel_mix_done.png` |
| 절반 선 | 1.5 | 트레이가 안쪽 얼룩 선(절반 깊이)에 닿음 → 물소리 멎음 | (없음) | `40_use_P07_dev_tray_0.png` |

- 쓰는 리소스: S04 싱크대 수도꼭지, P11 실린더, P07 트레이 액체 높이, pour.wav
- 새로 필요: 트레이 안쪽 절반 선 얼룩 데칼 1장
- 비용: 중 · 2일
- 근거: [Ilford, Developers for the dish/tray processing of B&W papers (MULTIGRADE 1+9, 섞는 순서)](https://pages.physics.wisc.edu/instructional/phys109/yoshi/Photography_Lab/ILFORD_Info/ILFORD_BW_Paper_Developer.pdf); [Wikipedia, Water pouring puzzle (다이하드 3 물통 퍼즐)](https://en.wikipedia.org/wiki/Water_pouring_puzzle); [Inverse, Potion Craft (갈기·젓기·물 붓기로 지도 위를 움직임)](https://www.inverse.com/gaming/potion-craft-alchemy-simulator-leaving-game-pass-switch-playstation-release)

#### mix-4 600까지 채우기 (1+9 고증안) ★추천

실린더를 실제 600ml 눈금(100 간격)으로 바꾸고, 엄마가 60·30·120 높이에 연필로 작은 표시를 해 둔다. 기억 B-3 대사는 "원액 하나에 물 아홉.. 언제나 600까지"로 바꾼다. 규칙은 하나다. 원액은 연필 표시에서 멈추고, 물은 무조건 600 선까지 채운다(Ilford의 '최종 부피로 맞추기'). 그러면 현상 60+540, 정지 30+570, 정착 120+480이 된다. 병 라벨에는 이름만 남는다. 어느 표시가 어느 약품인지는 기억 컷에서 엄마 손가락이 짚는 높이로 안다.

**플레이어 순서**
1. 기억 B-3: 엄마가 실린더를 눈높이로 들고 낮은 선, 더 낮은 선, 높은 선을 짚는다
2. 병을 고르고 누르고 있는 동안 원액이 차오른다. 맞는 연필 표시에서 놓는다
3. 물을 600 선까지 채운다(넘치면 비움)
4. 트레이에 붓고 다음 약품

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 기억 속 손가락 | 2.4 | B-3 컷1: 엄마가 실린더를 들어 아래쪽 연필 표시(60)를 짚음 | 엄마: 원액 하나에.. 물 아홉. 언제나 600까지. | `36_memory_b3_cut1.png` |
| 연필 표시까지 | 2 | 원액이 60 표시에 닿으면 손을 뗌(초당 20ml, 3초) | (없음) | `39_panel_mix_done.png` |
| 600 선 | 2.5 | 물을 600까지(초당 120ml, 4.5초) → 색이 옅은 홍차색으로 섞임 | (없음) | `39_panel_mix_done.png` |

- 쓰는 리소스: P11 실린더, B-3 컷1~3(대사만 수정), bottle_1~3.png(비율 지움), Mix 패널 코드의 수위 그리기, pour.wav
- 새로 필요: 600ml 눈금 + 연필 표시 텍스처 1장
- 비용: 중 · 1.5일
- 근거: [Ilford, Developers for the dish/tray processing of B&W papers (MULTIGRADE 1+9, 섞는 순서)](https://pages.physics.wisc.edu/instructional/phys109/yoshi/Photography_Lab/ILFORD_Info/ILFORD_BW_Paper_Developer.pdf); [[기존 조사 02-S1] Ilford, Making your first B&W print](https://www.ilfordphoto.com/wp/wp-content/uploads/2017/04/Making-your-first-print.pdf); [Science Friday, The World's Sound: Why Does a Bottle Sing?](https://www.sciencefriday.com/segments/world-sound-bottle-sing/)

#### mix-5 엄마 손 그림자에 맞추기

실린더를 들면 안전등이 한 번 깜빡이고 B-3 컷2(엄마가 병을 기울이는 모습)의 종이 그림자가 실린더 옆 벽에 30% 불투명도로 남는다. 그림자 속 실린더의 수위선이 지금 실린더와 같은 높이에 겹쳐 보인다. 플레이어가 따른 수위가 그림자 수위에 닿으면 그림자가 0.4초 선명해졌다 사라진다. 세 약품마다 다른 컷이 남는다. 기억이 곧 눈금이다.

**플레이어 순서**
1. 실린더를 들면 엄마 그림자가 벽에 흐리게 남는다
2. 그림자 속 수위를 보며 원액을 따른다
3. 수위가 겹치면 그림자가 선명해졌다 사라진다
4. 물도 같은 방식으로 맞춘 뒤 붓는다

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 그림자 남음 | 2 | 실린더 듦 → 안전등 1회 깜빡임 → 벽에 엄마 그림자 30% | (없음) | `39_panel_mix_done.png` |
| 겹침 | 1.5 | 지금 수위가 그림자 수위선과 같아짐 → 그림자 0.4초 100% 선명 | (없음) | `39_panel_mix_done.png` |
| 사라짐 | 1 | 그림자가 바닥부터 0.6초에 사라짐 → 실린더만 남음 | (없음) | `39_panel_mix_done.png` |

- 쓰는 리소스: Memory/B3 cut1~3 blur·sharp, MemoryScene 판 세우기(반투명 값만), P11 실린더
- 새로 필요: 없음
- 비용: 중 · 2일
- 근거: [[기존 조사] 01_퍼즐조작.md 2.7 Gorogoa·2.14 Edith Finch 항목](design_review/research/01_퍼즐조작.md); [Ilford, Developers for the dish/tray processing of B&W papers (MULTIGRADE 1+9, 섞는 순서)](https://pages.physics.wisc.edu/instructional/phys109/yoshi/Photography_Lab/ILFORD_Info/ILFORD_BW_Paper_Developer.pdf); [Game Developer, A breakdown of the drink choice mechanic in VA-11 Hall-A](https://gamedeveloper.com/design/a-breakdown-of-the-drink-choice-mechanic-in-sukeban-games-i-va-11-hall-a-i-)

### 조사원 추천: mix-4

고증(현상 1+9)을 고치는 김에 퍼즐 규칙을 '원액은 엄마 연필 표시까지, 물은 언제나 600까지'로 바꾼다. 세 약품의 손동작이 같아지고, 다른 것은 원액 높이(60·30·120)뿐이다. 그 높이는 라벨이 아니라 엄마 기억과 실린더의 연필 자국에서 읽는다. −/+ 카드와 '+5'가 사라져 UI 글이 없어지고, 같은 패널을 세 번 반복하는 지루함은 '세 높이 비교'라는 작은 발견으로 바뀐다. 붓는 소리 피치(mix-1)는 덤으로 붙이기 쉽다.

---

## 집게·트레이 순서와 인화 (`tongs`)

> **문제:** 집게를 트레이에 하나씩 갖다 대면 끝이야. 인화지는 내가 옮기지도 않는데 사진이 혼자 떠올라.

### 지금 상태 진단 (캡처 `57_use_P07_dev_tray_2.png` 등)

싱크대 아래 선반의 집게 세 개를 트레이에 하나씩 대면 걸린다. 화면에서는 집게가 빨강·노랑·보라 네모 덩어리처럼 보인다(55·57). 벽의 작업 순서표가 색·순서·시간을 다 적어 두어 그대로 따라 하면 되고, 인화지는 플레이어가 만지지 않는다. 마지막 집게를 놓으면 현상 트레이에서 사진이 15초에 걸쳐 저절로 떠오른다(58).

- 52~57: 행동은 '집게 들기 → 트레이 클릭'의 세 번 반복이다. 집게는 걸쳐 두기만 하고 아무것도 집지 않는다.
- 55·57: 걸린 집게가 트레이 옆 선반에 색 벽돌처럼 놓여 집게로 읽히지 않는다. 파랑이 보라로 보인다.
- D-11 작업 순서표가 '1.현상 빨강 집게 … 3.정착 파랑 집게'로 답을 다 적어 둔다. 할 일 나열 금지 규칙에 걸리고, 기억 B-3 컷4("집게는 자기 트레이에만")가 할 일이 없다.
- 58: 사진이 현상 트레이에서 떠오르는데 정지·정착 트레이로는 가지 않는다. 실제 순서(현상 → 정지 → 정착)와 이야기의 클라이맥스가 따로 논다.
- 틀렸을 때는 혼잣말뿐이다("순서가 틀렸어.."). 결과가 사진 위에 남지 않는다.

### 조사에서 가져온 원칙

- 집게는 자기 약품에만 쓴다. 모서리를 집어 들고 물기를 뺀 뒤 다음 트레이에 내려놓고, 그 트레이 집게로 눌러 담근다. ([LensNotes, Print tongs](https://lensnotes.com/darkroom/print-tongs/))
- 현상이 끝나기 10초 전에 꺼내 물기를 빼고 정지로 옮긴다. 한 장일 때는 트레이를 좌우로 살살 흔든다. ([Ilford, Developers for the dish/tray processing of B&W papers (MULTIGRADE 1+9, 섞는 순서)](https://pages.physics.wisc.edu/instructional/phys109/yoshi/Photography_Lab/ILFORD_Info/ILFORD_BW_Paper_Developer.pdf))
- 물기를 약 10초 빼면 정지액이 오래 간다. 현상 집게와 정지·정착 집게는 따로 둔다. ([Master Printer (Substack), Darkroom tips](https://masterprinter.substack.com/p/darkroom-tips))
- RC 인화지: 현상 1분 계속 흔들기, 정지 30초, 정착 2분. 정착을 마친 종이는 더 이상 빛을 타지 않는다. ([Reed College, Processing RC Prints](https://people.reed.edu/~miyos/PH/rcdev.html))
- 정착 뒤에는 흰 불에서 확인해도 된다. 그 전에 인화지 상자부터 닫는다. ([Parallax Photographic, How to make a darkroom print](https://parallaxphotographic.coop/how-to-make-a-darkroom-print/))
- The Medium: 노광 → 현상 → 정지 → 정착을 플레이어가 직접 옮긴다. 너무 빠르거나 늦으면 알려 주고, 틀리면 처음부터 다시 한다. ([PlayerAssist, The Medium Hidden Room Puzzle – Photo Development](https://playerassist.com/the-medium-hidden-room-puzzle-solution-photo-development/))

### 변형 5개

#### tongs-1 인화지를 직접 옮기기 ★추천

집게 셋은 이미 각 트레이 가장자리에 걸려 있다(색 고무 끝이 트레이 밖으로). 플레이어가 옮기는 것은 인화지다. 인화지 보관함(P13)에서 노광된 종이를 꺼내 현상 트레이에 넣으면, 6초부터 상이 떠오르기 시작해 15초에 다 올라온다(실제 1분을 압축). 빨간 집게로 들면 2초 동안 물방울이 떨어지고, 정지 트레이에 놓은 뒤 노란 집게로 눌러 담근다. 정지 5초 뒤 파란 집게로 정착 트레이까지 옮긴다. 다른 색 집게를 쓰면 종이 모서리에 갈색 얼룩이 번진다. 진행은 되지만 그 사진에 얼룩이 남는다.

**플레이어 순서**
1. 인화지 보관함에서 종이를 꺼내 현상 트레이에 넣는다
2. 빨간 집게로 흔들며 상이 떠오르는 것을 본다
3. 들어서 물기를 빼고 정지 트레이로, 노란 집게로 담근다
4. 파란 집게로 정착 트레이로 옮긴다

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 넣기 | 1.5 | 흰 인화지가 현상 트레이로 미끄러져 들어감, 빨간 집게는 가장자리에 | (없음) | `53_use_P07_dev_tray_0.png` |
| 떠오름 | 9 | 6초에 회색 윤곽 → 15초에 상이 다 올라옴(잘려 나간 바깥 인물 포함) | (없음) | `58_shot_print_rising.png` |
| 물기 빼기 | 2 | 빨간 집게로 모서리를 들어 2초 물방울 → 노란 집게 트레이 위로 | [똑.. 똑..] | `55_use_P07_dev_tray_1.png` |

- 쓰는 리소스: P13 인화지 보관함, PRINT_surfacing 종이와 _Reveal 셰이더, P10 집게 3개, P07 트레이, pour.wav(작게, 물방울), BurnPrint의 색 변화 코드(얼룩)
- 새로 필요: 얼룩 마스크 텍스처 1장
- 비용: 중 · 2일
- 근거: [LensNotes, Print tongs](https://lensnotes.com/darkroom/print-tongs/); [Master Printer (Substack), Darkroom tips](https://masterprinter.substack.com/p/darkroom-tips); [Gamepressure, The Medium: A secret room (암실 인화 퍼즐 공략)](https://www.gamepressure.com/the-medium/a-secret-room/z0e19a); [PlayerAssist, The Medium Hidden Room Puzzle – Photo Development](https://playerassist.com/the-medium-hidden-room-puzzle-solution-photo-development/)

#### tongs-2 흔들어야 고르게

인화지가 현상액에 들어가면 트레이 가장자리를 잡고 좌우로 끄는 동안만 상이 자란다. 1초에 한 번 왕복이 기준이고, 싱크대 옆 현상 타이머(P09)의 째깍과 박자가 같다. 손을 멈추면 그 자리의 상이 덜 올라와 얼룩이 조금 생긴다. 실패는 아니다. 흔드는 동안 B-3의 엄마 목소리가 숫자를 센다. "..하나, 둘, 셋.." 손은 리듬을 타고, 귀는 기억을 듣는다.

**플레이어 순서**
1. 인화지를 넣으면 타이머가 째깍인다
2. 트레이 가장자리를 좌우로 끈다
3. 엄마가 세는 숫자에 맞춰 흔든다
4. 다 올라오면 들어서 정지로

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 흔들기 | 3 | 트레이 좌우 3° 기울기 왕복 1초, 액체 물결 | 엄마: ..하나, 둘, 셋.. | `53_use_P07_dev_tray_0.png` |
| 멈추면 | 2 | 멈춘 3초 동안 위쪽 1/3만 덜 올라와 옅게 남음 | (없음) | `58_shot_print_rising.png` |
| 고르게 | 2 | 다시 흔들어 15초 → 고른 상 | (없음) | `58_shot_print_rising.png` |

- 쓰는 리소스: P07 트레이 기울기, P09 현상 타이머, tick.wav, B-3 목소리(대사 추가), _Reveal 셰이더
- 새로 필요: 없음(대사 한 줄)
- 비용: 중 · 1.5일
- 근거: [Ilford, Developers for the dish/tray processing of B&W papers (MULTIGRADE 1+9, 섞는 순서)](https://pages.physics.wisc.edu/instructional/phys109/yoshi/Photography_Lab/ILFORD_Info/ILFORD_BW_Paper_Developer.pdf); [Reed College, Processing RC Prints](https://people.reed.edu/~miyos/PH/rcdev.html); [[기존 조사] 01_퍼즐조작.md 2.7 Gorogoa·2.14 Edith Finch 항목](design_review/research/01_퍼즐조작.md)

#### tongs-3 집게 끝 얼룩으로 알아보기

집게에서 색 고무를 빼 셋 다 똑같은 대나무 집게로 만들고, 작업 순서표에서도 색 줄을 지운다(시간·순서만 남김). 대신 집게 끝을 들여다보면 단서가 있다. 현상 집게 끝은 갈색으로 산화된 얼룩이 있고, 정지 집게를 들면 혼잣말 "..식초 냄새"가 나오고, 정착 집게 끝에는 하얀 소금 같은 결정이 붙어 있다. 같은 얼룩이 해당 트레이 가장자리에도 있다. 플레이어가 짝을 '읽어서' 건다.

**플레이어 순서**
1. 선반에서 집게 하나를 든다
2. 끝을 들여다본다(얼룩·결정·냄새 혼잣말)
3. 같은 자국이 있는 트레이 가장자리에 건다
4. 틀린 트레이엔 걸리지 않고 미끄러진다

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 집게 끝 | 2 | 집게를 들고 끝 확대 → 갈색 얼룩 | (없음) | `52_aim_P10_tongs_0.png` |
| 다른 집게 | 2 | 다른 집게 끝에 하얀 결정 가루 | (없음) | `52_aim_P10_tongs_0.png` |
| 같은 자국 | 2 | 정착 트레이 가장자리에 같은 하얀 자국 → 걸면 '딸깍' | [딸깍] | `57_use_P07_dev_tray_2.png` |

- 쓰는 리소스: P10 집게 3개(색만 교체), D-11 순서표(색 줄 지움), P07 트레이 가장자리
- 새로 필요: 집게 끝·트레이 가장자리 얼룩 텍스처 3장 [추론: 현상액 산화 갈변·정착액 결정, 실물 사진 확인 필요]
- 비용: 중 · 1.5일
- 근거: [LensNotes, Print tongs](https://lensnotes.com/darkroom/print-tongs/); [Game Developer, Unpacking the design pillars of a chill puzzle game](https://www.gamedeveloper.com/design/unpacking-the-design-pillars-of-a-chill-puzzle-game); [Master Printer (Substack), Darkroom tips](https://masterprinter.substack.com/p/darkroom-tips)

#### tongs-4 꺼낼 때를 내가 정한다

현상 트레이에서 언제 꺼낼지 플레이어가 정한다(인화지 보는 대로 현상하기). 상은 6초에 시작해 20초(압축한 1분)에 완성된다. 잘려 나간 프레임 바깥의 인물은 가장 옅은 회색이라 끝까지 기다려야 드러난다. 일찍 꺼내면 그 부분이 하얗게 비고 혼잣말이 나온다. "..덜 됐어." 새 인화지로 다시 할 수 있다. 엄마 기억의 선명한 마지막 줄 "다 올라올 때까지.. 기다려"가 힌트다.

**플레이어 순서**
1. 인화지를 넣고 상이 올라오는 걸 본다
2. 어두운 부분이 먼저, 옅은 부분이 나중에 온다
3. 충분히 기다렸다고 생각할 때 빨간 집게로 든다
4. 덜 된 사진은 바깥 인물이 비어 있다

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 8초 | 2 | 8초: 짙은 부분(건물·도로)만 올라옴, 오른쪽 바깥은 흰 종이 | (없음) | `58_shot_print_rising.png` |
| 일찍 꺼냄 | 1.5 | 10초에 꺼내면: 오른쪽 바깥이 하얗게 빈 채 굳음 | ..덜 됐어. | `58_shot_print_rising.png` |
| 20초 | 2.5 | 20초까지 기다림 → 오른쪽 바깥에 사람 실루엣이 옅은 회색으로 드러남 | (없음) | `58_shot_print_rising.png` |

- 쓰는 리소스: _Reveal 셰이더(부분별 시작 시간만 다르게), print_uncropped.png, P13 인화지 보관함, B-3 sharp 대사
- 새로 필요: 없음
- 비용: 하 · 1일
- 근거: [[기존 조사 02-S1] Ilford, Making your first B&W print](https://www.ilfordphoto.com/wp/wp-content/uploads/2017/04/Making-your-first-print.pdf); [Ilford, Developers for the dish/tray processing of B&W papers (MULTIGRADE 1+9, 섞는 순서)](https://pages.physics.wisc.edu/instructional/phys109/yoshi/Photography_Lab/ILFORD_Info/ILFORD_BW_Paper_Developer.pdf); [Wired Productions, Martha is Dead Dev Blog: Photography](https://wiredproductions.com/es/developer-blogs/dev-blog-photography/)

#### tongs-5 정착 뒤에만 켜는 불

사진이 떠오른 뒤의 선택 ②(라이트박스에 태우기)를 실제 원리로 묶는다. 정착 트레이에 8초(압축한 30초) 담근 뒤에야 종이가 빛에 안전하다. 정착 전에 라이트박스 불에 대면 2.5초 동안 회색에서 검정으로 탄다(기존 BurnPrint). 정착을 끝낸 뒤 대면 사진이 흰 빛에 또렷이 보이고 잘린 바깥이 확인된다. 태울지 볼지가 '언제 빛에 대느냐'라는 손동작 하나로 갈린다.

**플레이어 순서**
1. 현상 → 정지 → 정착으로 옮긴다
2. 정착 트레이에서 8초 기다린다
3. 젖은 사진을 들고 라이트박스에 댄다
4. 정착 전에 대면 타 버린다(선택 ② A와 같은 결과)

**장면(시안 프레임)**

| 장면 | 초 | 일어나는 일 | 자막 | 바탕 캡처 |
|---|---|---|---|---|
| 정착 8초 | 2 | 정착 트레이에 담긴 사진, 파란 집게, 8초 | (없음) | `57_use_P07_dev_tray_2.png` |
| 라이트박스 | 2.5 | 정착 후 라이트박스에 대면 → 흰 빛에 잘린 바깥까지 또렷 | (없음) | `59_click_P14_light_box.png` |
| 정착 전이면 | 2.5 | 정착 전에 대면 2.5초에 회색→검정으로 탐 | (없음) | `59_click_P14_light_box.png` |

- 쓰는 리소스: P14 라이트박스, BurnPrint 코루틴, PrintEvent, P07 트레이
- 새로 필요: 없음
- 비용: 하 · 1일
- 근거: [Parallax Photographic, How to make a darkroom print](https://parallaxphotographic.coop/how-to-make-a-darkroom-print/); [Reed College, Processing RC Prints](https://people.reed.edu/~miyos/PH/rcdev.html); [[기존 조사 02-S45] Kodak AJ-3 How to Process and Print B&W Film](https://pages.physics.wisc.edu/instructional/phys109/yoshi/Photography_Lab/KODAK_Info/KODAK_BWFilm_Process_and_Print.pdf)

### 조사원 추천: tongs-1

지금 빠져 있는 '내 손으로 사진을 건진다'를 채운다. 집게 색 규칙은 그대로 두되, 걸쳐 두는 행동 대신 인화지를 집어 옮기는 행동으로 바꾼다. 잘못 쓴 집게는 '순서가 틀렸어' 혼잣말이 아니라 사진 모서리의 갈색 얼룩으로 남는다. 그 얼룩은 엄마의 "섞이면 사진 다 죽어"를 눈으로 보여 준다. 사진이 떠오르는 클라이맥스(58)가 플레이어 손안에서 일어나고, 떠오른 다음 정지·정착으로 옮기는 동안 선택 ②로 자연스럽게 이어진다. 순서표 D-11에서 색 줄을 지우면 할 일 나열도 사라진다.

---

## 출처 목록

### 이번에 새로 열어 읽은 곳 (31)

**잠금 (10)**

- [Vermont Dept. of Health, Darkroom Conditions (2026.3)](https://www.healthvermont.gov/sites/default/files/document/env-rad-darkroom-conditions.pdf)
- [Wikipedia, Adaptation (eye)](https://en.wikipedia.org/wiki/Adaptation_(eye))
- [EngineerFix, How to Install and Use an Intermatic Spring Wound Timer](https://engineerfix.com/how-to-install-and-use-an-intermatic-spring-wound-timer/)
- [Wikipedia, Time lock](https://en.wikipedia.org/wiki/Time_lock)
- [Kyle Switch Plates, Prevent darkroom disasters with illuminated light switches](https://kyleswitchplates.com/prevent-darkroom-disasters-with-illuminated-light-switches)
- [US Army MD0954, X-Ray Film Processing 출입구(단일 문 안쪽 잠금·경고등)](https://armymedical.tpub.com/MD0954/Diagram-of-typical-entrance-maze-X-Ray-Film-Processing-32.htm)
- [Room Escape Artist, Colder Starts (2022)](https://roomescapeartist.com/2022/09/04/colder-starts/)
- [Lock.me, Before removing the blindfold. Escape room intro – Part 2](https://lock.me/en/blog/before-removing-the-blindfold-escape-room-intro-part-2)
- [Wikipedia, Five Nights at Freddy's (문·불 버튼, 제한된 전력)](https://en.wikipedia.org/wiki/Five_Nights_at_Freddy%27s_(video_game))
- [Wikipedia, Amnesia: The Bunker (발전기 연료가 다하면 기지가 완전히 어두워짐)](https://en.wikipedia.org/wiki/Amnesia:_The_Bunker)

**되감기 (7)**

- [Nikon FM3A 사용설명서 p.22 Rewinding the Film](https://www.manualslib.com/manual/594230/Nikon-Fm3a.html?page=22)
- [Pentax P3 사용설명서 p.18 Unloading Film](https://www.manualslib.com/manual/3374242/Pentax-P3.html?page=18)
- [Canon F-1 사용설명서 p.40 Film Rewinding](https://www.manualslib.com/manual/457652/Canon-F-1.html?page=40)
- [UniquePhoto Q&A, 되감기 전에 뒷뚜껑을 열면 어느 컷이 타나](https://www.uniquephoto.com/community/qa/opened-the-back-of-my-film-camera-before-the-roll-was-fully-rewound-which-frames-are-likely-ruined)
- [Game Developer, (Literally) spinning a yarn in Crankin's Time Travel Adventure](https://www.gamedeveloper.com/playdate-launch/literally-spinning-a-yarn-in-time-bending-puzzler-crankin-s-time-travel-adventure)
- [Kotaku, Hands-on with the Playdate (Crankin 크랭크)](https://kotaku.com/hands-on-with-the-playdate-the-game-portable-with-a-cr-1835197195)
- [Engadget, Assemble with Care (ustwo) 리뷰·디자이너 인터뷰](https://www.engadget.com/2019-09-19-assemble-with-care-apple-arcade-ustwo-games.html)

**희석 (6)**

- [Ilford, Developers for the dish/tray processing of B&W papers (MULTIGRADE 1+9, 섞는 순서)](https://pages.physics.wisc.edu/instructional/phys109/yoshi/Photography_Lab/ILFORD_Info/ILFORD_BW_Paper_Developer.pdf)
- [Science Friday, The World's Sound: Why Does a Bottle Sing?](https://www.sciencefriday.com/segments/world-sound-bottle-sing/)
- [Wikipedia, Water pouring puzzle (다이하드 3 물통 퍼즐)](https://en.wikipedia.org/wiki/Water_pouring_puzzle)
- [Inverse, Potion Craft (갈기·젓기·물 붓기로 지도 위를 움직임)](https://www.inverse.com/gaming/potion-craft-alchemy-simulator-leaving-game-pass-switch-playstation-release)
- [Shacknews, How Kingdom Come: Deliverance influenced Potion Craft](https://shacknews.com/article/127752/how-kingdom-come-deliverance-influenced-potion-craft-alchemist-simulator)
- [Game Developer, A breakdown of the drink choice mechanic in VA-11 Hall-A](https://gamedeveloper.com/design/a-breakdown-of-the-drink-choice-mechanic-in-sukeban-games-i-va-11-hall-a-i-)

**집게 (8)**

- [Gamepressure, The Medium: A secret room (암실 인화 퍼즐 공략)](https://www.gamepressure.com/the-medium/a-secret-room/z0e19a)
- [PlayerAssist, The Medium Hidden Room Puzzle – Photo Development](https://playerassist.com/the-medium-hidden-room-puzzle-solution-photo-development/)
- [Wired Productions, Martha is Dead Dev Blog: Photography](https://wiredproductions.com/es/developer-blogs/dev-blog-photography/)
- [Game Developer, Unpacking the design pillars of a chill puzzle game](https://www.gamedeveloper.com/design/unpacking-the-design-pillars-of-a-chill-puzzle-game)
- [LensNotes, Print tongs](https://lensnotes.com/darkroom/print-tongs/)
- [Master Printer (Substack), Darkroom tips](https://masterprinter.substack.com/p/darkroom-tips)
- [Reed College, Processing RC Prints](https://people.reed.edu/~miyos/PH/rcdev.html)
- [Parallax Photographic, How to make a darkroom print](https://parallaxphotographic.coop/how-to-make-a-darkroom-print/)

메모
- Ilford 인화지 현상액 PDF와 Vermont PDF는 WebFetch가 본문을 못 풀어, 받은 PDF를 pypdf로 글자를 뽑아 읽었다.
- Shacknews(Potion Craft)는 KCD 연금술 조작이 불편했다는 말만 있고 손동작 설계는 없었다. Inverse 기사로 보충했다.
- VA-11 Hall-A 기사는 '레시피를 틀려도 되돌릴 수 있다'는 내용을 위키 요약(검색 결과)으로만 확인했다. 기사 본문은 대화 선택 구조 위주다.

### 열지 못한 곳 (7) [미확인]

- https://progameguides.com/martha-is-dead/how-to-develop-photos-in-martha-is-dead/: 403. 개발 블로그(Wired Productions)로 대체
- https://www.gamesradar.com/amnesia-the-bunker-generator: 본문 비어 있음. 위키백과로 대체
- https://pcgamer.com/games/rpg/after-75-hours-i-finally-cracked-what-i-was-doing-wrong-in-kingdom-come-deliverance-2s-terribly-explained-alchemy-system: 본문 비어 있음
- https://pcgamer.com/grind-the-herbs-yourself-in-alchemy-simulator-potion-craft: 본문 비어 있음. Inverse로 대체
- https://petapixel.com/2018/03/06/make-bw-photo-print-darkroom-7-minute-crash-course/: 403. Parallax·Reed로 대체
- https://www.canterburycollege.ac.uk/news/developing-a-print-in-the-darkroom-a-simple-guide-for-beginners/: 403
- https://pressbooks.cuny.edu/photographywhathowwhy/chapter/printing-the-negative-2/: 403

### 다시 인용한 기존 조사 출처

- [[기존 조사 02-S1] Ilford, Making your first B&W print](https://www.ilfordphoto.com/wp/wp-content/uploads/2017/04/Making-your-first-print.pdf)
- [[기존 조사 02-S34] Ilford, Common Processing Problems](https://www.ilfordphoto.com/common-film-processing-problems/)
- [[기존 조사 02-S45] Kodak AJ-3 How to Process and Print B&W Film](https://pages.physics.wisc.edu/instructional/phys109/yoshi/Photography_Lab/KODAK_Info/KODAK_BWFilm_Process_and_Print.pdf)
- [[기존 조사] 01_퍼즐조작.md 2.7 Gorogoa·2.14 Edith Finch 항목](design_review/research/01_퍼즐조작.md)

### 출처 없이 쓴 것 [제안]·[추론]

- lock-1에서 30눈금을 못 넘기면 태엽이 풀리는 동작: 게임용 제안이다(설명서는 '원하는 시간까지 시계 방향으로 감기'까지만 확인).
- tongs-3의 현상액 산화 갈변·정착액 흰 결정: 일반 상식이다. 구현 전에 실물 사진으로 확인할 것.
- 시간 압축(현상 1분 → 15~20초, 정착 30초 → 8초)은 게임 속도를 위한 조정이다.
- 기억 대사 변경("원액 하나에 물 아홉.. 언제나 600까지", "..하나, 둘, 셋..", "다 올라올 때까지.. 기다려")은 제안이며, 사용자 결정이 필요하다.
