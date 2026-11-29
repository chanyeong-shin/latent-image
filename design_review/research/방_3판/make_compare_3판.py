# 단계마다 "시안 그림 | 게임 캡처"를 나란히 붙인 대조 그림 (2026-11-29)
#   python make_compare_3판.py   (레포 루트에서)  -> design_review/research/대조_3판/<단계>.jpg
# 왼쪽: 시안 페이지의 그림(design_review/v5/img/<단계>_*.jpg, 없으면 '그림 없음') + 고른 시안의 연출 시간표(글)
# 오른쪽: 게임 캡처(unity/Assets/Screenshots/flow3_v3/<판>/NNN_<단계>_*.png) 가운데 고르게 뽑은 여섯 장
import io, os, re, glob, json
from PIL import Image, ImageDraw, ImageFont

FONT = r'C:\Windows\Fonts\malgunbd.ttf'
f_h = ImageFont.truetype(FONT, 20); f_t = ImageFont.truetype(FONT, 13); f_s = ImageFont.truetype(FONT, 12)
OUT = 'design_review/research/대조_3판'
SHOTS = 'unity/Assets/Screenshots/flow3_v3'
RUNS_FOR = {'j-01': ['A'], 'j-03': ['A'], 'j-02': ['B'], 'j-06': ['C1', 'C2'], 'k-05': ['B', 'C1', 'C2'], 'j-05': ['A', 'B', 'C1']}
# steps whose pictures carry another step's name in the game log
ALIAS = {'a-01': ['x'], 'j-05': ['x'], 'k-05': ['c-01', 'i-01'], 'k-04': ['h-02p3'], 'd-03': ['c-01'], 'd-04': ['c-01'], 'l-02': ['c-01'], 'k-01': ['h-02', 'h-03'], 'k-03': ['h-03'], 'l-04': ['h-01p2', 'd-02']}

chk = io.open('확정_연출_체크리스트.md', encoding='utf-8').read()
steps = re.findall(r'^## ([a-l]-\d\d) (.*)$', chk, re.M)
alts = {}
for f in glob.glob('design_review/research/v5_시안/r5_*.json'):
    alts.update(json.load(io.open(f, encoding='utf-8')))


def notes(step):
    m = re.search(r'## ' + re.escape(step) + r' .*?\n(.*?)(?=\n## |\Z)', chk, re.S)
    ns = [int(x) for x in re.findall(r'### 시안 (\d+)', m.group(1))] if m else []
    out = []
    for a in alts.get(step, {}).get('alts', []):
        if a['n'] in ns:
            out.append('시안 %d: %s' % (a['n'], a['name']))
            out += [x['text'] for x in a['tl'] if x['op'] == 'note']
    return out


def wrap(d, text, font, width):
    lines, cur = [], ''
    for ch in text:
        if d.textlength(cur + ch, font=font) > width:
            lines.append(cur); cur = ch
        else:
            cur += ch
    return lines + [cur]


def game_shots(step):
    keys = [step.replace('#', 'p')] + ALIAS.get(step, [])
    runs = RUNS_FOR.get(step, ['A', 'B', 'C1', 'C2'])
    found = []
    for r in runs:
        for f in sorted(glob.glob(os.path.join(SHOTS, r, '*.png'))):
            p = os.path.basename(f)[:-4].split('_', 2)
            if len(p) < 3 or p[2].startswith('aim_'):
                continue
            if p[1] in keys or (p[1].split('p')[0] == step and step not in ('h-02', 'h-01', 'j-06')) or (step in ('h-02', 'h-01', 'j-06') and p[1].startswith(step)):
                found.append(f)
        if len(found) >= 6:
            break
    if step == 'a-01':
        found = [f for f in found if 'title' in f or 'start_red' in f]
    if len(found) > 6:
        idx = [round(i * (len(found) - 1) / 5) for i in range(6)]
        found = [found[i] for i in idx]
    return found


def main():
    os.makedirs(OUT, exist_ok=True)
    for step, title in steps:
        refs = sorted(glob.glob('design_review/v5/img/%s_*.jpg' % step))[:3]
        shots = game_shots(step)
        ns = notes(step)
        W, LW = 2000, 760
        tmp = Image.new('RGB', (10, 10)); dd = ImageDraw.Draw(tmp)
        tl = []
        for n in ns:
            tl += wrap(dd, '· ' + n, f_s, LW - 20)
        ref_h = sum(int(im.height * (LW - 20) / im.width) + 8 for im in map(Image.open, refs)) if refs else 40
        cw = (W - LW - 30) // 2
        ch = int(cw * 582 / 1206) + 22
        H = max(60 + ref_h + len(tl) * 16 + 20, 60 + ((len(shots) + 1) // 2) * ch + 20, 200)
        sheet = Image.new('RGB', (W, H), (16, 16, 18)); d = ImageDraw.Draw(sheet)
        d.text((10, 8), '%s  %s' % (step, title), fill=(255, 236, 190), font=f_h)
        d.text((10, 36), '시안 (고른 안의 그림과 연출 시간표)', fill=(240, 210, 130), font=f_t)
        d.text((LW + 20, 36), '게임 캡처 (flow3_v3)' + ('' if shots else ' : 이 단계 이름으로 찍힌 화면 없음'), fill=(240, 210, 130), font=f_t)
        y = 60
        if not refs:
            d.text((10, y), '시안 그림 없음 (움직이는 시안: 시간표만)', fill=(150, 150, 150), font=f_t); y += 40
        for f in refs:
            im = Image.open(f).convert('RGB'); r = (LW - 20) / im.width
            im = im.resize((LW - 20, int(im.height * r))); sheet.paste(im, (10, y)); y += im.height + 8
        for line in tl:
            d.text((10, y), line, fill=(210, 210, 210), font=f_s); y += 16
        for i, f in enumerate(shots):
            x, yy = LW + 20 + (i % 2) * (cw + 10), 60 + (i // 2) * ch
            im = Image.open(f).convert('RGB').resize((cw, ch - 22)); sheet.paste(im, (x, yy + 18))
            d.text((x + 2, yy), os.path.basename(os.path.dirname(f)) + ' ' + os.path.basename(f)[:-4][:50], fill=(200, 200, 200), font=f_s)
        sheet.save(os.path.join(OUT, step + '.jpg'), quality=85)
    print(len(steps), 'sheets in', OUT)


main()
