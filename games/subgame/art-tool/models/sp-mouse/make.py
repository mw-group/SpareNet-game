"""node blender.mjs make.py -- all
    -- draft  for unpainted volume studies
    -- test   for a textured proof and contact sheet
"""
import bpy, sys, os, time
sys.path.insert(0,os.getcwd())
from model import *
from rig import anims,j,b,get,readglb,axes,struct,json
mode=sys.argv[-1] if sys.argv[-1] in ('audit','depth','check','draft','test','poses','motion','all') else 'all'
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
if mode=="check":
 import recheck
 sys.exit(0)
if mode=="depth":
 import depth
 sys.exit(0)
if mode=="audit":
 import audit
 sys.exit(0)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
bpy.ops.import_scene.gltf(disable_bone_shape=True,filepath=os.path.abspath('refs/sp-moves.glb'))
arm=bpy.data.objects['Snowball']
for o in list(bpy.data.objects):
 if o!=arm:bpy.data.objects.remove(o,do_unlink=True)
for mat in list(bpy.data.materials):bpy.data.materials.remove(mat)
arm.data.pose_position='REST'
objs=[]
def assign(name,sel):
 ids,faces=np.unique(F[sel],return_inverse=True)
 me=bpy.data.meshes.new(name);me.from_pydata(V[ids].tolist(),[],faces.reshape(-1,3).tolist());me.update()
 ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob);ob.parent=arm
 for i in j['skins'][0]['joints']:
  group=ob.vertex_groups.new(name=names[i])
  for k,id in enumerate(ids):
   if i in W[id]:group.add([k],W[id][i],'REPLACE')
 ob.modifiers.new('Snowball','ARMATURE').object=arm
 me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
 me.normals_split_custom_set_from_vertices(N[ids].tolist())
 objs.append((ob,ids,sel))
isTeam=np.isin(lab,list(team))
assign('body',~isTeam);assign('team',isTeam)
if mode!='draft':
 import paint
 data=paint.bake()
 tex=bpy.data.images.new('Mulberry',width=1024,height=1024,alpha=False,float_buffer=True)
 tex.colorspace_settings.name='sRGB'
 tex.pixels.foreach_set(np.concatenate((paint.linear(data),np.ones((1024,1024,1))),axis=2).astype('f').ravel())
 sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='JPEG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.quality=97
 tex.save_render(os.path.abspath('tmp/mulberry.jpg'),scene=sc)
 tex=bpy.data.images.load(os.path.abspath('tmp/mulberry.jpg'))
def material(ob,ids,sel):
 ma=bpy.data.materials.new(ob.name);ma.use_nodes=True
 nt=ma.node_tree;nt.nodes.clear()
 em=nt.nodes.new('ShaderNodeEmission');out=nt.nodes.new('ShaderNodeOutputMaterial')
 nt.links.new(em.outputs[0],out.inputs[0])
 me=ob.data;me.materials.append(ma)
 if mode=='draft':
  t=nt.nodes.new('ShaderNodeVertexColor');t.layer_name='study'
  nt.links.new(t.outputs[0],em.inputs[0])
  col=me.color_attributes.new('study','FLOAT_COLOR','CORNER')
  rgb=np.ones((len(F),3,3))*.6
  for i,la in enumerate(lab):
   mat=la.split('.')[0]
   rgb[i]=dict(scarf=[1,1,1],puff=[1,1,1],body=[.8,.1,.06],arm=[.75,.12,.04] if UV[i,:,1].mean()<.64 else [1,.5,.35],cave=[.06,.009,.012],tongue=[1,.1,.16],tail=[1,.34,.38],ear=[1,.36,.35]).get(mat,[.57,.39,.58])
  shade=np.clip(.54+N@[-.3,-.27,.5],.21,1)
  rgb*=shade[F,None]
  col.data.foreach_set('color',np.c_[rgb[sel].reshape(-1,3),np.ones(sel.sum()*3)].astype('f').ravel())
 else:
  t=nt.nodes.new('ShaderNodeTexImage');t.image=tex;nt.links.new(t.outputs[0],em.inputs[0])
  uv=me.uv_layers.new(name='UVMap')
  uv.data.foreach_set('uv',paint.coords[sel].ravel().astype('f'))
for ob,ids,sel in objs:material(ob,ids,sel)
if mode!='draft':
 if mode=='all':
  import depth
 import output
 output.save(objs,arm,mode=='all')
def render():
 from mathutils import Vector
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=4;sc.cycles.use_denoising=False
 sc.cycles.max_bounces=0;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG'
 sc.render.image_settings.color_mode='RGBA';sc.view_settings.view_transform='Standard'
 cam=bpy.data.cameras.new('preview');o=bpy.data.objects.new('camera',cam);sc.collection.objects.link(o);sc.camera=o
 cam.type='ORTHO'
 def shot(fn,a=0,e=5,act=None,f=0,size=540):
  P=V if not act else posed(anims[act][f])
  for ob,ids,sel in objs:
   ob.data.vertices.foreach_set('co',P[ids].astype('f').ravel());ob.data.update()
  a=math.radians(a);e=math.radians(e);direction=Vector([sin(a)*cos(e),-cos(a)*cos(e),sin(e)])
  o.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
  rot=o.rotation_euler.to_matrix();p=P@np.array(rot)
  c=(p.max(0)+p.min(0))*.5
  o.location=rot@Vector(c)+direction*4
  cam.ortho_scale=max(np.ptp(p[:,:2],axis=0))*1.08
  sc.render.resolution_x=size;sc.render.resolution_y=size;sc.render.resolution_percentage=100
  sc.render.filepath=os.path.abspath('tmp/'+fn+'.png');bpy.ops.render.render(write_still=True)
 for i,a in enumerate([0,90,180,-38]):shot('proof'+str(i),a,5)
 if mode=='draft':return
 shot('play',150,33,'run',9,230)
 if mode=='poses':
  opts=[('knead',[1,4,12,15,22,26],35),('throw',[2,4,5,6,7,9],-10),('run',[0,2,4,5,8,10],33),('glad',[0,4,7,10,14,20],12),('sad',[4,8,12,23,30,61],-14),('glad-2',[3,8,12,17,20,29],-32),('idle',[2,7,13,20,36,49],-28),('fall-front',[3,5,7,9,11,16],-50)]
  for i,(ac,fs,an) in enumerate(opts):
   for k,f in enumerate(fs): shot('pose'+str(i)+str(k),an,7,ac,f,254)
 if mode in ('motion','all'):
  for h,(ac,mm) in enumerate(anims.items()):
   for frame in range(4):
    i=int((len(mm)-1)*[.074,.33,.58,.8][frame])
    shot('action%02d_%d'%(h,frame),[18,-32,4,138][frame],[6,5,2,17][frame],ac,i,284)
 if mode=='all':
  for i,(ac,k,an,el) in enumerate(shots):shot('hero'+str(i),an,el,ac,k,1100 if i<4 else 850)
shots=[(None,0,0,4),(None,0,90,5),(None,0,180,5),('glad-2',29,-38,10),('knead',15,28,8),('throw',5,18,6),('fall-back',11,38,10),('fall-front',11,-55,10),('dizzy',6,5,8),('run',4,37,7),('glad',14,3,5),('sad',9,-12,7)]
render()
if mode=='all':
 import subprocess
 subprocess.run(['/opt/homebrew/bin/python3','sheet.py'],check=True)
 import recheck
