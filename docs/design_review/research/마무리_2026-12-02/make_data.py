"""마무리 작업(2026-12-02) 시안 페이지의 data.json을 만든다.

    python make_data.py   →  review/data.json, review/img/
그다음 mockup-review 스킬의 build_page.py로 review/dist를 만든다.
"""
import json, os, shutil
from PIL import Image

H = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(H, "..", "..", "..", ".."))
OUT = os.path.join(H, "review")
os.makedirs(os.path.join(OUT, "img"), exist_ok=True)


def img(name, src, crop=None, w=1280):
    im = Image.open(os.path.join(REPO, src)).convert("RGB")
    if crop:
        im = im.crop(crop)
    im.thumbnail((w, w))
    im.save(os.path.join(OUT, "img", name), quality=84)
    return "img/" + name


SS = "unity/Assets/Screenshots/flow3_v9/A/"
I_MIX = img("now_mix.jpg", SS + "103_d-02_aim_P08_chem_bottle_0.jpg")
I_MIX2 = img("now_mix_storage.jpg", SS + "118_d-02_did_N15_storage_bottle_1.jpg")
I_DARK = img("now_dark_wind.jpg", SS + "136_e-01_burst_wind.jpg")
I_SHEET = img("order_sheet.jpg", "unity/Assets/Resources/Story/Tex/T04_order_sheet.png", w=900)
I_DRUNK = img("now_drunk.jpg", "docs/media/voices.jpg")
I_FAN = img("now_fan.jpg", SS + "039_b-04_did_N03_fan_switch.jpg")

# ---------- 미리보기 조각 ----------
RED = "radial-gradient(ellipse at 55% 20%,#7a1410 0%,#3a0907 45%,#120302 100%)"
DARK = "radial-gradient(ellipse at 50% 60%,#16130f 0%,#070605 70%)"


def screen(inner, bg=RED):
    return ('<div style="position:relative;aspect-ratio:16/9;background:%s;border-radius:4px;overflow:hidden;'
            'font-family:\'Malgun Gothic\',sans-serif;color:#f1ebe0">%s</div>' % (bg, inner))


def obj(t):
    return '<div style="position:absolute;left:3%%;top:5%%;font-size:12px"><span style="color:#ffb84d">▍</span> %s</div>' % t


def thought(t, key=None):
    k = ' data-show-line="%s"' % key if key else ""
    return '<div style="position:absolute;left:0;right:0;bottom:9%%;text-align:center;font-size:13px;color:#d1dbe6"%s>%s</div>' % (k, t)


def cap(t):
    return '<div style="position:absolute;left:0;right:0;bottom:3%%;text-align:center;font-size:11px;color:#f4e9d8;opacity:.85">%s</div>' % t


def bottles(glow=None, tape=False, order=False, hide_wrong=False):
    """원액 병 4개(현상·정지·정착·조색) + 세정액 + 실린더 + 보관 병 3개"""
    names = ["현상", "정지", "정착", "조색", "세정"]
    tapes = ["#e9c46a", "#7fb3d5", "#9ad18b", None, "#eee"]
    out = []
    x = 8
    for i, n in enumerate(names):
        if hide_wrong and n == "조색":
            continue
        lit = glow == i
        sty = "box-shadow:0 0 14px 5px #ffd08a;background:#5b3a2a" if lit else "background:#2a1512"
        tp = ('<div style="position:absolute;left:0;right:0;top:38%%;height:5px;background:%s"></div>' % tapes[i]) if tape and tapes[i] else ""
        out.append('<div style="position:absolute;left:%d%%;bottom:30%%;width:5%%;height:26%%;border-radius:3px 3px 2px 2px;%s">%s'
                   '<div style="position:absolute;left:-40%%;right:-40%%;bottom:-16px;text-align:center;font-size:9px;color:#e7dccb;opacity:%s">%s</div></div>'
                   % (x, sty, tp, "1" if lit or glow is None else ".45", n))
        x += 8
    out.append('<div style="position:absolute;left:54%;bottom:30%;width:6%;height:30%;border:1px solid #c9b8a0;border-top:0;border-radius:0 0 3px 3px">'
               '<div style="position:absolute;left:0;right:0;bottom:0;height:40%;background:#a46a3a;opacity:.7"></div>'
               '<div style="position:absolute;left:-30%;right:-30%;bottom:-16px;text-align:center;font-size:9px">실린더</div></div>')
    for i in range(3):
        lit = glow == 10 + i
        tp = ('<div style="position:absolute;left:0;right:0;top:38%%;height:5px;background:%s"></div>' % tapes[i]) if tape else ""
        out.append('<div style="position:absolute;left:%d%%;bottom:30%%;width:6%%;height:22%%;border-radius:3px;background:%s;%s">%s</div>'
                   % (68 + i * 9, "#4a2f22" if lit else "#241210", "box-shadow:0 0 14px 5px #ffd08a;" if lit else "", tp))
    out.append('<div style="position:absolute;left:68%;bottom:22%;width:24%;text-align:center;font-size:9px;opacity:.6">보관 병</div>')
    out.append('<div style="position:absolute;left:4%;right:4%;bottom:28%;height:2px;background:#5a2a22"></div>')
    return "".join(out)


def paper(lines, style=""):
    return ('<div style="background:#efe6cf;color:#2a2018;padding:8px 10px;font-size:11px;line-height:1.55;transform:rotate(-1.2deg);'
            'box-shadow:0 2px 8px #0008;%s">%s</div>' % (style, "<br>".join(lines)))


def timeline(blocks, total=180, note=""):
    """blocks: [(시작초, 길이초, 세기 0~1)]"""
    bars = "".join('<div style="position:absolute;left:%.1f%%;width:%.1f%%;top:0;bottom:0;background:#d8342a;opacity:%.2f"></div>'
                   % (s / total * 100, max(0.6, d / total * 100), 0.35 + 0.65 * a) for s, d, a in blocks)
    ticks = "".join('<span style="position:absolute;left:%d%%;top:22px;font-size:9px;color:#888">%d초</span>' % (t / total * 100, t)
                    for t in range(0, total + 1, 30))
    return ('<div style="font-family:\'Malgun Gothic\',sans-serif;font-size:11px;color:#bbb;padding:6px 2px 4px">'
            '<div style="position:relative;height:18px;background:#1b1b1b;border:1px solid #444">%s</div>'
            '<div style="position:relative;height:18px">%s</div><div style="margin-top:2px">붉은 칸 = 화면이 겹쳐 흔들리는 때. %s</div></div>'
            % (bars, ticks, note))


def flow3(a, b, c):
    cell = '<div style="flex:1;min-width:0;border:1px solid %s;padding:8px 9px;font-size:12px;line-height:1.5"><b style="color:%s">%s</b><br>%s</div>'
    return ('<div style="display:flex;gap:6px;font-family:\'Malgun Gothic\',sans-serif;color:#e8e0d2">'
            + cell % ("#5fa76a", "#8fd19b", "일찍 고침", a) + cell % ("#c9973b", "#f0c060", "늦게 고침", b)
            + cell % ("#b0443c", "#ff8a80", "끝내 안 고침", c) + "</div>")


items = []

