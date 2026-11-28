# v3 퍼즐 C — 보드2 · 거울과 초 · 금고 · 라이트박스 고도화 시안

작성 2026-11-28. 범위: 4막 쪽 퍼즐 넷, 각 다섯 변형(총 20). 같은 내용의 JSON: 스크래치패드 `v3/puzC.json`(브리프 형식, frames 포함).

읽은 게임 파일: `MiniPuzzles.cs` Board2, `GameFlow.cs` Steps(99~136줄)·OpenDial/TryDial·Negatives·DrawDial·DrawNegatives, `MemoryScene.cs` B1·B6·A6, `puzzles.json`(R10, F16, P21, P01, P14, NEG_three_frames), 캡처 audit/A 59·82·83·90·91·92·94·95·96·99·100·101, 리소스 `Story/frame1~3_*`, `Story/puzzle/mirror_memo`. 기존 조사 `01_퍼즐조작.md`(다이얼 손맛·촛농 녹는 연출·천 끌기 제안)와 `02_암실실제절차.md`, `05_전환연출.md`(빛샘·새벽)를 바탕으로 넓혔다.

공통으로 지킨 것: 화면에 조작 설명 글 없음, 사각 패널 없음(지금 있는 금고 옆 판·보드 판은 없애는 쪽), 새 3D 모델 없음, 흐름은 기억 → 행동 → 기억 속 힌트.


## 1. 증거 보드2 — 카드 일곱 장 시간 순서

> **문제** — 날짜가 다 적혀 있으니 그냥 숫자 작은 순으로 누르면 끝나잖아. 왜 이 순서인지 아무 느낌이 없어.

### 지금 상태 진단

지금: 계획 벽을 누르면 코르크판 그림이 화면 가운데 네모로 뜨고, 카드 7장 밑에 날짜(20.10, 21.02 …)가 다 적혀 있어 숫자 작은 순서로 누르면 끝난다. 카세트 카드 다섯 장은 라벨이 비어 보이고, 다 맞혀도 벽은 그대로고 자막 한 줄뿐이다. (캡처 `83_panel_board2.png`)

- 캡처 `83_panel_board2.png`: 코르크판 그림이 화면 가운데 네모로 떠서 방을 가린다. 카드 밑 날짜(24.08, 21.02, 25.05.07 …)가 다 보여서, 할 일은 '숫자 작은 순으로 7번 클릭'이 전부다. 생각할 거리가 없다.
- 카세트 카드 다섯 장은 라벨 그림이 가운데 작은 '기록 N'뿐이라 빈 종이처럼 보인다.
- 틀리면 줄 전체가 지워진다(`row.Clear()`). 일곱 장 중 어디가 틀렸는지 알 수 없다.
- 다 맞혀도(`83_panel_board2_done.png`) 벽은 그대로고 자막 한 줄 '[2020년부터 2026년까지, 하나의 선으로 이어진다]'만 나온다. '하나의 선'이 화면에 없다.
- 코드: `MiniPuzzles.cs` Board2 — Answer {4,5,6,3,2,0,1}, 화면 배치 Shown {2,5,0,6,3,1,4}.

### 조사에서 가져온 원칙

