import bpy,math,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from meshwork import colors
def bind(arm,cs,geo,tex=False):
 V,W,F,U,L=geo
 me=bpy.data.meshes.new('Marksman')
 me.from_pydata(V.tolist(),[],F.tolist());me.update()
 ob=bpy.data.objects.new('body',me);bpy.context.collection.objects.link(ob)
 me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
 uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',U.ravel().astype(np.float32))
 for b in arm.data.bones:ob.vertex_groups.new(name=b.name)
 for i,w in enumerate(W):
  for n,k in w.items():ob.vertex_groups[n].add([i],k,'REPLACE')
 ob.parent=arm
 m=ob.modifiers.new('Rig','ARMATURE');m.object=arm
 arm.animation_data.action=None
 arm.animation_data.use_nla=False
 for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
 cats=['body','head'] if tex else list(colors)
 for name in cats:
  mat=bpy.data.materials.new(name+'_studio');mat.use_nodes=True
  tree=mat.node_tree;b=tree.nodes.get('Principled BSDF')
  if tex:
   def node(kind,**kw):
    o=tree.nodes.new('ShaderNode'+kind)
    for k,v in kw.items():setattr(o,k,v)
    return o
   link=tree.links.new
   for k in ['color','normal','orm']:
    im=bpy.data.images.load(str(Path('tmp',name+'_'+k+'.jpg').absolute()),check_existing=True)
    if k!='color':im.colorspace_settings.name='Non-Color'
    t=node('TexImage',image=im,name=k)
    if k=='color':link(t.outputs[0],b.inputs['Base Color'])
    if k=='normal':
     n=node('NormalMap');link(t.outputs[0],n.inputs[1]);link(n.outputs[0],b.inputs['Normal'])
    if k=='orm':
     n=node('SeparateColor');link(t.outputs[0],n.inputs[0]);link(n.outputs[1],b.inputs['Roughness']);link(n.outputs[2],b.inputs['Metallic'])
  else:b.inputs['Base Color'].default_value=tuple((v/255)**2.2 for v in colors[name])+(1.,)
  me.materials.append(mat)
 idx=np.array([cats.index(c.group if tex else c.mat) for c in cs],np.int32)
 me.polygons.foreach_set('material_index',idx[L]);me.update()
 bpy.context.view_layer.update()
 return ob
def setup():
 sc=bpy.context.scene;sc.render.engine='CYCLES'
 sc.cycles.samples=4;sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.use_denoising=True
 sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
 sc.render.film_transparent=True
 sc.world=bpy.data.worlds.new('soft');sc.world.color=(.65,.71,.83)
 sc.view_settings.view_transform='Standard'
 bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';sc.camera=cam
 for pos,energy,size,col in [((-3,-4,4.7),455,3.5,(1.,.86,.72)),((3,-2,2.6),220,3,(.74,.82,1)),((1.8,2,3.5),460,2,(1,.93,.81))]:
  bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=energy;o.data.shape='DISK';o.data.size=size;o.data.color=col
  o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
 return sc
def shot(sc,title,w,h,scale,at=(0,0,.9),angle=0,tilt=0,samples=4):
 cam=sc.camera;d=math.radians(angle);t=math.radians(tilt)
 cam.location=Vector(at)+Vector((math.sin(d)*math.cos(t),-math.cos(d)*math.cos(t),math.sin(t)))*5
 cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler()
 sc.render.resolution_x=w;sc.render.resolution_y=h;cam.data.ortho_scale=scale*max(1,w/h)
 sc.cycles.samples=samples;sc.render.filepath=str(Path('tmp',title+'.png').absolute())
 bpy.ops.render.render(write_still=True)
def flat(ob):
 for mat in ob.data.materials:
  tree=mat.node_tree
  e=tree.nodes.new('ShaderNodeEmission');tree.links.new(tree.nodes['color'].outputs[0],e.inputs[0])
  tree.links.new(e.outputs[0],tree.nodes.get('Material Output').inputs[0])
def preview(ob):
 sc=setup()
 for typ in ['lit','flat']:
  if typ=='flat':flat(ob)
  for i,d in enumerate([0,90,180,35,-90]):
   shot(sc,typ+str(i),480,1000,1.89,angle=d,samples=5 if typ=='lit' else 1)
  for i,d in enumerate([0,35,90]):
   shot(sc,typ+'face'+str(i),580,580,.371,(0,-.036,1.627),angle=d,samples=6 if typ=='lit' else 1)
def pose(arm,name,frame):
 action=bpy.data.actions[name]
 arm.animation_data.action=action
 if action.slots:arm.animation_data.action_slot=action.slots[0]
 bpy.context.scene.frame_set(int(frame))
 bpy.context.view_layer.update()
def relative(arm):
 r=arm.pose.bones['hold.R'].matrix
 l=arm.pose.bones['hold.L'].matrix
 print('grips',r.inverted()@l.translation, 'R',r,flush=True)
