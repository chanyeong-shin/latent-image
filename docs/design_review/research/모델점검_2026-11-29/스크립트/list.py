import bpy, json
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=r"C:\Users\scysc\AppData\Local\Temp\claude\modelcheck\room.glb")
out=[]
for o in bpy.data.objects:
    tris=0
    if o.type=='MESH':
        o.data.calc_loop_triangles(); tris=len(o.data.loop_triangles)
    out.append(dict(name=o.name,type=o.type,parent=o.parent.name if o.parent else None,tris=tris,
       dims=[round(x,3) for x in o.dimensions],loc=[round(x,3) for x in o.matrix_world.translation],
       mats=[m.name for m in o.data.materials if m] if o.type=='MESH' else []))
json.dump(out,open(r"C:\Users\scysc\AppData\Local\Temp\claude\modelcheck\list.json","w"),ensure_ascii=False,indent=0)
bpy.ops.wm.save_as_mainfile(filepath=r"C:\Users\scysc\AppData\Local\Temp\claude\modelcheck\room.blend")
print("IMAGES",[(i.name,tuple(i.size)) for i in bpy.data.images][:400])
