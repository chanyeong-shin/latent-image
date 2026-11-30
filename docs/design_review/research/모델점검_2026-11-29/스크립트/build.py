import json,os,sys,shutil
from PIL import Image, ImageDraw, ImageFont
from collections import Counter
sys.path.insert(0,'.')
from judge import J
S=json.load(open('stats.json',encoding='utf-8'))
OUT=r"C:\Users\scysc\Desktop\게임개발실습기말과제\game-dev-practice-final\design_review\research\모델점검_2026-11-29"
os.makedirs(OUT,exist_ok=True)
FB=r'C:\Windows\Fonts\malgunbd.ttf'
f1=ImageFont.truetype(FB,30); f2=ImageFont.truetype(FB,23); f3=ImageFont.truetype(FB,19)
COL={"좋음":(46,125,50),"보통":(230,145,0),"나쁨":(198,40,40)}
USECOL={"핵심":(21,101,192),"배경":(90,90,90),"치움":(150,150,150),"교체":(123,31,162),"남음·교체":(123,31,162)}
USETXT={"핵심":"새 이야기에서 씀","배경":"배경으로 남음","치움":"치울 예정","교체":"새 모델로 교체","남음·교체":"남음(그림 교체)"}
MULTI={"P02","P07","P08","P10"}
def size(k):
    return "%g×%g×%g cm"%tuple(S[k]['size_cm'])
def tris(k):
    s=S[k]; t=s['tris']
    return "%s삼각형"%format(t,',')+(" ×%d개"%s['n_inst'] if k in MULTI else "")
def fit(d,text,font,maxw):
    if d.textlength(text,font=font)<=maxw: return text
    while d.textlength(text+"…",font=font)>maxw: text=text[:-1]
    return text+"…"
