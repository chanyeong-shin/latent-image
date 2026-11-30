# 2026-11-26 (user: "대사도 '다'로 끝나는 게 아니라 '뭐뭐했지..', '뭐뭐였어' 같이 혼잣말하는 것처럼 전부 바꾸고 검수도 해")
# Every line Doyun says (stuck hints, panel hints, his judgements that were written as [captions]) becomes spoken
# monologue. Pure sound/action captions ([쾅], [철컥, 서랍이 열린다]) stay subtitles.
# Applies to GameFlow.cs, MiniPuzzles.cs, monologue.json and the script document, and writes the change table.
import json, re, io

ROOT = "C:/Users/scysc/Desktop/게임개발실습기말과제/game-dev-practice-final/"
GF = ROOT + "unity/Assets/Scripts/Navigation/GameFlow.cs"
MP = ROOT + "unity/Assets/Scripts/Navigation/MiniPuzzles.cs"
MJ = ROOT + "unity/Assets/Resources/Story/monologue.json"
DOC = ROOT + "docs/기획/대본_2026-11-25.md"

STEPS = [
    ["문부터 닫아야겠어.", "손잡이를 잡고 닫으면 돼.", "문 오른쪽 손잡이였지.. 당겨서 닫자."],
    ["다음은 잠금이었지.", "손잡이 위에 둥근 다이얼이 있었어.", "초록 바늘 타이머.. 돌려서 잠가야 해."],
    ["불을 켜야지.", "문 바로 위에 있었는데..", "고개를 들면 '사용 중' 표지가 있어. 저걸 켜야 해."],
    ["이제 안전등만 남았어.", "싱크대 쪽 벽 위였지.", "싱크대 위 작은 사각 등.. 저걸 켜면 돼."],
    ["필름부터 꺼내야겠어.", "책상 위 망원 카메라에 들어 있었지.", "되감기 버튼부터 누르고.. 크랭크를 돌려야 해."],
    ["서랍 열쇠가 필요해.", "싱크대 쪽 암실 도구 어딘가였는데..", "둥근 현상 탱크였나.. 뚜껑을 열어 보자."],
    ["이 열쇠, 어디 쓰는 거였지..", "책상 서랍 열쇠였어.", "열쇠를 든 채로 책상 서랍에 대 보자."],
    ["불빛을 바꿔야 해.", "서랍에서 호박색 필터가 나왔었지.", "필터를 들고 싱크대 위 안전등에 끼우자."],
    ["약부터 만들어야지.", "계량 실린더로 원액을 묽혀야 했어.", "병 라벨 비율대로 섞어서 맞는 트레이에.. 수세는 생수였지."],
    ["이제 집게 차례야.", "벽에 작업 순서표가 붙어 있었지.", "현상은 빨강, 정지는 노랑, 정착은 파랑.. 순서대로 옮기자."],
    ["그 수제 카메라.. 다시 볼까.", "책상 위 작은 나무 상자였어.", "간유리를 돌리면 거꾸로 맺힌 상이 바로 설 거야."],
    ["구석의 대형 카메라가 마음에 걸려.", "주름상자 틈이었나..", "주름 사이를 건드려 보자. 뭔가 끼어 있었어."],
    ["이 작은 열쇠도 쓸 데가 있을 텐데.", "남쪽 구석 도면함이었지.", "작은 열쇠를 들고 도면함에 대 보자."],
    ["계획 벽을 다시 봐야겠어.", "감시 사진이랑 시간표.. 맞춰 봐야 해.", "시간표에 적힌 장소를 사진에서 찾아서 빈칸에 넣자."],
    ["확대기로 봐야 할 게 있었어.", "잘린 필름 조각.. 확대기에 올려야지.", "작업대 위 필름 조각을 들고 확대기에 대자."],
    # the old second line sent him to an exposure notebook that cannot be read in the room (레퍼런스_점검표 P20)
    ["초점이 안 맞아..", "조리개였지. 심도를 깊게 해야 해.", "조리개를 조이고.. 초점은 뒤쪽으로."],
    ["끊어진 테이프가 있었지.", "카세트 ④가 끊겨 있었어.", "접합 키트를 들고 카세트 ④에 대 보자."],
    ["녹음기로 들어 봐야겠어.", "재생 속도가 이상했지..", "속도는 가운데, 표준 눈금이었어."],
    ["계획 벽을 다시 보자..", "카드 아래 연도가 적혀 있었지.", "2020년부터.. 오래된 날짜 순으로 놓자."],
    ["불을 켜야겠어.", "방 가운데 천장이었지.", "천장에 매달린 전구 줄.. 당기면 켜져."],
    ["거울.. 덮어 뒀었지.", "덮어 둔 천을 걷어 볼까.", "안락의자 쪽 벽, 천으로 덮인 거울이야."],
    ["불이 필요해.", "라이터로 초를 녹여 볼까.", "라이터를 들고 타다 남은 초에 대자."],
    ["금고를 열어야 해.", "번호는.. 그날 날짜였지.", "달력이 멈춘 달, 동그라미 친 날. 네 자리야."],
    ["그 필름.. 확인해야 해.", "3컷 네거티브, 라이트박스에 올려야지.", "금고에서 꺼낸 필름을 들고 라이트박스에 대자."],
    ["이제 나가자.", "들어왔던 철문이야.", "철문 손잡이.. 잡고 열자."],
    ["뭐라도 해야 해..", "빛이 닿은 것들.. 그중 하나야.", "빛이 닿은 것 중에 하나를 골라."],
    ["정해야 해..", "빛이 닿은 것들.. 그중 하나야.", "빛이 닿은 것 중에 하나를 골라."],
    ["정해야 해..", "책상 위에 있는 것들이야.", "책상 위 것 중에 하나를 골라."],
]

