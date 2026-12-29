import bpy, os
for kind in ['w','vm']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.scene.render.fps=30
 path=os.path.abspath('out/'+kind+'-sniper-bolt.glb')
 bpy.ops.import_scene.gltf(filepath=path)
 objs=list(bpy.context.scene.objects)
 print('Reopened',kind,len(objs),[a.name for a in bpy.data.actions])
 print('Geometry',sum(len(o.data.polygons) for o in objs if o.type=='MESH' and o.name!='Icosphere'))
 print('Objects',[(o.name,len(o.data.polygons)) for o in objs if o.type=='MESH'])
 if kind=='w':
  assert len(objs)==1 and objs[0].type=='MESH'
  print('World',objs[0].dimensions[:],objs[0].location[:])
  assert min(v.co.y for v in objs[0].data.vertices)<-.90
 else:
  a=next(o for o in objs if o.type=='ARMATURE')
  assert len(a.data.bones)==49
  assert len(bpy.data.actions)==12
  assert bpy.data.objects['lens'].type=='MESH'
  print('Tracks',[(t.name,int(t.strips[0].frame_end)) for t in a.animation_data.nla_tracks])