# ---------- 1. 보라색 ----------
items.append({
    "id": "purple", "group": "고칠 곳", "title": "필름 감을 때 현상 탱크 위에 보라색 기둥이 생기는 것",
    "rev": 1, "revnote": "보내 준 화면으로 원인을 찾았다. 보라색은 '릴에 감기는 필름 띠'였다. 후보를 새로 짰다.",
    "text": ("원인: 휠을 굴릴 때마다 릴에 감긴 필름이 두꺼워지는 것을 보여 주려고 원기둥을 하나 만든다. "
             "이 원기둥에 재질(색과 질감)을 붙이지 않았다. 에디터에서는 기본 재질이 자동으로 붙어 보이지 않았지만, "
             "빌드에서는 재질이 없다는 표시인 보라색으로 그려진다. 크기 계산도 틀려 탱크보다 훨씬 크다.\n"
             "그래서 감기를 시작하면 생기고, 다 감은 뒤([드륵.. 탁])에도 남아 있다. 12월 1일에 뺀 '잔상'은 원인이 아니었다. "
             "자동 플레이는 에디터에서 돌려 이 문제를 잡지 못했다."),
    "images": [{"src": "img/user_purple.jpg", "caption": "보내 준 화면: 다 감은 뒤에도 탱크 위에 보라색 원기둥이 남아 있다"}],
    "rules": ["게임 안에서 코드로 만드는 다른 물건(타이머 바늘, 약 줄기 등)도 빌드에서 같은 문제가 없는지 함께 점검한다",
              "고친 뒤에는 에디터가 아니라 빌드로 이 장면을 찍어 확인한다"],
    "alts": [
        {"n": 1, "name": "필름 띠를 제대로 보이게",
         "desc": "원기둥에 어두운 필름 색 재질을 붙이고, 크기를 릴 안쪽에 맞춘다. 휠 한 칸마다 릴 위의 필름이 조금씩 두꺼워진다. 다 감으면 릴과 함께 탱크 속으로 들어가 안 보인다.",
         "html": screen('<div style="position:absolute;left:40%;bottom:24%;width:20%;height:40%;border:2px solid #6b6258;border-radius:6px 6px 3px 3px;background:#1c1a17">'
                        '<div style="position:absolute;left:28%;right:28%;top:-14%;height:12%;background:#3a3631;border-radius:3px"></div>'
                        '<div style="position:absolute;left:18%;right:18%;top:-30%;height:18%;border-radius:50%;background:#0d0a08;box-shadow:0 0 0 3px #2d2520 inset"></div></div>'
                        + obj("휠을 굴려 필름을 릴에 감기 (5/8)") + cap("[드륵]"), DARK)},
        {"n": 2, "name": "필름 띠를 없앤다",
         "desc": "어차피 깜깜해서 잘 안 보이는 장면이다. 원기둥을 아예 만들지 않는다. 감기는 것은 소리([드륵])와 왼쪽 위 진행 숫자로만 알 수 있다.",
         "html": screen(obj("휠을 굴려 필름을 릴에 감기 (5/8)") + cap("[드륵]"), DARK)},
        {"n": 3, "name": "(3/8) 숫자만 조용히 바뀌게",
         "desc": "1·2와 함께 고를 수 있다. 지금은 휠 한 칸마다 목표 줄 전체가 지워졌다 다시 번쩍인다. 글은 그대로 두고 숫자만 바뀌게 한다.",
         "html": screen(obj("휠을 굴려 필름을 릴에 감기 <b style='color:#ffb84d'>(4/8)</b>"), DARK)},
    ]})

# ---------- 2. 약 조합 종이 ----------
SHEET_LINES = ["<b>도윤이랑 약 타는 법</b>", "현상액은 세정액 두 칸에 원액 한 칸", "정지액은 세정액 네 칸에 원액 한 칸", "정착액은 세정액 세 칸에 원액 한 칸",
               "<span style='color:#b3261e'>원액 먼저, 세정액은 나중에. 코 대고 맡지 말기.</span>"]
items.append({
    "id": "paper", "group": "고칠 곳", "title": "약 조합 종이(순서표) 연출",
    "text": ("지금: 순서표는 벽에 붙은 30×21cm 종이일 뿐이고, 약을 탈 때 한 번도 화면에 나오지 않는다. 빛도 가지 않는다. "
             "종이 윗부분에 비율 세 줄이 적혀 있지만, 플레이어가 비율을 듣는 것은 엄마의 기억 대사(세 줄)뿐이다. 목표 줄은 '순서표 칸 수대로'라고 하는데 정작 순서표를 볼 계기가 없다."),
    "images": [{"src": I_MIX, "caption": "지금 약 타는 화면. 순서표는 위쪽 벽의 종이"}, {"src": I_SHEET, "caption": "순서표 종이 그림"}],
    "rules": ["조작법 글은 쓰지 않는다. 물건에 적힌 글, 생각 자막, 목표 줄만", "사각 테두리 UI 금지 (종이는 종이로 보여야 한다)", "비율: 현상 2:1, 정지 4:1, 정착 3:1 (세정액:원액)"],
    "alts": [
        {"n": 1, "name": "시작할 때 순서표를 한 번 비춘다",
         "desc": "약 타기를 시작하면 시선이 순서표로 가서 2.5초 머문다. 비율 세 줄에 빛이 든다. 그리고 병 쪽으로 돌아온다. 그 뒤로는 화면에 뜨지 않는다.",
         "html": screen('<div style="position:absolute;left:30%;top:12%;width:40%">' + paper(SHEET_LINES, "box-shadow:0 0 30px 8px #ffd9a0aa") + "</div>"
                        + thought("순서표대로, 실린더 눈금을 세면서 따르자.", "paper-1-th")),
         "lines": [{"key": "paper-1-th", "label": "생각", "text": "순서표대로, 실린더 눈금을 세면서 따르자."}]},
        {"n": 2, "name": "타는 동안 종이가 화면 구석에 놓여 있다",
         "desc": "약을 타는 동안 순서표가 화면 오른쪽 위에 종이째로 작게 놓인다. 지금 타는 약의 줄만 밝고 나머지는 흐리다. 약을 다 타면 사라진다.",
         "html": screen(obj("현상액 타기") + bottles(glow=0)
                        + '<div style="position:absolute;right:3%;top:6%;width:34%">'
                        + paper([SHEET_LINES[0], SHEET_LINES[1], "<span style='opacity:.35'>" + SHEET_LINES[2] + "</span>",
                                 "<span style='opacity:.35'>" + SHEET_LINES[3] + "</span>", SHEET_LINES[4]]) + "</div>")},
        {"n": 3, "name": "병을 집으면 그 줄만 종이 조각으로 뜬다",
         "desc": "원액 병을 누르면 순서표에서 그 약의 한 줄만 찢은 종이 조각처럼 화면 아래에 뜬다. 다 따르면 사라진다. 화면이 가장 덜 가려진다.",
         "html": screen(obj("현상액 타기") + bottles(glow=0)
                        + '<div style="position:absolute;left:30%;right:30%;bottom:5%">' + paper([SHEET_LINES[1]], "text-align:center") + "</div>")},
        {"n": 4, "name": "순서표를 직접 보게 이끈다",
         "desc": "화면에 띄우지 않는다. 대신 약 타기를 시작하면 순서표에 은은한 빛이 들고 생각 자막이 순서표를 가리킨다. 누르면 가까이 보이고 비율 세 줄이 밝다. 한 번 보면 빛은 꺼진다.",
         "html": screen('<div style="position:absolute;left:44%;top:6%;width:13%;height:30%;background:#efe6cf;opacity:.9;box-shadow:0 0 26px 10px #ffd9a0"></div>'
                        + bottles() + thought("비율은.. 엄마 순서표에 적혀 있었지.", "paper-4-th")),
         "lines": [{"key": "paper-4-th", "label": "생각", "text": "비율은.. 엄마 순서표에 적혀 있었지."}]},
        {"n": 5, "name": "약마다 엄마 목소리가 다시 들린다",
         "desc": "종이 대신 기억으로. 원액 병을 집으면 그 약의 엄마 한 줄이 흑백 연출과 함께 다시 나온다. 순서표는 벽에 그대로 둔다.",
         "html": screen(bottles(glow=0) + '<div style="position:absolute;left:0;right:0;bottom:9%;text-align:center;font-size:13px">'
                        '<span style="color:#ffb84d">엄마</span> <span data-show-line="paper-5-m1">현상액은 세정액 두 칸에 원액 한 칸이면 돼.</span></div>',
                        "radial-gradient(ellipse at 55% 20%,#666 0%,#2a2a2a 45%,#0c0c0c 100%)"),
         "lines": [{"key": "paper-5-m1", "label": "엄마 (현상액)", "text": "현상액은 세정액 두 칸에 원액 한 칸이면 돼."},
                   {"key": "paper-5-m2", "label": "엄마 (정지액)", "text": "정지액은 아주 묽게. 세정액 네 칸에 한 칸이야."},
                   {"key": "paper-5-m3", "label": "엄마 (정착액)", "text": "정착액은 세정액 세 칸에 한 칸이면 돼."}]},
        {"n": 6, "name": "실린더에 엄마의 연필 자국",
         "desc": "종이를 안 봐도 되게, 실린더 유리에 엄마가 그어 둔 연필 선이 있다. 지금 타는 약의 선(원액 선, 세정액 선)만 빛난다. 선까지 채우면 된다.",
         "html": screen(obj("현상액 타기") + '<div style="position:absolute;left:40%;bottom:14%;width:20%;height:70%;border:2px solid #c9b8a0;border-top:0;border-radius:0 0 6px 6px">'
                        '<div style="position:absolute;left:0;right:0;bottom:0;height:22%;background:#a46a3a;opacity:.75"></div>'
                        '<div style="position:absolute;left:-8%;right:40%;bottom:22%;border-top:2px solid #ffd08a;box-shadow:0 0 8px #ffd08a"></div>'
                        '<div style="position:absolute;left:105%;bottom:19%;font-size:10px;white-space:nowrap;color:#ffd08a">원액</div>'
                        '<div style="position:absolute;left:-8%;right:40%;bottom:66%;border-top:2px dashed #c9b8a0"></div>'
                        '<div style="position:absolute;left:105%;bottom:63%;font-size:10px;white-space:nowrap;opacity:.7">세정액</div></div>')},
    ]})