def cell(k,W=1000,imgs=None,ih=None,long=False):
    n=3 if imgs is None else len(imgs)
    iw=W//n; ih=ih or iw
    LH=92 if not long else 150
    im=Image.new('RGB',(W,LH+ih),(255,255,255)); d=ImageDraw.Draw(im)
    name,v,short,use,fix,detail=J[k]
    kid=k.replace("M_","")
    d.rectangle((0,0,W,LH),fill=(250,250,250))
    bw=int(d.textlength(v,font=f1))+24
    d.rounded_rectangle((8,8,8+bw,48),8,fill=COL[v]); d.text((20,8),v,font=f1,fill='white')
    x=8+bw+12
    ut=USETXT[use]; uw=int(d.textlength(ut,font=f3))+16
    t=fit(d,"%s %s"%(kid,name),f1,W-x-uw-24); d.text((x,8),t,font=f1,fill=(20,20,20))
    d.rounded_rectangle((W-uw-8,12,W-8,44),6,fill=USECOL[use]); d.text((W-uw,15),ut,font=f3,fill='white')
    st=size(k)+" · "+tris(k)
    if not long:
        sw=d.textlength(st,font=f3)
        d.text((10,54),fit(d,short,f2,W-sw-40),font=f2,fill=COL[v] if v!="좋음" else (70,70,70))
        d.text((W-10-sw,58),st,font=f3,fill=(110,110,110))
    else:
        txt=detail or short; lines=[]; cur=""
        for ch in txt:
            if d.textlength(cur+ch,font=f2)>W-24: lines.append(cur); cur=ch
            else: cur+=ch
        lines.append(cur)
        if len(lines)>3:
            lines=lines[:3]; lines[2]=fit(d,lines[2]+"…",f2,W-24)
        for i,l in enumerate(lines): d.text((10,52+i*30),l,font=f2,fill=(60,20,20))
    paths=imgs or ["out/%s_iso0.jpg"%k,"out/%s_iso1.jpg"%k,"out/%s_ctx.jpg"%k]
    for i,p in enumerate(paths):
        if not os.path.exists(p):
            d.rectangle((i*iw,LH,i*iw+iw,LH+ih),fill=(225,225,225)); d.text((i*iw+20,LH+ih//2),"방 밖 모델(방 안 사진 없음)",font=f3,fill=(120,120,120)); continue
        t=Image.open(p).convert('RGB')
        r=max(iw/t.width,ih/t.height); t=t.resize((int(t.width*r+.5),int(t.height*r+.5)),Image.LANCZOS)
        l=(t.width-iw)//2; u=(t.height-ih)//2; t=t.crop((l,u,l+iw,u+ih)); im.paste(t,(i*iw,LH))
    if long:
        s2=st+" · 고치기: "+fix
        tw=d.textlength(s2,font=f3); d.rectangle((0,LH+ih-32,tw+20,LH+ih),fill=(255,255,255)); d.text((8,LH+ih-29),s2,font=f3,fill=(40,40,40))
    d.rectangle((0,0,W-1,LH+ih-1),outline=(180,180,180),width=2)
    return im
keys=sorted(J,key=lambda k:(k.startswith("M_"),k))
def header(W,title):
    h=Image.new('RGB',(W,56),(30,30,30)); d=ImageDraw.Draw(h); d.text((14,12),title,font=f2,fill='white'); return h
per=12; n=(len(keys)+per-1)//per
for s in range(n):
    part=keys[s*per:(s+1)*per]; cells=[cell(k) for k in part]
    ch=cells[0].height; rows=(len(cells)+1)//2
    sh=Image.new('RGB',(2000,56+rows*ch),(255,255,255))
    sh.paste(header(2000,"모델 점검 2026-11-29 · %d/%d장 · 칸마다 왼쪽부터: 앞 3/4 · 뒤 3/4(평면은 정면·비스듬히) · 방 안에서 눈높이 1.6m로 본 모습"%(s+1,n)),(0,0))
    for i,c in enumerate(cells): sh.paste(c,((i%2)*1000,56+(i//2)*ch))
    sh.save(os.path.join(OUT,"sheet_%02d.jpg"%(s+1)),quality=88)
BAD=[("P18",["out/P18_iso0.jpg","extra/P18_top.jpg"]),("P12",["extra/P12_close.jpg","out/P12_iso1.jpg"]),("P15",["out/P15_iso0.jpg","extra/P15_ctx.jpg"]),
("R11",["out/R11_iso0.jpg","extra/R11_ctx.jpg"]),("P14",["extra/P14_top.jpg","out/P14_iso0.jpg"]),("P11",["out/P11_iso0.jpg","out/P11_ctx.jpg"]),
("F03",["out/F03_iso0.jpg","extra/F03_top.jpg"]),("D10",["out/D10_iso0.jpg","out/D10_ctx.jpg"]),("D10b",["out/D10b_iso0.jpg","out/D10b_ctx.jpg"]),
("F10",["extra/F10_top.jpg","extra/F10_front.jpg"]),("F13",["out/F13_ctx.jpg","extra/F13_top.jpg"]),("P17",["out/P17_iso0.jpg","out/P17_iso1.jpg"]),
("F17",["out/F17_iso0.jpg","out/F17_iso1.jpg"]),("F06",["out/F06_iso0.jpg","out/F06_ctx.jpg"]),("C06",["out/C06_iso0.jpg","out/C06_ctx.jpg"])]
assert set(k for k,_ in BAD)==set(k for k,v in J.items() if v[1]=="나쁨")
cells=[cell(k,imgs=im,ih=420,long=True) for k,im in BAD]
ch=cells[0].height; rows=(len(cells)+1)//2
sh=Image.new('RGB',(2000,56+rows*ch),(255,255,255))
sh.paste(header(2000,"나쁨 모음 · 15개 · 심한 순서(왼쪽 위부터 가로로). 앞 12개는 새 이야기에 남는 것, 끝 3개(양동이·간이침대·머그컵)는 치울 것"),(0,0))
for i,c in enumerate(cells): sh.paste(c,((i%2)*1000,56+(i//2)*ch))
sh.save(os.path.join(OUT,"나쁨_모음.jpg"),quality=88)
os.makedirs(os.path.join(OUT,"낱장"),exist_ok=True)
for d_ in ("out","extra"):
    for fn in os.listdir(d_):
        if fn.endswith(".jpg") and not fn.startswith("mont"): shutil.copy(os.path.join(d_,fn),os.path.join(OUT,"낱장",fn))
os.makedirs(os.path.join(OUT,"스크립트"),exist_ok=True)
for fn in ("list.py","render.py","extra.py","judge.py","build.py","stats.json"): shutil.copy(fn,os.path.join(OUT,"스크립트",fn))
BADORDER=[k for k,_ in BAD]
vr={"나쁨":0,"보통":1,"좋음":2}
def order(k): return (vr[J[k][1]], BADORDER.index(k) if k in BADORDER else 0, k)
def tex(k):
    s=S[k]; return "%d / %s"%(s['materials'],", ".join(s['tex']) if s['tex'] else "없음")
def table(ks):
    L=["| ID | 이름 | 판정 | 문제 | 크기(cm) | 삼각형 수 | 재질 수 / 텍스처 | 새 이야기 | 고치는 방법 |","|---|---|---|---|---|---|---|---|---|"]
    for k in sorted(ks,key=order):
        name,v,short,use,fix,detail=J[k]
        prob=short if not detail else short+". "+detail
        L.append("| %s | %s | **%s** | %s | %s | %s | %s | %s | %s |"%(k.replace("M_",""),name,v,prob,"%g×%g×%g"%tuple(S[k]['size_cm']),tris(k).replace("삼각형",""),tex(k),USETXT[use],fix))
    return "\n".join(L)
cnt=Counter(v[1] for v in J.values())
def sub(uses):
    ks=[k for k in J if J[k][3] in uses]; c=Counter(J[k][1] for k in ks); return ks,c
core,cc=sub(("핵심","교체","남음·교체")); bgk,bc=sub(("배경",)); rm,rc=sub(("치움",))
md=open('report_template.txt',encoding='utf-8').read()
rep={"{CC_G}":cc['좋음'],"{CC_M}":cc['보통'],"{CC_B}":cc['나쁨'],"{CC_N}":len(core),
"{BC_G}":bc['좋음'],"{BC_M}":bc['보통'],"{BC_B}":bc['나쁨'],"{BC_N}":len(bgk),
"{RC_G}":rc['좋음'],"{RC_M}":rc['보통'],"{RC_B}":rc['나쁨'],"{RC_N}":len(rm),
"{G}":cnt['좋음'],"{M}":cnt['보통'],"{B}":cnt['나쁨'],"{N}":len(J),"{SHEETS}":"%02d"%n,
"{BAD_KEEP}":sum(1 for k in J if J[k][1]=="나쁨" and J[k][3]!="치움"),
"{BAD_CORE}":cc['나쁨'],"{BAD_BG}":bc['나쁨'],
"{T_CORE}":table(core),"{T_BG}":table(bgk),"{T_RM}":table(rm)}
for a,b in rep.items(): md=md.replace(a,str(b))
open(os.path.join(OUT,"모델점검_2026-11-29.md"),"w",encoding="utf-8").write(md)
shutil.copy('report_template.txt',os.path.join(OUT,"스크립트","report_template.txt"))
print("OK",n,dict(cnt),dict(cc),dict(bc),dict(rc))
