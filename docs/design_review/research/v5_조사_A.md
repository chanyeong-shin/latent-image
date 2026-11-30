# 3판 시안 조사 A: 타이틀 · 설정 · 프롤로그(2층의 싸움) · 셔터와 엄마 목소리 · 계단과 철문 (2026-11-29)

시안을 쓰기 전에 찾은 것만 적었다. 검색 18번, 글 읽기 3번(그중 1번은 본문을 못 읽음). 확인하지 못한 것은 "확인 못 함"으로 적었다.
시안은 `scratchpad/v4/r5_A.json`(단계 a-01 ~ a-05, 시안 26개)에 있다.

## a-01 타이틀

| 찾은 것 | 출처 |
| --- | --- |
| 메뉴는 대개 "배경 그림 + 고르는 표시 + 몇 줄"뿐이라 죽어 있다. 메뉴를 게임의 첫 장으로 다루라는 글. Dragon Age: Inquisition은 '새 게임'을 고르면 메뉴 뒤의 건물이 터진다 | [Game Developer: Setting the Tone — Main Menus are the Game](https://gamedeveloper.com/design/setting-the-tone-main-menus-are-the-game) |
| 엔진에서 실제 레벨을 메뉴 뒤에 그대로 띄우는 방법이 교재에 실려 있다 | [Torque 3D Cookbook](https://packtpub.com/en-nz/product/torque-3d-game-development-cookbook-9781849693547/chapter/graphical-user-interface-3/section/displaying-a-level-at-the-main-menu-ch03lvl1sec43) |
| 진행에 따라 타이틀 배경이 달라지는 게임 목록(Portal, Red Dead Redemption, SOMA 등) | [Giant Bomb: Evolving Title Screen](https://giantbomb.com/wiki/Concepts/Evolving_Title_Screen) |
| The Last of Us의 타이틀이 실제 장면을 그대로 쓰는지 | 확인 못 함 |

교훈: 뒤 그림을 따로 그리지 말고 실제 방을 그대로 띄운다. 엔딩 뒤에 달라질 것(건조줄의 사진, 열린 문)이 처음부터 구도 안에 있어야 한다(뒤 문장은 조사 결과가 아니라 이 시안의 판단).

## a-02 설정

| 찾은 것 | 출처 |
| --- | --- |
| 밝기는 바탕화면과 비교하지 말고 게임이 주는 기준 그림으로, 실제 방 조명에서, 대표적인 어두운 장면으로 확인하라는 안내 | [iTechGuides](https://www.itechguides.com/how-to-set-up-dark-games-for-clearer-shadows-and-more-comfortable-play) |
| "겨우 보일 때까지"를 그대로 따르면 너무 어둡다는 사용자 글. 한 칸 더 밝게 잡는다는 글도 있음 | [NeoGAF](https://www.neogaf.com/threads/recommended-gamma-settings-usually-too-dark.961495/), [PC Gamer 포럼](https://forums.pcgamer.com/threads/when-a-game-asks-you-to-adjust-your-brightness-what-do-you-do.128858) |
| 음량은 음악·목소리·효과음을 따로 줄일 수 있게 하라는 지침 | [Xbox Accessibility Guidelines 105](https://devdocs.xbox.com/gaming/accessibility/xbox-accessibility-guidelines/105) |
| 멈춤 화면을 반투명 겹으로 띄워 게임이 뒤에 보이게 하는 것이 엔진 기본 예제 | [Unreal: Creating a Pause Menu](https://docs.unrealengine.com/4.26/ko/InteractiveExperiences/UMG/HowTo/CreatePauseMenu) |
| 음량 손잡이를 움직일 때 견본 소리를 들려주는 것이 좋다는 근거 | 확인 못 함(직접 다룬 글을 못 찾음) |
| 밝기 설정의 공식 접근성 기준 | 확인 못 함 |

교훈: 밝기 기준 장면은 게임에서 실제로 가장 어두운 장면이어야 하고, 가장 오래 보는 장면(붉은 방)으로 한 번 더 보게 하면 "너무 어둡다"를 막는다.

## a-03 프롤로그: 2층의 싸움

| 찾은 것 | 출처 |
| --- | --- |
| 보이지 않고 목소리만 들리는 인물(아쿠스메트르)은 어디에나 있고 다 알고 다 할 수 있는 것처럼 느껴진다. 모습이 드러나면 그 힘을 잃는다(오즈의 마법사). 공포 영화가 즐겨 쓴다 | [USC Scalar: acousmêtre](https://scalar.usc.edu/works/audiovisualities/acousmtre), [Chion, The Voice in Cinema(발췌)](https://blogs.princeton.edu/voicecourse/wp-content/uploads/sites/662/2019/02/Chion-The-Voice-in-Cinema.pdf) |
| 검은 화면에 소리부터 들려주는 첫 장면: Whiplash는 검은 화면 5초 동안 북소리가 먼저 나와 주제를 알린다. Black Swan도 검은 화면에 음악부터 | [Whiplash 분석(학습 자료)](https://de.slideshare.net/SolaMedia/opening-film-textual-analysis-point-2), [Black Swan 분석(학습 자료)](https://www.slideshare.net/slideshow/black-swan-opening-analysis-69922922/69922922) |
| Florence는 싸움을 대사 없이 보여 준다. 말풍선 조각이 둥글다가 뾰족해지고 붉어진다. 처음에는 조각을 맞추는 퍼즐 하나로 하려다 "싸우는 느낌이 안 난다"고 버렸다 | [Milanote: Ken Wong](https://www.milanote.com/the-work/lead-designer-of-monument-valley-deconstructs-his-latest-game-florence), [GamesBeat](https://gamesbeat.com/florence-uses-clever-interactions-to-create-a-relatable-mobile-game-about-romance/) |
| Among the Sleep: 낮은 카메라(아이 눈높이)가 이야기·그림·조작 전부의 중심이라고 개발자가 말함. 3인칭도 해 봤지만 1인칭의 좁은 시야가 공포에 맞았다고 함 | [GameSpot 인터뷰](https://gamespot.com/articles/among-the-sleep-a-new-perspective-on-horror/1100-6407775/), [GamingBolt 인터뷰](https://gamingbolt.com/among-the-sleep-developer-interview-get-your-diapers-ready) |
| Peanuts는 어른을 그리지 않는다. 작가는 "어른은 이 세계에 필요 없고 불편할 뿐"이라고 했고, 화면 밖 목소리는 어색해서 그만뒀다 | [Mental Floss](https://mentalfloss.com/article/598218/peanuts-comic-strip-no-adults) |
| 기제사는 기일에 지내고 요즘은 저녁에 많이 지낸다. 사진이 있으면 지방 대신 사진을 모시기도 한다. 상은 보통 다섯 줄(잔 / 밥·국 / 적·전 / 나물 / 과일) | [기제사 정리](https://goodinfo.leedolife.com/%EA%B8%B0%EC%A0%9C%EC%82%AC-%EC%99%84%EB%B2%BD%ED%9E%88-%EC%A7%80%ED%82%A4%EB%8A%94-%EB%B2%95-%EB%9C%BB%C2%B7%EB%82%A0%EC%A7%9C%C2%B7%EC%8B%9C%EA%B0%84%C2%B7%EC%83%81%EC%B0%A8%EB%A6%BC%C2%B7%EC%88%9C/), [다음 카페 글](https://m.cafe.daum.net/okholee/N88Y/12) |
| 향합은 향로 옆에 둔다 | [한국민족문화대백과: 향합](https://encykorea.aks.ac.kr/Article/E0063001) |
| 향로와 촛대를 상의 어디에 놓는지, 5주기만의 예법 | 확인 못 함 |
| 문 밑 그림자로 문 뒤의 사람을 느끼게 하는 방법을 직접 다룬 글 | 확인 못 함(빛과 그림자를 골라 쓰는 것이 공포의 기본이라는 일반론만: [ASC](https://theasc.com/articles/terror-through-lighting)) |
| Among the Sleep 프롤로그에 부모가 싸우는 소리가 있는지 | 확인 못 함(공략 글에는 없음) |

교훈: 아버지는 끝까지 얼굴 없이 목소리(와 그림자)로만 둔다. 그래야 뒤의 환청이 힘을 갖고, 희망 엔딩에서 문을 열고 모습을 드러낸 아버지가 '그 목소리'보다 작아 보인다. 싸움은 말의 내용보다 모양(끊긴 문장, 꺼지는 불, 닫히는 문)으로 남긴다.

## a-04 셔터 소리와 엄마 목소리

| 찾은 것 | 출처 |
| --- | --- |
| 첫 장면과 끝 장면을 거의 같은 그림으로 맞춘 영화가 많다(Gone Girl, Saving Private Ryan, Forrest Gump 등) | [StudioBinder](https://www.studiobinder.com/blog/how-to-create-striking-first-and-final-frames-in-your-films/) |
| 되풀이되는 소리(소리 모티프)는 극적인 순간의 앞머리로 쓰인다는 정의 | [학습 자료](https://www.slideshare.net/slideshow/sound-handout/14648512) |
| 같은 효과음(셔터 등)으로 처음과 끝을 맞춘 구체적인 사례 | 확인 못 함 |

교훈: 처음의 찰칵을 그림(엄마 그림자)과 묶어 뜻을 분명히 해 두어야 엔딩의 찰칵이 짝으로 들린다.

## a-05 계단과 철문

| 찾은 것 | 출처 |
| --- | --- |
| 숨을 참고 내쉬는 길이와 세기만으로 움직임을 1인칭으로 느끼게 할 수 있다 | [SoundInGames: Breath](https://soundingames.dei.uc.pt/index.php/Breath) |
| The Last of Us Part II는 입 모양·부상·숨기·두려움·지침에 따라 숨소리를 따로 만들어 섞는다 | [Engadget](https://www.engadget.com/the-last-of-us-part-ii-sound-breakdown-175847688.html) |
| 벽에 막힌 소리는 소리 나는 곳과 듣는 곳 사이를 재서 막혀 있으면 음량을 줄이고 높은 소리를 깎는다(저역 필터). 재질마다 막는 정도를 따로 정한다 | [CRYENGINE 문서](https://www.cryengine.com/docs/static/engines/cryengine-3/categories/1114113/pages/18384659), [Audiokinetic](https://audiokinetic.com/a-wwise-approach-to-spatial-audio-part-2-diffraction) |
| Silent Hill 2의 끝없는 계단을 평론가는 "역사와 기억 속으로 내려가는 것"으로 읽는다(개발자 말은 아님) | [Kill Screen: Basement's Basement](https://www.killscreen.com/basements-basement/) |

교훈: 망설임은 글("...")보다 숨소리와 걸음의 멈춤으로, 2층과의 거리는 먹먹해지는 라디오로 들려준다. 문을 닫을 때 그 라디오가 끊기면 '아버지와 끊겼다'가 소리로 전해진다.

## 시안을 쓰며 발견한 모순(사용자 확인 필요)

1. 프롤로그의 끝과 계단 장면이 겹친다. 계획서는 프롤로그가 "문 닫히는 소리, 계단을 내려가는 발소리"로 끝난다고 했는데, 그 뒤에 찰칵 장면이 있고 다시 계단을 내려간다. 시안은 프롤로그를 문 소리에서 끝내고 계단은 a-05에서 처음 내려가는 것으로 썼다.
2. 첫 찰칵은 누구의 셔터인가. 고른 시안은 "엄마가 나를 찍던 소리"(엄마와 어린 도윤 그림자)인데, 새 이야기의 중심 사진은 "그날 도윤이 엄마를 찍은 한 컷"이다.
3. 아버지 목소리. 계획서는 "아버지의 소리는 취했을 때만 들린다"고 했는데 프롤로그에서는 맑은 상태로 진짜 목소리를 듣는다. 시안은 프롤로그의 말을 이름표 붙은 보통 자막으로, 환청은 이름 없는 가장자리 글로 나눴다.
4. 싸움인데 도윤의 대사를 쓸 글 종류가 없다. 시안 4에서만 도윤이 한마디 한다.


## 덧붙임 (2026-11-29, 사용자 보완안과 인터뷰 뒤)

위 모순 1~4는 풀렸다. 프롤로그 대사는 사용자 보완안(세 마디 + 계단 혼잣말 두 줄, 도윤은 대답하지 않음)으로 바뀌었고, 첫 찰칵은 시나리오 13장대로 '그날 도윤이 ①번 컷(우산 들고 웃는 엄마)을 찍은 셔터'로 정해졌다. a-04의 엄마 말은 '찍히는 사람이 그때 한 말'로 시안마다 다르게 넣었다. 예전 대사 '들어오면 문부터 닫아야 돼.'는 a-04에서 빠졌으므로 문 닫기 단계에서 다뤄야 한다.
