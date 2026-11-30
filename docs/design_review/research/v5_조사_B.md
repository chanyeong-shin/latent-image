# 3판 시안 조사 — 구간 B: 「0. 문을 닫는다」 (2026-11-29)

맡은 단계: b-01 문 닫기, b-02 잠금과 '사용 중' 불, b-03 안전등, b-04 환풍기가 멈춘다, b-05 순서를 틀렸을 때.
검색 18번. 아래는 검색에서 실제로 확인한 내용만 적었다. 확인하지 못한 것은 "확인 못 함"으로 적었다.
결과 시안: 작업 폴더 `r5_B.json` → 시안 페이지 `docs/design_review/v5/index.html`.

## b-01 문을 닫는다 (쾅, 그리고 완전한 어둠)

| 찾은 것 | 출처 |
| --- | --- |
| Left 4 Dead는 화면 안내 글이 거의 없어서 빛과 환경 단서가 길 안내의 중심이다. "사람은 빛을 찾아간다"는 성질을 써서 밝은 곳으로 플레이어를 이끈다 | Valve 개발자 위키 「Left 4 Dead Design Theory」 https://developer.valvesoftware.com/wiki/Left_4_Dead_Design_Theory / World of Level Design https://www.worldofleveldesign.com/categories/left4dead2_mapping/l4d2-visual-gameplay-reference-guide-campaign-design.php |
| 게임 소리 도구(Wwise)는 벽·문 너머의 소리를 음량과 저음만 남기는 필터(low-pass)로 표현한다. 가림 정도에 따라 곡선으로 바뀐다 | Audiokinetic 「Placing Sounds In 3D Spaces — Obstruction/Occlusion」 https://www.audiokinetic.com/learn/videos/HvxggNbbI9E |
| Firewatch의 소리 담당 Chris Remo는 처음 만든 소리가 "너무 게임 같고 과해서" 덜어 냈다고 했다. 조용한 화면을 소리가 가리지 않게 했다 | Designing Sound 인터뷰 https://designingsound.org/2017/07/19/firewatch-solitude-and-companionship-through-minimalism-an-interview-with-chris-remo/ |
| 뇌는 소리의 크기보다 변화에 반응한다. 냉장고 소리는 평소에 안 들리다가 멈추는 순간 알아챈다(글쓴이의 설명, 논문 아님). 반대로 "소리가 시작될 때보다 멈출 때는 덜 알아챈다"는 연구 소개도 있어 두 자료가 엇갈린다 | Hometracked https://www.hometracked.com/2006/04/30/on-the-importance-of-checking-a-reference-while-mixing/ / Hearing Health Matters https://hearinghealthmatters.org/?p=2634 |
| 문이 닫힐 때 바깥 소리가 끊기는 연출을 다룬 개발자 글 | 확인 못 함(검색에 나오지 않음) |

교훈: 열린 문은 화면에서 가장 밝아야 하고(글보다 빛이 먼저), 닫힘은 '쾅' 자막이 아니라 듣고 있던 라디오가 끊기는 것으로 느끼게 한다. 소리가 멈추는 것을 놓치는 사람도 있으므로 라디오 자막이 함께 사라지게 한다.

## b-02 문을 잠그면 '사용 중' 불이 저절로 켜진다

| 찾은 것 | 출처 |
| --- | --- |
| 암실 문밖의 "사용 중"·"노크 먼저" 표지는 작업 중에 남이 문을 열어 흰 빛이 들어오는 것을 막으려는 것이다 | B&H 암실 안전등 안내 https://www.bhphotovideo.com/find/Product_Resources/darkroom/safelights.jsp |
| 현상 전 필름·인화지에는 어떤 빛도 닿지 않게 해야 한다 | Kodak 「Darkroom Lighting Basics」 https://www.kodak.com/content/products-brochures/Film/Darkroom-Lighting-Basics.pdf |
| 경고등은 장비와 연결되어 저절로 켜지는 쪽이 더 믿을 만하다. 너무 높이 달렸거나 늘 켜져 있는 등은 무시되기 쉽다(레이저 실험실 사례, 암실 사례는 아님) | Photonics 「Eye Safety in the Laser Lab」 https://www.photonics.com/a29423/Eye_Safety_in_the_Laser_Lab |
| 눈이 어둠에 익는 데는 30~45분이 걸리고, 붉은 빛은 그 적응을 거의 깨지 않는다. 밝은 흰 빛은 1초만 봐도 적응이 크게 깨진다 | 미국 국립공원관리청 https://www.nps.gov/articles/dark-adaptation-of-the-human-eye-and-the-value-of-red-flashlights.htm |

