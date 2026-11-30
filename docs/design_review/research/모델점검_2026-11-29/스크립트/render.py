import bpy, bmesh, json, math, re, sys, os
from mathutils import Vector
W=r"C:\Users\scysc\AppData\Local\Temp\claude\modelcheck"
OUT=W+r"\out"
only=None
if "--" in sys.argv:
    a=sys.argv[sys.argv.index("--")+1:]
    if a: only=set(a)
bpy.ops.wm.open_mainfile(filepath=W+r"\room.blend")
sc=bpy.context.scene
for o in list(bpy.data.objects):
    if o.type=='LIGHT': bpy.data.objects.remove(o)
room_objs=set(o.name for o in bpy.data.objects)
extra={}
for fn in ("OUTSIDE_stairwell","R04_door_handle_lever"):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=W+"\\"+fn+".glb")
    extra["M_"+fn]=[o for o in bpy.data.objects if o not in before]
    for o in extra["M_"+fn]:
        if o.type=='LIGHT': o.hide_render=True
SPLIT={"P06_photo_frame_broken":"P06b","D10_test_strips":"D10b","D13_timetable":"D13b","D07_cropped":"D07a"}
IDRE=re.compile(r'^[A-Z]\d\d[_a-z]')
def inst_name(o):
    if IDRE.match(o.name) or not o.parent: return o.name
    return o.parent.name
def gkey(o):
    n=inst_name(o)
    for k,v in SPLIT.items():
        if n.startswith(k): return v
    m=re.match(r'^([A-Z]\d\d)_(.*)$',n)
    if not m: return None
    return m.group(1)
groups={}
for o in bpy.data.objects:
    if o.name not in room_objs or o.type!='MESH': continue
    k=gkey(o)
    if k is None:
        print("NOGROUP",o.name); continue
    groups.setdefault(k,[]).append(o)
for k,v in extra.items():
    groups[k]=[o for o in v if o.type=='MESH']
MULTI={"P02","P07","P08","P10"}
try: sc.render.engine='BLENDER_EEVEE'
except Exception: sc.render.engine='BLENDER_EEVEE_NEXT'
sc.render.resolution_x=640; sc.render.resolution_y=640; sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=90
sc.view_settings.view_transform='Standard'
try: sc.eevee.taa_render_samples=16
except Exception: pass
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True
bg=w.node_tree.nodes.get("Background")
bg.inputs[0].default_value=(0.45,0.45,0.45,1); bg.inputs[1].default_value=1.0
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera=cam
cam.data.clip_start=0.005; cam.data.clip_end=100
sun=bpy.data.objects.new("sun",bpy.data.lights.new("sun",'SUN')); sc.collection.objects.link(sun); sun.data.energy=2.5
try: sun.data.use_shadow=False
except Exception: pass
pt=bpy.data.objects.new("pt",bpy.data.lights.new("pt",'POINT')); sc.collection.objects.link(pt); pt.data.energy=22
try: pt.data.use_shadow=False
except Exception: pass
def look(obj,frm,to):
    obj.location=frm
    d=(Vector(to)-Vector(frm))
    obj.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
def bbox(objs):
    pts=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box]
    mn=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts)))
    mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
    return mn,mx
def render(path):
    sc.render.filepath=path; bpy.ops.render.render(write_still=True)
