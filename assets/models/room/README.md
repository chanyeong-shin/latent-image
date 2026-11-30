# 방 블록아웃과 배치 렌더 (1차, 2026-11-18)

- `room_shell.glb`: 방 껍데기 (벽·바닥·천장·철문·키패드·커튼·건조줄·계획 벽·창·환풍구). `assets/props/room_shell.py`로 생성
- `renders/`: 껍데기에 소품 48종을 실제 크기로 배치하고 Blender Cycles로 렌더한 것. `assets/props/assemble_room.py`로 생성
  - `view_*.jpg`: 분위기판. 빨간 안전등, 맨전구, 창틈 빛만 켬
  - `view_*_lit.jpg`: 배치 확인판. 천장 보조등을 켜서 소품이 보이게 함
  - `_room_sheet.jpg`: 6개 시점 비교 (왼쪽 분위기판, 오른쪽 배치 확인판)

![비교](renders/_room_sheet.jpg)

조립된 `room_layout.glb`(173MB)와 `.blend`(283MB)는 용량 때문에 올리지 않았다. 다시 만드는 법:

    python assets/props/assemble_room.py assets/models/room/room_shell.glb assets/models/props <출력 폴더>

(Blender `bpy` 모듈이 있는 파이썬으로 실행. 한글 경로에서는 출력을 영문 경로에 쓰는 편이 안전함)

배치는 블록아웃용 기준이다. 소품 크기는 큰 치수 하나에 맞춰 키웠으므로, 비율이 실제와 조금 다를 수 있다. 다음 단계는 문서 평면 부착, 벽 텍스처, 면 수 감면, 빛의 색 7종 조명 세트다.
