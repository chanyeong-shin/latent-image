# v3 화면 UI 다듬기 시안 — 타이틀·게임 중 글자·퍼즐 패널·일시정지 (+ 힌트 빛·살펴보기)

작성 2026-11-28. 공통 브리프(scratchpad/v3/brief.md) 기준. 같은 내용 JSON: scratchpad/v3/ui.json (변형 30개, 장면 frames 포함).

기존 조사 03_UI와자막.md(자막 48px·띠 65%·소리 40px 권장)를 수치 기준으로 그대로 쓰고, 이번에는 **화면 단위**로 어떻게 배치·등장시킬지를 넓혔다. 코드 진단은 GameFlow.cs(OnGUI·DrawObjective·타이틀), GameMenu.cs, InspectController.cs(OnGUI·초점 괄호·들고 있는 물건 칩), MiniPuzzles.cs(OnGUI·Area·DrawCue), SoftUI.cs, Hotspot.cs를 읽고 했다. 캡처는 audit/A 전체와 title_shots·title을 봤다.

## 지금 UI 수치 (1080p 환산)

| 요소 | 코드 | 지금 | 03 권장 |
|---|---|---|---|
| 타이틀 제목 | GameFlow H/11 | 98px | —(이번 시안 130~170px) |
| 타이틀 메뉴 | GameMenu H/32, 불투명 50% | 34px | 44~46px, 85% |
| 목표 줄 | H/36 | 30px | 36~40px |
| 물건 이름표 | H/40 | 27px | 36px |
| 혼잣말 자막 | H/30, 띠 60% | 36px | 48px, 띠 65% |
| 소리 캡션 | H/38 기울임 [ ] | 28px | 40px |
| 들고 있는 물건 | H/40 칩 | 27px | 32~36px 또는 물건 자체 |
| 퍼즐 패널 | 정사각 0.68H / 넓은 1.06H×0.707H, 그림자 70% | 곧은 모서리 | 가장자리 녹임·막 빛 곱하기 |

## 1. 타이틀 화면  (`title`)

> **문제(사용자 말투):** 타이틀 글씨가 조그맣고 화면 가운데만 덩그러니 있어. 메뉴는 회색이라 잘 안 보이고 화면이 텅 빈 느낌이야.

**지금 상태** — 방이 거의 검게 깔리고(01 캡처는 완전 검정) 가운데에만 '잠   상'(1080p 약 98px), 부제 32px, 메뉴 34px가 50% 회색으로 뜬다. 엔딩 A 뒤엔 '설정·종료' 두 줄만 남아 무엇을 하라는 화면인지 헷갈린다. (대표 캡처 `109_shot_title_after.png`)

- 01_shot_title: 방이 렌더되기 전이라 뷰파인더 모서리 넷과 글자만 보인다. 화면의 80%가 검정이다.
- 109_shot_title_after: 방은 보이지만 제목이 의자·싱크대 사이에 끼어 무엇이 주인공인지 모르겠다. 제목 98px는 1080p에서 화면 높이의 9%, 메뉴 34px·불투명 50%는 GAG '읽기 쉬운 기본 크기' 기준에 못 미친다(03 권장 본문 40px 이상).
- GameMenu.cs: 메뉴는 화면 가운데 세로 줄, 마우스를 올리면 앰버 점 하나. 키보드·패드로 고를 수 없다(XAG 112: 디지털 입력만으로 전부 이동 가능해야 함).
- 엔딩 A 뒤 '게임 시작'이 사라지는 건 기획 의도지만, 남은 두 줄이 가운데 아래 비어 있는 자리에 떠서 '버그인가?'로 읽힌다.

**조사에서 가져온 원칙**