allmesh=[o for o in bpy.data.objects if o.type=='MESH']
extra_objs=set(o for v in extra.values() for o in v)
stats={}
dg=None
for k in sorted(groups):
    if only and k not in only: continue
    objs=groups[k]
    insts=sorted(set(inst_name(o) for o in objs))
    iso=objs
    if k in MULTI:
        iso=[o for o in objs if inst_name(o)==insts[0]]
    tris=0;comp=0;bnd=0;mats=set();tex=set();dbl=0
    for o in iso:
        me=o.data; me.calc_loop_triangles(); tris+=len(me.loop_triangles)
        bm=bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
        bnd+=sum(1 for e in bm.edges if len(e.link_faces)==1)
        seen=set()
        for v in bm.verts:
            if v.index in seen: continue
            comp+=1; stk=[v]; seen.add(v.index)
            while stk:
                x=stk.pop()
                for e in x.link_edges:
                    y=e.other_vert(x)
                    if y.index not in seen:
                        seen.add(y.index); stk.append(y)
        bm.free()
        for m in me.materials:
            if not m: continue
            mats.add(m.name)
            if not m.use_backface_culling: dbl+=1
            if m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type=='TEX_IMAGE' and n.image: tex.add("%dx%d"%tuple(n.image.size))
    mn,mx=bbox(iso); size=mx-mn; c=(mn+mx)/2; r=max(size.length/2,0.01)
    st=dict(key=k,nodes=sorted(set(o.name for o in objs))[:6],instances=insts,n_inst=len(insts),tris=tris,components=comp,boundary_edges=bnd,
            size_cm=[round(size.x*100,1),round(size.y*100,1),round(size.z*100,1)],center=[round(c.x,3),round(c.y,3),round(c.z,3)],
            materials=len(mats),doublesided=dbl,tex=sorted(tex))
    for o in allmesh: o.hide_render=(o not in iso)
    pt.hide_render=True; sun.hide_render=False; bg.inputs[1].default_value=1.0
    cam.data.lens=50
    fov=2*math.atan(18/50)
    dist=r/math.sin(fov/2)*1.08
    f=Vector((-c.x,-c.y,0))
    if k.startswith("M_") or f.length<0.3: f=Vector((0,-1,0))
    f.normalize()
    flat = min(size)<0.012 and k[0] in "DR" and k not in ("R09",)
    views=[]
    if flat:
        ax=min(range(3),key=lambda i:size[i])
        n=Vector((0,0,0)); n[ax]=1
        if ax<2 and n.dot(f)<0: n=-n
        up_off=Vector((0,0.001,0)) if ax==2 else Vector((0,0,0))
        views.append(c+n*dist+up_off)
        side=Vector((-n.y,n.x,0)) if ax<2 else Vector((1,0,0))
        v=(n*0.75+side*0.5+ (Vector((0,0,0.45)) if ax<2 else Vector((0,-0.6,0)))).normalized()
        views.append(c+v*dist)
    else:
        for sgn,ang in ((1,35),(-1,35)):
            a=math.radians(ang)
            d=Vector((f.x*math.cos(a)-f.y*math.sin(a), f.x*math.sin(a)+f.y*math.cos(a),0))*sgn
            v=(d*math.cos(math.radians(25))+Vector((0,0,math.sin(math.radians(25))))).normalized()
            views.append(c+v*dist)
    for i,p in enumerate(views):
        look(cam,p,c)
        q=(Vector(p)-c).to_track_quat('Z','Y').to_euler()
        q.rotate_axis('X',math.radians(-20)); q.rotate_axis('Y',math.radians(25))
        sun.rotation_euler=q
        render(OUT+"\\%s_iso%d.jpg"%(k,i))
    if not k.startswith("M_"):
        for o in allmesh: o.hide_render=(o in extra_objs)
        sun.hide_render=True; pt.hide_render=False
        cam.data.lens=24
        if dg is None:
            for o in allmesh: o.hide_viewport=(o in extra_objs)
            bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
        best=None
        base=math.atan2(f.y,f.x)
        dlist=[max(1.0,min(r*3.2,2.6)),max(0.7,r*2.2),max(0.5,r*1.6)]
        gnames=set(o.name for o in objs)
        for di,d in enumerate(dlist):
            for off in (0,25,-25,50,-50,75,-75,100,-100,140,-140,180):
                a=base+math.radians(off)
                p=Vector((c.x+math.cos(a)*d,c.y+math.sin(a)*d,1.6))
                if abs(p.x)>2.1 or abs(p.y)>2.85: continue
                dirv=(c-p); L=dirv.length; dirv.normalize()
                hit,loc,nor,idx,ob,mat=sc.ray_cast(dg,p,dirv,distance=L+r)
                ok = hit and (ob.name in gnames or (loc-p).length>=L-r*1.0)
                score=(0 if ok else 1, abs(off)+di*10)
                if best is None or score<best[0]: best=(score,p)
            if best and best[0][0]==0: break
        if best is None: best=((1,0),Vector((0,0,1.6)))
        p=best[1]; st["ctx_clear"]=(best[0][0]==0)
        if (Vector((p.x,p.y,0))-Vector((c.x,c.y,0))).length<0.05: p=p+Vector((0.05,0,0))
        cam.data.lens=max(24,min(90,18*(c-p).length/(5.0*r)))
        bg.inputs[1].default_value=0.5
        look(cam,p,c); pt.location=p+Vector((0,0,0.15))
        render(OUT+"\\%s_ctx.jpg"%k)
        gaps={}
        for ins in insts:
            io=[o for o in objs if inst_name(o)==ins]
            imn,imx=bbox(io); h=imx.z-imn.z
            inames=set(o.name for o in io)
            best_gap=None
            for fx in (0.5,0.25,0.75):
                for fy in (0.5,0.25,0.75):
                    o0=Vector((imn.x+(imx.x-imn.x)*fx, imn.y+(imx.y-imn.y)*fy, imn.z+min(h*0.5,0.05)))
                    n=0
                    while n<30:
                        hit,loc,nor,idx,ob,mat=sc.ray_cast(dg,o0,Vector((0,0,-1)),distance=5)
                        if not hit: break
                        if ob.name in inames:
                            o0=loc+Vector((0,0,-0.0005)); n+=1; continue
                        g=imn.z-loc.z
                        if best_gap is None or g<best_gap[0]: best_gap=(round(g*100,1),inst_name(ob))
                        break
            gaps[ins]=best_gap
        st["gap_cm"]=gaps
    stats[k]=st
    print("DONE",k,flush=True)
fn=W+r"\stats.json"
old={}
if only and os.path.exists(fn): old=json.load(open(fn,encoding="utf-8"))
old.update(stats)
json.dump(old,open(fn,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