교훈: '사용 중' 불은 "밖에 있는 사람에게 보내는 신호"다. 잠금과 이어져 저절로 켜지는 것이 실제로도 자연스럽다. 오늘 밤 그 신호를 볼 사람은 아버지 하나뿐이라는 것이 이 불의 이야기다. 어둠 속 잠금쇠는 야광 점 하나로 찾게 한다(어둠에 익은 눈).

## b-03 안전등을 켜면 붉은 방이 천천히 떠오른다

| 찾은 것 | 출처 |
| --- | --- |
| 안전등은 인화지가 거의 느끼지 못하는 색의 빛만 낸다. 흑백 인화지는 주로 파란빛·초록빛에 반응하고 붉은빛에는 거의 반응하지 않는다 | Wikipedia 「Safelight」 https://en.wikipedia.org/wiki/Safelight |
| Ilford는 자사 흑백 인화지에 호박색 계열(902, SL1) 안전등을 권한다. 15W 전구, 1.2m 이상 떨어뜨리고 4분까지 안전하다고 적었다 | Ilford 기술 자료 https://www.ilfordphoto.com/amfile/file/download/file/605/product/613 / Ilford 「Making your first print」 https://www.ilfordphoto.com/wp/wp-content/uploads/2017/04/Making-your-first-print.pdf |
| 902 필터는 560nm보다 긴 빛(노랑~빨강)만 통과시킨다(포럼 글) | Photrio https://www.photrio.com/forum/threads/wavelength-of-ilfords-902-safelight.27551 |
| "붉은 안전등은 Ilford 인화지에 권하지 않는다"는 1995년 유즈넷 글이 있다(오래된 글이라 확실하지 않음) | rec.photo.darkroom https://groups.google.com/g/rec.photo.darkroom/c/QrEygVjq6EU |
| 눈이 어둠에 익는 데 30~45분 | 위 국립공원관리청 글 |

교훈: "인화지를 태우지 않는 빛"이라는 혼잣말은 사실과 맞다. 호박색이 실제로 인화지용 표준이라, 나중에 엄마가 "주황으로 바꿔 봐"라고 하는 것도 사실과 맞는다(빨강 → 호박색은 실제 암실에서 흔한 선택). 방은 번쩍 켜지지 않고 눈이 익듯 천천히 떠오른다.

## b-04 환풍기를 켜 보지만 멈춰 버린다 (갈림길)

