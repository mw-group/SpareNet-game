"""Preview the packed GLBs themselves. Skin with the exact keyed joint tracks at game time."""
import os,numpy as np,bpy
from mathutils import Vector,Matrix
from rig import *
from mesh import render,camera,setup,look
def image_load(g,b,i,base):
 im=g['images'][g['textures'][i]['source']];v=g['bufferViews'][im['bufferView']]
 f='tmp/'+('glove' if base=='arms' else 'tool')+str(i)+'.jpg'
 start=v.get('byteOffset',0);path=os.path.abspath(f)
 open(path,'wb').write(b[start:start+v['byteLength']])
 a=bpy.data.images.load(path,check_existing=True)
 if i!=0:a.colorspace_settings.name='Non-Color'
 return a
def finish(g,b,base):
 m=bpy.data.materials.new(base);m.use_nodes=True
 nt=m.node_tree;add=nt.nodes.new;link=nt.links.new
 bs=nt.nodes.get('Principled BSDF');out=nt.nodes.get('Material Output')
 imgs=[]
 for i in range(3):
  a=add('ShaderNodeTexImage');a.image=image_load(g,b,i,base);imgs.append(a.outputs[0])
 link(imgs[0],bs.inputs['Base Color'])
 nm=add('ShaderNodeNormalMap');link(imgs[1],nm.inputs['Color']);link(nm.outputs[0],bs.inputs['Normal'])
 rgb=add('ShaderNodeSeparateColor');link(imgs[2],rgb.inputs[0]);link(rgb.outputs[1],bs.inputs['Roughness']);link(rgb.outputs[2],bs.inputs['Metallic'])
 emit=add('ShaderNodeEmission');link(imgs[0],emit.inputs[0])
 def mode(flat):
  link(emit.outputs[0] if flat else bs.outputs[0],out.inputs[0])
 return m,mode

class Asset:
 def __init__(self,path):
  self.g,reader,b=glb(path)
  self.read=reader
  self.mesh=[]
  material,self.flat=finish(self.g,b,'arms' if path.startswith('refs') else 'tool')
  if 'skins' in self.g:self.ib=reader(self.g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
  for mesh in self.g['meshes']:
   for p in mesh['primitives']:
    d={k:reader(v) for k,v in p['attributes'].items()}
    verts=d['POSITION']@conv[:3,:3]
    normals=d['NORMAL']@conv[:3,:3]
    f=reader(p['indices']).reshape(-1,3)
    me=bpy.data.meshes.new(mesh['name']);me.from_pydata(verts.tolist(),[],f.tolist(),shade_flat=False);me.update()
    uv=me.uv_layers.new(name='Atlas')
    uv.data.foreach_set('uv',(d['TEXCOORD_0'][f.ravel()]*[1,-1]+[0,1]).astype('f').ravel())
    me.normals_split_custom_set_from_vertices(normals.tolist());me.update()
    ob=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(ob)
    ob.data.materials.append(material)
    self.mesh.append((ob,d))
 def show(self,on):
  for ob,_ in self.mesh:ob.hide_render=not on
 def keys(self,a,t):
  clip=next(q for q in self.g['animations'] if q['name']==a)
  n=len(self.read(clip['samplers'][0]['input']))
  return anim(clip,round((n-1)*t),self.read)
 def skin(self,m):
  xforms=conv@m@self.ib
  for ob,d in self.mesh:
   v=np.zeros_like(d['POSITION']);n=np.zeros_like(v)
   for j in range(4):
    w=d['WEIGHTS_0'][:,j:j+1]
    if not np.any(w):continue
    m=xforms[d['JOINTS_0'][:,j]]
    v+=(np.einsum('bij,bj->bi',m[:,:3,:3],d['POSITION'])+m[:,:3,3])*w
    n+=np.einsum('bij,bj->bi',m[:,:3,:3],d['NORMAL'])*w
   me=ob.data;me.vertices.foreach_set('co',v.ravel());me.update()
   n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-7)
   me.normals_split_custom_set_from_vertices(n.tolist());me.update()
 def zero(self):
  if 'skins' in self.g:
   for o,_ in self.mesh:o.location=-(Vector((conv@rest[38])[:3,3]))
 def center(self):
  ob=self.mesh[0][0]
  return (np.array(ob.bound_box).mean(axis=0)+ob.location)