- 전체가 맞았는지만 알려 주면 복잡한 추리에서 사람들이 어디가 틀렸는지 몰라 지친다. '두 칸 이하 틀림' 같은 중간 신호가 필요했다 — [Game Developer — Golden Idol](https://gamedeveloper.com/design/case-of-the-golden-idol)
- 답을 셋씩 묶어 확인하면 하나씩 찍어 보는 추측을 막는다(Obra Dinn은 마지막 여섯 명만 둘씩) — [Wikipedia — Obra Dinn](https://en.wikipedia.org/wiki/Return_of_the_Obra_Dinn)
- 셋씩 확인해도 확인 안 된 칸은 틀린 것이 드러나 찍기 여지가 남는다 — 묶음 확인만으로는 부족하다 — [Film Stories](https://filmstories.co.uk/?p=83249)
- 플레이어가 자물쇠에 넣기 전에 스스로 맞다고 확신할 수 있어야 한다. 맞음/틀림 피드백을 줘라 — [The Codex 규칙 4·10](https://thecodex.ca/12-rules-for-escape-room-puzzle-design/)
- Her Story는 300개 가까운 조각을 시간 순서 없이 주고, 플레이어 머리 속에서 줄을 세우게 한다 — [Game Developer — Her Story](https://gamedeveloper.com/design/-powerful-stories-require-ambiguity-a-story-about-i-her-story-i-)
- Blow-Up의 사진가는 공원 사진을 여러 장 확대해 차례로 보다가 한 장에서 시체를 본다 — 줄지어 놓은 사진이 이야기가 된다 — [Wikipedia — Blowup](https://en.wikipedia.org/wiki/Blowup)

### 변형 다섯

#### board2-1 · 셋씩 맞으면 핀이 박힌다

카드 밑 날짜를 지우고 연도 두 자리만 남긴다(‘20’ ‘21’ ‘24’ ‘25’). 같은 21년 카드 셋(졸업 21.02, 스트립 21.04, 상담실 21.05.14)은 사진 속 계절·교복·벽 달력으로 가려야 한다. 줄에 3장이 연속으로 맞으면 그 3장에 압정이 '툭' 박히고(0.3초 종이 소리) 붉은 실이 그 구간만 팽팽해진다. 틀린 카드는 1.2초 뒤 실에서 미끄러져 원래 자리로 돌아간다(전체 초기화 없음).

플레이 순서: 계획 벽 앞에 서면 카드 일곱 장에 연도 두 자리만 보인다 → 오래돼 보이는 것부터 붉은 실 아래 칸에 놓는다 → 앞 3장이 맞으면 압정이 박히고 실이 그 구간만 당겨진다 → 남은 4장 중 틀린 것은 미끄러져 돌아오고, 7장이 다 박히면 실 전체가 한 줄로 당겨진다

장면:
- **연도만** (2.0초) 카드 7장 밑 날짜가 '21' '24'처럼 두 자리만 남는다. 21년 카드 3장이 한눈에 구분되지 않는다. — 바탕 `83_panel_board2.png`
- **셋 박힘** (1.5초) 아래 줄 왼쪽 3칸에 카드가 놓였다. 0.3초 '툭' 소리와 함께 압정 3개가 깊이 박히고 붉은 실이 그 3칸 구간만 곧게 당겨진다. / 자막 「[툭]」 — 바탕 `83_panel_board2.png`
- **미끄러짐** (1.2초) 네 번째 칸에 놓은 '25' 카드가 1.2초 뒤 실에서 기울며 미끄러져 위 자기 자리로 돌아간다. 앞 3장은 그대로 박혀 있다. — 바탕 `83_panel_board2.png`

쓰는 리소스: 패널 그림 panel_board2, 카드 텍스처 cassette_1~5·graduation·test_strips; 효과음 paper.wav, paper_slide.wav, tick.wav  
새로 필요: 없음(카드 날짜 문자열만 바꿈)  
비용: 하 · 1일  
근거: [Game Developer — The Case of the Golden Idol 추리 설계](https://gamedeveloper.com/design/case-of-the-golden-idol), [Wikipedia — Return of the Obra Dinn](https://en.wikipedia.org/wiki/Return_of_the_Obra_Dinn), [Film Stories — Obra Dinn의 '셋씩 확인' 규칙](https://filmstories.co.uk/?p=83249), [The Codex — 12 rules for escape room puzzle design](https://thecodex.ca/12-rules-for-escape-room-puzzle-design/)

#### board2-2 · 뒷면 메모로 사슬 잇기

카드 앞면에는 날짜가 없다. 카드를 누르면 0.4초에 뒤집혀 뒷면의 그의 연필 메모가 보인다: '엄마 목소리 녹음 — 졸업 넉 달 전', '스트립 — 엄마 가기 한 달 전', '상담실 — 장례 일주일 뒤' 같은 '…전/뒤' 문장. 일곱 장의 앞뒤 관계를 이어 줄을 세우는 추리 퍼즐이 된다. 날짜를 읽는 게 아니라 '그날'을 기준으로 앞뒤를 따지게 되어, 4막 금고의 '그날'과 이어진다.

플레이 순서: 카드 한 장을 누르면 뒤집혀 연필 메모가 보인다 → '…두 달 전', '…일주일 뒤' 같은 말로 카드끼리 앞뒤를 잇는다 → 모든 메모가 가리키는 한 날(그날)이 비어 있음을 알게 된다 → 일곱 장을 줄에 놓으면 메모끼리 연필 화살표로 이어진다

장면:
- **앞면** (1.5초) 카드 7장 밑 날짜 줄이 비어 있다. 이름(침묵, 졸업사진, 파열음…)만 남았다. — 바탕 `83_panel_board2.png`
- **뒤집기** (1.0초) '기록 5' 카드가 0.4초에 좌우로 뒤집혀 뒷면이 보인다. 누런 종이에 연필로 '엄마 목소리 — 졸업 넉 달 전'. — 바탕 `83_panel_board2.png`
- **사슬** (2.0초) 아래 줄에 일곱 장이 놓이고, 뒷면 메모끼리 연필 화살표로 이어진다. 스트립과 상담실 사이 화살표 위에 '그날'이 적힌 빈 자리. / 자막 「[연필로 이어진다]」 — 바탕 `83_panel_board2.png`

쓰는 리소스: panel_board2, 카드 텍스처 7장(뒷면은 종이색 + 손글씨 글꼴); 효과음 paper.wav(뒤집기)  
새로 필요: 카드 뒷면 손글씨 문장 7개(글꼴로 그림)  
비용: 하~중 · 1.5일  
근거: [Game Developer — Unpacking, 물건으로 이야기하기](https://www.gamedeveloper.com/design/telling-story-someones-belongings-unpacking), [Game Developer — Her Story: 강한 이야기는 모호함이 필요하다](https://gamedeveloper.com/design/-powerful-stories-require-ambiguity-a-story-about-i-her-story-i-), [Wikipedia — Her Story](https://en.wikipedia.org/wiki/Her_Story_(video_game)), [Game Developer — The Case of the Golden Idol 추리 설계](https://gamedeveloper.com/design/case-of-the-golden-idol)

#### board2-3 · 놓을 때마다 그림자가 선다

패널 대신 실제 계획 벽 앞 시점에서 카드를 붉은 실에 건다. 맞는 칸에 걸면 그 카드의 기억(B-1~B-5 컷아웃 중 한 장)이 벽 앞에 0.8초 종이 그림자로 섰다가 접힌다 — 기억 다시 보기가 곧 정답 확인이다. 틀린 칸이면 그림자가 서지 않고 카드만 실에 매달려 흔들린다. 7장이 다 걸리면 그림자 일곱이 왼쪽부터 0.25초 간격으로 한 번 더 서고 사라진다(총 2.5초).

플레이 순서: 계획 벽에 다가가면 시점이 벽으로 붙고 카드 7장이 아래 선반에 놓여 있다 → 카드를 붉은 실에 건다 → 맞으면 그 날의 종이 그림자가 벽 앞에 잠깐 선다 → 다 걸면 그림자 일곱이 차례로 서고 '하나의 선'이 된다

장면:
- **걸기** (1.5초) 계획 벽 근접 시점. 녹색 3막 빛 아래 붉은 실에 카드 2장이 걸려 있고 세 번째 카드(졸업사진)를 거는 순간. — 바탕 `83_panel_board2_done.png`
- **그림자** (0.8초) 졸업사진 카드가 걸리자 그 앞에 교복 입은 소년의 검은 종이 그림자가 0.8초 선다. 바닥에 그림자가 진다. / 자막 「[귓가가 먹먹해진다]」 — 바탕 `83_panel_board2_done.png`
- **하나의 선** (2.5초) 일곱 장이 다 걸리고, 그림자 일곱이 왼쪽부터 0.25초 간격으로 섰다 접힌다. 마지막 그림자가 접히면 실이 곧게 당겨진다. / 자막 「[2020년부터 2026년까지, 하나의 선으로 이어진다]」 — 바탕 `83_panel_board2_done.png`

쓰는 리소스: Memory/B1~B5 컷아웃(cut*_sharp)과 floor_shadow; MemoryScene 접힘 연출; 계획 벽 R10 모델, 카드 텍스처 7장; 효과음 tinnitus.wav(짧게), paper.wav  
새로 필요: 없음(카드를 벽에 붙이는 작은 평면 7장)  
비용: 중 · 2.5일  
근거: [Wikipedia — Blowup (1966, 안토니오니)](https://en.wikipedia.org/wiki/Blowup), [Game Developer — Unpacking, 물건으로 이야기하기](https://www.gamedeveloper.com/design/telling-story-someones-belongings-unpacking), [Game Developer — Her Story: 강한 이야기는 모호함이 필요하다](https://gamedeveloper.com/design/-powerful-stories-require-ambiguity-a-story-about-i-her-story-i-), [The Codex — 12 rules for escape room puzzle design](https://thecodex.ca/12-rules-for-escape-room-puzzle-design/)

#### board2-4 · 눈금 줄과 빈 핀 하나 ★추천

붉은 실에 2020~2026 연도 눈금(실에 묶인 작은 종이 꼬리표 7개)이 일정 간격으로 달려 있고, 카드는 순서가 아니라 '그 해·그 달 자리'에 꽂는다. 카드 7장을 다 맞게 꽂으면 21.04 스트립과 21.05.14 상담실 사이, 21.05 눈금에 빈 압정 하나가 남는다. 압정이 1.5초 호박색으로 빛나고 그가 '여기.. 아무것도 없네.'라고 말한다 — 4막에서 금고 속 그날 필름이 이 빈자리를 채운다.

플레이 순서: 계획 벽 아래 붉은 실에 연도 꼬리표(20·21·…·26)가 달려 있다 → 카드를 그 해 꼬리표 근처에 꽂는다(21년은 달 순서로 촘촘히) → 다 꽂으면 21년 5월 자리에 빈 압정 하나가 남아 빛난다 → 4막 끝에 3컷 네거티브가 그 빈 핀에 꽂힌다

장면:
- **눈금** (2.0초) 붉은 실 위에 20·21·22·23·24·25·26 꼬리표가 같은 간격으로 달렸다. 아래 칸 그림이 사라지고 실과 꼬리표만 있다. — 바탕 `83_panel_board2.png`
- **빈 핀** (1.5초) 카드 7장이 실에 꽂혔다. 21 꼬리표 근처에 세 장이 몰렸고, 21.04 스트립과 21.05.14 상담실 사이 빈 압정 하나가 1.5초 호박빛으로 빛난다. / 자막 「여기.. 아무것도 없네.」 — 바탕 `83_panel_board2.png`
- **4막 채움** (1.5초) 4막 끝: 빈 핀 자리에 3컷 네거티브 띠가 꽂혀 있다(라이트박스 뒤 다시 본 벽). — 바탕 `83_panel_board2_done.png`

쓰는 리소스: panel_board2 또는 R10 벽, 카드 텍스처 7장; 압정 그림(패널 안 기존 압정); 효과음 paper.wav, glass_ting.wav(빈 핀)  
새로 필요: 연도 꼬리표 7개(글자만)  
비용: 하~중 · 1.5일  
근거: [Wikipedia — Blowup (1966, 안토니오니)](https://en.wikipedia.org/wiki/Blowup), [Game Developer — Her Story: 강한 이야기는 모호함이 필요하다](https://gamedeveloper.com/design/-powerful-stories-require-ambiguity-a-story-about-i-her-story-i-), [The Codex — 12 rules for escape room puzzle design](https://thecodex.ca/12-rules-for-escape-room-puzzle-design/), [Wikipedia — Return of the Obra Dinn](https://en.wikipedia.org/wiki/Return_of_the_Obra_Dinn)

#### board2-5 · 얻은 두 장만 끼워 넣기

벽에는 그가 예전에 순서대로 꽂아 둔 다섯 장(카세트 ①②③⑤ + 졸업사진)이 이미 실에 걸려 있다. 확대기(B-5)와 테이프(④) 퍼즐을 풀 때 얻은 두 장, '테스트 스트립'과 '기록 4 상담실'만 손에 들고 와 사이에 끼운다. 끼우면 오른쪽 카드들이 한 칸씩 밀려나며(0.4초) 실이 다시 팽팽해진다. 정렬 7번 대신 '어디 사이에 들어가는가'를 두 번 고르는 짧고 의미 있는 행동이 된다.

플레이 순서: 확대기·녹음기에서 스트립 사진과 카세트 ④를 손에 든다 → 계획 벽 실에 걸린 다섯 장 중 어느 사이에 넣을지 고른다 → 맞으면 오른쪽 카드들이 밀려나고 실이 당겨진다 → 두 장 다 들어가면 '하나의 선'

장면:
- **다섯 장** (1.5초) 실에 다섯 장이 이미 걸려 있고 손에 든 스트립 사진(오른쪽 아래)이 보인다. — 바탕 `82_click_R10_planning_board.png`
- **끼움** (1.0초) 졸업사진과 기록 4 자리 사이에 스트립을 끼우자 오른쪽 세 장이 0.4초에 한 칸씩 밀려난다. / 자막 「[종이가 밀린다]」 — 바탕 `82_click_R10_planning_board.png`

쓰는 리소스: Pickable 아이템(스트립·카세트 ④), R10 벽; 카드 텍스처 7장; 효과음 paper_slide.wav  
새로 필요: 없음  
비용: 하~중 · 1.5일  
근거: [Game Developer — Unpacking, 물건으로 이야기하기](https://www.gamedeveloper.com/design/telling-story-someones-belongings-unpacking), [The Codex — 12 rules for escape room puzzle design](https://thecodex.ca/12-rules-for-escape-room-puzzle-design/), [Game Developer — The Case of the Golden Idol 추리 설계](https://gamedeveloper.com/design/case-of-the-golden-idol), [Wikipedia — Blowup (1966, 안토니오니)](https://en.wikipedia.org/wiki/Blowup)

### 조사원 추천

**board2-4 눈금 줄과 빈 핀 하나.** 날짜를 그대로 둬도 '순서'가 아니라 '자리(연도 간격)'에 꽂게 되어 21년에 세 장이 몰리는 것이 눈에 보이고(21년이 이 가족의 해라는 것), 다 꽂으면 21년 5월에 빈 압정이 남아 4막 금고의 '그날'을 미리 가리킨다. 기억 → 행동 → 다음 기억 힌트 흐름이 보드 안에서 생긴다. 비용도 꼬리표 글자와 위치 계산뿐(1.5일). 틀린 카드만 미끄러지는 board2-1의 부분 피드백은 여기에 그대로 얹을 수 있다.


## 2. 덮인 거울 천 + 촛농 아래 글씨

> **문제** — 천은 눌렀더니 그냥 사라지고, 초는 불 붙이면 자막에 '그날'이라고 써 줄 뿐이야. 녹는 것도, 거울에 뭐가 비치는 것도 못 봤어.

### 지금 상태 진단

지금: 덮인 거울을 한 번 누르면 천이 즉시 사라지고 자막 '[검은 천이 흘러내린다…]'뿐이다. 거울 틀 메모는 손바닥만 해서 안 읽힌다. 바닥 라이터를 초에 대면 불이 붙고 자막에 '그날'이라고 써 줄 뿐, 초가 녹거나 글씨가 드러나는 모습은 없다. (캡처 `92_click_F16_covered_mirror.png`)

- 캡처 `92_aim`→`92_click`: 천을 한 번 누르면 바로 사라지고 긁힌 거울이 나온다. 걷는 동작이 없다. 틀 왼쪽 메모(‘보지 않으려면 가려라 / 숫자는 그날에 있다’)는 화면에서 손톱만 해 읽히지 않는다.
- 캡처 `94_use_P21_candle`: 라이터는 바닥에 덩그러니 있고, 초에 대면 불이 붙고 자막 '[촛농이 녹으며 아래 글씨가 비친다. '그날']'이 전부다. 녹는 모습도, 글씨도 화면에 없다 — 자막이 답을 읽어 준다.
- B-6 기억(`91_memory_b6_cut1~3`): 아빠·아들 그림자, '그날 걸..', '..왜 아직 갖고 있어.' 다음 행동(금고)을 바로 말해 버려서 거울·초 단계는 그 사이에 끼인 심부름이 된다.
- 코드: `puzzles.json` F16_covered_mirror(hide_room, show MIRROR_bare, D05_mirror_memo), P21_candle(with P05_lighter, fire, flag:candle_lit). `GameFlow.cs` 774~781줄 자막.

### 조사에서 가져온 원칙

- 애도하는 집의 거울을 덮는 건 날것의 슬픔 속에서 자기를 가혹하게 심판하지 않게 하려는 것 — 거울을 다시 여는 건 '이제 나를 본다'는 뜻 — [Chabad](https://www.chabad.org/article.asp?aid=2969340)
- 중국·빅토리아·슬라브·유대 풍습 모두 장례 동안 거울을 덮는다. 유대 시바는 일주일 — [Mental Floss](https://www.mentalfloss.com/culture/folklore-mythology/why-cover-mirrors-after-death)
- 애도의 초는 7일 동안 꺼지지 않게 둔다. 심지와 불꽃은 몸과 영혼 — [Chabad](https://www.chabad.org/article.asp?AID=281594)
- 초로 쓴 글은 물감을 칠할 때 물감을 밀어내 밝은 글씨로 드러난다 — [Tinkerlab](https://tinkerlab.com/candle-wax-watercolor-resist/)
- 레몬즙 글씨는 열을 받으면 당분이 산화해 갈색으로 천천히 나타난다 — [KiwiCo](https://www.kiwico.com/diy/stem/quick-easy-experiments/invisible-ink-with-lemon-juice)
- Silent Hill 2는 거울 앞에서 자기 얼굴을 못 알아보는 주인공으로 시작한다 — [Game Developer](https://www.gamedeveloper.com/design/the-punishment-dream-of-james-sunderland-in-silent-hill-2-)

### 변형 다섯

#### mirror-1 · 천을 끌면 그날의 방이 비친다

천 모서리를 잡고 아래로 끌어야 걷힌다(마우스 누른 채 아래로, 약 0.8초 분량). 끄는 동안 거울 속 방만 2021년 장례 직후 모습으로 바뀌어, 그의 등 뒤에 B-6 아빠 그림자가 비친다. 천이 바닥에 떨어지는 순간(종이·천 소리) 거울 속은 현재로 돌아오고, 긁힌 유리만 남는다. 거울을 '다시 본다'는 애도 풍습의 뜻을 행동으로 만든다.

플레이 순서: 덮인 거울 앞에서 천 아래 모서리가 살짝 들려 빛난다 → 모서리를 잡고 끌어내린다 → 끄는 동안 거울 속에 그날의 아빠 그림자가 비친다 → 천이 떨어지면 긁힌 거울과 메모만 남는다

장면:
- **모서리** (1.2초) 검은 천 아래 오른쪽 모서리가 2cm 들려 있고 그 틈으로 거울빛이 샌다. — 바탕 `92_aim_F16_covered_mirror.png`
- **반쯤** (0.8초) 천이 위에서 절반까지 흘러내렸다. 드러난 거울 윗부분에 그의 어깨 너머로 아빠의 검은 종이 그림자가 비친다. — 바탕 `92_aim_F16_covered_mirror.png`
- **떨어짐** (1.5초) 천이 바닥으로 떨어졌다. 거울 속은 다시 현재, 긁힌 유리와 틀의 메모. / 자막 「[검은 천이 흘러내린다]」 — 바탕 `92_click_F16_covered_mirror.png`

쓰는 리소스: F16 덮인 거울·MIRROR_bare, Memory/B6 cut3 컷아웃; 효과음 paper_slide.wav(천), tinnitus.wav; Story/mirror_scratched  
새로 필요: 천이 내려가는 짧은 애니메이션(스케일 한 축)  
비용: 중 · 2일  
근거: [Chabad — 애도하는 집에서 거울을 덮는 이유](https://www.chabad.org/article.asp?aid=2969340), [Mental Floss — Why do people cover mirrors after a death](https://www.mentalfloss.com/culture/folklore-mythology/why-cover-mirrors-after-death), [Game Developer — Silent Hill 2, 제임스의 거울 장면](https://www.gamedeveloper.com/design/the-punishment-dream-of-james-sunderland-in-silent-hill-2-)

#### mirror-2 · 6초 동안 녹는 촛농

타다 남은 초는 작은 종이 위에 촛농이 굳어 붙어 있다(종이 글씨가 촛농에 덮여 탁하게 안 보임). 라이터로 붙이면 6초 동안 불꽃 주변부터 촛농이 투명해지며(녹은 파라핀은 맑아짐) 글씨가 원을 그리며 드러난다: 0~2초 '그', 2~4초 '날', 4~6초 아래 작은 글씨 '5월'. 자막이 아니라 물건 위 글씨가 직접 보인다.

플레이 순서: 초 밑 종이에 탁한 촛농이 덮여 있다 → 라이터를 대면 불이 붙고 시점이 초로 붙는다 → 촛농이 둥글게 맑아지며 글씨가 6초에 걸쳐 드러난다 → 다 녹으면 '그날 · 5월'이 읽힌다

장면:
- **탁한 촛농** (1.5초) 초 근접. 밑 종이 위에 흰 촛농이 두껍게 굳어 글씨가 흐릿한 그림자로만 보인다. — 바탕 `94_use_P21_candle.png`
- **녹는 중** (3.0초) 불이 붙고 3초. 불꽃 주변 반지름 2cm만 촛농이 맑아져 '그날' 첫 글자가 보인다. — 바탕 `94_use_P21_candle.png`
- **다 녹음** (2.0초) 6초. 촛농이 다 맑아져 종이에 '그날', 아래 작은 글씨 '5월'. / 자막 「[촛농이 녹으며 아래 글씨가 비친다]」 — 바탕 `94_use_P21_candle.png`

쓰는 리소스: P21 초, P05 라이터, 불(fire 효과); 효과음 tick.wav(심지 타닥) 낮게  
새로 필요: 촛농 아래 종이 텍스처 1장 + 투명해지는 셰이더 값(원형 마스크)  
비용: 중 · 2일  
근거: [Tinkerlab — Candle wax watercolor resist](https://tinkerlab.com/candle-wax-watercolor-resist/), [Google Patents US6568934 — Message display candle](https://patents.google.com/patent/US6568934), [Chabad — Candles in the House of Mourning](https://www.chabad.org/article.asp?AID=281594)

#### mirror-3 · 촛불로 그을려 읽는 글씨

초는 '자물쇠'가 아니라 '도구'가 된다. 불붙인 초를 들 수 있고(손에 든 불빛 반경 1.5m), 거울 틀 메모 뒷면에 엄마가 레몬즙으로 쓴 글이 있다. 메모에 초를 3초 가까이 대면 갈색 글씨가 서서히 올라온다(1초 '숫자는', 2초 '그날', 3초 '엄마가 마지막으로 찍은 날'). 사진가 엄마의 장난(투명 잉크)이 기억 속 대사와 이어진다.

플레이 순서: 불을 붙인 초를 손에 든다(방이 따뜻하게 밝아짐) → 거울 틀 메모를 떼어 뒤집는다 → 초를 대고 기다리면 갈색 글씨가 떠오른다 → '그날' 뒤에 '엄마가 마지막으로 찍은 날'이 이어진다

장면:
- **초를 듦** (1.5초) 손에 든 촛불이 화면 아래에서 거울 쪽 벽을 따뜻하게 비춘다. — 바탕 `92_click_F16_covered_mirror.png`
- **그을림** (3.0초) 메모 뒷면을 촛불 위에 대자 갈색 글씨가 반쯤 올라왔다: '숫자는 그날'. — 바탕 `92_click_F16_covered_mirror.png`
- **다 드러남** (2.0초) 세 줄이 진한 갈색으로 다 보인다. — 바탕 `92_click_F16_covered_mirror.png`

쓰는 리소스: P21 초(들 수 있게 Pickable), D05 거울 메모 텍스처; 불 효과, 점광원 1개  
새로 필요: 메모 뒷면 텍스처 1장(갈색 글씨가 서서히 진해지는 2단)  
비용: 중 · 2일  
근거: [Popular Science — 레몬즙 투명 잉크](https://www.popsci.com/story/diy/invisible-ink/), [KiwiCo — Invisible Ink with Lemon Juice](https://www.kiwico.com/diy/stem/quick-easy-experiments/invisible-ink-with-lemon-juice), [Fireproof Games — The Room (접안렌즈로 숨은 글 보기)](https://fireproofgames.com/games/the-room)

#### mirror-4 · 촛불이 던지는 그날의 그림자 ★추천

초에 불을 붙이면 그 불꽃이 기억의 광원이 된다. 2초 뒤 촛불 반대편 벽에 B-6의 아빠·아들 종이 그림자가 촛불 흔들림대로 일렁이며 크게 드리워지고(3컷, 각 2초), 컷 3에서 아들이 끌어안은 필름 띠 그림자 위로 촛농이 흘러 '그날' 글씨가 비친다. 기억 회상 → (불 붙이기) 행동 → 기억 속 힌트의 흐름이 한 물건 안에서 닫힌다. 불을 끄지 않는 한 그림자는 4초마다 한 번 다시 살짝 일렁인다(다시 보기).

플레이 순서: 거울을 걷은 뒤 타다 남은 초가 희미하게 빛난다 → 라이터로 불을 붙인다 → 촛불 반대편 벽에 그날의 아빠·아들 그림자가 일렁이며 선다 → 그림자가 접히면 초 밑 촛농에 '그날'이 비친다

장면:
- **불** (1.0초) 초에 불이 붙었다. 작은 불꽃 하나가 선반과 액자를 따뜻하게 비춘다. — 바탕 `94_use_P21_candle.png`
- **그림자** (2.0초) 벽에 아빠와 아들의 검은 종이 그림자가 촛불에 일렁이며 크게 드리웠다. 아들은 필름 띠를 끌어안고 있다. / 자막 「아빠  그날 걸..」 — 바탕 `91_memory_b6_cut3.png`
- **글씨** (2.0초) 그림자가 접히고 초 밑 촛농에 '그날'이 비친다. / 자막 「[촛농이 녹으며 아래 글씨가 비친다. '그날']」 — 바탕 `94_use_P21_candle.png`

쓰는 리소스: Memory/B6 cut1~3 컷아웃, MemoryScene(back light 위치를 초로); P21 초, P05 라이터, fire; 효과음 tinnitus.wav  
새로 필요: 없음(MemoryScene에 광원 위치 지정만)  
비용: 하~중 · 1.5일  
근거: [Chabad — Candles in the House of Mourning](https://www.chabad.org/article.asp?AID=281594), [Chabad — 애도하는 집에서 거울을 덮는 이유](https://www.chabad.org/article.asp?aid=2969340), [Game Developer — Silent Hill 2, 제임스의 거울 장면](https://www.gamedeveloper.com/design/the-punishment-dream-of-james-sunderland-in-silent-hill-2-), [Tinkerlab — Candle wax watercolor resist](https://tinkerlab.com/candle-wax-watercolor-resist/)

#### mirror-5 · 거울로만 읽히는 뒤집힌 글

메모는 거울 틀이 아니라 맞은편 안락의자 위 벽에 좌우가 뒤집힌 글씨로 붙어 있다(그냥 보면 못 읽음). 천을 걷은 거울의 긁히지 않은 가장자리(왼쪽 아래 1/4)에 그 메모가 비쳐서, 거울 쪽으로 가서 그 각도에 서야 '보지 않으려면 가려라 / 숫자는 그날에 있다'가 바로 읽힌다. '어디서 보느냐'가 답이 되는 시선 퍼즐.

플레이 순서: 안락의자 위 벽에 알 수 없는 뒤집힌 글씨 종이가 있다 → 거울 천을 걷는다 → 거울 가장자리의 긁히지 않은 부분에 그 종이가 비친다 → 거울 앞에서 보면 글씨가 바로 읽힌다

장면:
- **뒤집힌 종이** (1.5초) 안락의자 위 벽에 좌우 반전된 손글씨 종이 한 장. — 바탕 `94_use_P21_candle.png`
- **거울 속** (2.0초) 긁힌 거울 왼쪽 아래 깨끗한 부분에 그 종이가 비쳐 '숫자는 그날에 있다'가 바로 읽힌다. — 바탕 `92_click_F16_covered_mirror.png`

쓰는 리소스: Story/puzzle/mirror_memo(좌우 반전), D05 메모 위치 이동; MIRROR_bare(반사는 평면 반사 또는 반전 텍스처)  
새로 필요: 없음(반사 텍스처 대체 가능)  
비용: 중 · 2일  
근거: [Fireproof Games — The Room (접안렌즈로 숨은 글 보기)](https://fireproofgames.com/games/the-room), [Game Developer — Silent Hill 2, 제임스의 거울 장면](https://www.gamedeveloper.com/design/the-punishment-dream-of-james-sunderland-in-silent-hill-2-), [The Codex — 12 rules for escape room puzzle design](https://thecodex.ca/12-rules-for-escape-room-puzzle-design/)

### 조사원 추천

**mirror-4 촛불이 던지는 그날의 그림자.** 지금 이 게임의 가장 강한 장치(종이 그림자 기억)를 촛불이라는 실제 광원으로 다시 쓴다. 새 그림 없이 B-6 컷아웃과 MemoryScene 광원 위치만 바꾸면 되고(1.5일), 자막이 읽어 주던 '그날'이 불빛 아래 물건 위 글씨로 바뀐다. 애도의 초(불꽃=영혼)라는 실제 풍습과도 맞는다. 천 걷기는 mirror-1의 끌기 동작만 따로 붙여도 된다.


## 3. 금고 다이얼 — 그날 네 자리

> **문제** — 4막 시작에 2021. 05. 07이 크게 떴는데 금고 번호가 0507이면 퍼즐이 아니잖아. 다이얼도 금고 옆에 네모 판으로 또 떠.

### 지금 상태 진단

지금: 금고를 누르면 금고 오른쪽에 금고 앞면 그림이 네모 판으로 한 번 더 뜨고, 숫자 칸을 누르면 숫자 키패드처럼 입력된다. 정답 0507은 4막 시작 날짜 카드(2021. 05. 07)와 1막 B-1 혼잣말('5월 7일')에 이미 그대로 나와 퍼즐이 아니다. (캡처 `96_shot_safe_dial.png`)

- 캡처 `95_click_P01_safe`/`96_shot_safe_dial`: 금고 오른쪽에 금고 앞면 그림이 네모 판으로 한 번 더 뜬다(같은 금고가 두 개). 사각 테두리 금지 규칙에 걸린다. 숫자 칸을 누르면 그 숫자가 위로 가는 '키패드'라 다이얼 손맛이 없다.
- 답 0507이 너무 많이 나온다: 4막 시작 날짜 카드 `90_shot_act4_start.png`에 '2021. 05. 07'이 크게 뜨고, 1막 B-1 혼잣말이 '..작년 오늘. 5월 7일.', 보드2 카드 '25. 05. 07', 달력, 병 라벨까지. 퍼즐이 아니라 입력이다.
- 틀리면 자막 '[다이얼이 헛돈다]'와 흔들림, 두 번 틀리면 혼잣말 힌트.
- 코드: `GameFlow.cs` OpenDial/DialDigit/TryDial(1211~1268줄), DrawDial(1712줄~).

### 조사에서 가져온 원칙

- 표준 금고 다이얼은 왼쪽으로 4바퀴(첫 숫자 3번 지나침) → 오른쪽 3바퀴 → 왼쪽 2바퀴 → 오른쪽으로 멈출 때까지 — [baremetal 다이얼 안내](https://safeopening.baremetal.com/standard_combination_lock.htm)
- 다이얼은 바퀴 묶음을 한 장씩 '집어' 돌리고, 방향을 바꾸면 맞춰 둔 바퀴는 남는다 — 그래서 좌우를 번갈아야 한다 — [Wikipedia — Rotary combination lock](https://en.wikipedia.org/wiki/Rotary_combination_lock)
- 다이얼을 빠르게 돌리면 바퀴를 하나씩 집는 것이 '손끝으로 느껴지고 들린다' — [Locksmith Ledger](https://www.locksmithledger.com/keys-tools/article/10234161/manipulation-for-mechanical-combination-safe-locks)
- 금고는 대략 ±1% 회전(눈금 1~2칸)의 여유가 있어 정확히 맞추지 않아도 열린다 — [Wikipedia — Safe-cracking](https://en.wikipedia.org/wiki/Safe-cracking)
- Lorelei에서는 글을 읽어 '연도'를 찾아 네 자리 자물쇠를 연다 — 날짜를 쓰려면 날짜가 숨겨져 있어야 한다 — [Game Informer](https://www.gameinformer.com/review/lorelei-and-the-laser-eyes/laser-focused-epiphany)
- 사람들은 의미 있는 날짜를 비밀번호로 고른다(생일 PIN으로 지갑 11~18개당 1번 뚫림) — [Schneier](https://www.schneier.com/blog/archives/2012/02/1234_and_birthd.html)

### 변형 다섯

#### safe-1 · 진짜 다이얼: 왼쪽 넷, 오른쪽 셋 ★추천

네모 판을 없애고 3D 금고 앞면을 그대로 확대한 시점에서 다이얼을 잡고 돌린다(누른 채 좌우 끌기, 0~99 눈금, 한 눈금마다 tick). 0507을 '05 · 07' 두 숫자로 읽어: 왼쪽으로 돌려 05에서 멈추고 → 방향을 바꿔 오른쪽으로 07 → 다시 오른쪽 끝까지 돌리면 '철컥'(lever_lock). 방향을 바꿀 때마다 바퀴 하나를 집는 '툭'이 손잡이 흔들림 0.1초로 보인다. 숫자 오차 ±1칸은 받아 준다. 틀리면 손잡이가 3mm만 움직이다 막힌다(자막 없음).

플레이 순서: 금고 앞으로 시점이 붙고 다이얼 위 눈금 표시(▼)만 보인다 → 다이얼을 잡고 왼쪽으로 돌려 05에 멈춘다 → 방향을 바꿔 오른쪽으로 07에 멈춘다 → 오른쪽으로 끝까지 돌리면 '철컥' 손잡이가 내려가고 문이 반쯤 열린다

장면:
- **잡기** (1.5초) 오른쪽 네모 판이 사라지고 금고 정면이 화면 가운데. 다이얼 위에 작은 ▼ 표시만. — 바탕 `95_click_P01_safe.png`
- **왼쪽 05** (2.0초) 다이얼이 왼쪽으로 돌아 05가 ▼ 아래 멈췄다. 회전 방향으로 살짝 흐림. / 자막 「[딸깍]」 — 바탕 `95_click_P01_safe.png`
- **철컥** (1.5초) 오른쪽 07 → 끝까지. 손잡이가 내려가고 문이 2cm 열려 틈으로 안이 어둡게 보인다. / 자막 「[철컥, 금고 문이 열린다]」 — 바탕 `95_click_P01_safe.png`

쓰는 리소스: P01 금고 모델(다이얼 메시만 회전), panel_dial_disc 눈금; 효과음 tick.wav, lever_lock.wav  
새로 필요: 다이얼 0~99 눈금 텍스처 1장(기존 디스크 수정)  
비용: 중 · 2일  
근거: [Standard Dial Combo Lock Directions (금고 다이얼 돌리는 법)](https://safeopening.baremetal.com/standard_combination_lock.htm), [Wikipedia — Rotary combination lock (바퀴 묶음 구조)](https://en.wikipedia.org/wiki/Rotary_combination_lock), [Locksmith Ledger — Manipulation for mechanical combination safe locks](https://www.locksmithledger.com/keys-tools/article/10234161/manipulation-for-mechanical-combination-safe-locks), [Wikipedia — Safe-cracking (손감각으로 금고 열기)](https://en.wikipedia.org/wiki/Safe-cracking), [PowerPyx — Resident Evil 2 Remake 금고 번호(L/R)](https://www.powerpyx.com/resident-evil-2-remake-all-safe-code-combinations-locations/)

#### safe-2 · 날짜를 숨기고 세 조각에서 모으기

4막 날짜 카드를 '2021.'까지만 보이게 하고(월·일은 현상되듯 번져 안 읽힘), B-1 혼잣말 '5월 7일'도 '..작년 오늘.'로 줄인다. 대신 숫자는 세 곳에서 조각으로 모인다: 달력(5월 한 장만 남은 달력, 7에 동그라미), 촛농 아래 '그날', 정착액 병 라벨 '05'와 '07'. 금고 위 종이 띠에 그가 연필로 '그날 = __ __'라고 써 둔 칸이 있어 자리 수와 형식(월·일)을 알려 준다.

플레이 순서: 4막 날짜 카드에 연도만 또렷하다 → 달력·병 라벨·촛농에서 숫자 조각을 본다 → 금고 위 종이 띠 '그날 = __ __'에서 월·일 두 자리씩임을 안다 → 다이얼에 05·07

장면:
- **번진 날짜** (2.0초) 4막 시작 날짜 카드: '2021.' 뒤 숫자가 현상액에 번진 듯 흐릿하다. — 바탕 `90_shot_act4_start.png`
- **종이 띠** (1.5초) 금고 윗면에 붙은 누런 종이 띠, 연필로 '그날 = __ __'. — 바탕 `95_click_P01_safe.png`

쓰는 리소스: 4막 날짜 카드(GameFlow dateCard), D17 달력, bottle_1~4 라벨; 금고 위 종이(텍스처 1장)  
새로 필요: 종이 띠 텍스처 1장  
비용: 하 · 1일  
근거: [Game Informer — Lorelei and the Laser Eyes 리뷰](https://www.gameinformer.com/review/lorelei-and-the-laser-eyes/laser-focused-epiphany), [Shacknews — Lorelei and the Laser Eyes 리뷰](https://www.shacknews.com/article/139878/lorelei-and-the-laser-eyes-review-score), [The Codex — 12 rules for escape room puzzle design](https://thecodex.ca/12-rules-for-escape-room-puzzle-design/), [Schneier on Security — 1234와 생일이 가장 흔한 PIN](https://www.schneier.com/blog/archives/2012/02/1234_and_birthd.html)

#### safe-3 · 숫자를 맞출 때마다 방이 대답한다

다이얼에서 첫 숫자를 05에 맞추면 방 건너편 달력의 '5월' 장이 1.2초 호박빛으로 숨 쉬듯 밝아지고, 07을 맞추면 그 달력의 7 동그라미가 밝아진다(빛 신호, 글 없음). 틀린 숫자에서는 아무것도 빛나지 않는다. 맞았다는 피드백을 자막이나 판이 아니라 방의 물건이 준다. 금고 시점에서 달력이 보이도록 시점을 15° 왼쪽으로 튼다.

플레이 순서: 금고 다이얼을 돌린다 → 05에 맞추는 순간 화면 가장자리 달력이 밝아진다 → 07에 맞추면 동그라미 친 날이 밝아진다 → 오른쪽 끝까지 돌려 연다

장면:
- **05** (1.5초) 금고 정면, 화면 왼쪽 끝 벽에 달력이 보이고 5월 장이 호박빛으로 은은히 빛난다. / 자막 「[딸깍]」 — 바탕 `95_click_P01_safe.png`
- **07** (1.5초) 07에 맞추자 달력의 7 동그라미만 작게 빛난다. / 자막 「[딸깍]」 — 바탕 `95_click_P01_safe.png`

쓰는 리소스: D17 달력(글로우), 금고, 기존 힌트 빛(glowId) 방식; 효과음 glass_ting.wav  
새로 필요: 없음  
비용: 하~중 · 1.5일  
근거: [The Codex — 12 rules for escape room puzzle design](https://thecodex.ca/12-rules-for-escape-room-puzzle-design/), [Wikipedia — Rotary combination lock (바퀴 묶음 구조)](https://en.wikipedia.org/wiki/Rotary_combination_lock), [Locksmith Ledger — Manipulation for mechanical combination safe locks](https://www.locksmithledger.com/keys-tools/article/10234161/manipulation-for-mechanical-combination-safe-locks)

#### safe-4 · 틀린 날짜마다 그 날의 혼잣말

이 방에는 날짜가 많다(20.10 엄마 목소리, 21.02 졸업, 21.05.14 상담실, 25.05.07 파열음). 금고에 다른 '의미 있는 날'을 넣으면 열리지 않는 대신 그가 그 날을 짧게 떠올린다: 1014 → '..엄마 목소리 녹음한 날.', 0514 → '상담실 간 날. 아니야.', 0202 → '졸업식.. 엄마는 없었지.' 아무 의미 없는 숫자는 손잡이만 막힌다. 오답이 이야기 조각이 되어 '그날'이 무엇인지 스스로 좁혀 간다.

플레이 순서: 금고에 생각나는 날짜를 넣는다 → 틀리면 그 날을 떠올리는 혼잣말이 나온다 → '그날'은 다른 날들과 다르다는 걸 깨닫는다 → 05·07을 넣는다

장면:
- **0514** (1.8초) 다이얼에 05·14가 맞춰졌지만 손잡이가 3mm 움직이다 막힌다. / 자막 「상담실 간 날.. 아니야.」 — 바탕 `95_click_P01_safe.png`
- **0507** (1.5초) 05·07에서 손잡이가 끝까지 내려간다. / 자막 「[철컥, 금고 문이 열린다]」 — 바탕 `95_click_P01_safe.png`

쓰는 리소스: 금고 다이얼, 혼잣말 시스템(Mutter); 보드2 카드 날짜 데이터  
새로 필요: 혼잣말 6줄  
비용: 하 · 0.5일  
근거: [Schneier on Security — 1234와 생일이 가장 흔한 PIN](https://www.schneier.com/blog/archives/2012/02/1234_and_birthd.html), [Game Informer — Lorelei and the Laser Eyes 리뷰](https://www.gameinformer.com/review/lorelei-and-the-laser-eyes/laser-focused-epiphany), [The Codex — 12 rules for escape room puzzle design](https://thecodex.ca/12-rules-for-escape-room-puzzle-design/)

#### safe-5 · 천천히 돌리면 손끝이 안다

두 번 틀린 뒤(지금은 hint_safe 혼잣말) 대신 손 감각 힌트를 준다: 다이얼을 아주 천천히 돌리면(초당 10눈금 이하) 05와 07에서만 tick 대신 낮은 '툭'(lever_lock 피치 0.7)이 나고 다이얼이 0.15초 멈칫한다. 실제 금고 조작(맞는 홈에서 레버 끝이 살짝 더 들어가는 느낌)을 이야기 안에서 '엄마가 손으로 여는 걸 봤던' 기억으로 쓴다. 숫자를 알려 주지 않고 손에 맡긴다.

플레이 순서: 두 번 틀리면 다이얼 가장자리가 희미하게 빛난다 → 천천히 돌린다 → 05에서 다이얼이 멈칫하고 낮게 '툭' → 07에서도 같은 느낌, 끝까지 돌려 연다

장면:
- **천천히** (2.0초) 다이얼 근접, 손끝이 다이얼을 아주 천천히 돌리고 05 눈금이 표시 아래 다가온다. — 바탕 `95_click_P01_safe.png`
- **멈칫** (0.6초) 05에서 다이얼이 0.15초 멈칫 — 둘레가 아주 약하게 떨린다. / 자막 「[툭]」 — 바탕 `95_click_P01_safe.png`

쓰는 리소스: 금고 다이얼, 효과음 tick.wav·lever_lock.wav(피치 낮춤)  
새로 필요: 없음  
비용: 하 · 1일  
근거: [Wikipedia — Safe-cracking (손감각으로 금고 열기)](https://en.wikipedia.org/wiki/Safe-cracking), [Locksmith Ledger — Manipulation for mechanical combination safe locks](https://www.locksmithledger.com/keys-tools/article/10234161/manipulation-for-mechanical-combination-safe-locks), [Wikipedia — Rotary combination lock (바퀴 묶음 구조)](https://en.wikipedia.org/wiki/Rotary_combination_lock)

### 조사원 추천

**safe-1 진짜 다이얼(왼쪽→05, 오른쪽→07, 오른쪽 끝까지).** 네모 판을 없애 규칙 위반을 고치고, 실제 금고 다이얼 순서(좌우 번갈아, 바퀴를 하나씩 집음)를 손으로 느끼게 한다. 다만 답이 너무 많이 노출된 문제는 다이얼만으로는 안 풀리므로, safe-2의 '4막 날짜 카드에서 월·일 번지게' 한 줄 수정(0.5일)을 같이 하길 권한다.


## 4. 라이트박스에 그날 네거티브 → 새벽

> **문제** — 필름 올리면 검은 화면에 사진 세 장 뜨고 끝. 새벽이 왔다는데 방은 그대로야.

### 지금 상태 진단

지금: 3컷 네거티브를 라이트박스에 대면 화면 전체가 검게 덮이고 가운데 사진 세 장이 2초에 네거→포지로 바뀐 뒤 3초 후 끝난다. 라이트박스는 켜진 티가 없고(캡처 99) 방에서 일어나는 일이 아니다. '새벽'은 자막 한 줄과 조명 교체뿐이라 캡처 100·101이 거의 같은 어두운 화면이다. (캡처 `100_shot_negatives.png`)

- 캡처 `99_use_P14_light_box`: 라이트박스가 꺼진 회색 상자처럼 보인다. 켜진 티가 없다.
- 넣으면 `Negatives()`가 화면 전체를 검게 칠하고 세 컷을 2초에 네거→포지로 바꾼 뒤 3초 쉬고 끝난다(총 약 7초). 방 밖의 슬라이드쇼라 '라이트박스에 올렸다'는 느낌이 없다.
- 캡처 `100_shot_negatives`와 `101_shot_dawn`이 거의 같은 그림이다. 'Act4_Dawn' 조명으로 바뀌었다는데 화면은 어둡고 새벽빛이 보이지 않는다. 자막 '[딸깍, 120분 타이머가 다 되어 잠금이 풀린다]'만 새벽을 말한다.
- 3막에서 이미 라이트박스를 한 번 쓴다(`neg_pos_compared`, `59_click_P14_light_box`는 2막 인화지 태우기 선택). 같은 물건의 세 번째 쓰임이 가장 밋밋하다.

### 조사에서 가져온 원칙

- 네거티브는 밝은 곳이 어둡게, 어두운 곳이 밝게 찍힌다 — 인화해야 다시 뒤집힌다 — [Wikipedia — Negative](https://en.wikipedia.org/wiki/Negative_(photography))
- 밀착 인화지는 고른 한 장 앞뒤의 컷을 다 보여 준다 — 한 장을 얻기까지의 과정이 보인다 — [Magnum Photos](https://www.magnumphotos.com/theory-and-practice/magnum-photographers-contact-sheets-the-images-behind-the-image/)
- 사진가들은 고른 컷에 색 그리스 펜슬로 동그라미를 친다(카르티에-브레송 흰 펜슬, 어윗 빨간 펜슬) — [Eye Magazine](https://eyemagazine.com/review/article/one-image-many-photos)
- 밀착 인화는 컷 번호(00, 0, 29…)로 하나씩 짚으며 빛샘·노출 실수를 찾는다 — [35mmc](https://www.35mmc.com/18/01/2021/3-ways-to-make-contact-sheets-and-what-they-can-tell-us-darkroom-technique-part-6-by-sroyon/)
- Blow-Up은 한 장을 계속 확대해 입자 속에서 시체를 본다 — [Wikipedia — Blowup](https://en.wikipedia.org/wiki/Blowup)
- 새벽 푸른 시간은 해가 지평선 아래 4~8°일 때, 위도 40°에서 약 20분 — [timeanddate](https://www.timeanddate.com/astronomy/blue-hour.html)

### 변형 다섯

#### lightbox-1 · 루페로 한 컷씩

검은 전체 화면을 없애고 라이트박스 확대 시점에서 진행한다. 라이트박스가 켜지며(0.3초 형광 '팅') 3컷 네거가 흰 빛 위에 놓인다. 화면 가운데 둥근 루페(지름 화면 높이 35%, 테두리는 검은 원통 그림자뿐)를 마우스로 옮기면 루페 안의 컷만 포지로 보인다. 1컷(엄마가 손 흔듦)에 올리면 A-6 '셔터는.. 숨 내쉴 때.', 1·2컷 사이 가위 자국에 올리면 3초 정적. 3컷을 다 보면 루페가 내려간다.

플레이 순서: 라이트박스에 필름을 대면 박스가 켜진다 → 루페를 컷 위로 옮긴다 → 루페 안에서만 네거가 포지로 바뀌어 엄마가 보인다 → 가위 자국에서 멈추고, 세 컷을 다 보면 내려놓는다

장면:
- **켜짐** (1.0초) 라이트박스가 하얗게 켜지고 위에 3컷 네거 띠가 놓였다. 주변 작업대가 아래에서 밝아진다. / 자막 「[팅]」 — 바탕 `99_use_P14_light_box.png`
- **루페** (2.6초) 둥근 루페가 1컷 위에. 루페 안만 포지: 우산 든 엄마가 손을 흔든다. 루페 밖은 네거 그대로. / 자막 「엄마  셔터는.. 숨 내쉴 때.」 — 바탕 `99_use_P14_light_box.png`
- **가위 자국** (3.0초) 루페가 1·2컷 사이 작은 가위 자국 위. 3초 정적. — 바탕 `99_use_P14_light_box.png`

쓰는 리소스: P14 라이트박스, Story/frame1~3_negative/positive; MemoryScene A-6, 효과음 glass_ting.wav  
새로 필요: 원형 마스크 셰이더(루페 안만 반전)  
비용: 중 · 2일  
근거: [Wikipedia — Negative (photography)](https://en.wikipedia.org/wiki/Negative_(photography)), [35mmc — 밀착 인화 세 가지와 거기서 읽는 것](https://www.35mmc.com/18/01/2021/3-ways-to-make-contact-sheets-and-what-they-can-tell-us-darkroom-technique-part-6-by-sroyon/), [Wikipedia — Blowup (1966, 안토니오니)](https://en.wikipedia.org/wiki/Blowup)

#### lightbox-2 · 그리스 펜슬로 한 컷 고르기

엄마의 붉은 그리스 펜슬(라이트박스 옆에 원래 있던 것처럼 놓음)로 세 컷 중 한 컷에 동그라미를 친다. 사진가가 밀착 인화지에서 '남길 컷'을 고르는 실제 작업이다. 1컷(웃는 엄마)에 치면 엔딩 마지막 인화가 그 사진, 3컷(넘어진 우산)에 치면 그 사진이 된다 — 무엇을 기억할지 고르는 마지막 선택. 동그라미는 마우스로 한 바퀴 그리는 동작(1.5초).

플레이 순서: 라이트박스 위 세 컷이 켜진다 → 옆의 붉은 펜슬을 든다 → 남길 한 컷에 동그라미를 그린다 → 엔딩 인화가 그 컷이 된다

장면:
- **세 컷** (1.5초) 켜진 라이트박스 위 3컷 네거. 옆에 빨간 그리스 펜슬 한 자루. — 바탕 `99_use_P14_light_box.png`
- **동그라미** (1.5초) 1컷 둘레에 빨간 펜슬 동그라미가 그려지는 중(3/4 완성). — 바탕 `99_use_P14_light_box.png`

쓰는 리소스: P14 라이트박스, frame1~3, 엔딩 인화 연출; 효과음 paper.wav(펜슬 긁는 소리 대용)  
새로 필요: 펜슬 선 그리기(라인 렌더) — 작은 평면 1개  
비용: 중 · 2일  
근거: [Eye Magazine — One image, many photos (Magnum Contact Sheets 서평)](https://eyemagazine.com/review/article/one-image-many-photos), [Magnum Photos — 밀착 인화지, 사진 뒤의 사진들](https://www.magnumphotos.com/theory-and-practice/magnum-photographers-contact-sheets-the-images-behind-the-image/), [The Next Web — Firewatch 게임 속 사진을 실제 인화로](https://thenextweb.com/news/firewatch-lets-you-order-prints-of-photos-from-your-in-game-camera)

#### lightbox-3 · 한 컷을 확대기로 끝까지 키우기

라이트박스에서 세 컷을 본 뒤, 3막에 쓴 확대기에 그날 필름을 올리면 한 장을 점점 키우는 4단계(1초씩)가 이어진다: 전체 → 횡단보도 → 넘어진 우산 → 입자. Blow-Up처럼 확대할수록 흐려지고, 마지막 입자 화면에서 그가 '..모르겠어. 아무것도.'라고 말한다. 증거가 아니라 '알 수 없음'을 받아들이는 장면으로 새벽 전환에 이어진다.

플레이 순서: 라이트박스에서 세 컷을 본다 → 필름을 확대기에 올린다 → 헤드를 올릴 때마다 한 단계씩 커진다(4번) → 입자만 남으면 혼잣말, 새벽이 온다

장면:
- **전체** (1.0초) 확대기 아래 이젤에 3컷 장면 전체가 투사됐다. — 바탕 `100_shot_negatives.png`
- **입자** (1.5초) 가장 크게 키운 화면: 넘어진 우산 부분이 거친 입자 덩어리. / 자막 「..모르겠어. 아무것도.」 — 바탕 `100_shot_negatives.png`

쓰는 리소스: 확대기 패널 enlarger(초점 패널 재사용), frame3_positive; 효과음 tick.wav  
새로 필요: 없음  
비용: 중 · 2일  
근거: [Wikipedia — Blowup (1966, 안토니오니)](https://en.wikipedia.org/wiki/Blowup), [Wikipedia — Negative (photography)](https://en.wikipedia.org/wiki/Negative_(photography)), [35mmc — 밀착 인화 세 가지와 거기서 읽는 것](https://www.35mmc.com/18/01/2021/3-ways-to-make-contact-sheets-and-what-they-can-tell-us-darkroom-technique-part-6-by-sroyon/)

#### lightbox-4 · 라이트박스가 꺼지고 새벽이 비춘다 ★추천

검은 전체 화면 없이 방 안에서 끝난다. ① 필름을 대면 라이트박스가 0.3초에 켜지고 시점이 위에서 내려다본다. 네거 세 컷이 흰 빛 위에 3초. ② A-6 '셔터는.. 숨 내쉴 때.'가 나오고 2초 동안 컷들이 위치 그대로 포지로 바뀐다. ③ 3초 정적 뒤 '딸깍'(120분 타이머) — 라이트박스 형광등이 두 번 깜빡이다 꺼지고(전력 아님, 수명), 동시에 문틈에서 푸른 새벽빛(약 7000K 느낌)이 20초에 걸쳐 바닥을 타고 들어와 작업대까지 닿는다. 마지막 5초에는 꺼진 라이트박스 위 필름이 새벽빛만으로 비친다. 새벽이 '보이는' 전환이 된다.

플레이 순서: 필름을 라이트박스에 대면 박스가 켜진다 → 엄마 목소리와 함께 세 컷이 그대로 포지가 된다 → '딸깍' 타이머가 풀리며 라이트박스가 꺼진다 → 문틈 푸른 빛이 바닥을 타고 와 필름을 비춘다 — 조작이 돌아온다

장면:
- **켜짐·네거** (3.0초) 라이트박스가 켜져 아래에서 작업대를 하얗게 비춘다. 3컷 네거가 위에 또렷하다. 방은 4막 전구빛. / 자막 「[팅]」 — 바탕 `99_use_P14_light_box.png`
- **포지** (2.0초) 같은 자리에서 세 컷이 포지로 — 우산 든 엄마, 흔들린 길, 넘어진 우산. / 자막 「엄마  셔터는.. 숨 내쉴 때.」 — 바탕 `99_use_P14_light_box.png`
- **새벽** (5.0초) 라이트박스는 꺼졌고, 문틈에서 들어온 푸른 새벽빛 띠가 바닥과 작업대를 비춘다. 필름이 그 빛에 비친다. / 자막 「[딸깍, 120분 타이머가 다 되어 잠금이 풀린다]」 — 바탕 `101_shot_dawn.png`

쓰는 리소스: P14 라이트박스(emissive 켜고 끔), frame1~3 negative/positive를 박스 위 평면에; ActRig Act4_Dawn 조명(문 쪽 빛 강도를 20초 보간); dawn_window_light, 효과음 tick.wav·glass_ting.wav; MemoryScene A-6  
새로 필요: 없음(라이트박스 위 평면 3장, 조명 보간)  
비용: 중 · 2일  
근거: [Wikipedia — Negative (photography)](https://en.wikipedia.org/wiki/Negative_(photography)), [timeanddate — Blue hour(새벽 푸른 시간)](https://www.timeanddate.com/astronomy/blue-hour.html), [Magnum Photos — 밀착 인화지, 사진 뒤의 사진들](https://www.magnumphotos.com/theory-and-practice/magnum-photographers-contact-sheets-the-images-behind-the-image/), [The Next Web — Firewatch 게임 속 사진을 실제 인화로](https://thenextweb.com/news/firewatch-lets-you-order-prints-of-photos-from-your-in-game-camera)

#### lightbox-5 · 숨 내쉴 때 마지막 셔터

A-6의 엄마 말 '셔터는.. 숨 내쉴 때.'를 마지막 행동으로 만든다. 세 컷을 본 뒤 타이머가 풀리고 문이 새벽빛으로 열리면, 책상 위 그의 망원 카메라를 든다. 타이틀 화면의 뷰파인더 테두리가 다시 나타나고, 누르고 있으면 화면이 1.5초에 걸쳐 살짝 커지며(들숨) 떼면 줄어들며(날숨) 셔터 '찰칵'. 찍힌 새벽 방이 엔딩 첫 인화가 된다. 첫 화면과 끝 화면이 같은 뷰파인더로 닫힌다.

플레이 순서: 세 컷을 보고 나면 새벽빛이 문틈으로 든다 → 책상 위 카메라를 든다 → 뷰파인더로 열린 문을 본다 → 누르고 있다가 떼면(숨 내쉼) 셔터가 눌린다

장면:
- **뷰파인더** (2.0초) 검은 뷰파인더 테두리 안으로 새벽빛 든 문이 보인다. 왼쪽 셔터 눈금, 가운데 원형 초점. — 바탕 `101_shot_dawn.png`
- **찰칵** (0.3초) 날숨에 셔터 — 0.1초 검정(미러 업) 뒤 같은 장면. / 자막 「[찰칵]」 — 바탕 `101_shot_dawn.png`

쓰는 리소스: 타이틀 뷰파인더 연출(GameFlow 타이틀 코드), P18 카메라; TakePrint() 인화 연출, 효과음 shutter.wav  
새로 필요: 없음  
비용: 중 · 2일  
근거: [The Next Web — Firewatch 게임 속 사진을 실제 인화로](https://thenextweb.com/news/firewatch-lets-you-order-prints-of-photos-from-your-in-game-camera), [Magnum Photos — 밀착 인화지, 사진 뒤의 사진들](https://www.magnumphotos.com/theory-and-practice/magnum-photographers-contact-sheets-the-images-behind-the-image/), [timeanddate — Blue hour(새벽 푸른 시간)](https://www.timeanddate.com/astronomy/blue-hour.html)

### 조사원 추천

**lightbox-4 라이트박스가 꺼지고 새벽이 비춘다.** 검은 전체 화면을 없애 '방 안에서 일어나는 일'로 돌리고, 지금 아무도 못 본 새벽을 20초에 걸친 빛의 이동으로 '보이게' 한다. 새 에셋 없이 라이트박스 발광 on/off, 박스 위 평면 3장, 조명 보간만 쓴다(2일). 엄마 목소리(A-6)와 정적 3초는 그대로 살린다.


## 출처 목록

### 열어서 읽은 출처 (31곳)

- Game Developer — The Case of the Golden Idol 추리 설계 — https://gamedeveloper.com/design/case-of-the-golden-idol
- The Codex — 12 rules for escape room puzzle design — https://thecodex.ca/12-rules-for-escape-room-puzzle-design/
- Wikipedia — Return of the Obra Dinn — https://en.wikipedia.org/wiki/Return_of_the_Obra_Dinn
- Film Stories — Obra Dinn의 '셋씩 확인' 규칙 — https://filmstories.co.uk/?p=83249
- Game Developer — Her Story: 강한 이야기는 모호함이 필요하다 — https://gamedeveloper.com/design/-powerful-stories-require-ambiguity-a-story-about-i-her-story-i-
- Wikipedia — Her Story — https://en.wikipedia.org/wiki/Her_Story_(video_game)
- Game Developer — Unpacking, 물건으로 이야기하기 — https://www.gamedeveloper.com/design/telling-story-someones-belongings-unpacking
- Wikipedia — Blowup (1966, 안토니오니) — https://en.wikipedia.org/wiki/Blowup
- Chabad — 애도하는 집에서 거울을 덮는 이유 — https://www.chabad.org/article.asp?aid=2969340
- Mental Floss — Why do people cover mirrors after a death — https://www.mentalfloss.com/culture/folklore-mythology/why-cover-mirrors-after-death
- Chabad — Candles in the House of Mourning — https://www.chabad.org/article.asp?AID=281594
- Tinkerlab — Candle wax watercolor resist — https://tinkerlab.com/candle-wax-watercolor-resist/
- Popular Science — 레몬즙 투명 잉크 — https://www.popsci.com/story/diy/invisible-ink/
- KiwiCo — Invisible Ink with Lemon Juice — https://www.kiwico.com/diy/stem/quick-easy-experiments/invisible-ink-with-lemon-juice
- Google Patents US6568934 — Message display candle — https://patents.google.com/patent/US6568934
- Game Developer — Silent Hill 2, 제임스의 거울 장면 — https://www.gamedeveloper.com/design/the-punishment-dream-of-james-sunderland-in-silent-hill-2-
- Fireproof Games — The Room (접안렌즈로 숨은 글 보기) — https://fireproofgames.com/games/the-room
- Standard Dial Combo Lock Directions (금고 다이얼 돌리는 법) — https://safeopening.baremetal.com/standard_combination_lock.htm
- PowerPyx — Resident Evil 2 Remake 금고 번호(L/R) — https://www.powerpyx.com/resident-evil-2-remake-all-safe-code-combinations-locations/
- Wikipedia — Safe-cracking (손감각으로 금고 열기) — https://en.wikipedia.org/wiki/Safe-cracking
- Wikipedia — Rotary combination lock (바퀴 묶음 구조) — https://en.wikipedia.org/wiki/Rotary_combination_lock
- Locksmith Ledger — Manipulation for mechanical combination safe locks — https://www.locksmithledger.com/keys-tools/article/10234161/manipulation-for-mechanical-combination-safe-locks
- Schneier on Security — 1234와 생일이 가장 흔한 PIN — https://www.schneier.com/blog/archives/2012/02/1234_and_birthd.html
- Game Informer — Lorelei and the Laser Eyes 리뷰 — https://www.gameinformer.com/review/lorelei-and-the-laser-eyes/laser-focused-epiphany
- Shacknews — Lorelei and the Laser Eyes 리뷰 — https://www.shacknews.com/article/139878/lorelei-and-the-laser-eyes-review-score
- Wikipedia — Negative (photography) — https://en.wikipedia.org/wiki/Negative_(photography)
- Magnum Photos — 밀착 인화지, 사진 뒤의 사진들 — https://www.magnumphotos.com/theory-and-practice/magnum-photographers-contact-sheets-the-images-behind-the-image/
- Eye Magazine — One image, many photos (Magnum Contact Sheets 서평) — https://eyemagazine.com/review/article/one-image-many-photos
- 35mmc — 밀착 인화 세 가지와 거기서 읽는 것 — https://www.35mmc.com/18/01/2021/3-ways-to-make-contact-sheets-and-what-they-can-tell-us-darkroom-technique-part-6-by-sroyon/
- The Next Web — Firewatch 게임 속 사진을 실제 인화로 — https://thenextweb.com/news/firewatch-lets-you-order-prints-of-photos-from-your-in-game-camera
- timeanddate — Blue hour(새벽 푸른 시간) — https://www.timeanddate.com/astronomy/blue-hour.html

### 열지 못한 출처 [미확인] (12곳, 내용은 쓰지 않음)

- [미확인] PC Gamer — RE2 Remake locker/safe codes — https://www.pcgamer.com/resident-evil-2-remake-locker-codes-and-safe-codes/ (본문 잘림)
- [미확인] B&H Explora — Editing tools for film shooters — https://www.bhphotovideo.com/explora/node/95531 (403)
- [미확인] B&H — Loupes & Lightbox — https://www.bhphotovideo.com/find/Product_Resources/darkroom/loupesLightbox.jsp (403)
- [미확인] Sargent & Greenleaf 다이얼 안내 — https://sargentandgreenleaf.com/?p=2765 (본문 없음)
- [미확인] Photrio — How to analyze a negative — https://www.photrio.com/forum/threads/how-to-analyze-a-negative.55483 (403)
- [미확인] Criterion — Blow-Up: In the Details — https://criterion.com/current/posts/4478-blow-up-in-the-details (403)
- [미확인] PC Gamer — Firewatch prints — https://www.pcgamer.com/firewatch-lets-you-turn-in-game-photos-into-real-world-prints (본문 잘림)
- [미확인] The Escape Game — locks and puzzles — https://theescapegame.com/blog/the-key-to-escape-room-locks-and-puzzles (404)
- [미확인] Giant Bomb — Gone Home locked things — https://www.giantbomb.com/forums/gone-home-231314/locked-thing-locations-clues-possible-spoilers-1449176/ (403)
- [미확인] Ilford — Making a contact sheet — https://ilfordphoto.com/making-a-contact-sheet (403)
- [미확인] CTU — Escape room design (PDF) — https://courses.fit.cvut.cz/NI-ESC/lectures/files/esc-room-design.pdf (PDF 글자 추출 실패)
- [미확인] Bonneau 외 — Banking PIN security (PDF) — https://www.cl.cam.ac.uk/~rja14/Papers/BPA12-FC-banking_pin_security.pdf (PDF 글자 추출 실패 — 수치는 Schneier 요약으로만 씀)

검색 결과 요약에만 기댄 사실은 쓰지 않았다. 예외: Bonneau 논문 수치(지갑 11~18개당 1번)는 PDF를 못 읽어 Schneier 블로그 원문 요약으로 확인했다.
