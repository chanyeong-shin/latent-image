# 확정_연출_체크리스트.md 에 확인 결과를 적는다 (2026-11-29, 레포 루트에서 실행)
#  - 글 줄: flow3_v3 실행 기록(log.tsv)에 그 글이 화면에 나온 것으로 찍혀 있으면 [x]. 종이 글은 종이 그림을 화면에서 읽은 것만.
#  - 연출 줄: 화면을 직접 본 번호(SEEN)만 [x]. 나머지는 [ ] 그대로 두고 이유를 줄 끝에 적는다.
import io, re, glob

SEEN = set([1, 2, 4, 10, 11, 12, 14, 18, 19, 20, 22, 23, 24, 25, 27, 28, 29, 30, 33, 35, 36, 37, 38, 39, 40, 41, 42, 45, 46,
            49, 50, 51, 52, 53, 61, 66, 67, 70, 71, 72, 89, 91, 105, 110, 111, 112, 113, 115, 116, 120, 123, 124, 126,
            128, 129, 130, 131, 132, 135, 136, 137, 140, 141, 142, 148, 149, 160, 161, 162, 164, 165, 166, 168, 174,
            186, 187, 200, 202, 203, 205, 226, 233, 247, 248, 249, 253, 254, 257, 259, 261, 271, 281])
EXTRA = {}   # filled by the caller's edits below when later runs show more

WHY_STEP = {
    'a-02': '설정 화면은 이번에 손대지 못함(옛 모습 그대로)',
    'd-01': '엄마 기억 그림자 컷 없음(글만 나옴)',
    'd-03': '쪽지를 훑는 시선 연출 없음(쪽지는 벽에 있고 가까이 보면 읽힘)',
    'j-05': '엔딩 그림에서 타이틀로 녹아드는 전환 없음(검정을 거쳐 타이틀 방이 다시 떠오름)',
    'l-03': '엄마 그림자 컷 없음(3초 바라보면 글 한 줄만)',
    'l-01': '따로 장면으로 확인하지 않음(글 모양은 옛 것 그대로)',
    'i-01': '엄마 그림자 컷 없음',
}
WHY = '이번에 넣지 못했거나 화면에서 확인하지 못함'
PAPER_SEEN = ['도윤이랑 약 타는 법', '현상액은 물 둘에 약 하나', '정지액은 스무 칸에 한 칸', '정착액은 다섯 칸에 한 칸', '정지액은 꼭 물 먼저',
              '뚜껑은 쓰고 바로 닫아', '필름은 현상 6분', '인화지는 현상 1분', '순서 건너뛰면', '집게는 자기 트레이에만 써', '환풍기 안 돌면', '먼지 끼면',
              '머리 아프면', '환   기', '작업 중에는 환풍기를', '환풍기가 멈추면', '냄새가 진해지면', '필름 다 감고 열 것', '밑 단추 먼저', '현상액', '정지액', '정착액', '조색액', '세정액',
              '병은 쓰고 바로 닫기', '나갈 때 물 잠그기']
MENU_SEEN = ['잠   상', '닫 힌  방 의  기 억', '게임 시작', '설정', '종료']
LABEL_SEEN = ['철문 손잡이', '빗장', '안전등', '환풍기 스위치', '그날 카메라', '엄마의 순서표', '전구 줄', '집게', '약병 라벨']


def main(extra_seen=()):
    said = set()
    for f in glob.glob('unity/Assets/Screenshots/flow3_v3/*/log.tsv'):
        for line in io.open(f, encoding='utf-8', errors='ignore'):
            a = line.rstrip('\n').split('\t')
            if len(a) >= 5 and (a[3].startswith('line') or a[3] in ('caption', 'voice', 'objective')):
                said.add(a[4].strip())
    p = '확정_연출_체크리스트.md'
    lines = io.open(p, encoding='utf-8').read().split('\n')
    out, n, step, nx, tot = [], 0, '', 0, 0
    seen = SEEN | set(extra_seen)
    i = 0
    while i < len(lines):
        l = lines[i]
        m = re.match(r'^## ([a-l]-\d\d) ', l)
        if m: step = m.group(1)
        l = re.sub(r'  — \(.*\)$', '', l)
        l = l.replace('- [x] ', '- [ ] ')
        if l.startswith('- [ ] 연출'):
            n += 1; tot += 1
            if n in seen: l = l.replace('- [ ] ', '- [x] ', 1); nx += 1
            else: l += '  — (' + WHY_STEP.get(step, WHY) + ')'
        elif l.startswith('- [ ] 글('):
            tot += 1
            kind, text = re.match(r'^- \[ \] 글\((.*?)\): ?(.*)$', l).groups()
            # a text over several lines (paper): only its first line is on this row
            ok = text.strip() in said
            if kind == '종이': ok = any(text.strip().startswith(x) for x in PAPER_SEEN)
            if kind == '메뉴': ok = text.strip() in MENU_SEEN and step == 'a-01'
            if kind == '이름표': ok = text.strip() in LABEL_SEEN
            if kind == '효과음' and not ok: ok = text.strip() in said
            if ok: l = l.replace('- [ ] ', '- [x] ', 1); nx += 1
            else:
                why = '이번 실행 화면에 나오지 않음'
                if kind == '이름표': why = '게임에 이 이름표가 없음'
                if kind == '이름표' and text.strip() == '호박색 필터': why = '게임에 넣었으나 화면에서 확인하지 못함'
                if kind == '메뉴': why = WHY_STEP.get(step, why)
                # do not append to a multi-line paper text's first row if the next row continues it
                l += '  — (' + why + ')'
        out.append(l); i += 1
    io.open(p, 'w', encoding='utf-8', newline='').write('\n'.join(out))
    print('checked', nx, 'of', tot)


if __name__ == '__main__':
    import sys
    main([int(x) for x in sys.argv[1:]])