def scene():
 sc=setup();cam=camera(sc)
 sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True;sc.cycles.max_bounces=2
 sc.cycles.use_adaptive_sampling=False
 sc.render.film_transparent=True
 sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.file_format='PNG'
 sc.world.use_nodes=True
 bg=sc.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.62,.72,.85,1);bg.inputs['Strength'].default_value=.40
 for pos,col,energy,size in [((-1.28,-1.16,2.15),(1,.88,.72),104,1.8),((1.14,.8,1.14),(.87,.9,1),65,1.25),((-.9,1.5,.5),(1,.89,.73),51,.88),((1.05,-.4,-.46),(.78,.86,1),12,1.4)]:
  d=bpy.data.lights.new('box','AREA');d.shape='DISK';d.size=size;d.color=col;d.energy=energy*.56
  ob=bpy.data.objects.new('box',d);sc.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 return sc,cam
def eye(cam):
 cam.location=(0,0,0);cam.rotation_euler=(np.pi/2,0,0);cam.data.type='PERSP'
 cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24;cam.data.lens=12/np.tan(np.radians(32.5));cam.data.clip_start=.015
def gallery(proof=False,only=''):
 sc,cam=scene()
 arms=Asset('refs/arms-police');arms.show(False)
 for k in ['cutter','drill']:
  for prefix in (['vm-'] if proof else ['vm-','w-']):
   f=prefix+k
   if only and only.removesuffix('-frames')!=f:continue
   obj=Asset('out/'+f);obj.zero()
   if not only.endswith('frames'):
    at=obj.center();vm=prefix=='vm-'
    views=[(-1,.02,.065),(.88,.55,.25)] if vm else [(1,-.025,.035),(-.86,-.67,.32)]
    if proof:views+=[(-.55,-1,.47),(0,1,0),(0,-1,0)]
    for j,dr in enumerate(views):
     sc.cycles.samples=5 if proof else 14
     look(cam,at,dr,((.605 if k=='drill' else .52) if j<3 else .34))
     render(sc,f+'-lit'+str(j),1080,650 if j<3 else 945)
     if j<2:
      obj.flat(True);sc.cycles.samples=12;sc.cycles.use_denoising=False
      render(sc,f+'-flat'+str(j),960,578)
      obj.flat(False);sc.cycles.use_denoising=True
    if f=='w-drill':
     mounted=obj.g['nodes'][1]
     for o,_ in obj.mesh:o.location=conv[:3,:3]@np.array(mounted['translation'])
     for j,dr in enumerate([(-1,-.43,.20),(.92,-.65,.42)]):
      look(cam,obj.center(),dr,.64)
      sc.cycles.samples=9;render(sc,'drill-on-lit'+str(j),1000,600)
      obj.flat(True);sc.cycles.samples=12;sc.cycles.use_denoising=False
      render(sc,'drill-on-flat'+str(j),900,540)
      obj.flat(False);sc.cycles.use_denoising=True
   if prefix=='vm-':
    for o,_ in obj.mesh:o.location=(0,0,0)
    arms.show(True);eye(cam)
    lights=[o.data for o in sc.objects if o.type=='LIGHT']
    colors=[tuple(l.color) for l in lights]
    for ob in sc.objects:
     if ob.type=='LIGHT':
      ob.data.color=(1,.70,.39) if ob.location.x<0 else (.64,.78,1)
    sc.cycles.samples=5
    for a,ts in shots.items():
     if proof and a not in ('idle','work','draw','away'):continue
     for j,t in enumerate(ts):
      if proof and (a,j) not in [('idle',0),('work',2),('draw',0),('draw',2),('away',3)]:continue
      m=obj.keys(a,t);obj.skin(m);arms.skin(m)
      render(sc,f+'-'+a+str(j),768 if proof else 544,432 if proof else 306)
    for light,color in zip(lights,colors):light.color=color
    arms.show(False)
   obj.show(False)
shots={'idle':[0,.25,.5,.75],'run':[0,.25,.5,.75],'draw':[0,.44,.61,1],'work':[0,.24,.55,.84],'done':[0,.33,.56,1],'away':[0,.31,.53,1]}