# ---------- 3. 약병 안내 ----------
items.append({
    "id": "bottle", "group": "고칠 곳", "title": "약병 안내 (어느 병을 집을지)",
    "text": ("지금: ① 안내 빛이 '병 근처에 켜지는 작은 전등'이라 18cm 옆 병들까지 같이 밝아진다. 어느 병인지 가리키지 못한다. "
             "② 틀린 병(조색액)도 이름표가 똑같이 밝게 떠서 써도 되는 병처럼 보인다. "
             "③ '원액을 다 따랐으면 세정액을 따르자' 같은 안내는 게임 전체에서 한 번만 나온다. 둘째·셋째 약에서는 안 나온다."),
    "images": [{"src": I_MIX, "caption": "지금: 병들이 붙어 있어 빛이 여러 병에 닿는다"}, {"src": I_MIX2, "caption": "지금: 보관 병으로 옮길 때"}],
    "rules": ["병 이름표는 각자 이름으로 (현상액 원액, 세정액, 보관 병)", "순서: 원액 → 세정액 → 보관 병"],
    "alts": [
        {"n": 1, "name": "지금 집을 병 하나만 빛난다",
         "desc": "전등 대신 병 자체가 은은히 빛난다(유리 속에서 빛이 도는 느낌). 옆 병은 그대로 어둡다. 다 따르면 다음 병으로 빛이 옮겨 간다.",
         "html": screen(obj("현상액 타기") + bottles(glow=0))},
        {"n": 2, "name": "목표 줄이 지금 할 일만 말한다",
         "desc": "긴 목표 한 줄 대신, 단계마다 짧게 바뀐다. 약 세 개 모두에서 매번 나온다.",
         "html": screen(obj('<span data-show-line="bottle-2-o2">세정액 두 칸 따르기</span> <b style="color:#ffb84d">(1/2)</b>') + bottles(glow=4)),
         "lines": [{"key": "bottle-2-o1", "label": "목표 ①", "text": "현상액 원액 한 칸 따르기", "was": "현상액 원액과 세정액을 순서표 칸 수대로 실린더에 따르고, 보관 병을 눌러 담기"},
                   {"key": "bottle-2-o2", "label": "목표 ②", "text": "세정액 두 칸 따르기"},
                   {"key": "bottle-2-o3", "label": "목표 ③", "text": "현상액 보관 병에 옮겨 담기"}]},
        {"n": 3, "name": "생각 자막이 단계마다 말한다",
         "desc": "목표 줄은 '현상액 타기'로 짧게 두고, 도윤의 생각이 단계마다 한 줄씩 나온다. 지금은 첫 약에서만 나오던 것을 세 약 모두에서.",
         "html": screen(obj("현상액 타기") + bottles(glow=4) + thought("이제 세정액 두 칸.", "bottle-3-t2")),
         "lines": [{"key": "bottle-3-t1", "label": "생각 ①", "text": "현상액 원액부터."},
                   {"key": "bottle-3-t2", "label": "생각 ②", "text": "이제 세정액 두 칸."},
                   {"key": "bottle-3-t3", "label": "생각 ③", "text": "보관 병에 옮기자."}]},
        {"n": 4, "name": "엄마가 붙인 색 테이프로 짝을 짓는다",
         "desc": "원액 병과 그 보관 병에 같은 색 테이프가 감겨 있다(현상 노랑, 정지 파랑, 정착 초록). 조색액에는 테이프가 없다. 글 없이도 짝이 보인다.",
         "html": screen(obj("현상액 타기") + bottles(tape=True))},
        {"n": 5, "name": "틀린 병은 뒤로, 쓰는 순서대로 놓는다",
         "desc": "조색액 병을 선반 뒤쪽으로 빼서 손이 덜 가게 한다. 나머지는 쓰는 순서(현상 → 정지 → 정착 → 세정액)대로 왼쪽부터 놓는다. 이름표도 조색액은 흐리게.",
         "html": screen(obj("현상액 타기") + bottles(hide_wrong=True))},
        {"n": 6, "name": "실린더 옆에 지금까지 따른 칸 수",
         "desc": "따를 때 뜨는 '원액 한 칸' 자막을 실린더 옆에 계속 남긴다. 얼마나 따랐는지 잊지 않게.",
         "html": screen(obj("현상액 타기") + bottles() + '<div style="position:absolute;left:50%;bottom:66%;font-size:11px;color:#ffe2b0">원액 1 · 세정액 1/2</div>')},
    ]})

