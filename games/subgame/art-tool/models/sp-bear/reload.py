def playback():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.render.fps=30
 bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sp-bear.glb'))
 arm=next(o for o in sc.objects if o.type=='ARMATURE')
 obs=[o for o in sc.objects if o.type=='MESH' and o.find_armature()]
 print('OBJECTS',[(o.name,o.data.name) for o in obs])
 assert sorted(o.name for o in obs)==['body','team']
 assert len(arm.data.bones)==42 and set(poses)==set(bpy.data.actions.keys())
 print('re-imported',arm.name,[o.name for o in obs])
 sc.render.engine='BLENDER_WORKBENCH'
 shade=sc.display.shading;shade.light='FLAT';shade.color_type='TEXTURE';shade.show_specular_highlight=False
 sc.view_settings.view_transform='Standard';sc.render.film_transparent=True;sc.display.render_aa='8'
 ca=bpy.data.cameras.new('replay');ca.type='PERSP';ca.lens=47
 cam=bpy.data.objects.new('replay',ca);sc.collection.objects.link(cam);sc.camera=cam
 sc.render.resolution_x=760;sc.render.resolution_y=576;sc.render.resolution_percentage=100
 for ob in obs:
  m=ob.data.materials[0];nt=m.node_tree;nt.nodes.active=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
 for k,f,a,e,d in [('run',6,151,33,6.),('glad',64,-4,13,2.55),('idle',6,29,4,2.6)]:
  arm.animation_data.action=bpy.data.actions[k]
  arm.animation_data.action_slot=bpy.data.actions[k].slots[0]
  sc.frame_set(f)
  M=camera(a,e)
  cam.matrix_world=Matrix.Translation(Vector([0,0,.64])+Vector(M[2]*d))@Matrix(M.T).to_4x4()
  sc.render.filepath=os.path.abspath('tmp/game-'+k+'.png')
  bpy.ops.render.render(write_still=True)
playback()
