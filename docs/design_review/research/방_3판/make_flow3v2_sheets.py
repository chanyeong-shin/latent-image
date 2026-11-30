# 3판 새 방 실행 확인 화면 모아 보기 (2026-11-29)
#   python make_flow3v2_sheets.py <out.jpg> "<제목>" <run 폴더> [<run 폴더> ...]
# run 폴더 = unity/Assets/Screenshots/flow3_v2/<판>/  (Flow3Play 가 찍은 NNN_<단계>_<무엇>.png 와 log.tsv)
# 칸마다 위에 "번호 단계 · 한 일", 아래에 그 순간 화면에 나온 글(log.tsv)을 적는다. 조준만 한 화면(aim_)은 뺀다.
import sys, os, glob
from PIL import Image, ImageDraw, ImageFont

FONT = r'C:\Windows\Fonts\malgunbd.ttf'
COLS, CW = 5, 400
f_head = ImageFont.truetype(FONT, 13)
f_text = ImageFont.truetype(FONT, 12)
f_title = ImageFont.truetype(FONT, 24)

WHAT = {'did': '누름', 'say': '글', 'gesture': '손 조작', 'timer': '타이머', 'stairs': '계단', 'title': '타이틀', 'after': '뒤',
        'look': '바라봄', 'fan': '환풍기', 'breaker': '두꺼비집', 'intro': '계단', 'nostand': '설 자리 없음', 'aimfail': '조준 실패', 'stuck': '멈춤', 'noeffect': '반응 없음'}


def read_log(folder):
    rows = []
    p = os.path.join(folder, 'log.tsv')
    if not os.path.exists(p):
        return rows
    for line in open(p, encoding='utf-8'):
        a = line.rstrip('\n').split('\t')
        if len(a) >= 5:
            try:
                rows.append((float(a[0]), a[1], a[2], a[3], a[4]))
            except ValueError:
                pass
    return rows


def tiles_of(folder):
    rows = read_log(folder)
    shot_at = {r[4]: (i, r) for i, r in enumerate(rows) if r[3] == 'shot'}
    out = []
    run = os.path.basename(os.path.normpath(folder))
    for f in sorted(glob.glob(os.path.join(folder, '*.png'))):
        name = os.path.basename(f)
        stem = name[:-4]
        parts = stem.split('_', 2)
        if len(parts) < 3 or parts[2].startswith('aim_'):
            continue
        num, step, what = parts
        kind = what.split('_')[0]
        target = what[len(kind) + 1:] if '_' in what else ''
        said, intox = '', ''
        if name in shot_at:
            i, r = shot_at[name]
            intox = r[2]
            for j in range(i - 1, max(-1, i - 14), -1):
                t, _, _, k, text = rows[j]
                if r[0] - t > 3.2:
                    break
                if k.startswith('line') or k in ('caption', 'voice'):
                    who = k.split(':')[-1] if k.count(':') == 2 else ''
                    said = (who + ': ' if who else '') + text
                    break
        head = f'{run} {num}  {step.replace("p", "#") if step[-2:-1] == "p" else step}  ·  {WHAT.get(kind, kind)} {target}'.strip()
        if intox:
            head += f'   취함 {intox}'
        out.append((f, head, said))
    return out


def main():
    out, title, folders = sys.argv[1], sys.argv[2], sys.argv[3:]
    tiles = []
    for fo in folders:
        tiles += tiles_of(fo)
    if not tiles:
        print('no pictures'); return
    im0 = Image.open(tiles[0][0])
    th = int(im0.height * CW / im0.width)
    ch = th + 40
    rows = (len(tiles) + COLS - 1) // COLS
    sheet = Image.new('RGB', (COLS * CW, rows * ch + 44), (16, 16, 18))
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), title, fill=(255, 236, 190), font=f_title)
    for k, (f, head, said) in enumerate(tiles):
        x, y = (k % COLS) * CW, 44 + (k // COLS) * ch
        im = Image.open(f).convert('RGB').resize((CW - 4, th))
        sheet.paste(im, (x + 2, y + 18))
        d.text((x + 4, y + 2), head[:62], fill=(240, 210, 130), font=f_head)
        if said:
            d.text((x + 4, y + 20 + th), said[:44], fill=(225, 225, 225), font=f_text)
    sheet.save(out, quality=86)
    print(out, sheet.size, len(tiles), 'tiles')


main()
