# 잠상 : 닫힌 방의 기억 (Latent Image)

게임개발실습 기말과제. 1인칭 심리 드라마 게임이다. 문을 잠근 옛 사진관 암실에서, 5년 동안 현상하지 못한 필름 한 롤을 직접 현상하고 인화한다. Blender로 방을 만들고 Unity(HDRP)로 만들었다.

![타이틀](docs/media/title.jpg)

## 이야기

엄마의 5주기 밤. 아버지와 싸운 도윤은 엄마의 마지막 사진 한 장을 뽑으려고 1층 사진관의 암실로 내려온다.
그날 도윤이 찍은 필름은 5년째 카메라 안에 현상되지 않은 채로 있다. 서툰 손으로 필름을 감고, 약을 타고, 인화하는 동안
환풍기가 멈춘 방에는 약품 냄새가 차오르고, 취할수록 들리지 않아야 할 목소리가 들린다.
엄마의 기억은 흐릿해도 진짜고, 아버지의 목소리는 또렷해도 가짜다.

| ![붉은 안전등](docs/media/red_room.jpg) | ![엄마의 기억](docs/media/memory.jpg) |
|---|---|
| ![필름 세 컷](docs/media/film.jpg) | ![떠오르는 사진](docs/media/print.jpg) |

엔딩은 셋이다. 인화의 갈림길에 섰을 때 얼마나 맑은 정신인지, 그리고 그 뒤에 무엇을 했는지로 정해진다.
방 곳곳에 경고와 엄마의 쪽지가 처음부터 있다. 두 번째 플레이에서 "다 적혀 있었네"가 되도록 만들었다.

## 플레이

**Windows 빌드와 플레이 영상은 [릴리스 v1.0](https://github.com/chanyeong-shin/latent-image/releases/tag/v1.0)에 있다.**

1. `LatentImage_v1.0_Windows.zip`을 받아 압축을 푼다.
2. `LatentImage/LatentImage.exe`를 실행한다. Windows 경고가 뜨면 '추가 정보 → 실행'.
3. DirectX 12를 지원하는 그래픽카드가 필요하다. 한 판은 15~25분쯤 걸린다.

| 조작 | 하는 일 |
|---|---|
| WASD, 마우스 | 이동, 둘러보기 |
| 왼쪽 클릭 | 살펴보기, 집기, 쓰기 |
| 왼쪽 버튼을 누른 채 마우스 좌우 | 필름 감기, 트레이 흔들기 같은 손동작 |
| Esc | 일시정지 메뉴 (감도·밝기·음량, 처음부터) |

조작 안내는 화면에 나오지 않는다. 할 일은 왼쪽 위의 목표 줄과 도윤의 생각 자막이 말해 준다. 엔딩 기억은 게임을 꺼도 남고, 설정의 '처음부터'로 지운다.

플레이 영상(실제 속도, 소리 포함): 릴리스의 `LatentImage_v1.0_hope_ending.mp4`(희망 엔딩), `LatentImage_v1.0_murder_ending.mp4`(살해 엔딩).

## 만든 방법

| 부분 | 도구 |
|---|---|
| 게임 | Unity 6000.3.22f1, HDRP 17.3. 흐름은 단계표 `unity/Assets/Resources/Story/steps3.json`을 `Flow3.cs`가 읽어 진행 |
| 방과 소품 | Blender(Python 스크립트로 생성·조립), 일부 소품은 이미지 → 3D 파이프라인(ComfyUI) |
| 연출 결정 | 장면마다 시안 여러 개를 만들어 웹 페이지에서 고르고, 고른 시안과 게임 화면을 나란히 대조 (`docs/design_review/`) |
| 음악 | 타이틀 피아노 한 곡. YuE2로 로컬 생성 |
| 효과음 | Freesound의 CC0 녹음(고른 것), 일부는 코드로 합성. 위층 라디오는 LibriVox(퍼블릭 도메인) 낭독을 옛 라디오처럼 다듬음 |
| 점검 | 스크립트로 조작하는 자동 플레이(`Assets/Scripts/Dev/Flow3Play.cs`)로 네 갈래를 끝까지 돌리고 장면마다 캡처 |

## 폴더

| 위치 | 내용 |
|---|---|
| `unity/` | Unity 프로젝트. 씬 `Assets/Scenes/Darkroom.unity`, 흐름 `Assets/Scripts/Navigation/Flow3.cs`·`Room3.cs`, 단계표 `Assets/Resources/Story/steps3.json`, 적용 메모 `unity/적용_메모_3판.md` |
| `docs/기획/` | 이야기와 흐름의 기준 [시나리오 3판](docs/기획/시나리오_3판_그리운밤_2026-11-29.md), 확정 연출 체크리스트, 옛 기획서 |
| `docs/design_review/` | 시안 페이지, 시안 프레임, 게임과의 대조 그림(`research/대조_3판/`)과 [남은 차이 목록](docs/design_review/research/대조_3판/차이_목록_2026-11-30.md) |
| `docs/작업노트/` | 날짜별 점검·플레이 피드백·이어하기 기록 |
| `docs/조사/` | 레퍼런스와 연출 조사 |
| `docs/media/` | 이 README의 그림 |
| `assets/` | 만든 재료: `models/`(방·소품 glb와 Blender 스크립트), `props/`, `concept/`(컨셉·목표 그림), `documents/`(게임 안 종이·사진), `images/`, `PK01/` |
| `audio/` | 효과음 만들기·고르기(`시안_녹음/`: Freesound 후보와 고른 기록) |

## 직접 빌드하기

Unity 6000.3.22f1로 `unity/` 폴더를 연다. 메뉴 `Darkroom > Build Windows`를 누르면 레포 바깥 `../build_out/LatentImage/`에 빌드된다.

## 소리 출처

- 효과음: [Freesound](https://freesound.org)의 CC0 녹음. 고른 녹음과 원본 링크는 `audio/시안_녹음/applied.json`, `candidates.json`.
- 위층 라디오: LibriVox 「Fables de La Fontaine」 프랑스어 낭독(퍼블릭 도메인).
- 타이틀 음악: YuE2로 생성.
