import bpy,os,math,numpy as np
from mathutils import Vector,Matrix,Quaternion
from math import pi,radians
def stage(flat=False):
 sc=bpy.context.scene
 sc.render.engine='CYCLES'
 sc.cycles.samples=4;sc.cycles.use_denoising=not flat;sc.cycles.max_bounces=2
 sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
 sc.view_settings.view_transform='Standard' if flat else 'AgX'
 if not flat:sc.view_settings.look='AgX - Medium High Contrast'
 world=bpy.data.worlds.new('Bounce')
 world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.68,.74,.85,1)
 world.node_tree.nodes.get('Background').inputs[1].default_value=.58
 sc.world=world
 cam=bpy.data.cameras.new('Lens');o=bpy.data.objects.new('Lens',cam);bpy.context.collection.objects.link(o);sc.camera=o
 cam.clip_start=.003;cam.clip_end=5000
 return sc
def area(pos,target,w,h,power,color):
 l=bpy.data.lights.new('Bank','AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=power;l.color=color
 o=bpy.data.objects.new('Bank',l);bpy.context.collection.objects.link(o)
 o.location=pos;o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def aim(sc,loc,at,width,angle=None):
 cam=sc.camera;cam.location=loc
 cam.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
 cam.data.type='ORTHO' if angle is None else 'PERSP'
 if angle is None:cam.data.ortho_scale=width
 else:cam.data.angle=angle
def shoot(sc,path,w,h):
 sc.render.resolution_percentage=100;sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.filepath=os.path.abspath('tmp/'+path+'.png')
 bpy.ops.render.render(write_still=True)
def clay(forms):
 sc=stage()
 for i,b in enumerate(forms):
  for key in b.keys:
   m=bpy.data.materials.new(key);m.use_nodes=True
   bs=m.node_tree.nodes.get('Principled BSDF')
   bs.inputs['Base Color'].default_value=(*({'ochre':(.65,.26,.035),'brass':(.62,.34,.1),'horn':(.08,.042,.023),'hone':(.66,.65,.64),'steel':(.46,.43,.4),'grind':(.52,.51,.49),'nick':(.12,.12,.12)}.get(key,(.055,.062,.07))),1)
   bs.inputs['Metallic'].default_value=.0 if key in ('rubber','check','horn') else .75
   bs.inputs['Roughness'].default_value=.4
   b.ob.data.materials.append(m)
  me=b.ob.data
  for poly,region in zip(me.polygons,me.attributes['region'].data):poly.material_index=region.value
  for j,(rx,rz) in enumerate([(0,0),(-22,178),(-78,0)]):
   o=b.ob if j==0 else b.ob.copy()
   if j:bpy.context.collection.objects.link(o)
   o.rotation_euler=(radians(rx),0,radians(rz));o.location=(0,0,155-j*124-i*60)
 aim(sc,(0,900,0),(0,0,0),349)
 area((-160,270,210),(0,0,0),280,180,1650000,(1,.88,.75))
 area((90,-130,210),(0,0,0),430,130,2150000,(.7,.81,1))
 shoot(sc,'clay',1280,1320)
def surface(base='tmp/',flat=False):
 m=bpy.data.materials.new('Tools');m.use_nodes=True
 tree=m.node_tree;nodes=tree.nodes;link=tree.links.new
 def tex(s,raw):
  t=nodes.new('ShaderNodeTexImage');im=bpy.data.images.load(os.path.abspath(base+s+'.jpg'),check_existing=True);t.image=im
  if raw:im.colorspace_settings.name='Non-Color'
  return t.outputs[0]
 output=nodes.get('Material Output')
 color=tex('Color',False)
 if flat:
  sh=nodes.new('ShaderNodeEmission');link(color,sh.inputs[0])
 else:
  sh=nodes.get('Principled BSDF')
  link(color,sh.inputs['Base Color'])
  n=nodes.new('ShaderNodeNormalMap');link(tex('Normal',True),n.inputs['Color']);link(n.outputs[0],sh.inputs['Normal'])
  split=nodes.new('ShaderNodeSeparateColor');link(tex('ORM',True),split.inputs[0])
  link(split.outputs[1],sh.inputs['Roughness']);link(split.outputs[2],sh.inputs['Metallic'])
 link(sh.outputs[0],output.inputs[0])
 return m
def review(forms,flat=False):
 sc=stage(flat);mat=surface(flat=flat)
 for i,b in enumerate(forms):
  b.ob.data.materials.clear();b.ob.data.materials.append(mat)
  for j,(rx,rz) in enumerate([(0,0),(-14,180),(-44,28)]):
   o=b.ob if j==0 else b.ob.copy()
   if j:bpy.context.collection.objects.link(o)
   o.rotation_euler=(radians(rx),0,radians(rz));o.location=((-15 if j!=1 else 15) if i==0 else (6 if j!=1 else -6),0,178-j*130-i*68)
 aim(sc,(0,900,14),(0,0,14),322)
 area((-210,290,220),(0,0,0),290,165,1640000,(1,.9,.79))
 area((90,-110,260),(0,0,0),360,130,2250000,(.72,.86,1))
 area((200,240,-165),(0,0,0),360,160,1190000,(.81,.9,1))
 sc.cycles.samples=2 if flat else 7
 shoot(sc,'flat' if flat else 'lit',1540,1950)
def mesh(name,p,n,uv,f,mat):
 me=bpy.data.meshes.new(name)
 me.from_pydata(p.tolist(),[],f.tolist())
 lay=me.uv_layers.new(name='UVMap')
 lay.data.foreach_set('uv',np.array(uv[f],np.float32).ravel())
 me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 me.normals_split_custom_set_from_vertices(n.tolist())
 me.materials.append(mat)
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 return ob
samples={
 'idle':[.0,.28,.5,.78],
 'run':[.13,.33,.62,.86],
 'draw':[.405,.485,.58,.81],
 'away':[0,.3,.40,.50],
 'cut-left':[.2,.43,.565,.72],
 'cut-right':[.26,.45,.59,.74],
 'stab':[.26,.41,.59,.77],
 'look':[.2,.37,.54,.73]}
def player(forms,proof=False):
 import rig,bake
 sc=stage(proof);sc.cycles.samples=1 if proof else 5
 sc.cycles.max_bounces=1
 armdata=list(rig.arms_data())
 ma=surface('tmp/arm',proof);mk=surface('tmp/',proof)
 for o in list(bpy.data.objects):
  if o.type=='MESH':o.hide_render=True
 area((-.52,-.2,.64),(0,.35,-.15),.64,.39,11,(1,.82,.59))
 area((.15,.92,.6),(0,.35,-.15),.74,.34,20,(.66,.84,1))
 area((.72,.1,-.13),(0,.32,-.12),.38,.55,6,(.96,.69,.53))
 sc.render.use_persistent_data=True
 for folder,b in enumerate(forms):
  d=bake.data(b)
  bind=np.array(rig.bind_transform(folder))
  kn=d['n']@bind[:3,:3].T
  kv=d['pts']*.001@bind[:3,:3].T+bind[:3,3]
  for act,times in samples.items():
   for i,t in enumerate(times):
    if proof and (act,i) not in [('idle',0),('draw',1),('look',1),('look',3),('cut-left',2),('cut-right',2),('stab',2)]:continue
    m=rig.pose(act,t,folder)
    T=rig.matrixes(m)
    obs=[]
    for q in armdata:
     p,n=rig.skin(q['POSITION'],q['NORMAL'],q['WEIGHTS_0'],q['JOINTS_0'],T)
     obs.append(mesh('Gloves',p,n,q['TEXCOORD_0']*[1,-1]+[0,1],q['f'],ma))
    p,n=rig.skin(kv,kn,np.ones((len(kv),1)),d['j'][:,None],T)
    obs.append(mesh('Study',p,n,d['uv'],d['tri'],mk))
    if proof:print(act,i,'knife',p.min(0),p.max(0))
    aim(sc,(0,0,0),(0,1,0),None,2*math.atan(math.tan(radians(32.5))*16/9))
    path=('try' if proof else 'act')+b.who+act+str(i)
    shoot(sc,path,800 if proof else 464,450 if proof else 261)
    for o in obs:bpy.data.meshes.remove(o.data)
def closeup(forms):
 import rig,bake
 sc=stage(True);sc.cycles.samples=3
 armdata=list(rig.arms_data())
 ma=surface('tmp/arm',True);mk=surface('tmp/',True)
 for o in list(bpy.data.objects):
  if o.type=='MESH':o.hide_render=True
 for folder,b in enumerate(forms):
  d=bake.data(b)
  bind=np.array(rig.bind_transform(folder))
  kn=d['n']@bind[:3,:3].T
  kv=d['pts']*.001@bind[:3,:3].T+bind[:3,3]
  m=rig.pose('idle',0,folder);T=rig.matrixes(m)
  obs=[]
  q=armdata[1]
  p,n=rig.skin(q['POSITION'],q['NORMAL'],q['WEIGHTS_0'],q['JOINTS_0'],T)
  obs.append(mesh('Gloves',p,n,q['TEXCOORD_0']*[1,-1]+[0,1],q['f'],ma))
  p,n=rig.skin(kv,kn,np.ones((len(kv),1)),d['j'][:,None],T)
  obs.append(mesh('Study',p,n,d['uv'],d['tri'],mk))
  H=rig.V.inverted()@rig.hierarchy(m)[22]
  P=H@Vector((-.03,.07,-.01))
  for i,D in enumerate([(-1,0,0),(0,1,.18),(0,-1,.2),(.05,.05,1)]):
   aim(sc,H@Vector(D),P,.225)
   sc.camera.rotation_euler=(H.to_3x3()@Vector(D)).to_track_quat('Z','Y').to_euler()
   shoot(sc,'hand'+b.who+str(i),490,440)
  for o in obs:bpy.data.meshes.remove(o.data)
def panels(forms):
 for o in list(bpy.data.objects):
  if o.type in ("CAMERA","LIGHT"):bpy.data.objects.remove(o,do_unlink=True)
 for flat in (False,True):
  sc=stage(flat);sc.cycles.samples=3 if flat else 9
  sc.render.use_persistent_data=True
  mat=surface(flat=flat)
  if not flat:
   area((-165,270,145),(0,0,0),275,147,1540000,(1,.89,.76))
   area((59,-120,210),(0,0,0),390,118,1890000,(.7,.83,1))
   area((160,203,-110),(0,0,0),260,110,780000,(.87,.9,1))
  for obj in bpy.data.objects:
   if obj.type=='MESH':obj.hide_render=True
  for i,b in enumerate(forms):
   obj=b.ob;obj.hide_render=False;obj.data.materials.clear();obj.data.materials.append(mat)
   mid=14.5 if i==0 else -7.05
   width=316 if i==0 else 234
   for j,(rx,rz,lean) in enumerate([(0,0,0),(-13,181,0),(-31,24,-3),(32,202,3)]):
    if flat and j>1:continue
    obj.rotation_euler=(radians(rx),radians(lean),radians(rz))
    obj.location=-(obj.rotation_euler.to_matrix()@Vector((mid,0,0)))
    aim(sc,(0,700,0),(0,0,0),width)
    shoot(sc,('base' if flat else 'light')+b.who+str(j),1032 if flat else 1376,284 if flat else 414)
   if not flat:
    obj.rotation_euler=(radians(-32 if i==0 else 18),radians(6 if i==0 else -6),radians(10))
    focus=Vector((20 if not i else -21,0,4 if not i else 0))
    obj.location=-(obj.rotation_euler.to_matrix()@focus)
    aim(sc,(0,700,0),(0,0,0),137 if i==0 else 106)
    shoot(sc,'detail'+b.who,1170,550)
   obj.location=(0,0,0);obj.rotation_euler=(0,0,0);obj.hide_render=True
  for o in list(bpy.data.objects):
   if o.type in ('LIGHT','CAMERA'):bpy.data.objects.remove(o,do_unlink=True)

def distances(forms):
 # World-size check, a 65 degree vertical field of view at 1080p
 sc=stage(True);sc.cycles.samples=5;mat=surface(flat=True)
 for idx,b in enumerate(forms):
  b.ob.data.materials.append(mat);b.ob.hide_render=True
  for d,x in ((1,-.43),(3,-.095),(8,.13),(16,.295),(40,.43)):
   ob=b.ob.copy();bpy.context.collection.objects.link(ob)
   ob.hide_render=False;ob.rotation_euler=(radians(-16),0,0)
   ob.location=(-d*1000*x,-1000*d,(.06-idx*.12)*1000*d)
 aim(sc,(0,0,0),(0,-1,0),None,2*math.atan(math.tan(radians(32.5))*16/9))
 sc.camera.data.clip_end=60000
 shoot(sc,'distance',1920,1080)
