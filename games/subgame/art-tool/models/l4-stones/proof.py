def proof():
 # CPU emission proof. Camera and object placements only exist in this preview scene.
 sc=bpy.context.scene
 sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.use_denoising=False
 sc.cycles.max_bounces=0
 sc.view_settings.view_transform='Standard'
 sc.render.film_transparent=False;sc.render.resolution_percentage=100
 sc.render.resolution_x=1960;sc.render.resolution_y=880
 sc.render.image_settings.file_format='PNG'
 sc.world=bpy.data.worlds.new("Paper")
 sc.world.color=(.68,.718,.785)
 cam=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
 sc.collection.objects.link(cam);sc.camera=cam
 cam.data.type='ORTHO';cam.data.ortho_scale=21.6
 cam.location=(0,-28,10.1)
 cam.rotation_euler=(Vector((0,0,4.56))-cam.location).to_track_quat('-Z','Y').to_euler()
 img=bpy.data.images.load(os.path.abspath('tmp/atlas.jpg'));img.scale(512,512)
 for mat in mats:
  for node in mat.node_tree.nodes:
   if node.type=='TEX_IMAGE':node.image=img
 for objs in models.values():
  for _,o in objs:o.hide_render=True
 for name,x,y,z,a in [('gate',-6.7,0,0,-.214),('fall',6.86,0,0,.36),('rock-b',.28,2,0,-.242),('rock-c',-2.69,-2.3,0,.321),('cairn',2.54,-2.73,0,-.24),('icicles',-6.2,0,9.11,-.04)]:
  for _,o in models[name]:o.hide_render=False;o.location=(x,y,z);o.rotation_euler[2]=a
 bpy.ops.mesh.primitive_plane_add(size=120,location=(0,0,-.002))
 mat=bpy.data.materials.new('Proof ground');mat.use_nodes=True
 nodes=mat.node_tree.nodes;nodes.clear()
 out=nodes.new('ShaderNodeOutputMaterial');em=nodes.new('ShaderNodeEmission')
 em.inputs[0].default_value=(.68,.718,.785,1)
 mat.node_tree.links.new(em.outputs[0],out.inputs[0])
 bpy.context.object.data.materials.append(mat)
 sc.render.filepath=os.path.abspath('tmp/blender.png')
 bpy.ops.render.render(write_still=True)
proof()
