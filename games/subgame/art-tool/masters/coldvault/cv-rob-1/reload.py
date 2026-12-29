for lod in ['-far','']:
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=60
 bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/cv-rob-1'+lod+'.glb'),bone_heuristic='BLENDER')
 rig=next(o for o in sc.objects if o.type=='ARMATURE')
 ob=next(o for o in sc.objects if o.type=='MESH');me=ob.data
 rig.data.pose_position='REST'
 camera();emit();sc.cycles.samples=5;sc.cycles.transparent_max_bounces=16
 for m in me.materials:
  nt=m.node_tree
  def node(typ):return nt.nodes.new('ShaderNode'+typ)
  def link(t,n,inp,out=0):nt.links.new(t.outputs[out],n.inputs[inp])
  color=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB')
  geo=node('NewGeometry');em=node('Emission');mix=node('MixShader');clear=node('BsdfTransparent');out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
  link(color,em,'Color');link(geo,mix,0,'Backfacing');link(em,mix,1);link(clear,mix,2);link(mix,out,0)
 for i,a in enumerate([0,92,180,-32]):shoot('re'+lod+str(i),a,318,680,1.92)
 if not lod:
  shoot('re-face',25,530,680,.52,(0,-.02,1.55))
  run('motion')
  for i,n in enumerate(['crouch-f','run-l','rifle-hold']):
   pose(n,.33)
   ctr,scale=centering(430,680)
   shoot('re-act'+str(i),35,430,680,scale,ctr,.12)