# ---------- 4. 환풍기 ----------
items.append({
    "id": "fan-when", "group": "환풍기", "pick": "one", "title": "환풍기: '일찍'과 '늦게'를 어디서 가를까",
    "text": ("지금은 숨겨진 점수(0~3)다. 단계마다 +0.13, 초마다 +0.0015, 실수 +0.35~0.45가 쌓이고, 갈림길에서 2.0 이상이면 취한 길이다. "
             "이것을 없애고 '일찍 고쳤나 / 늦게 고쳤나 / 끝내 안 고쳤나' 세 가지로만 나눈다. 먼저 '늦게'의 기준을 정한다."),
    "images": [{"src": I_FAN, "caption": "환풍기 스위치를 켜면 덜덜거리다 멈춘다 (b-04)"}],
    "rules": ["고치는 법은 처음부터 환풍기 아래 엄마 쪽지에 적혀 있다", "갈림길(첫 사진을 다 뽑은 순간)에서 길이 정해지고 그 뒤에는 바뀌지 않는다"],
    "alts": [
        {"n": 1, "name": "약을 타기 전까지가 '일찍'",
         "desc": "카메라를 찾고 약을 타기 시작하기 전에 고치면 일찍. 약 냄새를 맡기 시작한 뒤에 고치면 늦게. 약품을 여는 순간이 경계라 이야기로 설명이 쉽다."},
        {"n": 2, "name": "불을 끄기 전까지가 '일찍'",
         "desc": "약을 다 타고 불을 끄기 전까지 고치면 일찍. 깜깜한 데서 감고 탱크에 약을 붓는 동안이 가장 독한 때라는 설정."},
        {"n": 3, "name": "필름 세 컷을 보기 전까지가 '일찍'",
         "desc": "현상이 끝나 필름을 라이트박스에 올리기 전까지. 가장 너그럽다. 감정 장면(세 컷)부터는 맑은지 아닌지가 갈려 있다."},
        {"n": 4, "name": "시간으로: 멈춘 뒤 5분 안이 '일찍'",
         "desc": "단계가 아니라 시간으로 가른다. 느긋한 사람과 빠른 사람의 결과가 달라진다. 플레이어가 기준을 짐작하기는 어렵다."},
    ]})
items.append({
    "id": "fan-result", "group": "환풍기", "pick": "one", "title": "환풍기: 세 가지 상태에서 각각 무슨 일이 생기나",
    "text": "갈림길에서 어느 길로 가는지, 그 전에 어떤 증상을 겪는지.",
    "alts": [
        {"n": 1, "name": "늦게 = 겪고 나서 맑아진다",
         "desc": "늦게 고친 사람은 고치기 전까지 증상을 겪지만 갈림길에는 맑게 선다. 엔딩은 일찍 고친 사람과 같다.",
         "html": flow3("증상 없음.<br>갈림길: 맑음 → 희망 / 그대로 살기",
                       "고치기 전까지 숨소리·어지러움.<br>고치면 가라앉음.<br>갈림길: 맑음 → 희망 / 그대로 살기",
                       "증상이 점점 심해짐.<br>갈림길: 취함 → 찢어 버려 → 살해")},
        {"n": 2, "name": "늦게 = 맑지만 흔적이 남는다",
         "desc": "늦게 고치면 갈림길에서 맑게 서지만, 엄마 기억이 한 번 끊겨 들리고 아버지 목소리가 한 번 스친다. 엔딩은 같되 대사 몇 줄이 달라진다.",
         "html": flow3("증상 없음.<br>엄마 기억이 온전히 들림.<br>→ 희망 / 그대로 살기",
                       "증상 뒤 가라앉음.<br>엄마 기억 한 줄이 끊기고, 목소리가 한 번 스침.<br>→ 희망 / 그대로 살기",
                       "증상이 점점 심해짐.<br>→ 살해")},
        {"n": 3, "name": "늦게 = 희망 엔딩은 못 본다",
         "desc": "늦게 고치면 취하지는 않지만 남은 두 컷을 뽑을 기운이 없다. 그대로 살기 엔딩으로만 간다. 세 상태가 세 엔딩과 하나씩 짝이 된다.",
         "html": flow3("→ 희망 (세 컷 모두 인화)", "→ 그대로 살기 (한 장만 뽑고 나감)", "→ 살해")},
        {"n": 4, "name": "늦게 = 갈림길에서 흔들린다",
         "desc": "늦게 고치면 갈림길에서 '찢어 버려' 목소리가 한 번 들리지만 필름은 찢기지 않는다. 플레이어가 직접 뽑을지 문을 열지 고른다.",
         "html": flow3("갈림길이 조용함.<br>→ 희망 / 그대로 살기", "갈림길에서 목소리가 한 번.<br>그래도 고를 수 있음.<br>→ 희망 / 그대로 살기", "목소리가 화면을 채움.<br>→ 살해")},
    ]})
items.append({
    "id": "fan-mistake", "group": "환풍기", "pick": "one", "title": "환풍기: 점수를 없애면 실수(틀린 병, 집게 섞기)는 어떻게 하나",
    "text": "지금은 실수마다 점수가 +0.35~0.45 오른다. 점수가 없어지면 실수의 대가를 다시 정해야 한다.",
    "alts": [
        {"n": 1, "name": "실수는 그 자리의 연출로만",
         "desc": "기침, 눈 따가움, 냄새 혼잣말만 나온다. 엔딩에는 영향이 없다. 엔딩은 환풍기 하나로만 갈린다. 가장 단순하고 설명하기 쉽다."},
        {"n": 2, "name": "실수 세 번이면 한 단계 나빠진다",
         "desc": "일찍 고쳤어도 실수가 세 번 쌓이면 '늦게 고침'으로 내려간다. 환풍기를 고쳐도 조심해야 한다."},
        {"n": 3, "name": "환풍기를 안 고친 사람에게만 실수가 얹힌다",
         "desc": "환풍기가 돌면 실수해도 금방 빠진다(연출만). 안 고친 상태에서 실수하면 증상이 한 단계 앞당겨진다."},
        {"n": 4, "name": "큰 실수는 그 자리에서 되돌린다",
         "desc": "세 번 연달아 틀리면 그 단계 처음으로 돌아가는 지금 규칙만 남긴다. 엔딩에는 영향 없음."},
    ]})

# ---------- 5. 어지러운 화면 ----------
BREATH = [("dz-b1", "소리 자막", "[숨이 막힌다]"), ("dz-b2", "생각", "..숨이 잘 안 쉬어진다."), ("dz-b3", "생각", "공기가 무겁다."),
          ("dz-b4", "혼잣말", "..잠깐, 잠깐만."), ("dz-b5", "소리 자막", "[숨을 몰아쉰다]")]
