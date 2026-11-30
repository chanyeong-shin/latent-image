# 3판 시안 조사 — 공통 규칙 (화면 글 · 가까이 보기 · 막혔을 때 · 틀렸을 때)

2026-11-29. 맡은 단계: l-01, l-02, l-03, l-04. 검색 18번. 검색 결과에서 확인한 것만 적었고, 확인하지 못한 것은 "확인 못 함"이라고 적었다.

## l-01 화면에 뜨는 다섯 가지 글의 모양

| 찾은 사례 | 확인한 내용 | 출처 |
| --- | --- | --- |
| Xbox 접근성 지침 104(자막) | 자막에는 말하는 사람을 표시해야 한다. 화면 밖 소리는 방향 표시를 권한다 | https://devdocs.xbox.com/gaming/accessibility/xbox-accessibility-guidelines/104 |
| The Last of Us Part II 자막 설정 | 말하는 사람 이름, 사람마다 다른 이름 색, 말하는 쪽을 가리키는 화살표, 자막 배경(끔·기본·어둡게)을 따로 켜고 끈다 | https://www.playstation.com/en-us/games/the-last-of-us-part-ii/accessibility/ |
| Hellblade: Senua's Sacrifice | 화면 표시(HUD)가 없고 머릿속 목소리가 그 역할을 한다. 제작진은 목소리를 "우리의 HUD"라고 불렀다. 자막은 켜고 끄는 것과 크기 조절만 확인됨 | https://www.gamesradar.com/its-ingrained-in-humanity-to-be-scared-how-games-are-challenging-the-taboos-of-disability-and-mental-health/3 , https://www.familygamingdatabase.com/accessibility/Hellblade+Senuas+Sacrifice |
| What Remains of Edith Finch | 이야기 글을 자막 띠가 아니라 방 안의 자리에 놓는다. 이 글이 길 안내 역할도 한다 | https://www.pcgamer.com/the-making-of-what-remains-of-edith-finch |
| 자막 색 권고(BBC 기준 인용) | 자막 글자색은 흰색·노랑·청록·초록 순으로 권한다. 색 하나로만 구분하지 않는다 | https://www.gamedeveloper.com/audio/deaf-accessibility-in-video-games |

- 확인 못 함: Hellblade가 머릿속 목소리 자막을 화면 어느 자리에 어떤 모양으로 띄우는지, Disco Elysium이 생각과 말을 색·글씨체로 나누는지(검색 결과에 근거 없음), 속마음 자막을 기울임으로 쓰는 공식 지침.
- 이 게임에 주는 교훈: **글 종류를 색 하나로 나누지 말고 이름·자리·굵기·글씨체를 겹쳐 쓴다.** 아버지 목소리는 Hellblade와 반대로 "누구 말인지 확실히 다르게" 보여야 엔딩에서 가짜였음을 알 수 있다.

## l-02 물건을 가까이 볼 때와 종이를 읽을 때

| 찾은 사례 | 확인한 내용 | 출처 |
| --- | --- | --- |
| Inside | 버튼 안내를 포함해 조작 설명이 전혀 없다. 조작이 이동·점프·잡기뿐이라 8분 안에 다 배운다 | https://www.gamedeveloper.com/design/inside-teaching-through-level-design , https://www.mobygames.com/game/79643 |
| Limbo | 완성판에 안내 글을 두지 않는 것이 설계 목표였다. 새 규칙을 가르칠 때는 다시 해 보기 쉽게, 방해되는 것은 치운다 | https://en.wikipedia.org/wiki/Limbo_(video_game) , https://www.gamedeveloper.com/design/design-bits-analysis-limbo-s-level-design---mostly-perfect |
| Gone Home | 물건 살펴보기를 걷기와 같은 상태에 두었다. 물건을 '도로 내려놓기'가 가장 어려운 설계 문제였다 | https://www.gamedeveloper.com/design/gone-home-a-non-violent-immersive-sim- |
| Sea of Thieves | 방 안 물건의 글을 또렷한 글씨로 화면 한자리에 다시 보여 주는 설정이 있다 | https://support.seaofthieves.com/articles/24134290814994-Custom-Text-Overlay |
| 80 Days, Sunless Sea | 읽는 화면은 줄 간격과 여백을 넓히고, 읽는 자리를 가운데에 둔다 | https://www.gamedeveloper.com/design/how-to-remove-the-frustration-of-reading-in-games |

- 확인 못 함: Resident Evil 7의 문서 읽기 화면이 돌아가는 법을 어떻게 알리는지.
- 이 게임에 주는 교훈: **돌아가는 방법을 하나로 정해 가르치지 말고, 가르칠 필요가 없게 만든다**(아무 입력·바깥 누르기·손 떼기·다 읽으면 저절로). 손글씨는 또렷한 글로 다시 보여 줄 길을 둔다.

## l-03 막혔을 때 도와주는 방법

