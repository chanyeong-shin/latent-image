# 단계마다 "왼쪽 시안 프레임 | 오른쪽 같은 순간의 게임 캡처"를 줄마다 나란히 붙인 대조 그림 (2026-11-29, 4차 → 5차 구도 맞춤 뒤 flow3_v5로 다시 만듦)
#   python docs/design_review/research/방_3판/make_compare_3판.py   (레포 루트에서)  -> docs/design_review/research/대조_3판/<단계>.jpg
# 왼쪽: docs/design_review/research/시안_프레임/<단계>/alt<번호>_<초>s.jpg (목록.md 에 그 프레임에 보이는 글이 적혀 있다)
# 오른쪽: unity/Assets/Screenshots/flow3_v4/<판>/ 의 캡처. 짝짓기:
#   1) 시안 프레임에 보이는 글과 같은 글이 게임 기록(log.tsv)에 찍힌 직후(3초 안)의 캡처
#   2) 없으면 그 단계 이름으로 찍힌 캡처 가운데, 순서가 같은 자리의 것
# 줄 아래 작은 글: 시안 프레임 파일 / 게임 캡처 파일 + 짝지은 근거(글 일치 · 순서)
import io, os, re, glob
from PIL import Image, ImageDraw, ImageFont

FONT = r'C:\Windows\Fonts\malgunbd.ttf'
f_h = ImageFont.truetype(FONT, 20); f_s = ImageFont.truetype(FONT, 12)
OUT = 'docs/design_review/research/대조_3판'
REF = 'docs/design_review/research/시안_프레임'
SHOTS = 'unity/Assets/Screenshots/flow3_v6'      # 6차(2026-11-30 타이틀·시작 색감·목표 줄·문 닫기 고친 뒤). M2/M4/M6은 v5를 복사해 씀
RUNS = ['A', 'B', 'C1', 'C2', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6']   # M*: 한 장면만 따로 본 실행(뿌예지는 글, 틀렸을 때, 취한 큰 불, 흰 금, 급하게 감기)
RUNS_FOR = {'j-01': ['A', 'M5'], 'j-03': ['A'], 'j-02': ['B'], 'j-06': ['C1', 'C2'], 'k-05': ['C2', 'B', 'C1'], 'j-05': ['A', 'B', 'C1'], 'a-02': ['A'], 'a-03': ['M1', 'A'],
            'l-02': ['C1'], 'l-03': ['A'], 'd-04': ['C1'], 'l-04': ['M2', 'M3'], 'k-03': ['M2'], 'k-01': ['M6', 'M2', 'A'], 'k-02': ['M2', 'M4', 'A'], 'i-01': ['A', 'B', 'M4'],
            'f-01': ['A', 'M6'], 'e-01': ['A', 'M6'], 'h-01': ['A', 'M3'], 'l-01': ['A', 'M2']}
ALIAS = {'a-01': ['x'], 'a-02': ['x', 'h-01'], 'j-05': ['x'], 'k-05': ['c-01', 'i-01'], 'k-04': ['h-02p3'], 'd-04': ['c-01', 'd-02'], 'l-02': ['d-02', 'c-01'],
         'k-01': ['h-01', 'h-02', 'h-03', 'h-01p2'], 'k-02': ['h-01p2', 'h-02p3', 'i-01'], 'k-03': ['h-01p2', 'h-03'], 'l-04': ['h-01p2', 'd-02'], 'l-01': ['d-02', 'd-01'], 'l-03': ['h-02'], 'b-05': ['b-01', 'b-02']}
MAXROWS = 10


def frames(step):
    """[(file, [texts on screen])] of the chosen 시안, from 목록.md"""
    txt = io.open(os.path.join(REF, '목록.md'), encoding='utf-8').read()
    m = re.search(r'^## ' + re.escape(step) + r' .*?\n(.*?)(?=^## |\Z)', txt, re.S | re.M)
    out = []
    if not m: return out
    for line in m.group(1).split('\n'):
        mm = re.match(r"- `(alt[^`]+)`(.*)", line)
        if not mm: continue
        seen = mm.group(2).split('보이는 글:')[-1] if '보이는 글:' in mm.group(2) else ''
        texts = re.findall(r"'([^']+)'", seen)
        f = os.path.join(REF, step, mm.group(1))
        if os.path.exists(f): out.append((f, texts))
    return out


def norm(s):
    return re.sub(r'[\s\[\]\.\,\!\?…]+', '', s)


def load_run(run):
    """events [(t, text)], shots [(t, file, stepkey)]"""
    p = os.path.join(SHOTS, run, 'log.tsv')
    ev, sh = [], []
    if not os.path.exists(p): return ev, sh
    for line in io.open(p, encoding='utf-8'):
        c = line.rstrip('\n').split('\t')
        if len(c) < 5: continue
        try: t = float(c[0])
        except ValueError: continue
        if c[3] == 'shot':
            f = os.path.join(SHOTS, run, c[4])
            if os.path.exists(f): sh.append((t, f, c[4].split('_')[1] if '_' in c[4] else ''))
        elif c[3].startswith('line') or c[3] in ('caption', 'voice', 'news', 'objective'):
            ev.append((t, norm(c[4])))
    return ev, sh


LOGS = {r: load_run(r) for r in RUNS}


def step_shots(step, runs):
    keys = [step.replace('#', 'p')] + ALIAS.get(step, [])
    found = []
    for r in runs:
        for t, f, key in LOGS[r][1]:
            name = os.path.basename(f)
            if '_aim_' in name: continue
            if key in keys or key.split('p')[0] == step: found.append((r, t, f))
    return found


def match(step, fr):
    runs = RUNS_FOR.get(step, RUNS)
    pool = step_shots(step, runs)
    rows, used = [], set()
    for i, (f, texts) in enumerate(fr):
        got, why = None, ''
        for tx in texts:
            n = norm(tx)
            if len(n) < 2: continue
            for r in runs:
                ev, sh = LOGS[r]
                for t, e in ev:
                    if n in e or e in n and len(e) > 3:
                        cand = [(st, sf) for st, sf, key in sh if 0.2 <= st - t <= 3.2 and sf not in used and '_aim_' not in os.path.basename(sf)]
                        # the same words can come up in another step: prefer a shot that carries this step's name
                        mine = [c for c in cand if any(c[1] == p[2] for p in pool)]
                        cand = mine or (cand if step in ALIAS or not pool else [])
                        if cand: got, why = cand[0][1], "글 일치 '%s'" % tx[:18]; break
                if got: break
            if got: break
        rows.append([f, got, why])
        if got: used.add(got)
    # the rest by order among this step's shots
    free = [p for p in pool if p[2] not in used]
    empty = [r for r in rows if r[1] is None]
    for k, r in enumerate(empty):
        if not free: break
        j = round(k * (len(free) - 1) / max(1, len(empty) - 1)) if len(empty) > 1 else 0
        r[1], r[2] = free[j][2], '순서로 짝지음'
    return rows


def main():
    os.makedirs(OUT, exist_ok=True)
    chk = io.open('docs/기획/확정_연출_체크리스트.md', encoding='utf-8').read()
    steps = re.findall(r'^## ([a-l]-\d\d) (.*)$', chk, re.M)
    n_text = n_order = n_none = 0
    for step, title in steps:
        fr = frames(step)
        if len(fr) > MAXROWS:
            idx = sorted(set(round(i * (len(fr) - 1) / (MAXROWS - 1)) for i in range(MAXROWS)))
            fr = [fr[i] for i in idx]
        rows = match(step, fr)
        cw = 560; ch = int(cw * 618 / 1280); rh = ch + 20
        W = 30 + cw * 2; H = 70 + len(rows) * rh + 10
        sheet = Image.new('RGB', (W, max(H, 160)), (16, 16, 18)); d = ImageDraw.Draw(sheet)
        d.text((10, 8), '%s  %s' % (step, title), fill=(255, 236, 190), font=f_h)
        d.text((10, 40), '왼쪽: 시안 프레임 (시안_프레임/%s)' % step, fill=(240, 210, 130), font=f_s)
        d.text((20 + cw, 40), '오른쪽: 같은 순간의 게임 캡처 (flow3_v6)', fill=(240, 210, 130), font=f_s)
        y = 62
        for f, g, why in rows:
            sheet.paste(Image.open(f).convert('RGB').resize((cw, ch)), (10, y))
            d.text((12, y + ch + 2), os.path.basename(f), fill=(170, 170, 170), font=f_s)
            if g:
                im = Image.open(g).convert('RGB'); gh = int(cw * im.height / im.width)
                im = im.resize((cw, gh)); sheet.paste(im.crop((0, 0, cw, min(gh, ch))), (20 + cw, y))
                d.text((22 + cw, y + ch + 2), '%s/%s  (%s)' % (os.path.basename(os.path.dirname(g)), os.path.basename(g)[:-4][:44], why), fill=(170, 170, 170), font=f_s)
                if why.startswith('글'): n_text += 1
                else: n_order += 1
            else:
                d.text((30 + cw, y + ch // 2), '게임 캡처 없음', fill=(200, 120, 120), font=f_s); n_none += 1
            y += rh
        sheet.save(os.path.join(OUT, step + '.jpg'), quality=84)
    print(len(steps), 'sheets in', OUT, '| pairs by text', n_text, 'by order', n_order, 'missing', n_none)


main()