items.append({
    "id": "dizzy", "group": "어지러운 화면", "title": "어지러운 화면이 계속 나오지 않게: 언제, 얼마나",
    "text": ("지금: 취하면(2.0 이상) 화면이 둘로 겹치고 좌우로 흔들리는 것이 한 번 켜지면 계속 간다. 숨소리와 이명도 계속 깔린다. "
             "이것을 '주기적으로 잠깐'으로 바꾸고, 그때마다 숨이 막힌다는 말을 붙인다. 엔딩 장면의 연출(찢어 버려, 살해 엔딩)은 그대로 둔다."),
    "images": [{"src": I_DRUNK, "caption": "지금: 겹쳐 흔들리는 화면이 계속된다"}],
    "rules": ["들여다보는 사진 둘레는 겹침에서 빼서 또렷하게 둔다", "깜짝 놀라게 하는 소리는 쓰지 않는다"],
    "alts": [
        {"n": 1, "name": "파도처럼: 40초마다 6초",
         "desc": "평소에는 화면이 깨끗하다. 40초마다 6초 동안 겹쳐 흔들리고, 그때 숨 자막이 한 줄 뜬다. 간격은 일정하다.",
         "html": timeline([(40, 6, .7), (86, 6, .7), (132, 6, .7), (174, 6, .7)], note="예: 3분 동안 4번")},
        {"n": 2, "name": "일을 하나 끝낼 때마다 4초",
         "desc": "시간이 아니라 행동에 맞춘다. 단계 하나를 끝내고 숨을 돌리는 순간에 4초 올라온다. 손으로 조작하는 동안에는 절대 안 나온다.",
         "html": timeline([(25, 4, .7), (70, 4, .7), (95, 4, .7), (150, 4, .7)], note="단계가 끝나는 순간에만")},
        {"n": 3, "name": "숨에 맞춰 짧게, 갈수록 잦게",
         "desc": "처음에는 60초에 한 번 2초. 갈림길에 가까워질수록 간격이 20초까지 줄고 길이는 5초까지 늘어난다. 점점 조여 오는 느낌.",
         "html": timeline([(30, 2, .4), (88, 3, .55), (128, 4, .75), (154, 5, .9), (174, 5, 1)], note="뒤로 갈수록 잦고 길게")},
        {"n": 4, "name": "가만히 서 있을 때만",
         "desc": "움직이거나 조작하는 동안에는 깨끗하다. 3초 넘게 멈춰 서면 천천히 올라오고, 다시 움직이면 가라앉는다. 플레이를 방해하지 않는다.",
         "html": timeline([(48, 9, .6), (120, 14, .8)], note="멈춰 선 동안만")},
        {"n": 5, "name": "평소에는 가장자리만, 겹침은 고비에서만",
         "desc": "평소 증상은 화면 가장자리가 어두워지는 것과 숨소리뿐. 둘로 겹치는 것은 정해진 고비 세 곳(필름 세 컷, 노크, 갈림길)에서만 잠깐씩 쓴다.",
         "html": timeline([(60, 5, .8), (118, 5, .8), (168, 8, 1)], note="정해진 장면 세 곳에서만")},
    ]})
items.append({
    "id": "dizzy-lines", "group": "어지러운 화면", "title": "어지러울 때 붙는 숨 막히는 말",
    "text": "어지러움이 올라올 때마다 아래 중 하나가 돌아가며 나온다. 고르고, 글을 고치거나 빼 달라. 여러 개를 고르면 모두 돌아가며 쓴다.",
    "rules": ["소리 자막은 [대괄호], 생각은 얇은 글, 혼잣말은 따옴표 없이"],
    "alts": [
        {"n": 1, "name": "소리 자막으로만",
         "desc": "글은 [대괄호] 소리 자막 한 줄. 숨소리 효과음과 함께.",
         "html": screen(cap('<span data-show-line="dz-b1">[숨이 막힌다]</span>')),
         "lines": [{"key": "dz-b1", "label": "소리 자막", "text": "[숨이 막힌다]"}, {"key": "dz-b5", "label": "소리 자막", "text": "[숨을 몰아쉰다]"}]},
        {"n": 2, "name": "도윤의 생각으로",
         "desc": "생각 자막이 몸 상태를 말한다. 무엇 때문인지 플레이어가 알아차리게 돕는다.",
         "html": screen(thought("숨이 잘 안 쉬어진다.", "dz-b2")),
         "lines": [{"key": "dz-b2", "label": "생각", "text": "..숨이 잘 안 쉬어진다."}, {"key": "dz-b3", "label": "생각", "text": "공기가 무겁다."},
                   {"key": "dz-b6", "label": "생각", "text": "머리가 띵하다."}]},
        {"n": 3, "name": "환풍기를 떠올리게",
         "desc": "숨이 막힐 때마다 생각이 환풍기 쪽으로 간다. 고치라고 시키지는 않는다.",
         "html": screen(thought("..환풍기 소리가 안 난다.", "dz-b7")),
         "lines": [{"key": "dz-b7", "label": "생각", "text": "..환풍기 소리가 안 난다."}, {"key": "dz-b8", "label": "생각", "text": "약 냄새가.. 이제 안 난다."}]},
        {"n": 4, "name": "혼잣말로 넘긴다",
         "desc": "도윤이 스스로 괜찮다고 넘긴다. '잠깐이면 돼'의 연장.",
         "html": screen(thought("..괜찮아. 거의 다 했어.", "dz-b9")),
         "lines": [{"key": "dz-b9", "label": "혼잣말", "text": "..괜찮아. 거의 다 했어."}, {"key": "dz-b4", "label": "혼잣말", "text": "..잠깐, 잠깐만."}]},
        {"n": 5, "name": "글 없이 소리와 화면만",
         "desc": "자막을 띄우지 않는다. 숨소리가 커졌다 잦아드는 것과 화면만으로."},
    ]})

# ---------- 6. 문서·영상 ----------
items.append({
    "id": "video", "group": "문서와 제출", "pick": "one", "title": "플레이 영상 다시 찍기",
    "text": ("위 고친 것이 들어간 빌드로 다시 찍는다. 제출 페이지에는 '프로젝트 실행 영상 링크' 하나를 넣게 되어 있다. "
             "지금 README에는 희망 엔딩·살해 엔딩 13분짜리 둘이 있다(11월 30일 빌드)."),
    "alts": [
        {"n": 1, "name": "희망·살해 둘 다 다시 (각 13분쯤)", "desc": "지금과 같은 구성. 제출 링크에는 희망 엔딩 영상을 넣고, README에 둘 다 둔다."},
        {"n": 2, "name": "세 엔딩 모두", "desc": "그대로 살기 엔딩까지 세 개. 환풍기 세 상태를 하나씩 보여 줄 수 있다."},
        {"n": 3, "name": "3분 요약 하나 + 전체 둘", "desc": "제출 링크용으로 핵심 장면만 이은 3분 요약을 따로 만든다. 평가자가 끝까지 안 봐도 된다. 전체 영상 둘은 README에."},
        {"n": 4, "name": "5분 요약 하나만", "desc": "전체 영상은 다시 찍지 않는다. 시작부터 갈림길까지 줄인 5분 영상 하나."},
    ]})
items.append({
    "id": "docs", "group": "문서와 제출", "single": True, "title": "README와 문서에서 고칠 것 (확인)",
    "text": "위 항목이 정해져 게임에 들어간 뒤에 한다. 빠진 것이 있으면 코멘트로.",
    "alts": [{"n": 1, "name": "이대로 고친다",
              "desc": ("① README 3장 '약품에 취하는 장치': 점수 표를 '일찍 / 늦게 / 안 고침' 세 상태 설명으로 바꿈\n"
                       "② README 2장: 약 타기 설명(종이·병 안내)과 그림 교체\n"
                       "③ README 맨 위 플레이 영상과 움직이는 그림 교체\n"
                       "④ 시나리오 3판, 확정 연출 체크리스트: 환풍기 규칙과 어지러움 연출 줄 고침\n"
                       "⑤ 발표 자료 슬라이드: 7·8번째 장(취하는 장치)과 문제와 해결 표 고침\n"
                       "⑥ 릴리스 v1.0: 새 빌드로 교체, '12월 2일 업데이트' 줄 추가\n"
                       "⑦ docs/작업노트에 12월 2일 마무리 기록 추가")}]})