| 찾은 사례 | 확인한 내용 | 출처 |
| --- | --- | --- |
| Adventure Game Designer Handbook | 막힘은 시간이나 행동으로 알아채고, 흐릿한 귀띔에서 또렷한 안내까지 3~5단으로 준다 | https://brycecovert.github.io/adventure-game-designer-handbook/docs/faq.html |
| UHS식 힌트 | 처음엔 흐릿하게 주어 스스로 깨닫는 순간을 남기고, 필요하면 점점 또렷하게 | https://www.gamedeveloper.com/design/how-and-why-to-write-low-spoiler-hints-for-adventure-games- |
| The Room | 일정 시간 풀지 못하면 힌트가 열린다. 약한 힌트 다음에 센 힌트. 쓸지는 플레이어가 정한다 | https://uxmag.com/articles/player-centric-design-the-ux-of-the-room , https://www.pocketgamer.com/the-room-old-sins/how-the-room-old-sins-makes-you-wait-in-the-best-possible-way/ |
| Outer Wilds | 아는 것이 유일한 진행 수단이다. 기록장은 일부러 흐릿하다. 단점은 힌트가 적어 진행이 느려질 수 있다는 것 | https://www.gamedeveloper.com/design/outer-wilds-critical-analysis |
| 힌트의 일관성 | 플레이어는 첫 힌트에서 힌트 방식을 배우므로 끝까지 같은 방식이어야 한다 | https://www.adventuregamestudio.co.uk/forums/index.php?msg=486631 |

- 확인 못 함: 한 게임 안에서 "할 일 힌트는 주고 안전 힌트는 안 주는" 식으로 힌트를 둘로 나눈 사례. The Room의 마지막 힌트가 답을 그대로 알려 주는지는 출처끼리 말이 다르다.
- 이 게임에 주는 교훈: **할 일 힌트는 흔한 사다리(빛 → 글)로, 안전 수칙은 Outer Wilds처럼 '아는 것이 열쇠'로 둔다.** 두 가지를 섞지 않아야 플레이어가 "이 게임은 안전을 알려 주지 않는다"를 배운다.

## l-04 틀렸을 때 '틀렸습니다' 대신 무엇이 일어나나

| 찾은 사례 | 확인한 내용 | 출처 |
| --- | --- | --- |
| Papers, Please | 실수하면 벌금으로 급여가 깎이고, 그 결과 가족이 아프다. 제작자는 "판단하지 않는 모호한 태도"를 의도했다 | https://www.gamedeveloper.com/design/designing-the-bleak-genius-of-i-papers-please-i- , https://www.newstatesman.com/science-tech/2013/09/papers-please-why-make-computer-game-about-border-control |
| Amnesia: The Dark Descent | 정신 수치는 일부러 모호하게 만들었다. 화면과 소리가 변하지만 실제로 죽는 조건은 없었고, 그것을 숨긴 편이 더 잘 통했다 | https://www.gamedeveloper.com/design/game-design-deep-dive-i-amnesia-i-s-sanity-meter- |
| 실패 반응 설계 글 | 실패를 글 대신 세계의 반응으로 준다(잘못하면 스테이지에 불이 난다, 나무를 흔들면 벌집이 떨어진다) | https://medium.com/hcil-at-umd/designing-feedback-failure-in-videogames-55b99d5b1ad1 |
| 실제 암실: 인화 실패 | 빛이 새면 인화지 전체가 뿌옇게 어두워진다. 정지를 건너뛰거나 정착이 덜 된 채 불을 켜면 누렇거나 보랏빛 얼룩이 생긴다. 오래된 약은 갈색 얼룩 | https://www.firstcall-photographic.co.uk/userfiles/file/faults_on_black_and_white_prints.pdf , https://en.wikipedia.org/wiki/Fogging_(photography) , https://www.photrio.com/forum/threads/problem-with-stains-appearing-on-my-prints.166899/ |
| 실제 필름: 구멍 찢김 | 되감기 단추를 누르지 않고 억지로 감으면 필름 구멍이 찢어진다 | https://evidentscientific.com/en/microscope-resource/knowledge-hub/photomicrography/bwprocessingerrors |
| 실제 암실 안전 | 쓰지 않는 약 트레이는 덮어 증기를 줄인다. 환기를 한다 | https://www.uvm.edu/d10-files/documents/2025-12/Darkroom_Guidance-Document_Nov2025.pdf |

- 확인 못 함: 정지액을 진하게 탔을 때 냄새가 얼마나 심해지는지(검색 결과에 직접 근거 없음. 계획서의 약품 조사에 기댄다). Papers, Please의 경고장 인쇄기에 대한 제작자 설명.
- 이 게임에 주는 교훈: **실수의 대가는 바로(소리·몸), 조금 뒤(취함), 맨 마지막(사진의 흠)의 세 겹으로 돌려준다.** 정확히 무엇을 틀렸는지는 알려 주지 않는 편이 공포에 맞다.
- 사실 확인에서 나온 문제: 정착까지 끝난 사진은 불을 켜도 타지 않는다. "다 마르기 전에 큰 불을 켜면 탄다"는 실제와 다르다(보고의 모순 항목 참고).
