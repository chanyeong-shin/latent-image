"""타이틀 글꼴 시안 -> review/data.json (mockup-review)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
REV = os.path.join(H, "review"); os.makedirs(REV, exist_ok=True)
P = lambda f: os.path.join(H, f)
alts = [
    ("검은고딕 · 잠상 크게", "mock_1_blackhan_jamsang.png", "참고 그림과 가장 닮은 굵은 네모 고딕. 지금 자리 그대로 '잠상'을 크게, 부제는 같은 글꼴로 작게. 금 간 질감은 큰 글자에 진하게, 부제엔 옅게."),
    ("검은고딕 · 참고 그림 배치", "mock_2_blackhan_ref_layout.png", "참고 그림처럼 '닫힌 방의 / 기억'을 크게 두 줄로, '잠상'은 위에 작게. '기억' 양옆에 가는 선."),
    ("도현", "mock_3_dohyeon.png", "검은고딕보다 가는 네모 고딕. 덜 무겁고 조금 더 차분함."),
    ("구기", "mock_4_gugi.png", "각지고 모양을 낸 글꼴. 획이 얇아서 금 간 질감이 덜 보임."),
    ("검은고딕 · 질감 없이", "mock_5_blackhan_clean.png", "1번과 같은데 금 간 질감 없이 깨끗하게. 질감만 비교해 보라고 넣음."),
    ("검은고딕 · 붉은 번짐", "mock_6_blackhan_redglow.png", "1번에 안전등 같은 붉은 빛이 글자 뒤로 번짐(참고 그림의 붉은 조명 느낌)."),
    ("2번 고침 · 게임 화면", "game_title_r2.jpg", "고른 2번에서 '기억' 옆 줄을 빼고 글자 전체를 내렸어요. 메뉴도 아래(게임 시작이 화면 66%)로 내려 글자와 띄웠어요. 실제 게임에서 찍은 화면이에요."),
]
data = {"id": "jamsang-title-font", "title": "잠상 타이틀 글꼴 시안", "rev": 1,
        "intro": "팀원 타이틀 그림 느낌의 글꼴로 타이틀을 바꿔 보는 시안이에요. 바탕은 지금 게임 타이틀 화면이고, 글자만 바꿨어요.\n"
                 "마음에 드는 것을 고르고(여러 개면 섞어 달라는 뜻), 고칠 점은 코멘트로 적어 주세요.",
        "items": [{"id": "title_font", "group": "타이틀", "title": "타이틀 글꼴", "rev": 2,
                   "revnote": "2번 코멘트 반영: 줄 빼고 글자와 메뉴를 내려 게임에 넣었어요. 7번이 실제 게임 화면이에요.",
                   "text": "참고: 팀원 타이틀 그림. 아주 굵은 네모 고딕, 흰 글자에 금 가고 닳은 질감. 무료 글꼴 3개(검은고딕·도현·구기, OFL)를 받아 질감을 입혔어요.",
                   "images": [{"src": P("reference_team_title.webp"), "caption": "참고: 팀원 타이틀 그림"},
                              {"src": P("capture_title_2026-11-30.jpg"), "caption": "지금 게임 타이틀"}],
                   "rules": ["메뉴(게임 시작·설정·종료)는 그대로", "글꼴은 무료(OFL)"],
                   "alts": [{"n": i + 1, "name": n, "desc": d, "images": [{"src": P(f), "caption": n}]} for i, (n, f, d) in enumerate(alts)]}]}
json.dump(data, open(os.path.join(REV, "data.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