PANEL = {
    "hint_rewind": "되감기 버튼부터 눌러야 했지.. 안 그럼 필름이 끊어져.",
    "hint_mix": "병 라벨에 희석 비율이 적혀 있었어.",
    "hint_pinhole": "바늘구멍을 지나면 상이 거꾸로 맺혔지.. 간유리를 돌려 보자.",
    "hint_board1": "시간표에 적힌 장소.. 사진에서 찾아 맞춰 보자.",
    "hint_enlarger": "조리개를 충분히 조이고.. 초점은 뒤쪽이었어.",
    "hint_tape": "표준 재생 속도로 들어야 해.",
    "hint_board2": "제일 오래된 날짜부터.. 차례로 놓자.",
    "hint_safe": "달력이 멈춘 달, 동그라미 친 날이었지.",
}

# his judgements that were written as [captions] -> spoken lines (code: Mutter / a line without brackets)
# and captions that read oddly (검수)
GF_REPL = [
    ('Caption("[약품 원액 병. 계량 실린더가 있어야 덜 수 있다]", 2.5f)', 'Mutter("원액이네.. 계량 실린더가 있어야 덜지.")'),
    ('Caption("[아직 확인하지 않은 기록이 남아 있다]", 3f)', 'Mutter("아직 안 본 기록이 남았어.")'),
    ('Caption("[다른 약품이 묻은 집게다. 약품이 섞이면 얼룩이 생긴다]", 3f)', 'Mutter("다른 약품 묻은 집게잖아.. 섞이면 얼룩져.")'),
    ('Caption("[이 트레이에 넣을 약품이 아니다]"', 'Mutter("이 트레이 약이 아니야."'),
    ('Caption("[순서가 틀렸다. 작업 순서표를 다시 확인한다]"', 'Mutter("순서가 틀렸어.. 순서표를 다시 보자."'),
    ('{ "[여기에 쓰는 게 아니다]", "[아무 반응이 없다]", "[맞지 않는다]" }', '{ "여기 쓰는 게 아닌데.", "아무 반응이 없네.", "이건 안 맞아." }'),
    ('Caption(WrongLines[wrongN++ % WrongLines.Length], 2f)', 'Mutter(WrongLines[wrongN++ % WrongLines.Length])'),
    ('"[딸깍, 맞춰 두었던 120분 타이머 잠금이 만료되어 풀린다]"', '"[딸깍, 120분 타이머가 다 되어 잠금이 풀린다]"'),
    ('"[찢긴 필름 조각과 녹음기 속 긴 침묵이 책상 위에 놓여 있다]"', '"[책상 위에 찢긴 필름 조각과 녹음기가 놓여 있다]"'),
]
MP_REPL = [
    ('"[필름이 팽팽하게 걸린다. 이대로 돌리면 끊어진다]"', '"이대로 돌리면 끊어져.."'),
    ('"[수세는 생수병 물을 그대로 쓴다]"', '"수세는 생수를 그대로 쓰면 돼."'),
    ('"[먼저 약품 병을 고른다]"', '"약품 병부터 골라야지."'),
    ('"[라벨에 적힌 비율과 다르다. 실린더를 비운다]"', '"라벨 비율이랑 달라.. 다시 하자."'),
    ('"[상을 바로 세우자, 화면 속 대형 카메라 주름 사이에 열쇠가 비친다]"', '"[상을 바로 세우자, 대형 카메라 주름 사이에 열쇠가 비친다]"'),
    ('"[맞지 않는 칸이 있다]"', '"어딘가 안 맞아.."'),
    ('"[심도가 얕아 뒤쪽 글씨가 뭉개진다]"', '"심도가 얕아.. 뒤쪽 글씨가 뭉개지잖아."'),
    ('"[시간 순서가 맞지 않는다]"', '"순서가 안 맞아.."'),
]