# ---------- 7. 보고서 ----------
items.append({
    "id": "report-team", "group": "문서와 제출", "pick": "one", "title": "팀 공통 보고서 (T1~T5, 50점) 구성",
    "text": ("제출 페이지 기준: 팀 공통 보고서 PDF 1개(6MB 이하) + 팀원별 개인 보고서 PDF. 마감 12월 8일(화) 오후 3시.\n"
             "T1 기획 의도·목표 8점 / T2 핵심 기능 구현 15점(입력→처리→결과를 코드와 화면으로) / T3 사용 흐름·기본 완성도 12점 / "
             "T4 기획 대비 결과·한계 8점(완료·일부 완료·변경과 이유, 남은 한계를 정직하게) / T5 실행 안내·자료 연결 7점.\n"
             "커밋 횟수, 분량, AI 사용 횟수, 그래픽의 화려함은 점수가 아니라고 적혀 있다."),
    "rules": ["근거는 작업 기록, GitHub 기록, README, 시안 페이지 저장 기록에서 가져온다", "'AI가 다 했다' 식 표현은 쓰지 않는다. 무엇을 지시하고 결정했는지로 쓴다"],
    "alts": [
        {"n": 1, "name": "평가 항목 순서 그대로",
         "desc": ("제목을 T1~T5 그대로 달아 채점하기 쉽게 쓴다. 8쪽쯤.\n"
                  "T1 누구에게 어떤 경험을: 네 가지 약속, 만들 범위(방 하나, 인화 한 번)\n"
                  "T2 핵심 기능 셋을 입력→처리→결과로: ① 진행 목록 파일을 읽어 실행 ② 약 타기 칸 세기와 비율 확인 ③ 환풍기 상태로 엔딩 갈림. 각각 코드 위치와 화면\n"
                  "T3 타이틀부터 엔딩까지 흐름 그림, 목표 줄·생각 자막 안내, 설정·일시정지\n"
                  "T4 계획 대비 표(완료/일부/변경과 이유) + 남은 한계\n"
                  "T5 저장소·릴리스·영상·실행 방법·폴더 안내")},
        {"n": 2, "name": "맨 앞에 한 쪽 요약표 + 본문",
         "desc": "첫 쪽에 T1~T5마다 '어디를 보면 되는지'(쪽 번호, 파일, 영상 시각)를 표로 둔다. 본문은 1번과 같다. 채점자가 표만 보고 찾아갈 수 있다. 9쪽쯤."},
        {"n": 3, "name": "짧게 5쪽",
         "desc": "항목마다 한 쪽. 그림은 항목당 한두 장. 자세한 것은 README와 발표 자료 링크로 넘긴다."},
    ]})
items.append({
    "id": "report-me", "group": "문서와 제출", "single": True, "title": "개인 보고서 (I1~I5, 50점): 필요한 정보",
    "text": ("I1 담당 작업·기여 15점 / I2 기여 근거 10점(GitHub 파일·변경 기록과 맞는지) / I3 AI에게 질문하기 7점(조건을 어떻게 전달했고 왜 고쳐 다시 물었나) / "
             "I4 AI 답 판단·직접 확인 10점(채택·수정·버림과 확인 방법) / I5 문제 해결·마무리 8점.\n"
             "개인 보고서는 팀원마다 따로 낸다. 제출 칸은 팀원 2~4명이고 학번, 이름, GitHub ID, 역할을 적는다."),
    "rules": ["학번·이름 같은 개인 정보는 공개 저장소에 올리지 않는다 (PDF는 저장소 밖 폴더에 둔다)"],
    "ask": {"text": "개인 보고서는 누구 것까지 쓸까요? 팀원 구성과 각자 맡은 일을 코멘트에 적어 주세요 (이름은 PDF에만 들어갑니다).",
            "options": ["내 것만 쓴다 (팀원은 각자 쓴다)", "내 것 + 팀원 것 초안까지", "팀 구성부터 다시 알려 줄게요 (코멘트)"]},
    "alts": [{"n": 1, "name": "내 개인 보고서 구성안",
              "desc": ("I1 맡은 일: 기획·시나리오 결정, 작업 지시와 검수, 시안 선택, 플레이 테스트. 결과물이 어디에 쓰였나\n"
                       "I2 근거: 커밋 기록, 시안 페이지 저장 기록(3판 8번 저장), 작업 기록 날짜별 줄, 플레이 피드백 문서\n"
                       "I3 질문하기: 말로만 지시하던 것 → HTML 시안 페이지 방식으로 바꾼 이유와 예 (엄마 대사 연출, 약 타기 '20칸은 많다')\n"
                       "I4 판단·확인: 채택(흑백 연출), 수정(타이틀 글씨 위치), 버림(사실적 얼굴, 합성 효과음, 새 타이틀곡 12개). 직접 플레이와 시안·게임 대조로 확인\n"
                       "I5 문제 해결: 화면이 엉뚱한 곳을 봄, 보라색, 옛 빌드 업로드 → 시도·관찰·바꾼 것·남은 한계·배운 점")}]})

# ================= 2차 (1차 저장 반영, 2026-12-02) =================
def item(i):
    return next(x for x in items if x["id"] == i)


def chart(lit, dim_rest=True, glow=True):
    """순서표 그림 흉내: lit = 밝힐 줄 번호 목록 (0 제목, 1~3 비율, 4 빨간 줄, 5~6 필름·인화 시간)"""
    rows = ["<b>도윤이랑 약 타는 법</b>", "현상액은 세정액 두 칸에 원액 한 칸", "정지액은 세정액 네 칸에 원액 한 칸", "정착액은 세정액 세 칸에 원액 한 칸",
            "<span style='color:#b3261e'>원액 먼저, 세정액은 나중에.</span>", "필름은 현상 6분, 정지 30초, 정착 5분", "인화지는 현상 1분, 정지 10초, 정착 30초"]
    out = []
    for k, r in enumerate(rows):
        on = k in lit
        sty = "opacity:%s;%s" % ("1" if on or not dim_rest else ".35", "background:#ffe7b3;box-shadow:0 0 10px 4px #ffe7b3" if on and glow else "")
        out.append('<div style="%s">%s</div>' % (sty, r))
    return ('<div style="position:absolute;left:28%;top:8%;width:44%;background:#efe6cf;color:#2a2018;padding:8px 12px;font-size:11px;line-height:1.7;'
            'box-shadow:0 2px 10px #000a">' + "".join(out) + "</div>")


p = item("paper")
p["rev"] = 1
p["revnote"] = "코멘트대로 고칠 곳을 바로잡았다: 약 타는 도중 순서표를 보면 아래쪽 필름 시간 줄에 빛이 드는 것. 후보를 새로 짰다."
p["text"] = ("지금: 약을 타다가 벽의 순서표를 누르면, 도윤이 '필름은 현상 6분, 정지 30초…'를 읽으며 종이 아래쪽(필름·인화 시간) 줄에 차례로 빛이 든다. "
             "약을 타는 중인데 필름 이야기에 초점이 가고, 갑자기 아래 줄이 밝아져 이상하다. 비율이 적힌 윗줄은 읽지 않는다.\n"
             "(이 반응은 순서표를 처음 누를 때 한 번만 나오는데, 언제 누르든 같은 내용이다.)")
