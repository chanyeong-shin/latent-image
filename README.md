# 게임개발실습 기말과제

## PK01 — 보라 가시 망토 기사

앞·뒤·좌·우 4장의 컨셉 이미지로 만든 3D 캐릭터입니다. 리깅과 애니메이션까지 마쳤습니다.

| 정면 | 측면 | 뒷면 |
|---|---|---|
| ![front](PK01/preview/model_front.png) | ![side](PK01/preview/model_side.png) | ![back](PK01/preview/model_back.png) |

### 파일

| 파일 | 내용 |
|---|---|
| `PK01/PK01_MODEL.glb` | 컬러 3D 모델 (정지, 고해상도) |
| `PK01/PK01_RIG_FIXED.glb` | 뼈대 52개 + 보정한 스킨 가중치, 동작 없음 |
| `PK01/walk/PK01_WALK_FIXED.glb` | 제자리 걷기 (30fps, 약 2초) |
| `PK01/idle/PK01_IDLE_FIXED.glb` | 제자리 대기 (30fps, 약 2초) |

모든 GLB에는 메시, 텍스처, 재질이 함께 들어 있습니다. 애니메이션 GLB에는 뼈대와 동작 클립도 포함됩니다.

### 제작 과정

1. **모델링**: Pixal3D 4방향 생성. 원본 이미지의 색상과 무늬를 표면에 투영했습니다.
2. **리깅**: UniRig 자동 리깅 (사람형 뼈대 52개).
3. **애니메이션**: UniMate 텍스트 기반 동작 생성.
   - 걷기 `An object walks in place on two legs.`
   - 대기 `An object stands still.`
4. **찌그러짐 보정**: 동작은 그대로 두고 스킨 가중치만 고쳤습니다.
   - 어깨 가시: 팔을 내릴 때 판처럼 휘던 문제 → 가시를 쇄골에 고정
   - 망토: 다리 사이에서 찢어지고 뒤로 늘어나던 문제 → 골반 기준으로 바꾸고 양 허벅지를 일부만 따라가게 수정

### 보정 전후

걷기 (위: 보정 전, 아래: 보정 후 / 정면·측면·탑뷰)

![walk](PK01/preview/walk_before_after.gif)

대기

![idle](PK01/preview/idle_before_after.gif)

스킨 가중치 지도 (색 = 정점을 가장 강하게 움직이는 뼈)

![weights](PK01/preview/weight_map_before_after.jpg)

### 알려진 한계

- 걷기 중 몸이 위에서 볼 때 조금씩 돌아갑니다. 루프의 시작과 끝 자세가 맞는지는 확인하지 않았습니다.
- 어깨 가시가 쇄골에 고정되어 있어, 팔을 크게 드는 동작에서는 팔이 가시를 통과할 수 있습니다.
- 망토는 천 시뮬레이션이 아니므로 걸을 때 뒷다리가 망토에 가려집니다.
- UniMate 모델 가중치는 CC BY-NC 4.0(비상업용)입니다.
