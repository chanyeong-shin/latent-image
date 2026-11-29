# sheet.py : 렌더 여러 장을 한 장으로 붙인다 (보통 파이썬, PIL)
# python sheet.py <out.jpg> <열 수> <그림[=설명]> ...     (설명은 한글 가능, 맑은고딕 굵게)
import sys, os
from PIL import Image, ImageDraw, ImageFont

OUT = r"C:\Users\scysc\AppData\Local\Temp\claude\roomwork\out"
FONT = r"C:\Windows\Fonts\malgunbd.ttf"


def sheet(out, cols, items, cell=640, title=None, label_h=44):
    font = ImageFont.truetype(FONT, 22)
    tfont = ImageFont.truetype(FONT, 34)
    rows = (len(items) + cols - 1) // cols
    top = 64 if title else 0
    S = Image.new("RGB", (cols * cell, top + rows * (cell + label_h)), (245, 243, 238))
    d = ImageDraw.Draw(S)
    if title:
        d.text((16, 12), title, font=tfont, fill=(20, 20, 20))
    for i, it in enumerate(items):
        path, _, label = it.partition("=")
        if not os.path.isabs(path):
            path = os.path.join(OUT, path)
        x, y = (i % cols) * cell, top + (i // cols) * (cell + label_h)
        if os.path.exists(path):
            im = Image.open(path).convert("RGB")
            im.thumbnail((cell - 4, cell - 4))
            S.paste(im, (x + (cell - im.width) // 2, y + label_h + (cell - im.height) // 2))
        else:
            d.text((x + 10, y + label_h + 10), "없음: " + os.path.basename(path), font=font, fill=(200, 0, 0))
        d.rectangle([x, y, x + cell - 1, y + label_h - 1], fill=(40, 40, 44))
        d.text((x + 10, y + 8), label or os.path.splitext(os.path.basename(path))[0], font=font, fill=(255, 255, 255))
    if not os.path.isabs(out):
        out = os.path.join(OUT, out)
    S.save(out, quality=88)
    print("sheet", out, S.size)


if __name__ == "__main__":
    sheet(sys.argv[1], int(sys.argv[2]), sys.argv[3:])
