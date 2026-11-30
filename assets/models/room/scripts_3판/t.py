# t.py : 시험용. roomA.blend 를 열고 지정한 함수만 돌린 뒤 tmp_test.blend 로 저장한다 (그 뒤 look.py 로 본다)
# sh run.sh t.py <blend> module.func [module.func ...]
import bpy, os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3 import *

a = args()
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, a[0]))
for o in [o for o in bpy.data.objects if o.name.startswith("DBG_")]:
    bpy.data.objects.remove(o)
std_mats()
for spec in a[1:]:
    m, f = spec.split(".")
    getattr(importlib.import_module(m), f)()
    bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, "tmp_test.blend"))