p["images"] = [{"src": I_SHEET, "caption": "순서표. 윗줄이 비율, 아랫줄이 필름·인화 시간"}]
p["alts"] = [
    {"n": 7, "name": "누르는 때에 맞는 줄을 읽는다",
     "desc": "약을 타기 전·타는 동안에 누르면 비율 세 줄과 빨간 줄을 읽고 그 줄에 빛이 든다. 약을 다 탄 뒤(현상·인화 때)에 누르면 지금처럼 시간 줄을 읽는다.",
     "html": screen(chart([2]) + thought("정지액은 세정액 네 칸에 원액 한 칸.", "paper-7-t2")),
     "lines": [{"key": "paper-7-t1", "label": "생각 (현상액 줄)", "text": "현상액은 세정액 두 칸에 원액 한 칸."},
               {"key": "paper-7-t2", "label": "생각 (정지액 줄)", "text": "정지액은 세정액 네 칸에 원액 한 칸."},
               {"key": "paper-7-t3", "label": "생각 (정착액 줄)", "text": "정착액은 세정액 세 칸에 원액 한 칸."},
               {"key": "paper-7-t4", "label": "생각 (빨간 줄)", "text": "원액 먼저, 세정액은 나중에."}]},
    {"n": 8, "name": "7과 같되 줄에 빛을 넣지 않는다",
     "desc": "읽는 내용은 7처럼 때에 맞춘다. 종이에 빛이 드는 연출은 없앤다. 종이는 가까이 본 그대로 두고, 생각 자막만 따라 읽는다.",
     "html": screen(chart([], dim_rest=False) + thought("현상액은 세정액 두 칸에 원액 한 칸."))},
    {"n": 9, "name": "약 탈 때는 지금 타는 약의 줄만",
     "desc": "약을 타는 동안 누르면 지금 타는 약 한 줄(예: 정지액)만 읽고 그 줄만 밝힌다. 다른 줄은 흐리게 둔다. 가장 짧다.",
     "html": screen(obj("정지액 타기") + chart([2]) + thought("정지액은 세정액 네 칸에 원액 한 칸."))},
]

b = item("bottle")
b["rev"] = 1
b["revnote"] = "코멘트의 세 가지를 반영해 다시 짰다: 병이 겹치는 것, 보관 병에 담기 안내, 이미 탄 약병."
b["text"] = ("코멘트로 받은 세 가지:\n① 약병을 들고 따르는 도중(병이 공중에 있을 때)에 조색액 같은 다른 병을 누르면 병끼리 겹친다.\n"
             "② 약을 다 따른 뒤 보관 병을 눌러야 한다는 것을 모를 가능성이 크다. 이때만 보관 병 위에 이름표처럼 할 일을 띄운다.\n"
             "③ 이미 다 탄 약병을 다시 누르면 '이 약은 이미 탔다'는 말이 나오고, 가까이 보기(확대)는 하지 않는다.\n"
             "①과 ③은 그대로 고친다. 아래 후보는 ②의 모양과 ③의 말을 고르는 것이다.")
b["images"] = [{"src": I_MIX2, "caption": "지금: 보관 병으로 옮길 때"}]
b["rules"] = ["병을 들고 따르는 동안에는 다른 병을 눌러도 반응하지 않는다 (병이 겹치지 않게)",
              "이미 다 탄 약병을 누르면 확대하지 않고 말만 나온다",
              "병 이름표는 각자 이름으로 (현상액 원액, 세정액, 보관 병)"]


def store_tag(t):
    return ('<div style="position:absolute;left:68%;bottom:55%;width:7%;text-align:center;font-size:12px;white-space:nowrap">'
            '<span style="color:#ffb84d">' + t + '</span></div>')


b["alts"] = [
    {"n": 7, "name": "보관 병 위에 '담기'만",
     "desc": "원액과 세정액을 다 따르면 현상액 보관 병 위에 이름표 자리로 '현상액 보관 병에 담기'가 뜬다. 다른 때는 지금처럼 이름만.",
     "html": screen(obj("현상액 타기") + bottles() + store_tag('<span data-show-line="bottle-7-tag">현상액 보관 병에 담기</span>')),
     "lines": [{"key": "bottle-7-tag", "label": "보관 병 위", "text": "현상액 보관 병에 담기"}]},
    {"n": 8, "name": "'담기' + 은은한 빛",
     "desc": "7과 같고, 그 보관 병 하나만 은은히 빛난다. 옆 보관 병은 어둡다.",
     "html": screen(obj("현상액 타기") + bottles(glow=10) + store_tag("현상액 보관 병에 담기"))},
    {"n": 9, "name": "'담기' + 따른 양",
     "desc": "보관 병 위에 따른 양까지 함께 띄운다. 맞게 탔는지 담기 전에 다시 볼 수 있다.",
     "html": screen(obj("현상액 타기") + bottles() + store_tag("현상액 보관 병에 담기<br><span style='color:#e9dccb;font-size:10px'>원액 1 · 세정액 2</span>"))},
]

items.insert(items.index(b) + 1, {
    "id": "bottle-done", "group": "고칠 곳", "pick": "one", "title": "이미 탄 약병을 다시 누르면 나오는 말",
    "text": "확대는 하지 않고, 아래 말이 생각 자막으로 한 번 나온다. 글을 고쳐도 된다.",
    "alts": [
        {"n": 1, "name": "약 이름을 말한다", "html": screen(bottles() + thought("현상액은 이미 탔다.", "bd-1")),
         "lines": [{"key": "bd-1", "label": "생각", "text": "현상액은 이미 탔다."}]},
        {"n": 2, "name": "짧게", "html": screen(bottles() + thought("이건 이미 했어.", "bd-2")),
         "lines": [{"key": "bd-2", "label": "생각", "text": "이건 이미 했어."}]},
        {"n": 3, "name": "다음 할 일까지", "html": screen(bottles() + thought("현상액은 됐다. 다음은 정지액.", "bd-3")),
         "lines": [{"key": "bd-3", "label": "생각", "text": "현상액은 됐다. 다음은 정지액."}]},
    ]})

fw = item("fan-when")
fw["alts"].append({"n": 5, "name": "필름 두 칸을 찢기 전까지가 '일찍'",
                   "badge": "코멘트",
                   "desc": "코멘트로 받은 기준. 갈림길에서 필름 두 칸을 찢기 전에 고치면 '일찍', 찢은 뒤에 고치면 '늦게', 끝까지 안 고치면 '안 고침'. "
                           "'세 상태' 항목에서 고른 3번과 이어 붙이면: 일찍 → 희망(세 컷 모두 인화), 늦게 → 그대로 살기, 안 고침 → 살해."})

dl = item("dizzy-lines")
for a in dl["alts"]:
    for ln in a.get("lines", []):
        if ln["key"] == "dz-b2":
            ln["text"] = "숨이 잘 안 쉬어진다."
dl["lrev"] = 1
item("report-me").pop("ask", None)  # 1차 답: 내 것만 쓴다

# ================= 3차 (12-02 저녁): 필름 감기의 '꺾임' =================
I_WIND = img("now_wind_drag.jpg", "docs/design_review/research/마무리_2026-12-02/review/img/now_wind_drag.jpg")


