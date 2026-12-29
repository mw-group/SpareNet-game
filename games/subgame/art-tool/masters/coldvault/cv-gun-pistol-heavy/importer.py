for key in ['w','vm']:
 reset()
 bpy.context.scene.render.fps=30
 opts={}
 if 'disable_bone_shape' in bpy.ops.import_scene.gltf.get_rna_type().properties:opts['disable_bone_shape']=True
 bpy.ops.import_scene.gltf(**opts,filepath=os.path.abspath('out/'+key+'-pistol-heavy.glb'),import_pack_images=True)
 controls={p.custom_shape for o in bpy.data.objects if o.type=='ARMATURE' for p in o.pose.bones if p.custom_shape}
 print('Imported mesh objects',[(o.name,len(o.data.loop_triangles),o in controls) for o in bpy.data.objects if o.type=='MESH'])
 objs=[o for o in bpy.data.objects if o.type=='MESH' and o not in controls]
 print(key,'loaded',len(objs),'meshes',sum(len(o.data.loop_triangles) for o in objs),'triangles')
 print('bones',sum(len(a.bones) for a in bpy.data.armatures),'clips',[(a.name,list(a.frame_range)) for a in bpy.data.actions])
 if key=='w':
  assert len(objs)==1 and len(bpy.data.armatures)==0
  print('bound',np.round([list(c) for c in objs[0].bound_box],4))
 else:assert len(objs)==18 and len(bpy.data.armatures[0].bones)==49