| 찾은 것 | 출처 |
| --- | --- |
| 빨간 필터(빨간 빛)로 보면 빨간 글씨가 사라진다. 흰 종이도 빨간 글씨도 빨간빛을 그대로 반사해서 둘의 차이가 없어지기 때문이다. 파랑·초록·검정 글씨는 빨간빛을 흡수해 검게 남는다 | Science Rendezvous 「Secret Messages — Cellophane Decoders」 https://www.sciencerendezvous.ca/resources/labour-intensive-activities/secret-messages-part-iii-cellophane-decoders-exploring-visible-light-optics-colour-filtration/ / Museums Victoria 「Hidden messages in colour」 https://museumsvictoria.com.au/scienceworks/at-home/play/hidden-messages-in-colour/ |
| 암실은 시간당 공기를 10번쯤 바꾸라고 한다. 빼낸 공기는 건물 밖으로 내보낸다. 3×3×3m 방에서 흑백 작업은 이 정도면 대개 충분하다 | ILO 직업안전 백과 「Photography」 https://iloencyclopaedia.org/part-xvii-65263/entertainment-and-the-arts/item/725-photography / Clemson 대학 암실 안전 자료 https://media.clemson.edu/research/oes/industhygiene/IH%20Programs/arts/Photographic%20Darkrooms%20Fact%20Sheet.pdf |
| 환풍기에 먼지가 쌓이면 모터가 과열되고 전기를 더 먹어 차단기가 내려갈 수 있다. 모터가 걸리면 웅 소리만 나고 안 돌며, 과열 보호 장치가 전원을 끊는다 | AppliancePartsPros 「Troubleshooting a Bathroom Fan That Trips the Circuit Breaker」 https://www.appliancepartspros.com/b/?p=19477 / iFixit 답변 https://www.ifixit.com/Answers/View/717249/Fan+suddenly+stopped+working |
| "일탈의 정상화"(Diane Vaughan): 규칙을 어겼는데 당장 아무 일이 없으면 그다음에는 어기는 것이 정상처럼 느껴진다. 챌린저호 사고가 대표 사례 | 미 육군 안전센터 https://www.army.mil/article/286745/ / AVweb 「Normalizing Deviance」 https://www.avweb.com/features/normalizing-deviance/ |
| 익숙한 물건에 붙은 경고는 얼마나 심각한 내용이든 사람들이 잘 보지 않는다. 위험이 작다고 믿으면 경고가 있는 줄 알아도 읽지 않는다 | Visual Expert 「Warnings and Warning Labels」 https://visualexpert.com/Resources/warnings.html |
| 황화수소는 맡다 보면 냄새를 못 느끼게 된다(100ppm에서 2~15분). 냄새로 판단하지 말라고 한다 | OSHA https://www.osha.gov/hydrogen-sulfide/hazards |
| 복선은 "플레이어가 그때 볼 여유가 있는가"를 따져야 한다. God of War Ragnarök은 자막의 작은 표기 차이로 반전을 숨겼고 두 번째 플레이에서 보인다 | Game Developer 「7 great examples of foreshadowing in games」 https://gamedeveloper.com/design/7-great-examples-of-foreshadowing-in-games-that-devs-should-study / GamingBolt https://gamingbolt.com/how-god-of-war-ragnarok-hides-its-biggest-twist |
| Outer Wilds는 능력·아이템 잠금이 없다. 끝내는 데 필요한 것은 처음부터 다 있고 모자란 것은 지식뿐이다(플레이어·평론 글, 개발자 발언은 확인 못 함) | Super Jump https://medium.com/super-jump/outer-wilds-reinvented-video-game-progression-74ec5e5fdd5 |

교훈
1. 빨간 글씨가 빨간 불에서 사라지는 것은 진짜 물리다. 엄마의 쪽지를 "검은 글씨 줄 + 빨간 글씨 줄"로 쓰면, 붉은 불 아래에서는 검은 줄만 남아 뜻이 순해진다.
2. 환풍기가 "덜덜 → 웅 → 탁(차단기) → 멈춤"으로 죽는 것은 실제 고장 순서와 맞고, 나중에 고치는 방법(덮개 먼지, 차단기)의 단서가 된다.
3. "잠깐이면 돼"는 사람이 실제로 규칙을 어길 때 하는 생각이다. 당장 아무 일도 일어나지 않아야 한다(바로 벌을 주면 갈림길이 아니라 튜토리얼이 된다).
4. 두 번째 플레이의 "다 적혀 있었네"는 새 정보가 아니라 같은 자리의 같은 종이여야 한다. 첫 플레이에서 그 종이를 화면에 분명히 잡아 주되 읽을 이유는 주지 않는다.

## b-05 순서를 틀리거나 엉뚱한 물건을 눌렀을 때