- 메뉴를 게임과 따로 떼지 말고 '첫 장'으로 다뤄라. 배경 그림+버튼만 있는 화면은 '생기가 없다' — [Max Pears, Setting the tone: main menus are the game (Game Developer)](https://gamedeveloper.com/design/setting-the-tone-main-menus-are-the-game)
- Inside는 제목이 소리 없이 그대로 플레이로 녹아든다. 메뉴는 아주 작고 단순하게 — [Developers provide their spoiler-free take on Inside (Game Developer, James Cox)](https://gamedeveloper.com/design/developers-provide-their-spoiler-free-take-on-i-inside-i-)
- 첫 실행에는 메뉴를 거치게 하지 말고 강한 첫 장면으로 바로 들여보내라(Limbo, Journey) — [How to create immersive game intros (Game Developer)](https://www.gamedeveloper.com/design/how-to-create-immersive-game-intros)
- Firewatch 메뉴 배경은 기기 시계를 따라 새벽에서 저녁으로 바뀐다 — 정지 화면이 아니라 살아 있는 창 — [Kotaku, PS4 Firewatch theme (시계 따라 바뀌는 메뉴 배경)](https://kotaku.com/playstation-4s-firewatch-theme-is-my-window-to-a-better-1844654431)
- 게임은 메뉴를 여러 단계 거치지 않고 시작할 수 있어야 하고, 메뉴는 키보드·패드만으로 다 움직여야 한다 — [GAG + XAG 112](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/112)

### title-1 왼쪽 큰 제목, 오른쪽 빛 든 방

제목을 화면 왼쪽 3분의 1에 세로로 크게(1080p 170px, 화면 높이 16%) 두고, 메뉴 세 줄을 그 아래 왼쪽 맞춤 46px·불투명 85% 크림색으로 놓는다. 오른쪽 3분의 2는 대형 카메라와 의자 하나에만 차가운 빛(지금 TitleLight 한 개)을 모아, 빈 화면 대신 '사진 한 장' 구도를 만든다. 고른 줄은 앰버 점 대신 글자 밝기 100%와 왼쪽 2px 앰버 막대.

플레이어 순서: 타이틀이 뜨면 오른쪽 대형 카메라에 빛이 1.2초 동안 차오른다 → 왼쪽에 '잠상' 큰 글자와 부제가 0.6초 간격으로 나타난다 → 메뉴 줄에 마우스·방향키를 대면 그 줄만 밝아진다 → '게임 시작'을 누르면 빛이 0.8초 만에 꺼지고 인트로 날짜로 넘어간다

장면: **빛이 참**(2.0초) 0~1.2초: 검은 화면에서 오른쪽 대형 카메라에 차가운 빛(색온도 약 7000K)이 차오른다. 왼쪽은 아직 비어 있다. / **제목**(2.5초) 1.2~2.4초: 왼쪽 3분의 1에 '잠상'(170px)과 그 아래 '닫힌 방의 기억'(44px)이 차례로 떠오른다. 메뉴 세 줄은 46px, 왼쪽 맞춤. / **고르기**(2.0초) '게임 시작'에 마우스를 대면 그 줄만 100% 밝기, 왼쪽에 2px 앰버 막대. 나머지 줄은 60%.

- 쓰는 것: GameFlow.ShowTitle의 TitleLight(스폿 1개 재배치), GameMenu.MenuItem(위치·크기만 바꿈), 대형 카메라 F11·의자 모델
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [Max Pears, Setting the tone: main menus are the game (Game Developer)](https://gamedeveloper.com/design/setting-the-tone-main-menus-are-the-game); [Game Accessibility Guidelines 전체 목록](https://gameaccessibilityguidelines.com/full-list/); [Xbox Accessibility Guideline 112 (UI 이동)](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/112)

### title-2 뷰파인더 눈금이 메뉴 ★추천

지금의 뷰파인더 틀은 그대로 두고(사용자가 '원래 타이틀에서 너무 벗어나지 말라'고 함), 비어 있는 파인더 정보를 채운다. 제목은 가운데 130px로 키우고, 메뉴는 파인더 왼쪽 셔터 속도 눈금 자리에 세로로 42px로 적는다. 마우스·방향키로 줄을 고르면 노출계 바늘이 그 줄로 0.15초 만에 움직이고, 위쪽 조리개 창에는 '2026. 5. 7'이 뜬다. 고르면 미러가 올라가는 0.12초 암전과 셔터 소리 뒤 바로 인트로로 이어진다.

플레이어 순서: 뷰파인더 너머로 밤의 방이 보이고, 가운데 '잠상'이 크게 떠 있다 → 왼쪽 눈금 세 칸(게임 시작·설정·종료)에 마우스나 방향키를 대면 노출계 바늘이 그 칸을 가리킨다 → 클릭하면 찰칵 소리와 함께 화면이 0.12초 검게 닫혔다가 인트로 날짜 장면으로 열린다

장면: **파인더**(2.0초) 제목 130px(지금 98px), 부제 40px. 파인더 왼쪽 눈금에 메뉴 세 칸 42px, 위 조리개 창에 작은 '2026. 5. 7'(28px). 제목 뒤 어두운 판은 지금보다 넓게(가로 60%). / **바늘**(1.5초) '설정' 칸에 마우스를 대면 노출계 바늘이 0.15초 만에 그 칸으로 기울고, 그 칸 글자만 밝아진다(나머지 55%). / **찰칵**(1.0초) 클릭: 0.12초 미러 암전(화면 위아래에서 검정이 닫힘) + shutter.wav. 열리면 바로 인트로 날짜.

- 쓰는 것: GameFlow.DrawViewfinder(이미 그리는 눈금·바늘·조리개 창), shutter.wav, TitleShots의 미러 암전 코드
- 새로 필요: 없음
- 비용: 하 · 0.5~1일
- 근거: [Developers provide their spoiler-free take on Inside (Game Developer, James Cox)](https://gamedeveloper.com/design/developers-provide-their-spoiler-free-take-on-i-inside-i-); [How to create immersive game intros (Game Developer)](https://www.gamedeveloper.com/design/how-to-create-immersive-game-intros); [Xbox Accessibility Guideline 112 (UI 이동)](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/112); [Max Pears, Setting the tone: main menus are the game (Game Developer)](https://gamedeveloper.com/design/setting-the-tone-main-menus-are-the-game)

### title-3 안전등이 켜지며 깨어나는 방

타이틀은 불 꺼진 방에서 시작해, 3초 뒤 안전등이 0.6초 동안 두 번 깜빡이다 켜지며 방이 붉게 차오른다. 빛이 다 차면 제목(130px)이 그 붉은 방 위에 떠오르고, 메뉴는 1초 늦게 46px로 나온다. 정지 화면 대신 '불이 들어오는 순간'을 보여 줘서 빈 느낌을 없앤다. 시작하면 안전등이 '딸깍' 꺼지며 암전.

플레이어 순서: 검은 방, 환풍기 소리만 들린다 → 안전등이 두 번 깜빡이고 켜진다 — 방 전체가 붉게 차오른다 → 제목, 이어서 메뉴가 뜬다 → '게임 시작'을 누르면 안전등이 꺼지고 인트로로

장면: **어둠**(2.0초) 0~3초: 방은 거의 검정, 싱크대 위 안전등 갓만 희미하게 보인다. 환풍기 소리. / **불 켜짐**(1.5초) 3.0~3.6초: 안전등이 두 번 깜빡이고 켜진다. 방이 진한 빨강으로 0.8초에 걸쳐 차오른다. / **제목**(2.5초) 4.4초: 붉은 방 위로 크림색 '잠상' 130px와 부제, 5.4초에 메뉴 세 줄 46px. 글자 뒤에는 테두리 없는 어두운 그림자만.

- 쓰는 것: 안전등 F14 조명(ActRig 'Act1' 빛), Flicker.cs, roomtone.wav, lever_lock.wav(딸깍)
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [Max Pears, Setting the tone: main menus are the game (Game Developer)](https://gamedeveloper.com/design/setting-the-tone-main-menus-are-the-game); [Kotaku, PS4 Firewatch theme (시계 따라 바뀌는 메뉴 배경)](https://kotaku.com/playstation-4s-firewatch-theme-is-my-window-to-a-better-1844654431); [Developers provide their spoiler-free take on Inside (Game Developer, James Cox)](https://gamedeveloper.com/design/developers-provide-their-spoiler-free-take-on-i-inside-i-)

### title-4 계단 위 철문에서 바로 시작

타이틀 배경을 방 안이 아니라 인트로 첫 장면인 계단 아래 철문으로 바꾼다. 문 위 '사용 중' 표지는 꺼져 있고, 그 표지 아래 벽에 제목이 놓인다. '게임 시작'을 누르면 메뉴만 0.5초에 사라지고 카메라는 그 자리에서 그대로 인트로(계단을 내려와 문을 여는 장면)를 이어 간다 — Inside처럼 제목이 그대로 플레이가 된다.

플레이어 순서: 계단 아래 어두운 복도, 닫힌 철문과 꺼진 '사용 중' 표지 → 문 옆 벽에 제목, 아래에 메뉴 → '게임 시작': 메뉴가 사라지고 발소리와 함께 문 앞으로 다가간다

장면: **문 앞**(2.5초) 계단 위에서 내려다본 철문. 위쪽 벽 가운데 제목 120px, 오른쪽 아래 메뉴 44px. / **시작**(2.0초) 클릭 뒤 0.5초: 글자만 흩어지듯 사라지고, 카메라가 한 계단 내려간다. 발소리.

- 쓰는 것: 인트로 계단·철문 장면(04_shot_intro_stairs 위치), steps_stairs.wav, door 모델 R04
- 새로 필요: 없음
- 비용: 중 · 1일(인트로 카메라와 이어 붙이기)
- 근거: [Developers provide their spoiler-free take on Inside (Game Developer, James Cox)](https://gamedeveloper.com/design/developers-provide-their-spoiler-free-take-on-i-inside-i-); [How to create immersive game intros (Game Developer)](https://www.gamedeveloper.com/design/how-to-create-immersive-game-intros); [Spectre Collie, One thing I like about Firewatch (검은 제목 카드)](https://spectrecollie.com/2018/05/20/one-thing-i-like-about-firewatch/)

### title-5 메뉴가 방 안 물건 세 개

메뉴 글을 화면 가운데 세로 줄로 두지 않고, 방 안 물건 세 곳에 놓는다: '게임 시작'은 철문 손잡이 아래, '설정'은 책상 위 카메라 아래, '종료'는 천장 전구 줄 옆. 마우스를 대면 그 물건에 따뜻한 빛(SoftUI.Light와 같은 빛)이 0.3초에 번지고 글자가 44px로 밝아진다. 화면 여기저기에 쓸 것이 생겨 빈 느낌이 줄고, 게임 안 조작(빛 = 만질 수 있음)을 미리 익힌다.

플레이어 순서: 방 전체가 보이는 넓은 구도 → 철문·카메라·전구 줄 아래 작은 글자 세 개 → 대면 그 물건에 빛이 번진다 → 철문을 누르면 문이 열리듯 인트로로

장면: **세 물건**(2.5초) 넓은 구도. 제목은 위 가운데 120px. 문손잡이·카메라·전구 줄 아래 각각 44px 글자. / **문에 빛**(2.0초) '게임 시작'에 마우스를 대면 문손잡이 둘레에 지름 약 화면 12%의 따뜻한 빛이 0.3초에 번진다.

- 쓰는 것: SoftUI.Light, R04 문손잡이, P18 카메라, 전구 줄, 가까이 띄우는 이름표 코드(InspectController 칩)
- 새로 필요: 없음
- 비용: 중 · 1일
- 근거: [Max Pears, Setting the tone: main menus are the game (Game Developer)](https://gamedeveloper.com/design/setting-the-tone-main-menus-are-the-game); [Wayline, Designing immersive pause menus](https://www.wayline.io/blog/designing-immersive-pause-menus); [Xbox Accessibility Guideline 112 (UI 이동)](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/112)

**조사원 추천: title-2 뷰파인더 눈금이 메뉴** — 사용자가 '원래 타이틀에서 너무 벗어나지 말라'고 했으므로 뷰파인더 틀을 지키면서, 이미 코드에 있는 눈금·바늘·조리개 창에 메뉴와 날짜를 넣어 빈 화면을 '사진기 정보'로 채운다. 글자는 키우고, 고르는 순간이 셔터라 Inside처럼 바로 플레이로 이어진다. 비용이 가장 낮다. title-3(안전등이 켜지는 방)의 '빛이 들어오는 첫 3초'를 앞에 붙이면 더 좋다.

## 2. 게임 중 화면 글자(목표·이름표·자막·소리)  (`hud`)

> **문제(사용자 말투):** 화면 아래에 글자가 겹겹이 쌓여. 혼잣말, 소리 글 두 줄, 이름표, 들고 있는 물건까지 한꺼번에 떠서 뭘 읽어야 할지 모르겠어.

**지금 상태** — 1080p에서 목표 30px(왼쪽 위), 이름표 27px, 혼잣말 36px(띠 60%), 소리 캡션 28px 기울임체 [괄호], 들고 있는 물건 27px(왼쪽 아래). 23 캡처처럼 다섯 겹이 한 번에 뜨고, 소리 글이 '탱크 뚜껑을 돌려 연다'처럼 화면에 보이는 행동을 다시 적는다. (대표 캡처 `23_click_P12_dev_tank.png`)

- 23_click_P12_dev_tank: 혼잣말 띠 + 소리 글 2줄 + 이름표 + 들고 있는 '황동 열쇠' + 목표 = 글자 덩어리 5개. 목표 판이 벽 종이와 겹쳐 목표 글자가 종이 위에서 흐리다.
- 31·58 캡처: 소리 글이 혼잣말 띠 바로 밑에 붙어 반쯤 가려지고, 58에서는 '[트레이 속에서 ... 떠오른다]'가 물건 위에 잘려 있다.
- 09·94 캡처: 소리 글이 소리보다 행동 설명이다('빨간 불이 켜진다', '검은 천이 흘러내린다'). 94에서는 앞 장면(거울)의 글이 초 장면까지 남아 있다.
- 03 조사 권장값(자막 48px, 띠 65%, 소리 40px)보다 모두 작다. 지금 소리 글 28px는 권장의 70%.
- 40 캡처: 이름표는 초점 괄호 아래에 붙어 잘 읽히지만, '현상 트레이 ①'의 원문자는 작은 글자에서 뭉개진다.

**조사에서 가져온 원칙**

- Firewatch는 점 하나 조준, 상호작용 가능한 물건 '이름'만, 목표는 화면 아래 띠 — 그 밖엔 아무것도 없다 — [Realism in games: what makes Firewatch feel personal (Game Developer)](https://gamedeveloper.com/design/realism-in-games-what-makes-firewatch-feel-personal)
- 잠깐 뜨는 중요한 정보는 플레이어 시선(화면 가운데) 가까이에. 가장자리 고정 UI는 괜찮다 — [GAG: 중요한 일시 정보는 시선 밖에 두지 않기](https://gameaccessibilityguidelines.com/avoid-placing-essential-temporary-information-outside-the-players-eye-line/)
- 자막은 1080p 46px 이상, 소리 캡션은 자막과 구별되게, 배경 판은 조절 가능하게(03 조사 재확인) — [Xbox Accessibility Guideline 104 (자막·캡션) — 03에서 확인](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/104)
- Edith Finch는 이야기 글을 세계 속 물건처럼 띄워 길 안내까지 맡긴다 — [What Remains of Edith Finch (Wikipedia: 세계 속에 뜨는 글)](https://en.wikipedia.org/wiki/What_Remains_of_Edith_Finch)
- 글자 크기·대비를 바꿀 수 있게(Pentiment: 쉬운 글꼴, 글자 크기, 고대비) — [Pentiment 공식 페이지 (접근성: 쉬운 글꼴·글자 크기·고대비)](https://pentiment.obsidian.net/)

### hud-1 필름 가장자리 띠 한 장

03 조사의 방향 A를 그대로 화면 세트로 만든다. 화면 아래에 끝이 흐린 검은 띠(높이 14%, 불투명 65%) 하나만 두고, 혼잣말은 그 안 48px 크림색, 소리 글은 같은 띠의 위 가장자리에 40px로 괄호 없이 앞에 앰버 점 하나. 목표는 왼쪽 위 40px, 이름표 36px, 들고 있는 물건은 띠의 왼쪽 끝 안쪽 32px로 넣어 글자 자리가 '띠' 하나와 '왼쪽 위' 하나 두 곳뿐이다.

플레이어 순서: 걸어 다닐 때: 왼쪽 위 목표 한 줄, 가운데 점 → 물건을 보면 초점 괄호와 36px 이름 → 소리가 나면 아래 띠 위쪽에 40px 소리 글이 뜬다 → 혼잣말은 같은 띠 안 48px

장면: **걷기**(2.0초) 목표 40px(지금 30px), 아래 띠는 비어 있으면 0%. 화면에 글자는 목표 한 줄뿐. / **소리+말**(3.0초) 아래 띠(화면 높이 14%, 65%) 안: 위에 소리 글 40px '· 딸깍, 서랍이 열린다', 아래 혼잣말 48px. 들고 있는 물건 '황동 열쇠'는 띠 왼쪽 끝에 32px.

- 쓰는 것: GameFlow.OnGUI 자막·캡션 위치 상수, SoftUI.Shade, BandTex
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [Xbox Accessibility Guideline 104 (자막·캡션) — 03에서 확인](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/104); [Ian Hamilton, How to do subtitles well (Game Developer) — 03에서 확인](https://www.gamedeveloper.com/audio/how-to-do-subtitles-well-basics-and-good-practices); [Realism in games: what makes Firewatch feel personal (Game Developer)](https://gamedeveloper.com/design/realism-in-games-what-makes-firewatch-feel-personal)

### hud-2 한 번에 한 줄 (우선순위) ★추천

화면 아래에는 언제나 '한 덩어리'만 뜨게 순서를 정한다: 혼잣말 > 소리 글 > 이름표. 혼잣말이 나오는 동안 소리 글은 그 아래 작은 둘째 줄(40px)로 합쳐지고, 3개 이상 쌓이면 오래된 것부터 0.3초에 사라진다. 이름표는 자막이 떠 있으면 물건 바로 아래(초점 괄호 밑)로만 뜬다. 목표는 바뀐 뒤 8초 동안 100%, 그다음엔 35%로 낮춰 두고 힌트 혼잣말이 나올 때 다시 100%. 글자 크기는 03 권장(48/40/40/36px).

플레이어 순서: 새 목표가 왼쪽 위에 100%로 뜨고 8초 뒤 35%로 낮아진다 → 서랍을 열면 아래에 소리 글 한 줄 → 곧바로 혼잣말이 나오면 소리 글은 그 아래 작은 둘째 줄로 합쳐진다 → 글자 덩어리는 아래 하나, 왼쪽 위 하나뿐

장면: **지금**(2.0초) 지금: 목표 + 혼잣말 띠 + 소리 2줄 + 이름표 + 들고 있는 물건, 글자 덩어리 5개. / **한 덩어리**(3.0초) 정리 뒤: 아래 띠 하나에 혼잣말 48px + 둘째 줄 소리 글 40px('딸깍, 탱크 뚜껑이 열린다' 하나만). 이름표는 탱크 바로 아래 36px. 목표는 35%로 흐림. / **목표 다시**(2.0초) 30초 막히면 힌트 혼잣말과 함께 목표가 0.4초에 100%로 돌아온다.

- 쓰는 것: GameFlow.captions·monoQueue(이미 있는 큐에 순서 규칙만), DrawObjective의 objAlpha
- 새로 필요: 없음
- 비용: 하 · 1일
- 근거: [GAG: 중요한 일시 정보는 시선 밖에 두지 않기](https://gameaccessibilityguidelines.com/avoid-placing-essential-temporary-information-outside-the-players-eye-line/); [Realism in games: what makes Firewatch feel personal (Game Developer)](https://gamedeveloper.com/design/realism-in-games-what-makes-firewatch-feel-personal); [Xbox Accessibility Guideline 104 (자막·캡션) — 03에서 확인](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/104); [Game Accessibility Guidelines 전체 목록](https://gameaccessibilityguidelines.com/full-list/)

### hud-3 소리 글은 소리 나는 곳에

소리 글을 화면 아래가 아니라 소리가 난 물건 위치에 띄운다(Edith Finch의 세계 속 글처럼). 문 두드림은 철문 위에, 서랍 소리는 서랍 옆에 40px로 2.5초. 소리 난 곳이 화면 밖이면 화면 가장자리 그쪽에 붙고 글 앞에 '‹' 한 글자로 방향만 알린다. 아래 띠는 혼잣말 전용이 되어 겹침이 사라진다.

플레이어 순서: 문밖에서 똑똑 — 철문 위에 '똑, 똑, 똑'이 뜬다 → 뒤돌아 있으면 화면 왼쪽 끝에 '‹ 똑, 똑, 똑' → 혼잣말은 아래 띠에만

장면: **문 위**(2.5초) 철문 위 문틀 높이에 '똑, 똑, 똑' 40px. 아래 띠는 비어 있음. / **화면 밖**(2.0초) 뒤돌아 있을 때: 화면 왼쪽 가장자리 중간에 '‹ 똑, 똑, 똑'.

- 쓰는 것: Camera.WorldToScreenPoint(초점 괄호에서 이미 씀), Sfx 재생 위치
- 새로 필요: 없음
- 비용: 중 · 1~1.5일
- 근거: [What Remains of Edith Finch (Wikipedia: 세계 속에 뜨는 글)](https://en.wikipedia.org/wiki/What_Remains_of_Edith_Finch); [GAG: 중요한 일시 정보는 시선 밖에 두지 않기](https://gameaccessibilityguidelines.com/avoid-placing-essential-temporary-information-outside-the-players-eye-line/); [Ian Hamilton, How to do subtitles well (Game Developer) — 03에서 확인](https://www.gamedeveloper.com/audio/how-to-do-subtitles-well-basics-and-good-practices)

### hud-4 목표는 마스킹테이프 메모

왼쪽 위 목표를 화면 글자 대신 '종이'로 만든다: 크림색 마스킹테이프 조각(가로 약 화면 22%) 위에 그의 손글씨(나눔펜 44px, 진한 잉크). 목표가 바뀌면 테이프가 찢겨 나가는 소리(paper_tear.wav)와 함께 0.25초에 떨어지고, 새 테이프가 3° 기울어져 붙는다. 사용자 규칙 '종이 글만'에 맞고, 판(그림자 판) 없이도 어떤 조명 아래서든 읽힌다.

플레이어 순서: 왼쪽 위 테이프 메모에 '책상 서랍 열기' → 서랍을 열면 테이프가 찢겨 떨어진다 → 새 테이프가 붙는다: '문 밑으로 들어온 사진..'

장면: **메모**(2.0초) 왼쪽 위: 크림색 마스킹테이프에 손글씨 44px '엄마가 섞던 대로.. 약품 만들기'. / **찢김**(1.5초) 목표 달성: 테이프가 한쪽부터 찢기며 0.25초 만에 아래로 떨어진다.

- 쓰는 것: Fonts/NanumPenScript, paper_tear.wav, paper.wav, 패널 그림의 테이프 질감(panel_mix의 테이프)
- 새로 필요: 테이프 조각 텍스처 1장(패널 그림에서 잘라 씀)
- 비용: 하 · 0.5일
- 근거: [What Remains of Edith Finch (Wikipedia: 세계 속에 뜨는 글)](https://en.wikipedia.org/wiki/What_Remains_of_Edith_Finch); [itch.io, Why Tacoma's UI is secretly brilliant](https://itch.io/blog/7433/why-tacomas-ui-is-secretly-brilliant.amp); [Pentiment 공식 페이지 (접근성: 쉬운 글꼴·글자 크기·고대비)](https://pentiment.obsidian.net/)

### hud-5 평소엔 아무것도 없는 화면

Firewatch·Silent Hill 2 리메이크처럼 기본 화면에서 글자를 다 뺀다. 목표는 새로 생긴 순간 6초와 막혀서 힌트 혼잣말이 나올 때만 뜨고, 이름표는 물건에 0.3초 머물러야 뜬다. 소리 글은 켜고 끌 수 있는 접근성 설정으로 남기되 기본은 켬(03·XAG 104). 방과 조명이 화면의 주인공이 된다.

플레이어 순서: 걷는 동안 화면엔 가운데 점 하나 → 새 목표가 생기면 6초 떴다 사라짐 → 물건을 0.3초 바라보면 이름이 뜬다

장면: **빈 화면**(2.5초) 걷기: 목표·이름 모두 숨김. 화면에 글자 0개, 가운데 4px 점만. / **새 목표**(2.0초) 목표가 바뀐 순간: 왼쪽 위에 40px로 0.5초에 떠서 6초 머문 뒤 1초에 사라진다.

- 쓰는 것: DrawObjective의 objAlpha, InspectController 이름표 지연
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [Realism in games: what makes Firewatch feel personal (Game Developer)](https://gamedeveloper.com/design/realism-in-games-what-makes-firewatch-feel-personal); [[미확인·제목만] GamesRadar, Silent Hill 2 remake UI 전부 끄기](https://gamesradar.com/games/silent-hill/silent-hill-2-remake-lets-you-disable-all-ui-elements-for-the-most-immersive-experience-and-youll-be-told-where-to-go-by-visual-sound-and-character-cues); [Xbox Accessibility Guideline 104 (자막·캡션) — 03에서 확인](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/104)

**조사원 추천: hud-2 한 번에 한 줄 (우선순위)** — 사용자가 실제로 보는 문제는 '글자가 겹겹이'다. 크기만 키우면(hud-1) 겹침이 더 커진다. 우선순위 규칙으로 아래 한 덩어리·위 한 줄만 남기고, 크기는 03 권장값을 쓴다. 이미 있는 큐(captions·monoQueue) 위에 규칙만 얹으면 된다.

## 3. 퍼즐 패널을 띄우는 방식  (`panel`)

> **문제(사용자 말투):** 퍼즐 패널이 물건 옆에 사진 카드처럼 덩그러니 떠 있어. 방은 초록인데 패널만 하얀 스튜디오 사진이라 따로 놀아.

**지금 상태** — 패널은 화면 오른쪽 정사각(화면 높이 68%) 또는 가운데 넓은 판(106%×71%)에 그림을 그대로 붙이고 뒤에 70% 그림자를 깐다. 그림은 중립 조명으로 그려져 붉은·초록 방과 색이 다르고, 81처럼 실제 녹음기를 반쯤 가린다. (대표 캡처 `81_panel_tape.png`)

- 18_panel_rewind: 붉은 방 오른쪽에 검은 정사각 판이 딱 붙어 있다. 판의 위·오른쪽 모서리가 곧은 선이라 '사각 테두리'로 보인다(그림자 판 깃털이 그림 밖으로만 퍼짐).
- 75_panel_enlarger·81_panel_tape: 초록 방 안에 무채색 사진 패널. 81은 진짜 녹음기와 패널 녹음기가 나란히 두 번 나온다.
- 96_shot_safe_dial: 3D 금고 바로 옆에 같은 금고 앞면 그림이 하나 더 있다 — 같은 물건이 두 번(Zarf가 Gone Home 자물쇠에서 지적한 '실물 조작과 입력 화면이 따로 노는' 문제).
- 83_panel_board2: 카드마다 '기록 3' 같은 입력칸 모양 상자와 빈칸의 검은 사각 선 — 사각 테두리 금지 규칙과 부딪친다.
- 39_panel_mix: 넓은 판이 화면 가운데를 덮어 손에 든 실린더·트레이가 안 보인다. 결과(트레이에 붓기)가 판 밖에서 일어난다.

**조사에서 가져온 원칙**

- The Room은 물건을 화면 가운데 고정하고 확대해 '그 물건 안에서' 조작한다. 확대·축소가 곧 들어가고 나오기 — [UX Magazine, Player-centric design: the UX of The Room](https://uxmag.com/articles/player-centric-design-the-ux-of-the-room)
- The Room은 화면 위에 UI를 덧씌우는 방탈출 게임과 달리 촉각 인터페이스로 '인지 끊김'을 줄인다 — [Pratt IXD, Design critique: The Room](https://ixd.prattsi.org/2019/09/design-critique-the-room-android-app)
- 움직이는 부품마다 물리 무게를 줘서 실제로 미는 느낌(The Room) — [The Room (Wikipedia: 렌즈·물리 무게)](https://en.wikipedia.org/wiki/The_Room_(video_game))
- 실물로는 좌우로 돌리는 자물쇠를 화살표 네 자리 화면으로 입력하게 하면 어긋난다(Gone Home 비평) — [Zarf, Gone Home: design ruminations (다이얼 자물쇠 입력 불일치)](https://blog.zarfhome.com/2014/12/gone-home-design-ruminations)
- 조명을 어둡게 두고 빛으로 시선을 모으는 방탈출 기법(Barry Meade) — [Room Escape Artist, Barry Meade 팟캐스트 요약](https://roomescapeartist.com/2021/03/30/repod-barry-meade-creating-room/)

### panel-1 몸을 숙여 들여다보기 (전체 화면 전환) ★추천

패널을 카드로 띄우지 않고, 지금 보고 있는 3D 물건에서 이어지게 한다: 시야각이 0.45초 동안 40°→22°로 좁혀지며 물건으로 다가가고, 마지막 0.2초에 패널 그림이 같은 자리에서 서서히 겹쳐 화면 높이 100%를 채운다. 그림 가장자리 15%는 검정으로 녹아 사각 모서리가 없고, 그림 위에 막의 빛 색(1막 빨강 35%, 3막 초록 30%)을 곱해 방과 같은 빛 아래 있게 한다. 나갈 땐 거꾸로 0.35초.

플레이어 순서: 녹음기를 클릭하면 시야가 0.45초 동안 녹음기로 다가간다 → 녹음기 앞면이 화면을 가득 채운 패널 그림으로 이어진다(초록 빛이 든 채) → 속도 스위치를 밀고 재생을 누른다 → 오른쪽 클릭이나 다 풀면 시야가 뒤로 물러난다

장면: **다가감**(1.5초) 0~0.45초: 시야각 40°→22°, 녹음기가 화면 70%로 커진다. 주변은 30% 어두워짐. / **들여다봄**(3.0초) 0.45~0.65초: 같은 자리에서 패널 그림(속도 2.4 / 4.8 / 9.5, 재생 단추)이 화면 높이 100%로 겹친다. 그림에 초록 빛 30% + 가장자리 15% 검정 녹임. / **물러남**(1.5초) 다 풀면 0.35초 동안 거꾸로: 그림이 녹고 3D 녹음기로 돌아온다. 테이프 소리는 계속.

- 쓰는 것: InspectController 글라이드·FOV, MiniPuzzles.Area(전체 화면으로), 패널 그림 7장 그대로, ActRig 빛 색
- 새로 필요: 없음(가장자리 비네트는 GameFlow.DrawVignette 재사용)
- 비용: 중 · 1~1.5일
- 근거: [UX Magazine, Player-centric design: the UX of The Room](https://uxmag.com/articles/player-centric-design-the-ux-of-the-room); [Pratt IXD, Design critique: The Room](https://ixd.prattsi.org/2019/09/design-critique-the-room-android-app); [Room Escape Artist, Barry Meade 팟캐스트 요약](https://roomescapeartist.com/2021/03/30/repod-barry-meade-creating-room/)

### panel-2 방의 빛을 입힌 패널 (위치는 그대로)

가장 싼 고침: 패널 위치·크기는 그대로 두되, ① 그림에 그 막의 빛 색을 곱해(빨강·호박·초록 30~40%) 방과 같은 빛 아래 두고, ② 그림 가장자리를 12% 너비로 투명하게 녹여 곧은 모서리를 없애고, ③ 마우스 위치에 따라 그림을 1.5% 움직여(시차) 종이처럼 떠 있는 느낌을 준다. 그림자 판(70%)은 그림 안쪽까지 깔아 모서리 선을 지운다.

플레이어 순서: 카메라를 클릭하면 오른쪽에 패널이 뜬다 — 붉은 빛이 든 채 → 마우스를 움직이면 그림이 아주 살짝 따라 움직인다 → 되감기 크랭크를 돌린다

장면: **지금**(1.5초) 지금: 붉은 방 옆에 무채색 검은 정사각 판, 위·오른쪽 모서리가 곧다. / **빛 입힘**(2.5초) 같은 자리, 그림에 빨강 35% 곱하기. 가장자리 12%가 투명하게 녹아 판 모서리 선이 사라진다.

- 쓰는 것: MiniPuzzles.OnGUI(GUI.color로 곱하기), SoftUI.Soft 텍스처를 마스크로
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [Pratt IXD, Design critique: The Room](https://ixd.prattsi.org/2019/09/design-critique-the-room-android-app); [Room Escape Artist, Barry Meade 팟캐스트 요약](https://roomescapeartist.com/2021/03/30/repod-barry-meade-creating-room/)

### panel-3 손에 든 종이처럼 (종이 패널만)

종이로 된 퍼즐(약품 라벨 표, 증거판 1·2)은 '손에 든 인화지·메모'로 보여 준다: 화면 아래에서 0.35초에 올라오며 3° 기울어지고, 흰 종이 여백 4%와 아래쪽으로 떨어지는 부드러운 그림자, 종이 소리(paper.wav). 종이 그 자체가 테두리라 사각 UI 상자가 아니다. 쇠붙이 패널(되감기·금고·녹음기)은 panel-1 방식. 83의 '기록 3' 입력칸 상자는 손글씨 연필 밑줄로 바꾼다.

플레이어 순서: 증거판을 클릭하면 종이가 아래에서 손에 들리듯 올라온다 → 카드를 끌어 빈칸에 놓는다(빈칸은 연필로 그린 희미한 자리) → 다 맞추면 종이가 아래로 내려간다

장면: **올라옴**(1.5초) 0~0.35초: 증거판 종이가 화면 아래에서 올라오며 3° 기운다. 뒤 방은 40% 어두워짐. / **놓기**(3.0초) 빈칸의 검은 사각 선 대신 연필로 그린 희미한 자리. 카드 위 '기록 3' 상자는 손글씨 '기록 3'과 밑줄.

- 쓰는 것: panel_board1/2, panel_mix 그림, paper.wav, paper_slide.wav, Fonts/NanumPenScript
- 새로 필요: 없음
- 비용: 하~중 · 1일
- 근거: [Zarf, Gone Home: design ruminations (다이얼 자물쇠 입력 불일치)](https://blog.zarfhome.com/2014/12/gone-home-design-ruminations); [Game Developer, Lucas Pope와 Obra Dinn 설계 문제](https://gamedeveloper.com/design/for-lucas-pope-i-return-of-the-obra-dinn-i-was-a-bunch-of-appealing-design-problems); [Pratt IXD, Design critique: The Room](https://ixd.prattsi.org/2019/09/design-critique-the-room-android-app)

### panel-4 루페 원 (둥근 확대경)

패널을 사각 카드 대신 둥근 루페(사진가의 확대경) 시야로 띄운다. 지름은 화면 높이 72%, 중심은 실제 물건의 해당 부품 화면 위치(예: 확대기 이젤) 바로 위에 두고, 원 밖은 50% 어둡게. 원 가장자리는 검은 금속 테두리 대신 렌즈처럼 4% 너비로 흐려진다. 사진·암실 도구라 세계관에 맞고, 사각형이 하나도 없다.

플레이어 순서: 확대기를 클릭하면 이젤 위로 둥근 루페 시야가 0.3초에 열린다 → 루페 안에 패널 그림(흐린 상, 조리개 링, 초점 손잡이) → 초점이 맞으면 루페 안 상이 선명해지고 원이 닫힌다

장면: **루페**(3.0초) 지름 화면 높이 72% 원, 중심은 이젤 바로 위. 원 밖 50% 어둡게, 원 가장자리 4% 흐림. / **맞춤**(2.0초) 조리개 11 + 초점 맞춤: 원 안 상이 0.6초에 선명해지고 원이 0.4초에 닫힌다.

- 쓰는 것: 패널 그림 그대로(원형 마스크), SoftUI.Glow를 원 마스크로
- 새로 필요: 원형 마스크 텍스처 1장(코드로 생성 가능)
- 비용: 하 · 0.5~1일
- 근거: [The Room (Wikipedia: 렌즈·물리 무게)](https://en.wikipedia.org/wiki/The_Room_(video_game)); [Pratt IXD, Design critique: The Room](https://ixd.prattsi.org/2019/09/design-critique-the-room-android-app)

### panel-5 3D 물건 위에서 바로 조작

2D 그림을 없애고 살펴보기 화면의 3D 물건 부품을 직접 누른다. 되감기 크랭크·금고 다이얼·녹음기 속도 스위치에 HotspotPart(이미 있는 부품 클릭 구조)를 붙이고, 마우스를 대면 그 부품에만 따뜻한 빛. 숫자처럼 작은 글은 부품 바로 옆 물건 글(예: 프레임 카운터 '24')로만. 금고처럼 물건이 두 번 나오는 문제가 없어진다. 대신 모델 부품이 분리돼 있어야 해서 비용이 높다.

플레이어 순서: 금고 앞에 서면 다이얼이 화면 가운데 크게 → 다이얼 칸에 마우스를 대면 그 칸에 빛 → 누르면 다이얼이 실제로 돌아 숫자가 위 표시에 맞는다

장면: **지금**(1.5초) 지금: 3D 금고 옆에 같은 금고 앞면 그림이 하나 더. / **직접**(3.0초) 그림 패널을 없애고 3D 금고를 화면 가운데 80%로. 다이얼 숫자 칸 하나에 마우스 — 그 칸에만 따뜻한 빛. 위에 작은 ▼ 표시, 아래 입력한 자리 점 4개.

- 쓰는 것: HotspotPart.cs, P01 금고·P18 카메라·녹음기 모델, SoftUI.Light
- 새로 필요: 모델 부품 분리(다이얼·크랭크·스위치) 3~4개
- 비용: 상 · 3~4일
- 근거: [UX Magazine, Player-centric design: the UX of The Room](https://uxmag.com/articles/player-centric-design-the-ux-of-the-room); [The Room (Wikipedia: 렌즈·물리 무게)](https://en.wikipedia.org/wiki/The_Room_(video_game)); [Zarf, Gone Home: design ruminations (다이얼 자물쇠 입력 불일치)](https://blog.zarfhome.com/2014/12/gone-home-design-ruminations)

**조사원 추천: panel-1 몸을 숙여 들여다보기 (전체 화면 전환)** — '카드처럼 떠 있다'와 '방과 색이 따로 논다' 두 지적을 한 번에 없앤다. 물건에서 이어져 들어가니 같은 물건이 두 번 보이는 문제(금고·녹음기)도 사라지고, 패널 그림 7장을 그대로 쓴다. 종이 패널(증거판)은 panel-3의 '손에 든 종이'를 같이 쓰기를 권한다.

## 4. 일시정지·설정과 들고 있는 물건  (`pause`)

> **문제(사용자 말투):** Esc 누르면 그냥 까만 화면에 글자 몇 줄이야. 설정은 얇은 줄에 설명문까지 붙어 있고, 들고 있는 물건은 왼쪽 아래 글자 하나뿐이라 뭘 들고 있는지 잘 안 보여.

**지금 상태** — 일시정지는 화면 전체 72% 검정 위에 '일시정지'(H/30)와 메뉴 네 줄(34px, 50% 회색). 설정은 2px 줄 슬라이더 셋과 '밝기: 화면이 어두워 ... 올리세요' 설명문. 들고 있는 물건은 화면 왼쪽 아래 27px 글자 칩('계량 실린더'). (대표 캡처 `40_use_P07_dev_tray_0.png`)

- GameMenu.OnGUI: 방이 72% 가려져 지금 어디서 무엇을 하던 중인지 안 보인다. 목표 줄도 OverlayUp이라 숨는다 — 쉬다 돌아왔을 때 기억할 단서가 없다.
- 설정 아래 설명문은 '조작·설명 글 금지' 규칙에 걸린다. 밝기를 얼마나 올릴지 알 기준(그림)이 없다.
- 슬라이더 트랙 2px, 손잡이는 기본 GUI — 1440p에서 거의 안 보인다(2026-11-24 플레이테스트 기록). 키보드로 못 고른다(XAG 112).
- 40·27·94 캡처: 들고 있는 물건 칩은 이름만 있어 '커터 칼'처럼 짧은 이름이 화면 구석에 떠 보인다. 손에 든 3D 물건(40의 실린더)과 칩이 따로 논다.

**조사에서 가져온 원칙**

- Gone Home은 입력 상황(기본·살펴보기·일지·지도)마다 일시정지 여부를 따로 정한다 — [Fullbright, Gone Home's input system (입력 상황별 일시정지)](https://fullbright.company/2013/02/15/gone-homes-input-system/)
- Alan Wake 2의 Mind Place는 세상이 계속 흐르게 해 '피난처'가 되지 않게 했다 — 반대로 우리 일시정지는 확실한 쉼이어야 함을 보여 줌 — [Game Developer, Alan Wake II Mind Place (세상은 계속 흐른다)](https://www.gamedeveloper.com/design/true-detective-meets-hearthstone-the-unlikely-inspirations-behind-alan-wake-ii-s-metaphyiscal-mind-place)
- Inside: 게임으로 돌아갈 때 소리 없이 바로 플레이로 — [Developers provide their spoiler-free take on Inside (Game Developer, James Cox)](https://gamedeveloper.com/design/developers-provide-their-spoiler-free-take-on-i-inside-i-)
- 모든 설정은 저장돼야 하고, 메뉴는 키보드·패드만으로 이동, 마지막 항목에서 처음으로 돌아가게 — [GAG + XAG 112](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/112)
- 일시정지를 세계 속 물건(일지·장치)으로 — Red Dead Redemption 2 일지, Dead Space 홀로그램 — [Wayline, Designing immersive pause menus](https://www.wayline.io/blog/designing-immersive-pause-menus)

### pause-1 방이 보이는 왼쪽 세로 메뉴 ★추천

72% 검정 대신 방을 그대로 두고 0.25초 동안 채도 0·밝기 55%로 바랜다(정지욕에 담근 것처럼). 메뉴 네 줄은 화면 왼쪽 8% 지점에 왼쪽 맞춤 46px, 고른 줄은 100% + 2px 앰버 막대(타이틀과 같은 문법). 오른쪽 아래엔 '지금' 세 줄만: 막 날짜(필름 가장자리 글자처럼 28px '2025'), 목표 한 줄 36px, 들고 있는 물건 이름 36px. 방향키·Enter·Esc로 다 움직인다.

플레이어 순서: Esc: 방이 0.25초에 회색으로 바래며 멈춘다 → 왼쪽에 계속하기·설정·타이틀로·종료 → 오른쪽 아래에 지금 목표와 들고 있는 물건 → Esc나 '계속하기'로 색이 0.2초에 돌아온다

장면: **멈춤**(2.5초) 방은 회색 55% 밝기. 왼쪽 메뉴 46px, '계속하기' 고름. 오른쪽 아래 '2025' / 목표 / '계량 실린더'. / **돌아옴**(1.5초) '계속하기': 색이 0.2초에 돌아오고 소리 없이 바로 플레이.

- 쓰는 것: GameMenu(그리기만 바꿈), HDRP ColorAdjustments(Volume, 이미 밝기용 Volume 있음), CurrentObjective(), InspectController.Held
- 새로 필요: 없음
- 비용: 하 · 0.5~1일
- 근거: [Xbox Accessibility Guideline 112 (UI 이동)](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/112); [Game Accessibility Guidelines 전체 목록](https://gameaccessibilityguidelines.com/full-list/); [Developers provide their spoiler-free take on Inside (Game Developer, James Cox)](https://gamedeveloper.com/design/developers-provide-their-spoiler-free-take-on-i-inside-i-); [Fullbright, Gone Home's input system (입력 상황별 일시정지)](https://fullbright.company/2013/02/15/gone-homes-input-system/)

### pause-2 작업 노트 펼치기

일시정지를 그의 작업 노트(계획표 종이와 같은 종이 질감)로 만든다. 화면 가운데에 종이가 0.3초에 펼쳐지고(paper.wav), 왼쪽 면엔 지금 목표를 그의 손글씨로 한 줄, 그 아래 들고 있는 물건 이름; 오른쪽 면엔 메뉴 네 줄을 인쇄체 46px로. 종이 자체가 바탕이라 사각 UI 상자가 아니라 '물건'이다. 설정을 누르면 노트 다음 장으로 넘긴다.

플레이어 순서: Esc: 방 위로 작업 노트가 펼쳐진다 → 왼쪽 면: 손글씨 목표와 들고 있는 물건 → 오른쪽 면: 계속하기·설정·타이틀로·종료 → 설정은 다음 장 — 종이 넘기는 소리

장면: **펼침**(3.0초) 종이(화면 높이 70%)가 3° 기울어 가운데에. 왼쪽 손글씨 목표, 오른쪽 메뉴 46px. 뒤 방은 50% 어둡게.

- 쓰는 것: Polish/docs 종이 질감, 계획표 텍스처, Fonts/NanumPenScript, paper.wav
- 새로 필요: 노트 펼친 종이 그림 1장(기존 종이 질감으로 합성)
- 비용: 중 · 1일
- 근거: [Wayline, Designing immersive pause menus](https://www.wayline.io/blog/designing-immersive-pause-menus); [What Remains of Edith Finch (Wikipedia: 세계 속에 뜨는 글)](https://en.wikipedia.org/wiki/What_Remains_of_Edith_Finch); [Pentiment 공식 페이지 (접근성: 쉬운 글꼴·글자 크기·고대비)](https://pentiment.obsidian.net/)

### pause-3 밀착 인화지 메뉴

Esc를 누르면 지금 화면이 '찍혀서' 밀착 인화지의 한 칸이 된다(타이틀이 이미 쓰는 TakePrint 렌더 재사용). 가로로 네 칸: 첫 칸은 방금 화면(계속하기), 나머지는 설정·타이틀로·종료를 뜻하는 방 안 사진(카메라·철문·전구). 칸 아래에 필름 가장자리 글자처럼 30px 이름. 고른 칸 위에 둥근 루페 빛이 얹힌다.

플레이어 순서: Esc: 찰칵 — 화면이 작아지며 인화지의 첫 칸이 된다 → 네 칸 중 하나에 마우스: 루페 빛 → 첫 칸을 누르면 그 칸이 화면 전체로 커지며 돌아온다

장면: **찍힘**(1.5초) 0~0.3초: 셔터 소리, 화면이 60% 크기로 줄며 흰 테두리 인화지 칸이 된다. / **네 칸**(3.0초) 인화지 줄 네 칸(각 화면 너비 21%). 칸 밑에 30px '계속하기 / 설정 / 타이틀로 / 종료'. 첫 칸에 루페 빛.

- 쓰는 것: GameFlow.TakePrint/printRT, shutter.wav, title_shots 캡처들
- 새로 필요: 없음
- 비용: 중 · 1~1.5일
- 근거: [Wayline, Designing immersive pause menus](https://www.wayline.io/blog/designing-immersive-pause-menus); [Game Developer, Lucas Pope와 Obra Dinn 설계 문제](https://gamedeveloper.com/design/for-lucas-pope-i-return-of-the-obra-dinn-i-was-a-bunch-of-appealing-design-problems)

### pause-4 설정의 밝기를 그림으로 맞추기

설정 화면의 설명문('밝기: ...만 올리세요')을 없애고, 밝기 줄 위에 테스트 스트립 띠(회색 5칸, 2·4·8·16·32 노출처럼 점점 진해짐)를 보여 준다. 가장 진한 칸 안에 작은 '잠' 글자가 있고, 플레이어는 그 글자가 '겨우 보일 때까지'만 밝기를 올린다 — 설명 없이 그림으로 기준을 준다(암실 실제 테스트 스트립 방식, 02 조사). 슬라이더는 트랙 6px·손잡이 지름 24px, 방향키로 0.1씩.

플레이어 순서: 설정을 연다 → 밝기 줄 위 회색 띠 다섯 칸, 맨 오른쪽 칸 속 글자가 안 보인다 → 밝기를 올리다 그 글자가 겨우 보이면 멈춘다 → 음량을 바꾸면 tick.wav가 한 번 울려 크기를 들려준다

장면: **맞추기**(3.0초) 밝기 줄 위 5칸 띠(각 화면 높이 6%). 맨 오른쪽 칸의 '잠' 글자가 겨우 보이는 정도가 맞는 밝기. 슬라이더 트랙 6px.

- 쓰는 것: GameMenu.DrawSettings/Row, tick.wav, 05 조사의 테스트 스트립
- 새로 필요: 없음(띠는 코드로 그림)
- 비용: 하 · 0.5일
- 근거: [Game Accessibility Guidelines 전체 목록](https://gameaccessibilityguidelines.com/full-list/); [Xbox Accessibility Guideline 112 (UI 이동)](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/112); [Pentiment 공식 페이지 (접근성: 쉬운 글꼴·글자 크기·고대비)](https://pentiment.obsidian.net/)

### pause-5 손에 든 물건을 보이게

'들고 있는 물건'을 글자 칩 대신 물건 자체로 보여 준다. 걷는 중엔 화면 오른쪽 아래에 손에 든 3D 물건이 지금보다 15% 크게, 따뜻한 손전등 같은 약한 빛(물건만 비추는 0.3 세기 포인트 라이트)을 받아 어떤 빛 아래서도 형태가 보인다. 이름 칩은 처음 집을 때 2초만 그 물건 옆에 뜨고 사라진다. 일시정지 때는 그 물건이 천천히 한 바퀴(8초) 돈다.

플레이어 순서: 커터 칼을 집으면 오른쪽 아래 손에 칼이 보이고 '커터 칼'이 2초 뜬다 → 걷는 동안 이름 없이 칼만 → Esc: 칼이 천천히 돈다

장면: **집음**(2.0초) 집은 순간: 오른쪽 아래 손에 커터 칼(화면 높이 18%), 그 옆에 36px '커터 칼' 2초. / **걷기**(2.0초) 2초 뒤: 이름은 사라지고 손에 든 칼만.

- 쓰는 것: InspectController.ShowHeld/SetHeldVisible, Pickable 모델
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [Realism in games: what makes Firewatch feel personal (Game Developer)](https://gamedeveloper.com/design/realism-in-games-what-makes-firewatch-feel-personal); [Fullbright, Gone Home's input system (입력 상황별 일시정지)](https://fullbright.company/2013/02/15/gone-homes-input-system/); [Zarf, Gone Home: design ruminations (다이얼 자물쇠 입력 불일치)](https://blog.zarfhome.com/2014/12/gone-home-design-ruminations)

**조사원 추천: pause-1 방이 보이는 왼쪽 세로 메뉴** — 가장 싸고, 쉬다 돌아왔을 때 '어디서 무엇을 하던 중'인지 남겨 준다(목표·물건·막 날짜). 키보드 이동을 같이 넣어 XAG 112도 맞춘다. 설정 화면은 pause-4(그림으로 밝기 맞추기)를 함께 쓰면 남은 설명문도 없어진다.

## 5. 빛 힌트와 선택 순간 표시 (추가 발견)  (`hint`)

> **문제(사용자 말투):** '빛이 닿은 것들'이라는데 뭐가 빛나는지 모르겠어. 바닥에 하얀 점 하나만 보이고 액자인지 계획표인지 커튼인지 알 수가 없어.

**지금 상태** — 아버지가 문 앞에 온 선택 순간(26·27)에 혼잣말은 '액자.. 계획표.. 빛이 닿은 것들이야'라고 하지만 화면에는 문 앞 바닥의 작은 흰 빛 하나만 보인다. 패널 안 힌트는 8초 뒤 부품에 맥박 치는 빛과 앰버 '▶' 화살표(UI 기호)다. (대표 캡처 `27_shot_door_event_choice.png`)

- 26/27: 붉은 방에서 가장 밝은 건 오른쪽 벽 사진들이다. 선택지(깨진 액자, 계획표, 커튼)는 빛 차이가 없다. 문 앞 흰 점은 무엇인지 모른다.
- MiniPuzzles.DrawCue: '▶' 화살표는 화면 기호라 '빛·종이·물건으로 표시' 규칙과 어긋난다.
- GlowOn(...) 빛은 세기 30~40, 범위 8 — 1막 붉은 빛(안전등) 아래서 붉은 계열 빛이라 묻힌다(03 조사: 같은 색상은 대비 1.2~1.6:1).

**조사에서 가져온 원칙**

- 노란 페인트 논쟁: 눈에 띄는 표시는 돕지만 세계와 안 맞으면 몰입을 깬다. 둘 사이 균형이 핵심 — [Yellow paint debate (Wikipedia)](https://en.wikipedia.org/wiki/Yellow_paint_debate)
- Control 디렉터: '여기로 가'라고 정해 주면 더는 플레이어의 결정이 아니다 — [Game Developer, Control 디렉터의 노란 페인트 반대 이유](https://www.gamedeveloper.com/design/control-resonant-director-lays-out-case-for-avoiding-excessive-yellow-paint-)
- 만질 수 있는 것은 주변보다 확실히 구별되게, 주변 디테일은 낮춰서 튀게 하라(Mirror's Edge의 세계 속 붉은 표시) — [Critical Points, It's not the yellow paint, it's what the paint represents](https://critpoints.net/2024/03/03/yellow-paint-is-fine-actually/)
- The Room 힌트는 막힌 시간이 지나야 나오고, 슬쩍 → 분명하게 3~4단계로 커진다 — [UX Magazine, Player-centric design: the UX of The Room](https://uxmag.com/articles/player-centric-design-the-ux-of-the-room)
- 어두운 방에서 빛으로 시선을 모으는 방탈출 조명 기법 — [Room Escape Artist, Barry Meade 팟캐스트 요약](https://roomescapeartist.com/2021/03/30/repod-barry-meade-creating-room/)

### hint-1 방이 어두워지고 세 곳에 좁은 빛 ★추천

선택 순간이 오면 방 전체 빛이 1.5초에 걸쳐 45%로 내려가고, 선택지 세 물건(깨진 액자·계획표·커튼) 위에 좁은 스폿(각 18°, 따뜻한 흰빛 3200K)이 1.2초 간격으로 하나씩 켜진다. 빛 색을 안전등 빨강과 다른 '흰빛'으로 해서 붉은 방에서 확실히 튄다. 노크 소리(knock.wav)가 스폿이 켜질 때마다 한 번. 고르면 나머지 두 빛은 0.5초에 꺼진다.

플레이어 순서: 문밖 발소리가 멈춘다 → 방이 어두워진다 → 액자, 계획표, 커튼에 차례로 흰 빛이 내려앉는다 → 하나를 집으면 나머지 빛이 꺼진다

장면: **지금**(1.5초) 지금: 문 앞 작은 흰 점 하나. 선택지가 어디인지 모른다. / **어두워짐**(1.5초) 0~1.5초: 방 빛 100%→45%. 붉은 벽 사진들도 어두워진다. / **세 빛**(3.0초) 1.5~3.9초: 깨진 액자(바닥), 계획표(책상), 커튼(문 왼쪽)에 18° 흰 스폿이 1.2초 간격으로 켜짐.

- 쓰는 것: GlowOn(색만 흰빛으로, 스폿으로), ActRig 빛 세기, knock.wav
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [Critical Points, It's not the yellow paint, it's what the paint represents](https://critpoints.net/2024/03/03/yellow-paint-is-fine-actually/); [Room Escape Artist, Barry Meade 팟캐스트 요약](https://roomescapeartist.com/2021/03/30/repod-barry-meade-creating-room/); [Yellow paint debate (Wikipedia)](https://en.wikipedia.org/wiki/Yellow_paint_debate)

### hint-2 기억 그림자가 손을 뻗는다

막혀서 두 번째 힌트 단계가 되면, 해당 물건 옆에 엄마의 종이 그림자(이미 있는 B 컷아웃 중 손을 뻗은 자세)가 불투명 35%로 1.2초에 걸쳐 떠올라 4초 서 있다 사라진다. 대사는 없고 바닥 그림자만 물건 쪽으로 늘어진다. '막히면 빛 → 혼잣말 → 기억 다시 보기' 규칙의 마지막 단계를 화면으로 보여 준다.

플레이어 순서: 30초 막힘: 혼잣말 힌트 → 다시 30초: 물건 옆에 엄마의 그림자가 희미하게 선다 → 그림자가 가리키는 쪽을 보면 그 물건 이름표가 뜬다

장면: **그림자**(3.0초) 현상 탱크 옆에 엄마의 검은 종이 그림자(35%)가 서서 손을 탱크 쪽으로. 바닥 그림자가 탱크까지 늘어짐.

- 쓰는 것: Memory/B1~B6 컷아웃, cutout.mat, floor_shadow.mat, MemoryScene 등장·사라짐 코드
- 새로 필요: 없음
- 비용: 중 · 1일
- 근거: [UX Magazine, Player-centric design: the UX of The Room](https://uxmag.com/articles/player-centric-design-the-ux-of-the-room); [Game Developer, Control 디렉터의 노란 페인트 반대 이유](https://www.gamedeveloper.com/design/control-resonant-director-lays-out-case-for-avoiding-excessive-yellow-paint-)

### hint-3 손때 반짝임 (패널 안)

패널 안의 '▶' 화살표와 맥박 빛을 없애고, 만질 부품에 '사람 손이 닿아 닳은 자리'를 보여 준다: 8초 막히면 그 부품 위로 가는 빛줄기가 0.6초 동안 한 번 쓸고 지나가며(반사광 스윕) 닳아 반짝이는 놋쇠·손잡이가 드러난다. 16초째 한 번 더. 화면 기호 없이 물건 자체가 말한다.

플레이어 순서: 패널을 열고 8초 아무것도 안 함 → 되감기 단추 위로 빛줄기가 한 번 스쳐 지나간다 → 단추 가장자리가 닳아 반짝인다

장면: **스윕**(2.0초) 8초째: 'R' 단추 위로 폭 화면 2%의 빛줄기가 0.6초에 대각선으로 지나간다.

- 쓰는 것: MiniPuzzles.DrawCue(그리기만 교체), SoftUI.Glow를 가늘게 늘려 스윕
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [Critical Points, It's not the yellow paint, it's what the paint represents](https://critpoints.net/2024/03/03/yellow-paint-is-fine-actually/); [The Room (Wikipedia: 렌즈·물리 무게)](https://en.wikipedia.org/wiki/The_Room_(video_game))

### hint-4 소리로 가리키기

막히면 빛보다 먼저 소리: 해야 할 물건이 6초마다 작은 제 소리를 낸다(타이머는 똑딱, 서랍은 덜컹, 종이는 바스락). 3D 위치에서 나는 소리라 고개를 돌리면 방향을 안다. 소리 글은 hud-3처럼 그 물건 위에 뜬다. 소리를 못 듣는 사람도 글로 같은 정보를 받는다(GAG: 소리만으로 중요 정보를 주지 말 것).

플레이어 순서: 30초 막힘 → 타이머에서 '똑딱' — 문 쪽에서 들린다 → 고개를 돌리면 타이머 위에 '똑딱'

장면: **똑딱**(2.5초) 타이머 위 '똑딱' 40px, 2초.

- 쓰는 것: Sfx(3D 재생), tick.wav, paper.wav, lever_lock.wav
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [Game Accessibility Guidelines 전체 목록](https://gameaccessibilityguidelines.com/full-list/); [GAG: 중요한 일시 정보는 시선 밖에 두지 않기](https://gameaccessibilityguidelines.com/avoid-placing-essential-temporary-information-outside-the-players-eye-line/); [[미확인·제목만] GamesRadar, Silent Hill 2 remake UI 전부 끄기](https://gamesradar.com/games/silent-hill/silent-hill-2-remake-lets-you-disable-all-ui-elements-for-the-most-immersive-experience-and-youll-be-told-where-to-go-by-visual-sound-and-character-cues)

### hint-5 안전등이 그쪽을 비춘다

빛 힌트를 따로 켜지 않고 방의 안전등 자체가 살짝 고개를 돌린 듯 움직인다: 막힌 지 30초면 안전등 빛의 중심이 1.5초 동안 해야 할 물건 쪽으로 15° 기울고 그 물건이 20% 밝아진다. 세계 안의 빛이 움직인 것이라 표시처럼 보이지 않는다. 막마다 다른 빛(빨강·호박·초록·새벽)에 그대로 맞는다.

플레이어 순서: 30초 막힘 → 안전등 빛이 천천히 탱크 쪽으로 기운다 → 탱크 주변이 조금 밝아진다

장면: **기욺**(3.0초) 안전등 빛 중심이 15° 기울어 현상 탱크 둘레 20% 밝아짐. 나머지는 그대로.

- 쓰는 것: ActRig 안전등 스폿(방향만 Lerp)
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [Room Escape Artist, Barry Meade 팟캐스트 요약](https://roomescapeartist.com/2021/03/30/repod-barry-meade-creating-room/); [Game Developer, Control 디렉터의 노란 페인트 반대 이유](https://www.gamedeveloper.com/design/control-resonant-director-lays-out-case-for-avoiding-excessive-yellow-paint-); [Critical Points, It's not the yellow paint, it's what the paint represents](https://critpoints.net/2024/03/03/yellow-paint-is-fine-actually/)

**조사원 추천: hint-1 방이 어두워지고 세 곳에 좁은 빛** — 선택 순간은 놓치면 시간 제한으로 지나가 버려 가장 아프다. 붉은 방에서 붉은 빛은 안 보이므로 '방은 어둡게, 선택지는 흰빛'이라는 대비 원칙(Critical Points)과 방탈출 조명 기법을 그대로 쓴다. 기존 GlowOn을 스폿·흰빛으로 바꾸는 정도다.

## 6. 살펴보기 확대 화면 (추가 발견)  (`inspect`)

> **문제(사용자 말투):** 물건을 확대하면 아래에 '우클릭: 돌아가기'가 떠. 설명 글 쓰지 말랬잖아. 그리고 확대한 종이 위로 자막·소리 글이 겹쳐서 읽던 게 가려져.

**지금 상태** — 살펴보기는 물건으로 시야가 날아가 가운데 크게 보인다. 처음 3번은 화면 아래 '우클릭: 돌아가기'가 뜨고, 목표 줄은 그대로 왼쪽 위에, 자막 띠(화면 85% 높이)와 소리 글이 물건 아래쪽을 덮는다(92 거울). (대표 캡처 `16_click_D13_timetable.png`)

- 16_click_D13_timetable: 종이는 잘 보이지만 붉은 빛이 그대로라 손글씨가 분홍 바탕에 빨강 — 읽기 힘들다. 아래 '우클릭: 돌아가기'는 규칙 위반.
- 92_click_F16_covered_mirror: 자막 띠가 거울 아래 테두리와 메모를 덮는다. 앞 장면 소리 글이 남아 있다.
- 08_click_P25: 타이머를 확대했는데 실제론 화면 높이 8%로 작다 — 확대가 확대 같지 않다.
- 목표 줄이 확대 화면에도 남아 화면 왼쪽 위 종이(23)나 사진 위에 겹친다.

**조사에서 가져온 원칙**

- The Room: 확대 = 그 물건 안으로 들어가기, 오므리면 나오기 — 따로 '나가기' 글이 없다 — [UX Magazine, Player-centric design: the UX of The Room](https://uxmag.com/articles/player-centric-design-the-ux-of-the-room)
- Gone Home: 작은 물건은 집어서 어느 쪽에서나 돌려 본다. 뒤집어서 글을 찾을 때 '작은 짜릿함' — [Zarf, Gone Home: design ruminations (다이얼 자물쇠 입력 불일치)](https://blog.zarfhome.com/2014/12/gone-home-design-ruminations)
- 잠깐 뜨는 중요한 글은 시선 근처, 고정 UI는 가장자리에 — [GAG: 중요한 일시 정보는 시선 밖에 두지 않기](https://gameaccessibilityguidelines.com/avoid-placing-essential-temporary-information-outside-the-players-eye-line/)
- Firewatch: 화면엔 점 하나와 물건 이름뿐 — 사이에 끼는 것이 없을수록 세계가 가깝다 — [Realism in games: what makes Firewatch feel personal (Game Developer)](https://gamedeveloper.com/design/realism-in-games-what-makes-firewatch-feel-personal)
- Edith Finch: 글이 물건과 같은 공간에 있어 읽기와 보기가 끊기지 않는다 — [What Remains of Edith Finch (Wikipedia: 세계 속에 뜨는 글)](https://en.wikipedia.org/wiki/What_Remains_of_Edith_Finch)

### inspect-1 안내 글 대신 가장자리 숨쉬기

'우클릭: 돌아가기'를 지운다. 대신 처음 세 번의 살펴보기에서, 3초 동안 아무것도 안 하면 화면 가장자리 비네트가 0.8초 동안 한 번 어두워졌다 돌아온다(숨 한 번) — '뒤로 물러날 수 있다'는 느낌만. 마우스를 화면 끝으로 밀면 시야가 그쪽으로 끌리다 한계(yawLimit 20°)에서 0.3초 버티고, 그 상태로 1초 더 밀면 저절로 물러난다(우클릭과 같은 결과).

플레이어 순서: 시간표를 클릭해 확대 → 3초 가만히 있으면 화면 가장자리가 한 번 숨 쉬듯 어두워진다 → 마우스를 끝까지 밀면 시야가 물러난다

장면: **숨**(2.0초) '우클릭: 돌아가기' 없음. 3초째 가장자리 비네트 0→40%→0 (0.8초).

- 쓰는 것: GameFlow.DrawVignette, InspectController yawLimit
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [UX Magazine, Player-centric design: the UX of The Room](https://uxmag.com/articles/player-centric-design-the-ux-of-the-room); [Game Accessibility Guidelines 전체 목록](https://gameaccessibilityguidelines.com/full-list/)

### inspect-2 읽을 땐 읽는 빛

종이(시간표·메모·계획표)를 살펴볼 때만 빛을 바꾼다: 0.3초 동안 화면의 막 색을 70%에서 30%로 낮추고 종이에 중립 흰빛을 더해, 손글씨가 크림 바탕에 진한 잉크로 읽히게 한다. 종이는 화면 높이 78%까지 다가가고 아래 20%는 비워 자막 자리로 남긴다. 실제 암실에서도 안전등 아래 글은 읽기 힘들어 메모는 밝은 곳에서 읽는다는 고증과도 맞다.

플레이어 순서: 시간표를 클릭 → 종이가 화면 78%로 다가오고 붉은 빛이 엷어진다 → 종이 아래로 자막이 뜬다 — 겹치지 않는다

장면: **지금**(1.5초) 지금: 분홍 바탕에 빨강 글씨. / **읽는 빛**(3.0초) 붉은 빛 30%로 엷어짐. 종이는 크림, 글씨는 진한 잉크. 종이 아래 20% 비움.

- 쓰는 것: InspectController 눈 적응 Volume(이미 +1EV), ColorAdjustments 채도
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [Game Accessibility Guidelines 전체 목록](https://gameaccessibilityguidelines.com/full-list/); [Xbox Accessibility Guideline 104 (자막·캡션) — 03에서 확인](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/104)

### inspect-3 확대하면 화면 글자를 걷는다 ★추천

살펴보기에 들어가면 0.3초 동안 목표 줄이 사라지고, 소리 글은 화면 위 가운데(위에서 6%)로 옮겨 40px, 자막 띠는 말이 있을 때만 화면 맨 아래 12%에. 물건은 화면 세로 가운데 45% 지점, 높이 60~75%를 차지하도록 시야각을 물건 크기에 맞춰 자동 조정(작은 타이머도 크게). '우클릭: 돌아가기'는 지운다. 물건과 글자가 한 화면에서 서로 자리를 나눠 쓰고 겹치지 않는다.

플레이어 순서: 거울을 클릭: 목표 줄이 사라지고 거울이 화면 70%로 → 말이 나오면 거울 아래 빈 자리에 자막 → 소리 글은 위쪽 가운데

장면: **지금**(1.5초) 지금: 자막 띠가 거울 아래 테두리와 메모를 덮고, 앞 장면 소리 글이 남아 있다. / **걷음**(3.0초) 목표 줄 없음. 거울은 위로 올라 화면 70%, 아래 15%는 빈 벽. 자막은 그 빈 자리에, 소리 글은 위 가운데 40px.

- 쓰는 것: InspectController(inspectFov 자동), GameFlow.OnGUI monoY·캡션 y
- 새로 필요: 없음
- 비용: 하~중 · 1일
- 근거: [GAG: 중요한 일시 정보는 시선 밖에 두지 않기](https://gameaccessibilityguidelines.com/avoid-placing-essential-temporary-information-outside-the-players-eye-line/); [Realism in games: what makes Firewatch feel personal (Game Developer)](https://gamedeveloper.com/design/realism-in-games-what-makes-firewatch-feel-personal); [UX Magazine, Player-centric design: the UX of The Room](https://uxmag.com/articles/player-centric-design-the-ux-of-the-room)

### inspect-4 손으로 돌려 보기

작은 물건(사진, 카세트, 필름 조각, 열쇠)은 살펴볼 때 마우스를 누른 채 끌면 손에 든 듯 최대 160°까지 돌아간다(물리 관성 0.2초). 뒷면에만 있는 글(사진 뒤 날짜, 카세트 옆 라벨)이 힌트가 된다 — Gone Home에서 비평가가 말한 '뒤집어 찾는 짜릿함'. 돌릴 수 있다는 건 처음 집었을 때 물건이 저절로 15° 흔들리며 보여 준다.

플레이어 순서: 문 밑 사진을 집는다 → 사진이 저절로 살짝 흔들린다 → 끌어서 뒤집으면 뒷면에 연필 날짜

장면: **앞**(1.5초) 사진 앞면, 처음 집을 때 15° 흔들림. / **뒤**(2.5초) 끌어서 뒤집음: 뒷면에 연필 '21. 5. 7'.

- 쓰는 것: Pickable·InspectController, photo_mother 텍스처(뒷면 1장 추가)
- 새로 필요: 사진 뒷면 텍스처 1장
- 비용: 중 · 1~1.5일
- 근거: [Zarf, Gone Home: design ruminations (다이얼 자물쇠 입력 불일치)](https://blog.zarfhome.com/2014/12/gone-home-design-ruminations); [The Room (Wikipedia: 렌즈·물리 무게)](https://en.wikipedia.org/wiki/The_Room_(video_game)); [Fullbright, Gone Home's input system (입력 상황별 일시정지)](https://fullbright.company/2013/02/15/gone-homes-input-system/)

### inspect-5 초점 당기기로 들어가기

살펴보기 진입을 사진기 초점 당김으로 바꾼다: 시야가 날아가는 0.5초 동안 배경에 얕은 심도(조리개 f/2 느낌)를 걸어 물건만 선명하고 뒤는 흐리게, 도착하면 배경 흐림 60%로 유지. 나올 땐 초점이 다시 방 전체로 풀린다. 초점 괄호(지금 조준 표시)와 같은 '카메라' 문법이라 일관되고, 물건이 작아도 눈이 바로 간다.

플레이어 순서: 타이머를 클릭 → 날아가는 동안 배경이 흐려지고 타이머만 선명 → 나오면 방 전체 초점이 돌아온다

장면: **초점**(2.5초) 타이머만 선명, 문·벽은 흐림 60%. 타이머는 화면 높이 30%까지 다가감.

- 쓰는 것: HDRP DepthOfField(Volume), InspectController 글라이드
- 새로 필요: 없음
- 비용: 하 · 0.5일
- 근거: [UX Magazine, Player-centric design: the UX of The Room](https://uxmag.com/articles/player-centric-design-the-ux-of-the-room); [Realism in games: what makes Firewatch feel personal (Game Developer)](https://gamedeveloper.com/design/realism-in-games-what-makes-firewatch-feel-personal)

**조사원 추천: inspect-3 확대하면 화면 글자를 걷는다** — '설명 글 금지' 위반과 '읽던 게 가려짐'을 같이 고친다. 물건과 글자가 자리를 나눠 쓰게 하는 배치 규칙이라 모든 살펴보기에 한 번에 적용된다. 종이는 inspect-2(읽는 빛)를 더하면 1막 붉은 빛 문제까지 풀린다.

## 추가로 찾은 '사용자가 지적할 만한 것' (그룹으로 만들지 않은 것)

- 살펴보기 화면의 '우클릭: 돌아가기', 퍼즐 패널의 '우클릭: 그만두기'(DrawSteps, 지금은 호출 안 됨), 설정의 '밝기: ... 올리세요' — 남은 설명 글 3곳(InspectController.cs 433줄, GameMenu.cs DrawSettings).
- 소리 캡션이 소리가 아니라 행동 설명이다: '[문 위 사용 중 등에 빨간 불이 켜진다]', '[탱크 뚜껑을 돌려 연다. 황동 열쇠가 들어 있다]', '[검은 천이 흘러내린다 ...]'. 화면에 보이는 걸 다시 적고, 다음 장면까지 남는다(94).
- 막 전환 날짜 카드(69·90): 굵은 기본 글꼴 숫자가 천장 모서리·빈 벽 같은 아무 데나 향한 카메라 위에 뜬다. 05_전환연출의 '테스트 스트립 날짜 카드'가 아직 안 들어갔다.
- 증거판 2(83): 카드 사진 속 얼굴이 흐린 모자이크 스톡 사진처럼 보이고, '기록 3' 입력칸 모양 상자·빈칸 검은 사각 선이 사각 테두리 규칙과 부딪친다.
- 금고 다이얼(96): 3D 금고 옆에 같은 금고 그림이 한 번 더 — 같은 물건이 두 번 보인다.
- 01_shot_title 캡처가 완전히 검정(방 렌더 전 찍힘)이라 자동 캡처로는 타이틀을 검토할 수 없다 — 캡처 타이밍을 TitleShots 첫 프레임 뒤로.
- 타이틀 메뉴·일시정지·설정이 마우스만 받는다(키보드·패드로 줄을 못 고름). 설정 슬라이더 손잡이는 기본 GUI라 1440p에서 작다.
- 이름표 '현상 트레이 ①'처럼 원문자가 27px에서 뭉개진다(40). 36px 이상이거나 '현상 트레이 1'로.
- 목표 줄 그림자 판이 벽 종이 위에 겹치면(23) 종이 글과 목표 글이 섞여 보인다 — 밝은 배경에서 판 불투명도를 올리는 적응형 판(03 5.4) 필요.

그중 가장 중요한 두 가지(선택 순간 빛, 살펴보기 화면)는 위 5·6번 그룹으로 변형을 만들었다.

## 출처
### 이번에 직접 열어 내용을 확인한 곳

- [Max Pears, Setting the tone: main menus are the game (Game Developer)](https://gamedeveloper.com/design/setting-the-tone-main-menus-are-the-game)
- [How to create immersive game intros (Game Developer)](https://www.gamedeveloper.com/design/how-to-create-immersive-game-intros)
- [Developers provide their spoiler-free take on Inside (Game Developer, James Cox)](https://gamedeveloper.com/design/developers-provide-their-spoiler-free-take-on-i-inside-i-)
- [Kotaku, PS4 Firewatch theme (시계 따라 바뀌는 메뉴 배경)](https://kotaku.com/playstation-4s-firewatch-theme-is-my-window-to-a-better-1844654431)
- [Spectre Collie, One thing I like about Firewatch (검은 제목 카드)](https://spectrecollie.com/2018/05/20/one-thing-i-like-about-firewatch/)
- [Realism in games: what makes Firewatch feel personal (Game Developer)](https://gamedeveloper.com/design/realism-in-games-what-makes-firewatch-feel-personal)
- [Game Accessibility Guidelines 전체 목록](https://gameaccessibilityguidelines.com/full-list/)
- [GAG: 중요한 일시 정보는 시선 밖에 두지 않기](https://gameaccessibilityguidelines.com/avoid-placing-essential-temporary-information-outside-the-players-eye-line/)
- [Xbox Accessibility Guideline 112 (UI 이동)](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/112)
- [Pentiment 공식 페이지 (접근성: 쉬운 글꼴·글자 크기·고대비)](https://pentiment.obsidian.net/)
- [What Remains of Edith Finch (Wikipedia: 세계 속에 뜨는 글)](https://en.wikipedia.org/wiki/What_Remains_of_Edith_Finch)
- [itch.io, Why Tacoma's UI is secretly brilliant](https://itch.io/blog/7433/why-tacomas-ui-is-secretly-brilliant.amp)
- [UX Magazine, Player-centric design: the UX of The Room](https://uxmag.com/articles/player-centric-design-the-ux-of-the-room)
- [Pratt IXD, Design critique: The Room](https://ixd.prattsi.org/2019/09/design-critique-the-room-android-app)
- [Pocket Gamer, Behind the touchscreen: The Room](https://www.pocketgamer.com/the-room/behind-the-touchscreen-the-room/)
- [The Room (Wikipedia: 렌즈·물리 무게)](https://en.wikipedia.org/wiki/The_Room_(video_game))
- [Room Escape Artist, Barry Meade 팟캐스트 요약](https://roomescapeartist.com/2021/03/30/repod-barry-meade-creating-room/)
- [Zarf, Gone Home: design ruminations (다이얼 자물쇠 입력 불일치)](https://blog.zarfhome.com/2014/12/gone-home-design-ruminations)
- [Fullbright, Gone Home's input system (입력 상황별 일시정지)](https://fullbright.company/2013/02/15/gone-homes-input-system/)
- [Game Developer, Alan Wake II Mind Place (세상은 계속 흐른다)](https://www.gamedeveloper.com/design/true-detective-meets-hearthstone-the-unlikely-inspirations-behind-alan-wake-ii-s-metaphyiscal-mind-place)
- [Game Developer, Fog of woe: Silent Hill 2 remake 몰입](https://gamedeveloper.com/design/fog-of-woe-what-the-silent-hill-2-remake-gets-right-about-immersing-players-in-its-world)
- [Wayline, Designing immersive pause menus](https://www.wayline.io/blog/designing-immersive-pause-menus)
- [Yellow paint debate (Wikipedia)](https://en.wikipedia.org/wiki/Yellow_paint_debate)
- [Game Developer, Control 디렉터의 노란 페인트 반대 이유](https://www.gamedeveloper.com/design/control-resonant-director-lays-out-case-for-avoiding-excessive-yellow-paint-)
- [Critical Points, It's not the yellow paint, it's what the paint represents](https://critpoints.net/2024/03/03/yellow-paint-is-fine-actually/)
- [Game Developer, Lucas Pope와 Obra Dinn 설계 문제](https://gamedeveloper.com/design/for-lucas-pope-i-return-of-the-obra-dinn-i-was-a-bunch-of-appealing-design-problems)
- [Intertitle (Wikipedia: 제목 카드·시간과 장소 표기)](https://en.wikipedia.org/wiki/Intertitle)
- [Interface In Game (게임 UI 아카이브, 406개 게임)](https://interfaceingame.com/games/)
- [[미확인·제목만] GamesRadar, Silent Hill 2 remake UI 전부 끄기](https://gamesradar.com/games/silent-hill/silent-hill-2-remake-lets-you-disable-all-ui-elements-for-the-most-immersive-experience-and-youll-be-told-where-to-go-by-visual-sound-and-character-cues)

### 03 조사에서 이미 확인한 것을 다시 인용

- [Xbox Accessibility Guideline 104 (자막·캡션) — 03에서 확인](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/104)
- [Ian Hamilton, How to do subtitles well (Game Developer) — 03에서 확인](https://www.gamedeveloper.com/audio/how-to-do-subtitles-well-basics-and-good-practices)

### 열지 못했거나 내용이 없던 곳 [미확인]

- https://medium.com/the-virtual-diary/subject-1-firewatch-e9694b8ac34c — 403 차단
- https://www.gameuidatabase.com/ — 403 차단
- https://gamesradar.com/the-hidden-value-of-video-game-main-menus-and-the-design-secrets-that-compel-you-to-hit-play — 본문 잘림
- https://gamesradar.com/deathloop-and-dishonored-developers-reveal-the-effort-they-go-to-guide-players-without-using-that-immersion-breaking-yellow-paint — 본문 잘림
- https://gamesradar.com/games/silent-hill/silent-hill-2-remake-lets-you-disable-all-ui-elements-...  — 본문 잘림(제목만)
- https://pcgamer.com/how-pentiments-hand-crafted-fonts-give-pen-and-ink-a-voice — 본문 잘림
- https://www.pcgamer.com/the-making-of-what-remains-of-edith-finch — 본문 잘림
- https://forums.tigsource.com/index.php?topic=40832.0 (Obra Dinn 개발 일지) — 403 차단
- https://interfaceingame.com/games/signalis/ — 404
- https://www.vice.com/en/article/signalis-game-rose-engine-interview — 열림, 그러나 UI 내용 없음(인벤토리 6칸 이야기만)

### 항목별 출처 수 (이번에 연 원문 기준)

- 타이틀 화면: 8곳
- 게임 중 화면 글자(목표·이름표·자막·소리): 9곳
- 퍼즐 패널을 띄우는 방식: 6곳
- 일시정지·설정과 들고 있는 물건: 11곳
- 빛 힌트와 선택 순간 표시 (추가 발견): 9곳
- 살펴보기 확대 화면 (추가 발견): 9곳
