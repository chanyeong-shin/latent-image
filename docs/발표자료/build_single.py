"""index.html(슬라이드)에서 파일 하나로 열리는 판을 만든다.

- 그림을 HTML 안에 넣는다.
- 시안 장: 다른 파일을 띄울 수 없으므로, 시안 페이지 하나(엄마 대사 연출, design_review/v7_mom)를
  그림·소리까지 안에 넣어 그대로 띄운다. 후보 다섯 개를 재생하고 고르는 것을 바로 해 볼 수 있다.

    python build_single.py            # 발표자료_단일파일.html
    python build_single.py <조각.html> # 머리·몸통 태그 없는 조각도 함께 저장
"""
import base64, html, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
MOM = os.path.join(os.path.dirname(D), "design_review", "v7_mom")


def data_uri(path):
    mime = {"jpg": "image/jpeg", "png": "image/png", "wav": "audio/wav"}[path.rsplit(".", 1)[1]]
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def mom_page():
    s = open(os.path.join(MOM, "index.html"), encoding="utf-8").read()
    assets = {}
    for sub in ("img", os.path.join("fx", "sfx")):
        for f in sorted(os.listdir(os.path.join(MOM, sub))):
            assets[sub.replace("\\", "/") + "/" + f] = data_uri(os.path.join(MOM, sub, f))
    n0 = len(s)
    reps = [
        ('@font-face{font-family:"JPen";src:url("fx/pen.ttf") format("truetype")}', ""),
        ("`img/${p[0]}_${p[1]}.jpg`:`img/${b.id}_${p[0]}.jpg`", "__a(`img/${p[0]}_${p[1]}.jpg`):__a(`img/${b.id}_${p[0]}.jpg`)"),
        ('return`img/c_${s.slice(4).replace(/\\.png$/,"")}.jpg`', 'return __a(`img/c_${s.slice(4).replace(/\\.png$/,"")}.jpg`)'),
        ("""url('img/${which==="now"?"c_"+esc(f.img.replace(/\\.png$/,".jpg")):b.id+"_"+(k+1)+".jpg"}')""",
         """url('${__a("img/"+(which==="now"?"c_"+esc(f.img.replace(/\\.png$/,".jpg")):b.id+"_"+(k+1)+".jpg"))}')"""),
        ("new Audio(`fx/sfx/${e.name}.wav`)", "new Audio(__a(`fx/sfx/${e.name}.wav`))"),
        ('const cur0="overview"', 'const cur0="a-04"'),
    ]
    for a, b in reps:
        if a not in s:
            raise SystemExit("시안 페이지에서 못 찾음: " + a[:50])
        s = s.replace(a, b)
    import json
    boot = "<script>const __A=" + json.dumps(assets) + ";const __a=p=>__A[p]||p;</script>"
    return boot + s


def build(frag_out=None):
    h = open(os.path.join(D, "index.html"), encoding="utf-8").read()
    frame = ('<p class="dim" style="font-size:17px">엄마 대사 연출을 정할 때 쓴 시안 페이지. 후보 다섯 개를 재생해 보고(▶ 재생), 표시하고, 코멘트를 단다. '
             '이 중 4번(둘레가 닫히고 색이 빠진다)을 골라 게임의 흑백 연출이 됐다.</p>'
             '<div class="mockbox"><iframe class="mock" title="엄마 대사 연출 시안 페이지" srcdoc="'
             + html.escape(mom_page(), quote=True) + '"></iframe></div>')
    single = re.sub(r"<!--EMBED-->.*?<!--/EMBED-->", lambda m: frame, h, flags=re.S)
    single = re.sub(r'src="img/([^"]+)"', lambda m: 'src="' + data_uri(os.path.join(D, "img", m.group(1))) + '"', single)
    out = os.path.join(D, "발표자료_단일파일.html")
    open(out, "w", encoding="utf-8").write(single)
    print(out, os.path.getsize(out))
    if frag_out:
        open(frag_out, "w", encoding="utf-8").write(single.split("<!--PAGE-->")[1].split("<!--/PAGE-->")[0].strip() + "\n")


build(sys.argv[1] if len(sys.argv) > 1 else None)