table = []  # (where, old, new)

# ---- GameFlow: Steps lines in order
gf = open(GF, encoding="utf-8").read()
start = gf.index("Steps =\n"); end = gf.index("};", start)
block = gf[start:end]
arrs = list(re.finditer(r'new\[\] \{ ("[^}]*") \}\)', block))
assert len(arrs) == len(STEPS), (len(arrs), len(STEPS))
out = []; last = 0
for m, new in zip(arrs, STEPS):
    old = re.findall(r'"([^"]*)"', m.group(1))
    for o, n in zip(old, new):
        if o != n: table.append(("막힐 때 힌트", o, n))
    out.append(block[last:m.start(1)]); out.append(", ".join(f'"{s}"' for s in new)); last = m.end(1)
out.append(block[last:])
gf = gf[:start] + "".join(out) + gf[end:]
for o, n in GF_REPL:
    assert o in gf, o
    gf = gf.replace(o, n)
    table.append(("자막→혼잣말/다듬기", re.findall(r'"([^"]*)"', o)[0] if '"' in o else o, re.findall(r'"([^"]*)"', n)[0] if '"' in n else n))
open(GF, "w", encoding="utf-8").write(gf)

mp = open(MP, encoding="utf-8").read()
for o, n in MP_REPL:
    assert o in mp, o
    mp = mp.replace(o, n)
    table.append(("퍼즐 패널", o.strip('"'), n.strip('"')))
open(MP, "w", encoding="utf-8").write(mp)

mj = json.load(open(MJ, encoding="utf-8"))
for e in mj["entries"]:
    if e["key"] in PANEL:
        table.append(("패널 힌트", e["lines"][0], PANEL[e["key"]]))
        e["lines"] = [PANEL[e["key"]]]
mj["note"] += " 2026-11-26: 모든 혼잣말을 말하듯 바꿈('~했지..', '~였어')."
json.dump(mj, open(MJ, "w", encoding="utf-8"), ensure_ascii=False)

# the script document: every old line that appears there becomes the new one
doc = open(DOC, encoding="utf-8").read()
missing = []
for where, o, n in table:
    if o in doc: doc = doc.replace(o, n)
    else: missing.append(o)
open(DOC, "w", encoding="utf-8").write(doc)

with io.open(ROOT + "assets/concept/lines_2026-11-26/바뀐_대사.md", "w", encoding="utf-8") as f:
    f.write("# 바뀐 대사 (2026-11-26)\n\n혼잣말은 모두 말하듯 바꿨다. 소리·행동 자막(`[쾅]`, `[철컥, 서랍이 열린다]`)은 그대로 두었다.\n\n| 어디 | 전 | 후 |\n| --- | --- | --- |\n")
    for w, o, n in table: f.write(f"| {w} | {o} | {n} |\n")
print(len(table), "changes; not found in the script doc:", len(missing))
for m in missing: print("  ", m)
