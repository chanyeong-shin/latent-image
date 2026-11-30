import bpy, math, json, re
import numpy as np
from mathutils import Vector
W=r"C:\Users\scysc\AppData\Local\Temp\claude\modelcheck"
bpy.ops.wm.open_mainfile(filepath=W+r"\room.blend")
sc=bpy.context.scene
for o in list(bpy.data.objects):
    if o.type=='LIGHT': bpy.data.objects.remove(o)
IDRE=re.compile(r'^[A-Z]\d\d[_a-z]')
def inst(o): return o.name if (IDRE.match(o.name) or not o.parent) else o.parent.name
mesh=[o for o in bpy.data.objects if o.type=='MESH']
def grp(pref): return [o for o in mesh if inst(o).startswith(pref)]
res={}
for p in ["P18_film_camera","F11_large","F13_","F18_","P07_dev_tray_0","P15_","F05_","P12_","P23_","F12_","P04_key","P10_tongs_0","P08_chem_bottle_0","F10_","F02_"]:
    pts=[]
    for o in grp(p):
        m=o.matrix_world
        pts+= [tuple(m@v.co) for v in o.data.vertices]
    a=np.array(pts); xy=a[:,:2]-a[:,:2].mean(0)
    w,v=np.linalg.eigh(np.cov(xy.T)); pr=xy@v
    res[p]=dict(obb_cm=[round(float(pr[:,1].max()-pr[:,1].min())*100,1),round(float(pr[:,0].max()-pr[:,0].min())*100,1),round(float(a[:,2].max()-a[:,2].min())*100,1)],zmin=round(float(a[:,2].min()),3),zmax=round(float(a[:,2].max()),3),c=[round(float(x),3) for x in a.mean(0)])
json.dump(res,open(W+r"\extra\obb.json","w"),indent=1)
sc.render.engine='BLENDER_EEVEE'
sc.render.resolution_x=800; sc.render.resolution_y=640
sc.render.image_settings.file_format='JPEG'; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True
bg=w.node_tree.nodes.get("Background"); bg.inputs[0].default_value=(0.45,0.45,0.45,1); bg.inputs[1].default_value=1.0
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera=cam
cam.data.clip_start=0.005
sun=bpy.data.objects.new("sun",bpy.data.lights.new("sun",'SUN')); sc.collection.objects.link(sun); sun.data.energy=2.5
try: sun.data.use_shadow=False
except Exception: pass
sun.rotation_euler=(math.radians(35),math.radians(15),math.radians(30))
def bbox(objs):
    pts=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box]
    mn=Vector([min(p[i] for p in pts) for i in range(3)]); mx=Vector([max(p[i] for p in pts) for i in range(3)])
    return mn,mx
def shot(name,target,offset,lens=50,only=None,hide=()):
    objs=[o for p in target for o in grp(p)]
    mn,mx=bbox(objs); c=(mn+mx)/2
    hid=[o for p in hide for o in grp(p)]
    onl=None if only is None else [o for p in only for o in grp(p)]
    for o in mesh:
        o.hide_render = (o in hid) or (onl is not None and o not in onl)
    p=c+Vector(offset); cam.location=p; cam.data.lens=lens
    d=c-p
    cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=W+"\extra\\"+name+".jpg"; bpy.ops.render.render(write_still=True)
room_dir=lambda c: Vector((-c[0],-c[1],0)).normalized()
def toward_room(p,d,h):
    o=grp(p); mn,mx=bbox(o); c=(mn+mx)/2; f=room_dir(c); return (f.x*d,f.y*d,h)
shot("P18_top",["P18_film_camera","P02_cassette_0","P02_cassette_1","P04_key"],(0.001,0,0.9),lens=50)
shot("P14_top",["P14_"],toward_room("P14_",0.35,0.45),lens=40,hide=["D14","D10_test","P16"])
shot("P12_close",["P12_"],toward_room("P12_",0.3,0.15),lens=50)
shot("P12_close_b",["P12_"],tuple(-x if i<2 else x for i,x in enumerate(toward_room("P12_",0.3,0.15))),lens=50,only=["P12_"])
shot("F03_low",["F03_sink"],toward_room("F03_sink",2.4,-0.1),lens=35,only=["F03_","R02"])
shot("F03_top",["F03_sink"],toward_room("F03_sink",0.9,1.3),lens=28)
shot("F10_top",["F10_"],toward_room("F10_",0.7,0.9),lens=35,only=["F10_"])
shot("F10_front",["F10_"],toward_room("F10_",1.9,0.3),lens=35,only=["F10_","R02"])
shot("P17_ctx",["P17_"],toward_room("P17_",0.5,0.6),lens=28)
shot("C05_ctx",["C05_"],toward_room("C05_",1.0,0.1),lens=35)
shot("F13_top",["F13_"],toward_room("F13_",1.5,2.2),lens=50,only=["F13_","R02"])
shot("P15_ctx",["P15_"],toward_room("P15_",0.6,0.25),lens=35)
shot("F05_base",["P15_"],toward_room("P15_",1.0,0.05),lens=35,only=["F05_","F04_","P15_"])
shot("F18_side",["F18_"],toward_room("F18_",1.6,0.3),lens=50,only=["F18_","R02"])
shot("P23_close",["P23_"],toward_room("P23_",0.3,0.2),lens=50,only=["P23_"])
shot("P04_close",["P04_key"],(0.0005,0,0.12),lens=50,only=["P04_key"])
shot("F02_front",["F02_"],toward_room("F02_",1.8,0.5),lens=35,only=["F02_","R02","F18_"])
shot("P09_face",["P09_"],toward_room("P09_",0.35,0.02),lens=50,only=["P09_"])
shot("D10_ctx",["D10_mother"],toward_room("D10_mother",0.35,0.1),lens=50)
shot("R11_ctx",["R11_"],toward_room("R11_",1.5,-0.6),lens=35)
shot("P08_under",["P08_chem_bottle_3"],toward_room("P08_chem_bottle_3",1.2,0.3),lens=35)
print("EXTRA_DONE")