| 찾은 것 | 출처 |
| --- | --- |
| 기본 거절 문구("그건 안 돼")는 도움이 되는 피드백의 적이다. 맞는 길에 있는 플레이어에게 틀린 길이라고 믿게 만들 수 있다 | IFWiki 「Feedback」 https://ifwiki.org/Feedback |
| 버튼을 눌렀는데 좋다/나쁘다 반응이 없는 것은 조작 언어의 실패다 | Game Developer 「Why good interactive language matters」 https://gamedeveloper.com/design/why-good-interactive-language-matters |
| 실패에 피드백이 붙어야 맞는 행동을 배운다. 피드백 없는 실패는 틀린 줄도 모르게 한다 | 메릴랜드 대학 HCIL 「Designing Feedback & Failure in Videogames」 https://medium.com/hcil-at-umd/designing-feedback-failure-in-videogames-55b99d5b1ad1 |
| "저걸 봐!" 버튼 안내는 좋은 방법이 아니다. 새 떼가 날아오르는 것 같은 장면 속 사건이나 소품 배치로 고개를 돌리게 한다. 너무 자주 쓰면 효과가 준다 | Game Developer 「How designers turn heads」 https://gamedeveloper.com/design/how-designers-turn-heads |
| Thief는 단서를 뒤에서 다시 말해 주지 않는다. 플레이어가 스스로 찾게 하려는 것 | PC Gamer https://www.pcgamer.com/thiefs-brilliant-subtlety-is-still-unmatched-18-years-later |

교훈: 틀렸을 때 "아무 일도 없음"이 가장 나쁘다. 반응(0.3초 불) + 이유와 다음 할 일을 담은 완전한 문장 + 그 물건 쪽으로 가는 시선, 세 가지가 함께 와야 한다. 같은 실수를 되풀이하면 같은 말을 반복하지 않는다.

## 작업 중 반영한 사용자 결정 (2026-11-29)
- 환풍기 장면의 글은 생각과 혼잣말로 나눈다: 생각 "환풍기가 돌지 않는다." → 혼잣말 "잠깐이면 돼. 한 장만 뽑으면 되니까." (b-04 시안 1). 계획서의 "..안 도네. 잠깐이면 돼."는 쓰지 않는다.
- 지금 만질 물건은 평소에 은은하게 밝고, 한동안 진행이 없을 때만 맥박처럼 밝아졌다 어두워진다.
- 말은 완전한 문장으로.

## 발견한 모순 (사용자 확인 필요)
1. **"완전한 어둠" ↔ "문 밑 빛에 그림자"**: 계획서 0장은 문을 닫으면 완전한 어둠이라고 하고, 6장은 문밖의 기척 때 "문 밑 빛에 그림자가 진 듯도 하다"고 한다. 빛이 전혀 안 새는 문이면 문 밑 빛도 없다. 해결안 ① 계단 등이 저절로 꺼지는 등이라 평소엔 완전한 어둠이고, 누가 계단에 있을 때만 문 밑에 실금이 생긴다(b-01 시안 3, 추천) ② 6장에서 문 밑 빛을 빼고 발소리·노크만 쓴다 ③ 문 밑 빛은 처음부터 늘 있고 "완전한 어둠"이라는 말을 뺀다.
2. **환풍기 스위치를 누가 누르게 하나**: 규칙은 "환기 같은 조심할 일은 생각 자막이 말하지 않는다"인데, 계획서 0장은 플레이어가 환풍기를 켜 보는 것을 전제로 한다. 아무 안내가 없으면 대부분 스위치를 안 눌러서 환풍기가 멈춘 것조차 모른다. 해결안 ① 글 없이 스위치의 야광 점만 둔다(b-04 시안 1·4·5, 추천) ② 도윤이 엄마의 순서대로 스스로 켠다(시안 2) ③ 가장 밝은 쪽지를 먼저 읽게 한다(시안 3).
3. **환풍기 고장의 원인**: 계획서 5장은 고치는 법을 "덮개 먼지를 떼고 차단기를 올린다"로 적었다. 차단기가 처음부터 내려가 있었다면 스위치를 눌러도 덜덜거리지 않는다. 시안은 "먼지 때문에 덜덜거리다 멈추면서 차단기가 내려간다('탁')"로 썼다. 환풍기 고치기 단계(k-05)와 맞춰야 한다.
