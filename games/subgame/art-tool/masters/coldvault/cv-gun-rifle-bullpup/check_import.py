import bpy,os
for kind in ('vm','w'):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.scene.render.fps=30
 s=bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/'+kind+'-rifle-bullpup.glb'))
 assert 'FINISHED' in s
 objs=bpy.context.scene.objects
 meshes=[o for o in objs if o.type=='MESH'];skeleton=[o for o in objs if o.type=='ARMATURE']
 print(kind,len(meshes),'meshes',len(skeleton),'rigs',len(bpy.data.actions),'actions')
 print([(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
 print('Helper objects',[(o.name,len(o.data.loop_triangles),o.hide_render) for o in meshes if not o.name.startswith(('gun-','w-'))])
 print('Triangles in imported file',sum(len(m.data.loop_triangles) for m in meshes if m.name.startswith(('gun-','w-'))))
 if kind=='vm':assert len(skeleton)==1 and len(skeleton[0].data.bones)==49 and len(bpy.data.actions)==11
 else:
  assert len(meshes)==1 and len(skeleton)==0
  print('World',meshes[0].location[:],meshes[0].dimensions[:])
