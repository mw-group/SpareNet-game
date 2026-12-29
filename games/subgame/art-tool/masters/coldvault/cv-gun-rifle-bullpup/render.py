import os,bpy,pickle,math,sys
from mathutils import Vector,Matrix
from rig import *
from atlas import normal
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=6;sc.cycles.max_bounces=2;sc.cycles.use_denoising=True
sc.cycles.transparent_max_bounces=1
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Softbox')
sc.world.color=(.62,.66,.72)
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
def material(name,files,flat=False):
 m=bpy.data.materials.new(name);m.use_nodes=True
 ns=m.node_tree.nodes;link=m.node_tree.links.new
 p=ns.get('Principled BSDF')
 def tex(i):
  t=ns.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.abspath('tmp/'+files[i]+'.jpg'),check_existing=True)
  if i:t.image.colorspace_settings.name='Non-Color'
  return t.outputs[0]
 if flat:
  e=ns.new('ShaderNodeEmission');link(tex(0),e.inputs[0]);link(e.outputs[0],ns.get('Material Output').inputs[0])
 else:
  sep=ns.new('ShaderNodeSeparateColor');link(tex(2),sep.inputs[0])
  mx=ns.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.28;link(tex(0),mx.inputs[1]);link(sep.outputs[0],mx.inputs[2])
  link(mx.outputs[0],p.inputs['Base Color'])
  link(sep.outputs[1],p.inputs['Roughness']);link(sep.outputs[2],p.inputs['Metallic'])
  norm=ns.new('ShaderNodeNormalMap');link(tex(1),norm.inputs[1]);link(norm.outputs[0],p.inputs['Normal'])
 return m
files=['sand','normal','orm']
lit=material('Pale sand',files);flat=material('Color only',files,True)
for img in ag['images']:
 bv=ag['bufferViews'][img['bufferView']];start=bv.get('byteOffset',0);open('tmp/'+img['name']+'.jpg','wb').write(ab[start:start+bv['byteLength']])
police=material('Field kit',[d['name'] for d in ag['images']])
def make(name,v,f,uv,n,material):
 m=bpy.data.meshes.new(name);m.from_pydata(v.tolist(),[],f.tolist());m.update()
 m.materials.append(material)
 uv=uv.copy().reshape(-1,2);uv[:,1]=1-uv[:,1]
 m.uv_layers.new().data.foreach_set('uv',uv.astype('f').ravel())
 m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 if n is not None:m.normals_split_custom_set(n.reshape(-1,3).tolist())
 m.update()
 ob=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(ob)
 return ob
def lights(pos,color,watts,size):
 bpy.ops.object.light_add(type='AREA',location=pos)
 l=bpy.context.object;l.data.energy=watts;l.data.shape='DISK';l.data.size=size;l.data.color=color
 l.rotation_euler=(Vector((0,.1,0))-l.location).to_track_quat('-Z','Y').to_euler()
lights((-.65,-.15,.94),(1,.86,.68),17,1.)
lights((.65,-.2,.52),(.68,.8,1),13,.9)
lights((.1,.75,.18),(1,.78,.56),8,.44)
bpy.ops.object.camera_add()
cam=sc.camera=bpy.context.object;cam.data.clip_start=.005
def shot(name,pos,target,w,h,span=0,unlit=False):
 cam.location=pos;cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 if span:cam.data.type='ORTHO';cam.data.ortho_scale=span
 else:cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.angle_y=math.radians(65)
 sc.render.resolution_x=w;sc.render.resolution_y=h
 sc.view_settings.view_transform='Standard' if unlit else 'AgX'
 sc.view_settings.look='None' if unlit else 'AgX - Medium High Contrast'
 sc.cycles.samples=5 if unlit else 10;sc.cycles.use_denoising=not unlit
 sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
 bpy.ops.render.render(write_still=True)
def clear():
 for ob in list(sc.objects):
  if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
def gun(P,w=None,m=None):
 for d in P:
  T=A@w[d['bone']]@inv(R[d['bone']])@bind if w is not None else np.eye(4)
  make(d['name'],trans(T,d['v']*.001),d['f'],d['uv']/4096,d['n']@T[:3,:3].T,m or lit)
vm=pickle.load(open('tmp/uv.pkl','rb'))
if 'review' in sys.argv or 'sheet' in sys.argv:
 for idx,P in enumerate([vm,pickle.load(open('tmp/world.pkl','rb'))]):
  clear();gun(P)
  p='w' if idx else 'v'
  shot(p+'0',(-1,.05,.02),(0,.05,.02),1320,640,.70)
  shot(p+'1',(.95,.55,.29),(0,.05,.028),1320,640,.704)
  for ob in sc.objects:
   if ob.type=='MESH':ob.data.materials[0]=flat
  shot(p+'2',(-.95,-.34,.18),(0,.05,.02),1320,640,.71,True)
  shot(p+'3',(1,.05,.02),(0,.05,.02),1320,640,.70,True)
 clear();gun(vm)
 shot('macro',(-.55,-.95,.54),(0,-.075,.117),1100,616,.255)
 shot('nose',(-.47,1,.38),(0,.233,.078),1100,616,.33)
 shot('rear',(0,-1,.022),(0,.11,.022),500,780,.36)
 shot('front',(0,1,.022),(0,.11,.022),500,780,.36)
for name,i in [('idle',38),('run',9),('fire',7),('aim-idle',30),('reload',18),('reload',44),('reload-empty',66),('look',24)]:
 if 'sheet' not in sys.argv and 'game' not in sys.argv and name not in sys.argv:continue
 clear();w=fk(keys(name)[i]);gun(vm,w)
 for j in [0,1]:
  m=mesh(ag,ab,j)
  v=trans(A,skin(m,w));f=m['tri']
  # blend reference normals with the same four weights as the skin
  B=A@w@inv(R)
  rot=(B[m['JOINTS_0'],:3,:3]*m['WEIGHTS_0'][:,:,None,None]).sum(1)
  n=unit((rot@m['NORMAL'][:,:,None]).squeeze(-1))
  make('sleeve',v,f,m['TEXCOORD_0'][f],n[f],police)
 shot(name+str(i),(0,0,0),(0,1,0),1056,594)
