import bpy, os, numpy as np
from mathutils import Vector,Matrix
def image(name,data,fmt='PNG'):
 h,w=data.shape[:2]
 im=bpy.data.images.new(name,w,h,alpha=False)
 c=np.ones((h,w,4),'f');c[:,:,:3]=data[:,:,:3]/255
 im.pixels.foreach_set(c.ravel())
 sc=bpy.context.scene
 sc.render.image_settings.file_format=fmt
 sc.render.image_settings.color_mode='RGB';sc.render.image_settings.quality=95
 im.filepath_raw=os.path.abspath(name)
 im.file_format=fmt
 im.save(quality=95)
 return im
def material(im):
 m=bpy.data.materials.new('Indigo');m.use_nodes=True
 t=m.node_tree;t.nodes.clear()
 e=t.nodes.new('ShaderNodeEmission');p=t.nodes.new('ShaderNodeTexImage');p.image=im
 t.links.new(p.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
 return m
def setup():
 global camera,sc
 sc=bpy.context.scene
 sc.render.engine='CYCLES'
 sc.cycles.samples=10;sc.cycles.use_denoising=True;sc.cycles.max_bounces=0
 sc.render.film_transparent=True;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
 sc.view_settings.view_transform='Khronos PBR Neutral'
 camera=bpy.data.objects.new('Plate',bpy.data.cameras.new('Eye'))
 sc.collection.objects.link(camera);sc.camera=camera
 camera.data.clip_start=1.;camera.data.clip_end=8000
def render(file,w,h,direction=None,scale=720,target=(0,45,6)):
 if direction is not None:
  camera.data.type='ORTHO';camera.data.ortho_scale=scale
  v=Vector(direction).normalized()
  camera.matrix_world=Matrix.Translation(Vector(target)+v*1800)@(-v).to_track_quat('-Z','Y').to_matrix().to_4x4()
 else:
  camera.data.type='PERSP';camera.data.sensor_fit='VERTICAL';camera.data.sensor_height=24
  camera.data.lens=12/np.tan(np.deg2rad(32.5))
  camera.matrix_world=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
 sc.render.resolution_x=w;sc.render.resolution_y=h
 sc.render.filepath=os.path.abspath('tmp/'+file+'.png')
 bpy.ops.render.render(write_still=True)
def views(high,low):
 setup()
 for p in low:p.ob.hide_render=True
 render('left',1504,704,(-1,0,0),675)
 render('right',1504,704,(1,-.37,.245),680)
 render('rear',500,720,(0,-1,0),305)
 render('front',500,720,(0,1,0),305)
 render('hero',1440,830,(-.88,-.55,.48),660)
 render('other',1200,700,(.78,.84,.36),600)

def game(high,low,actions,shots,size=960):
 from rig import arms,posed_arms,names,gunbind,world,inv,bind,vec
 paths=[]
 for n,v in enumerate(arms[0]['images']):
  im=arms[0]['bufferViews'][v['bufferView']]
  path=os.path.abspath('tmp/glove'+str(n)+'.jpg')
  open(path,'wb').write(arms[1][im['byteOffset']:im['byteOffset']+im['byteLength']])
  paths.append(path)
 m=pbr(paths)
 gloves=[]
 for j,(pose,tri,uv) in enumerate(posed_arms()):
  me=bpy.data.meshes.new('gloves')
  me.from_pydata(pose(bind).tolist(),[],tri.tolist());me.update()
  ob=bpy.data.objects.new('sleeve',me);sc.collection.objects.link(ob)
  layer=me.uv_layers.new();layer.data.foreach_set('uv',uv[tri].astype('f').ravel())
  for tri0 in me.polygons:tri0.use_smooth=True
  me.materials.append(m);gloves.append((pose,me))
 for p in low:p.ob.hide_render=True
 for p in high:p.ob.hide_render=False
 for name,j in shots:
  a=world(actions[name][j])
  for p in high:
   k=names.index(p.joint)
   pos=vec(a[k]@inv(bind[k])@gunbind,p.pos*.001)*1000
   p.ob.data.vertices.foreach_set('co',pos.astype('f').ravel());p.ob.data.update()
  for pose,me in gloves:
   me.vertices.foreach_set('co',pose(a).astype('f').ravel());me.update()
  render(name+str(j),size,size*9//16)

def world_views(high,low):
 for p in high:p.ob.hide_render=True
 for p in low:p.ob.hide_render=False
 render('w-left',1504,704,(-.98,.33,.23),690)
 render('w-right',1504,704,(1,0,0),675)
 render('w-detail',1440,830,(1,-.69,.37),660)


def lights():
 scene=bpy.context.scene
 scene.world=bpy.data.worlds.new('Soft sky')
 scene.world.color=(.55,.558,.585)
 def box(pos,colour,power,w,h):
  light=bpy.data.lights.new('Bank',type='AREA')
  obj=bpy.data.objects.new('Bank',light)
  scene.collection.objects.link(obj)
  obj.location=pos
  obj.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
  light.shape='RECTANGLE';light.size=w;light.size_y=h
  light.energy=power*.56e6;light.color=colour
 box((-590,-110,630),(1,.91,.79),14,375,1150)
 box((440,380,590),(.79,.9,1),19,440,950)
 box((60,-620,300),(1,.88,.76),8,460,120)
 box((-620,-400,86),(.95,.97,1),3.35,560,860)
 box((660,-240,90),(1,.97,.92),2.95,480,780)
 box((-60,720,-260),(.85,.9,1),5,360,680)
 box((-790,50,-240),(.78,.86,1),5,370,960)
def pbr(paths):
 m=bpy.data.materials.new('Field kit' if 'glove' in paths[0] else 'Indigo Steel');m.use_nodes=True
 nt=m.node_tree
 bs=nt.nodes.get('Principled BSDF')
 def link(out,inp):nt.links.new(out,inp)
 def node(kind):return nt.nodes.new('ShaderNode'+kind)
 images=[]
 for i,path in enumerate(paths):
  pic=node('TexImage');pic.image=bpy.data.images.load(os.path.abspath(path),check_existing=True)
  if i:pic.image.colorspace_settings.name='Non-Color'
  images.append(pic.outputs[0])
 sep=node('SeparateColor');link(images[2],sep.inputs[0])
 mix=node('MixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.51
 link(images[0],mix.inputs[1]);link(sep.outputs[0],mix.inputs[2]);link(mix.outputs[0],bs.inputs['Base Color'])
 link(sep.outputs[1],bs.inputs['Roughness']);link(sep.outputs[2],bs.inputs['Metallic'])
 nm=node('NormalMap');link(images[1],nm.inputs['Color']);link(nm.outputs[0],bs.inputs['Normal'])
 return m
def plate_views(high,low,actions,shots,quick=False):
 paths=['tmp/'+x+'.jpg' for x in ('Indigo','Relief','Response')]
 full=pbr(paths);flat=material(bpy.data.images.load(os.path.abspath(paths[0]),check_existing=True))
 setup()
 def assign(grp,m):
  for q in high+low:
   q.ob.hide_render=q not in grp
   q.ob.data.materials.clear();q.ob.data.materials.append(m)
  if m==flat:
   sc.cycles.samples=4;sc.cycles.use_denoising=False;sc.view_settings.view_transform='Standard'
  else:
   sc.cycles.samples=8 if quick else 22;sc.cycles.use_denoising=True;sc.view_settings.view_transform='Khronos PBR Neutral'
 for mdl,prefix in [(high,''),(low,'w-')]:
  if quick and prefix:continue
  assign(mdl,flat)
  render(prefix+'flat-left',1504,704,(-1,0,0),675)
  render(prefix+'flat-right',1504,704,(1,0,0),675)
  if not prefix:
   render('rear',500,720,(0,-1,0),305)
   render('front',500,720,(0,1,0),305)
   render('flat-inhand',1440,830,(-.7,-.85,.4),553)
  assign(mdl,full)
  render(prefix+'left',1504,704,(-1,.21,.13) if prefix else (-1,0,.06),675)
  render(prefix+'right',1504,704,(1,0,.05) if prefix else (1,-.385,.22),675)
  if not prefix:
   render('hero',1680,936,(-.88,-.55,.48),648)
   render('other',1440,830,(.72,.84,.36),600)
   render('rear-detail',976,550,(-.625,-.93,.417),161,(0,-29,91))
   render('vent-detail',976,550,(-.86,.6,.31),207,(0,229,87))
   render('tape-detail',976,550,(-1,-.245,.34),164,(0,-132,52))
 assign(high,full)
 game(high,low,actions,shots if not quick else [shots[0],shots[3],shots[7]],1504)

def archive(sculpt,view,world):
 """Save a separately editable modeling scene. Keep the export hierarchy untouched."""
 sc=bpy.context.scene
 current=bpy.context.view_layer
 paths=['tmp/'+x+'.jpg' for x in ('Indigo','Relief','Response')]
 m=pbr(paths)
 # Lay out the packed material for subsequent editing.
 loc={'BSDF_PRINCIPLED':(300,300),'OUTPUT_MATERIAL':(670,300),'SEPARATE_COLOR':(-420,20),'NORMAL_MAP':(-380,-300),'MIX_RGB':(-40,410)}
 for n in m.node_tree.nodes:
  if n.type=='TEX_IMAGE':
   n.image.pack()
   j=next(i for i,a in enumerate(paths) if os.path.basename(a).lower()==os.path.basename(n.image.filepath).lower())
   n.location=(-900,[500,50,-370][j]);n.label=('Base colour','Tangent normal   +Y','Occlusion / Roughness / Metallic')[j]
  elif n.type in loc:n.location=loc[n.type]
 clay=bpy.data.materials.new('Tooling clay')
 clay.diffuse_color=(.22,.26,.3,1)
 originals=[]
 for level,group,name in [('source',sculpt,'01   Sculpt'),('view',view,'02   View'),('world',world,'03   World')]:
  c=bpy.data.collections.new(name);sc.collection.children.link(c)
  c.hide_render=level!='view'
  for p in group:
   ob=p.ob
   originals.append((ob.name,ob.hide_render,ob))
   sc.collection.objects.unlink(ob);c.objects.link(ob)
   ob.name=level+'  /  '+p.name;ob.hide_render=False
   ob['Attachment']=p.joint
   ob.data.materials.append(clay if level=='source' else m)
   ob.data.transform(Matrix.Diagonal((-.001,-.001,.001,1.)))
  current.layer_collection.children[name].hide_viewport=level!='view'
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type!='VIEW_3D':continue
   sp=area.spaces.active
   sp.overlay.show_overlays=False
   sp.shading.type='SOLID';sp.shading.color_type='TEXTURE'
   sp.clip_start=.001
   rv=sp.region_3d
   rv.view_location=Vector((0,-.045,.012))
   rv.view_distance=.83
   rv.view_rotation=Vector((-1,-.47,-.3)).to_track_quat('-Z','Y')
 sc.unit_settings.system='METRIC'
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('art/smg-police.blend'),compress=True,copy=True)
 for name,hidden,ob in originals:
  c=ob.users_collection[0]
  c.objects.unlink(ob);sc.collection.objects.link(ob);ob.name=name;ob.hide_render=hidden
  ob.data.materials.clear()
  ob.data.transform(Matrix.Diagonal((-1000.,-1000.,1000.,1.)))
  if not c.objects:bpy.data.collections.remove(c)
