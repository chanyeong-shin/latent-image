# 새 방을 게임 불빛에서 보고 적은 문제 목록 한 장 (2026-11-29)
#   python make_flow3v2_problems.py <그림 폴더> <out.jpg>
# 그림 폴더의 파일 이름 = 아래 목록의 키.png
import sys, os
from PIL import Image, ImageDraw, ImageFont

FONT = r'C:\Windows\Fonts\malgunbd.ttf'
f_h = ImageFont.truetype(FONT, 15)
f_t = ImageFont.truetype(FONT, 13)
f_title = ImageFont.truetype(FONT, 24)

ITEMS = [
    ('01a', '1. 붉은 불 아래 붉은 펜 글씨 (고치기 전 상태 그대로)', '붉은 안전등에서 빨간 펜 줄이 종이에 묻혀 안 읽힌다 → 규칙을 넣음(오른쪽)'),
    ('01b', '1-고침. 가까이 볼 때 종이만 제 색', '방은 붉은 채 종이는 크림색, 검은 줄·빨간 줄이 구분된다. 해결'),
    ('16', '2. 카메라 딱지', '딱지가 5×1.8cm라 눈앞에 들어도 글이 작다. 자막 두 줄을 남겨 둠'),
    ('03', '3. 병의 엄마 테이프', '테이프 자리가 좁아(1.9cm) 이름 줄만 보인다. 당부 줄은 잘림'),
    ('04', '4. 약병·보관 병·실린더', '각이 보이는 단색 손 모델. 옆의 생성 모델(수도꼭지·타이머)과 질감이 다르다'),
    ('08', '5. 서랍장(F10)·날개판', '민무늬 회색 상자. 낡은 방·책상과 어울리지 않게 새것 같다'),
    ('17', '6. 차단기', '몸통이 밝은 크림색이라 멀리서 글자 C 셋처럼 보인다. 내려간 레버 하나가 눈에 잘 안 띈다'),
    ('13', '6-2. 차단기 레버 (붉은 불)', "'환'만 내려간 것이 레버 그림자 차이로만 보인다"),
    ('12', '7. 먼지', '찍을 때는 네모난 입자였다 → 둥글고 어두운 점으로 바꿈(다시 찍지는 못함)'),
    ('05', '8. 라이트박스 위 필름 띠', '띠가 11cm라 서서는 컷 그림이 거의 안 보인다. 유백 판은 조금 밝다'),
    ('06', '9. 바닥의 찢어진 필름', '조각이 6cm라 바닥에서 점처럼 보인다'),
    ('07', '10. 호박색 불 아래 현상 트레이', '안전등을 45W로 낮춘 뒤. 사진은 보이지만 날개판·트레이가 여전히 밝다'),
    ('18', '11. 큰 불 아래 줄의 사진', '전구 바로 옆이라 종이가 하얗게 탔다 → 밝기를 낮추고 엔딩에서는 제 색으로 띄움'),
    ('19', '11-고침. 희망 엔딩에서 세 장', '사진 앞 80cm에 서서 본다'),
    ('14', '12. 싱크대 전체 (큰 불)', '트레이 넷·집게·병은 제자리에 놓여 있고 뜨거나 파묻힌 것은 없다'),
    ('15', '13. 서랍 (큰 불)', '서랍 속이 살색 새 나무라 낡은 책상과 색이 다르다. 카메라·펼친 천은 자리에 맞다'),
    ('20', '14. 받침판의 음화와 초점', '끼우개·초점·음화는 읽힌다. 확대기 불빛이 주변까지 밝히는 것은 줄였다'),
    ('21', '15. 타이틀 방 (살해 뒤)', '찢어진 조각이 작아 제목 글 옆에서 잘 안 보인다'),
]


def main():
    src, out = sys.argv[1], sys.argv[2]
    cols, cw = 3, 660
    tiles = [(k, h, t) for k, h, t in ITEMS if os.path.exists(os.path.join(src, k + '.png'))]
    ih = int(cw * 9 / 16)
    ch = ih + 50
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cw, rows * ch + 46), (16, 16, 18))
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), '3판 새 방 · 게임 불빛에서 본 문제 목록 (2026-11-29)', fill=(255, 236, 190), font=f_title)
    for i, (k, h, t) in enumerate(tiles):
        x, y = (i % cols) * cw, 46 + (i // cols) * ch
        im = Image.open(os.path.join(src, k + '.png')).convert('RGB')
        r = min((cw - 6) / im.width, ih / im.height)
        im = im.resize((int(im.width * r), int(im.height * r)))
        sheet.paste(im, (x + 3, y + 22))
        d.text((x + 5, y + 2), h, fill=(240, 210, 130), font=f_h)
        d.text((x + 5, y + 24 + ih), t[:60], fill=(225, 225, 225), font=f_t)
    sheet.save(out, quality=88)
    print(out, sheet.size, len(tiles))


main()
