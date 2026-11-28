// ---- staging timeline engine: the whole stage is a pure function of time t (seekable, so it can be reviewed frame by frame)
const FXE=(()=>{
  const ease=x=>x<=0?0:x>=1?1:x*x*(3-2*x);
  const srcOf=(b,s)=>{if(!s||s==="black")return"";if(s==="white")return"white";if(s.startsWith("prop:")){const p=s.slice(5).split(":");return p.length>1?`img/${p[0]}_${p[1]}.jpg`:`img/${b.id}_${p[0]}.jpg`}if(s.startsWith("now:"))return`img/c_${s.slice(4).replace(/\.png$/,"")}.jpg`;return s};
  function len(tl){let m=1;for(const e of tl)m=Math.max(m,(e.t||0)+(e.d||0));return m+0.8}
  function trackAt(tl,op,key,def,t){let v=def;for(const e of tl){if(e.op!==op||e[key]===undefined)continue;if(e.t>t)break;const k=e.d?ease((t-e.t)/e.d):1;v=v+(e[key]-v)*k}return v}
  function win(e,t,f){const d=e.d??2,fi=Math.min(e.fi??f??e.f??0.25,d/2),fo=Math.min(e.fo??f??e.f??0.25,d/2);if(t<e.t||t>e.t+d)return 0;return Math.min(1,fi>0?(t-e.t)/fi:1,fo>0?(e.t+d-t)/fo:1)}
  function build(host,b){
    host.innerHTML=`<div class="fxs"><div class="fxin"><div class="fxcam"><div class="fxa"></div><div class="fxb"></div><div class="fxghost"></div><div class="fxlay"></div></div><div class="fxtint"></div><div class="fxvig"></div><div class="fxiris"></div><div class="fxflash"></div><div class="fxbar t"></div><div class="fxbar b"></div><div class="fxui"></div><div class="fxdate"></div><div class="fxobj"></div><div class="fxlabels"></div><div class="fxsubs"></div></div><span class="fxtime"></span></div>`;
    const q=s=>host.querySelector(s);
    return {b,tl:[...b.tl].sort((x,y)=>(x.t||0)-(y.t||0)),el:{in:q(".fxin"),cam:q(".fxcam"),a:q(".fxa"),bb:q(".fxb"),gh:q(".fxghost"),lay:q(".fxlay"),tint:q(".fxtint"),vig:q(".fxvig"),iris:q(".fxiris"),flash:q(".fxflash"),bt:q(".fxbar.t"),bb2:q(".fxbar.b"),ui:q(".fxui"),date:q(".fxdate"),obj:q(".fxobj"),labels:q(".fxlabels"),subs:q(".fxsubs"),time:q(".fxtime")},pool:{},cur:{}};
  }
  function setImg(div,src){if(div._src===src)return;div._src=src;div.style.backgroundColor=src==="white"?"#fff":"#000";div.style.backgroundImage=src&&src!=="white"?`url('${src}')`:"none"}
  function render(S,t,textOf){
    const {tl,el,b}=S;
    // base image: last two img events
    let cur=null,prev=null;for(const e of tl){if(e.op!=="img")continue;if(e.t>t)break;prev=cur;cur=e}
    const k=cur?(cur.d?ease((t-cur.t)/cur.d):1):1;
    setImg(el.a,prev?srcOf(b,prev.src):"");setImg(el.bb,cur?srcOf(b,cur.src):"");el.bb.style.opacity=k;el.a.style.opacity=1;
    const s=trackAt(tl,"cam","s",1,t),x=trackAt(tl,"cam","x",50,t),y=trackAt(tl,"cam","y",50,t);
    const dv=trackAt(tl,"drunk","v",0,t);
    el.cam.style.transformOrigin=`${x}% ${y}%`;el.cam.style.transform=`scale(${s+dv*0.012}) translate(${Math.sin(t*1.3)*dv*0.35}%,${Math.cos(t*0.9)*dv*0.25}%) rotate(${Math.sin(t*0.7)*dv*0.3}deg)`;
    setImg(el.gh,cur?srcOf(b,cur.src):"");el.gh.style.opacity=dv>0.05?Math.min(0.5,dv*0.13)*k:0;el.gh.style.transform=`translate(${(0.5+0.5*Math.sin(t*1.7))*dv*0.9}%,${Math.cos(t*1.1)*dv*0.25}%)`;
    const li=trackAt(tl,"light","v",1,t),sa=trackAt(tl,"sat","v",1,t),bl=trackAt(tl,"blur","v",0,t);
    const bl2=bl+dv*0.45;el.cam.style.filter=`brightness(${li}) saturate(${sa*(1-0.1*dv)})${bl2>0.05?` blur(${bl2}px)`:""}`;
    let ta=0,tc="#000";for(const e of tl){if(e.op!=="tint")continue;if(e.t>t)break;tc=e.color||tc}ta=trackAt(tl,"tint","a",0,t);el.tint.style.background=tc;el.tint.style.opacity=ta;
    el.vig.style.opacity=Math.min(1,trackAt(tl,"vig","v",0.25,t)+dv*0.14);
    {const ir=trackAt(tl,"iris","v",160,t),ix=trackAt(tl,"iris","x",50,t),iy=trackAt(tl,"iris","y",50,t);el.iris.style.background=ir>=150?"none":`radial-gradient(circle at ${ix}% ${iy}%,transparent ${ir*0.5}cqw,#000 ${ir*0.5+1.5}cqw)`}
    const bars=trackAt(tl,"bars","v",0,t);el.bt.style.height=el.bb2.style.height=(bars*11)+"%";
    // flash + shake
    let fa=0,fc="#fff",sx=0,sy=0;
    for(const e of tl){if(e.t>t)break;const d=e.d||0.3;if(e.op==="flash"&&t<=e.t+d){const a=1-(t-e.t)/d;if(a>fa){fa=a;fc=e.color||"#fff"}}
      if(e.op==="shake"&&t<=e.t+d){const a=(e.a||8)*(1-(t-e.t)/d);sx+=Math.sin(t*67)*a;sy+=Math.cos(t*53)*a*0.7}}
    el.flash.style.background=fc;el.flash.style.opacity=fa;el.in.style.transform=`translate(${sx}px,${sy}px)`;
    // window layers: glow, shadow, date, obj, label, sub
    const keep=new Set();
    tl.forEach((e,i)=>{
      if(e.op==="pic"){const a=win(e,t,e.f??0.2);if(a<=0)return;keep.add(i);let n=S.pool[i];if(!n){n=document.createElement("img");n.className="fxpic";n.src=srcOf(b,e.src);(e.ui?el.ui:el.lay).appendChild(n);S.pool[i]=n}
        const k=e.m?ease((t-e.t)/e.m):1,L=(p,q)=>p===undefined?q:q===undefined?p:p+(q-p)*k;
        n.style.cssText=`left:${L(e.x,e.x2)}%;top:${L(e.y,e.y2)}%;width:${L(e.w,e.w2)}%;transform:translate(-50%,-50%) rotate(${L(e.r||0,e.r2)}deg);opacity:${a*(e.a??1)};filter:brightness(${e.light??1})${e.blur?` blur(${e.blur}px)`:""};box-shadow:${e.shadow===false?"none":"0 4px 18px #000a"}`;return}
      if(e.op==="voice"){const a=win(e,t,e.f??0.12);if(a<=0)return;keep.add(i);let n=S.pool[i];if(!n){n=document.createElement("div");n.className="fxvoice";el.ui.appendChild(n);S.pool[i]=n}
        n.textContent=e.key?textOf(e.key):(e.text||"");const fl=e.steady?1:(0.72+0.28*Math.sin(t*19+i*2.1));const ec=e.echo?`,${0.35*(e.echo)}em ${0.12*e.echo}em 0 rgba(200,210,220,.28),${-0.3*e.echo}em ${-0.1*e.echo}em 0 rgba(200,210,220,.18)`:"";
        n.style.cssText=`left:${e.x??50}%;top:${e.y??50}%;font-size:max(9px,${e.size||1.6}cqw);color:${e.color||"#cdd5db"};opacity:${a*(e.a??0.9)*fl};transform:translate(-50%,-50%) translate(${Math.sin(t*7+i)*0.12}em,${Math.cos(t*5+i)*0.08}em) rotate(${e.r||0}deg);filter:${e.blur?`blur(${e.blur}px)`:"none"};text-shadow:0 0 6px #000,0 1px 3px #000${ec};letter-spacing:${e.sp??0.02}em`;return}
      if(e.op==="box"||e.op==="text"){const a=win(e,t,e.f??0.2);if(a<=0)return;keep.add(i);let n=S.pool[i];if(!n){n=document.createElement("div");n.className="fx"+e.op;(e.ui?el.ui:el.lay).appendChild(n);S.pool[i]=n}
        const k=e.m?ease((t-e.t)/e.m):1,L=(p,q)=>p===undefined?q:q===undefined?p:p+(q-p)*k;
        const X=L(e.x,e.x2),Y=L(e.y,e.y2),W=L(e.w,e.w2),Hh=L(e.h,e.h2);
        if(e.op==="box")n.style.cssText=`left:${X}%;top:${Y}%;width:${W}%;height:${Hh}%;background:${e.bblur&&!e.color?"transparent":(e.color||"#000")};backdrop-filter:${e.bblur?`blur(${e.bblur}px)`:"none"};opacity:${a*L(e.a??1,e.a2)};mix-blend-mode:${e.blend||"normal"};filter:${e.blur?`blur(${e.blur}px)`:"none"};transform:rotate(${e.r||0}deg);border-radius:${e.round||0}%`;
        else{n.textContent=e.key?textOf(e.key):(e.text||"");n.style.cssText=`left:${X}%;top:${Y}%;font-size:${(e.size||3)}cqw;color:${e.color||"#2b2018"};opacity:${a*(e.a??1)};transform:translate(-50%,-50%) rotate(${e.r||0}deg);font-family:${e.font==="pen"||!e.font?"'JPen'":"'Gothic A1',sans-serif"};white-space:pre;line-height:1.1;text-align:center;filter:${e.blur?`blur(${e.blur}px)`:"none"}`}
        return}
      if(!["glow","shadow"].includes(e.op))return;const a=win(e,t,e.op==="shadow"?(e.f??0.08):0.35);if(a<=0)return;keep.add(i);
      let n=S.pool[i];if(!n){n=document.createElement(e.op==="glow"?"div":"img");n.className="fx"+e.op;if(e.op==="shadow")n.src=`fx/mem/${e.src}.png`;(e.ui?el.ui:el.lay).appendChild(n);S.pool[i]=n}
      if(e.op==="glow"){const r=e.r||8,p=e.pulse?(0.75+0.25*Math.sin((t-e.t)*6.3)):1;n.style.cssText=`left:${e.x-r}%;top:${e.y}%;width:${2*r}%;aspect-ratio:1;transform:translateY(-50%);background:radial-gradient(circle,${e.color||"#ffd08a"} 0%,transparent 68%);opacity:${a*p*(e.a??0.9)}`}
      else{const k=e.m?ease((t-e.t)/e.m):1,L=(p,q)=>q===undefined?p:p+(q-p)*k;n.style.cssText=`left:${L(e.x,e.x2)}%;bottom:${L(e.y??4,e.y2)}%;height:${L(e.h||70,e.h2)}%;transform:translateX(-50%)${e.flip?" scaleX(-1)":""};opacity:${a*(e.a??1)};filter:${e.blur?`blur(${e.blur}px)`:"none"}`}
    });
    for(const i in S.pool)if(!keep.has(+i))S.pool[i].style.opacity=0;
    const vis=(op)=>tl.filter(e=>e.op===op).map(e=>[e,win(e,t)]).filter(p=>p[1]>0);
    const txt=e=>e.key?textOf(e.key):(e.text||"");
    const dt=vis("date").pop();el.date.textContent=dt?txt(dt[0]):"";el.date.style.opacity=dt?dt[1]:0;
    const ob=vis("obj").pop();el.obj.textContent=ob?txt(ob[0]):"";el.obj.style.opacity=ob&&txt(ob[0])?ob[1]*(ob[0].a??0.9):0;
    el.labels.innerHTML=vis("label").map(([e,a])=>`<span style="left:${e.x}%;top:${e.y}%;opacity:${a}">${esc(txt(e))}</span>`).join("");
    el.subs.innerHTML=vis("sub").slice(-2).map(([e,a])=>{const s=txt(e);if(!s)return"";const fx=!e.plain&&/^\[.*\]$/.test(s);return `<div class="sub${fx?" fx":""}${e.bare?" bare":""}${e.think?" think think"+(+e.think||1):""}" style="opacity:${a};${e.align==="left"?"align-self:flex-start;text-align:left":""}">${e.who?`<b>${esc(e.who)}</b>`:""}${esc(s)}</div>`}).join("");
    el.time.textContent=t.toFixed(1)+"초";
    S.t=t;
  }
  return {len,render,build};
})();