def mini(obj_t, cap_t="", th="", shift=0, tilt=0, note="", key=None):
    tr = "transform:translateY(%dpx) rotate(%sdeg);" % (shift, tilt) if (shift or tilt) else ""
    inner = ('<div style="position:absolute;inset:0;%s">' % tr
             + '<div style="position:absolute;left:34%;top:30%;width:32%;height:46%;border:1px solid #3a342d;border-radius:5px;background:#100e0c">'
             '<div style="position:absolute;left:22%;right:22%;top:-12%;height:22%;border-radius:50%;background:#1c1915"></div></div></div>'
             + '<div style="position:absolute;left:3%;top:5%;font-size:10px"><span style="color:#ffb84d">▍</span> ' + obj_t + '</div>'
             + (('<div style="position:absolute;left:4%;right:4%;bottom:22%;text-align:center;font-size:11px;line-height:1.35;color:#d1dbe6"'
                 + (' data-show-line="%s"' % key if key else "") + '>' + th + '</div>') if th else "")
             + (cap(cap_t) if cap_t else ""))
    return ('<div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:4px">' + screen(inner, DARK)
            + '<div style="font-size:11px;color:#bbb;font-family:\'Malgun Gothic\',sans-serif;text-align:center">' + note + '</div></div>')


def seq(*frames):
    return '<div style="display:flex;gap:6px">' + "".join(frames) + '</div>'


OBJ = "휠을 굴려 필름을 릴에 감기"
items.insert(0, {
    "id": "wind-kink", "group": "추가 (12-02 저녁)", "title": "필름 감기 중 '끼릭' 하고 화면이 아래를 봤다가 돌아오는 것",
    "text": ("지금: 왼쪽 버튼을 누른 채 좌우로 빠르게 감으면(두 번이 0.22초보다 빠르면) '필름이 꺾였다'로 친다. "
             "[끽] 소리와 함께 화면이 0.35초 흔들리는데, 깜깜한 화면에서는 아래를 봤다가 돌아오는 것처럼 보인다. "
             "그 뒤 \"필름이 꺾이는 소리다. 천천히 감아야 한다.\"가 나오지만 다른 소리 자막 뒤로 밀려 늦게 나올 때가 많다. "
             "감긴 칸이 줄거나 필름이 상하는 결과는 없다. 휠로 감을 때는 생기지 않는다.\n"
             "그래서 플레이어는 왜 화면이 움직였는지, 무엇을 잘못했는지 알 수 없다 (사용자 플레이 피드백)."),
    "images": [{"src": I_WIND, "caption": "지금: 불을 끄고 필름을 감는 화면 (빌드). 왼쪽 위 진행 숫자, 아래 소리 자막"}],
    "rules": ["불을 끈 동안 화면은 거의 까맣다", "휠 한 칸 = 한 칸, 8칸이면 끝 (12-01 확정)", "조작법 설명 글은 쓰지 않는다. 생각 자막과 목표 줄만"],
    "alts": [
        {"n": 1, "name": "꺾임을 없앤다",
         "desc": "너무 빠른 동작은 그냥 한 칸으로 치지 않는다(휠과 같은 규칙). 소리도 흔들림도 없다. 결과가 없는 경고를 빼서 헷갈릴 일이 없다. 가장 단순하다.",
         "html": seq(mini(OBJ + " (4/8)", "[드륵]", note="천천히 감음: 한 칸"),
                     mini(OBJ + " (4/8)", "", note="빠르게 휘저음: 아무 일 없음, 칸도 안 오름"),
                     mini(OBJ + " (5/8)", "[드륵]", note="다시 감으면 계속"))},
        {"n": 2, "name": "흔들림만 없애고 바로 말한다",
         "desc": "화면은 움직이지 않는다. [끽] 소리와 함께 생각이 기다리지 않고 바로 나온다(다른 자막보다 먼저). 칸은 줄지 않는다.",
         "html": seq(mini(OBJ + " (4/8)", "[드륵]", note="감는 중"),
                     mini(OBJ + " (4/8)", "[끽]", "필름이 꺾이는 소리다. 천천히 감아야 한다.", note="빠르게: 소리 + 생각이 바로", key="wk-2"),
                     mini(OBJ + " (5/8)", "[드륵]", note="천천히 다시")),
         "lines": [{"key": "wk-2", "label": "생각", "text": "필름이 꺾이는 소리다. 천천히 감아야 한다."}]},
        {"n": 3, "name": "꺾이면 한 칸이 줄어든다",
         "desc": "흔들림 없이 [끽] + 생각, 그리고 진행 숫자가 한 칸 내려간다(4/8 → 3/8). 빨리 감으면 손해라는 것이 숫자로 보인다.",
         "html": seq(mini(OBJ + " (4/8)", "[드륵]", note="감는 중"),
                     mini(OBJ + " <b style='color:#ff8a80'>(3/8)</b>", "[끽]", "꺾였다. 한 바퀴 풀고 다시.", note="빠르게: 한 칸 뒤로", key="wk-3"),
                     mini(OBJ + " (4/8)", "[드륵]", note="천천히 다시")),
         "lines": [{"key": "wk-3", "label": "생각", "text": "꺾였다. 한 바퀴 풀고 다시."}]},
        {"n": 4, "name": "손이 잠깐 멈춘다",
         "desc": "꺾이면 0.6초 동안 감기가 먹지 않는다(손을 멈추고 필름을 바로잡는 시간). 화면은 고정, [끽] 소리와 짧은 생각만. 칸은 줄지 않는다.",
         "html": seq(mini(OBJ + " (4/8)", "[드륵]", note="감는 중"),
                     mini(OBJ + " (4/8)", "[끽]", "..천천히.", note="빠르게: 0.6초 안 감김", key="wk-4"),
                     mini(OBJ + " (5/8)", "[드륵]", note="다시 감김")),
         "lines": [{"key": "wk-4", "label": "생각", "text": "..천천히."}]},
        {"n": 5, "name": "감기 전에 엄마 말로 미리 알려 준다",
         "desc": "불을 끄기 전, 엄마 목소리가 한 줄 떠오른다(흑백 연출). 그 뒤 빨리 감으면 2번처럼 소리와 생각만 나온다(흔들림 없음). 플레이어가 '빨리 감으면 안 된다'를 미리 안다.",
         "html": seq(mini("불을 끄고 필름을 릴에 감기", "", "", note="불 끄기 직전"),
                     '<div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:4px">'
                     + screen('<div style="position:absolute;left:0;right:0;bottom:12%;text-align:center;font-size:12px"><span style="color:#ffb84d">엄마</span> '
                              '<span data-show-line="wk-5m">릴은 천천히 감아. 급하면 필름이 꺾여.</span></div>',
                              "radial-gradient(ellipse at 50% 40%,#555 0%,#222 60%,#0b0b0b 100%)")
                     + '<div style="font-size:11px;color:#bbb;font-family:\'Malgun Gothic\',sans-serif;text-align:center">엄마 기억 한 줄 (흑백)</div></div>',
                     mini(OBJ + " (4/8)", "[끽]", "필름이 꺾이는 소리다.", note="빠르게 감으면: 소리 + 생각")),
         "lines": [{"key": "wk-5m", "label": "엄마", "text": "릴은 천천히 감아. 급하면 필름이 꺾여."}]},
    ]})

data = {"id": "jamsang-final-1202", "title": "잠상 마무리 시안", "build": "3차 (2026-12-02 저녁)",
        "intro": "마무리 작업에서 바꿀 것을 모았다. 항목마다 후보를 보고 마음에 드는 것에 표시하고, 코멘트를 달고, 글을 고쳐 저장하면 된다. 여러 개를 고르면 합쳐 달라는 뜻으로 읽는다. 정해진 것만 게임에 넣는다.",
        "items": items}
json.dump(data, open(os.path.join(OUT, "data.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(items), "items", sum(len(i["alts"]) for i in items), "alts")
