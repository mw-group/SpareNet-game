import bpy,os
from mathutils import Vector

def surf(paths,name):
 m=bpy.data.materials.new(name);m.use_nodes=True
 t=m.node_tree;t.nodes.clear()
 def node(k):return t.nodes.new('ShaderNode'+k)
 def link(a,b):t.links.new(a,b)
 def img(path,non=False):
  n=node('TexImage');n.image=bpy.data.images.load(os.path.abspath(path),check_existing=True)
  if non:n.image.colorspace_settings.name='Non-Color'
  return n.outputs[0]
 base=img(paths[0]);normal=img(paths[1],True);orm=img(paths[2],True)
 split=node('SeparateColor');link(orm,split.inputs[0])
 bump=node('NormalMap');link(normal,bump.inputs['Color'])
 ao=node('MixRGB');ao.blend_type='MULTIPLY';ao.inputs[0].default_value=.46
 link(base,ao.inputs[1]);link(split.outputs[0],ao.inputs[2])
 p=node('BsdfPrincipled')
 link(ao.outputs[0],p.inputs['Base Color']);link(split.outputs[1],p.inputs['Roughness'])
 link(split.outputs[2],p.inputs['Metallic']);link(bump.outputs[0],p.inputs['Normal'])
 link(p.outputs[0],node('OutputMaterial').inputs[0])
 return m

def lights(scene):
 scene.world=bpy.data.worlds.new('soft box');scene.world.use_nodes=True
 bg=scene.world.node_tree.nodes.get('Background')
 bg.inputs[0].default_value=(.42,.47,.57,1);bg.inputs[1].default_value=.74
 def card(name,loc,tint,power,w,h):
  lamp=bpy.data.lights.new(name,'AREA');lamp.energy=power;lamp.color=tint
  lamp.shape='RECTANGLE';lamp.size=w;lamp.size_y=h
  ob=bpy.data.objects.new(name,lamp);scene.collection.objects.link(ob)
  ob.location=loc;ob.rotation_euler=(Vector((0,-.20,.0))-ob.location).to_track_quat('-Z','Y').to_euler()
 card('overhead',(0.26,-.37,.96),(.95,.97,1),17,1.25,.47)
 card('left fill',(.92,.44,.45),(1,.80,.63),10,1.1,.75)
 card('right rim',(-.68,-.6,.48),(.74,.86,1),19,.97,.28)
 card('sweep',(-.27,.81,.2),(1,.87,.74),9,1.3,.6)
 scene.cycles.samples=7;scene.cycles.max_bounces=1;scene.cycles.use_denoising=True
