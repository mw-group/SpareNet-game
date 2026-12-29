"""Bandit rifle. Run node blender.mjs make.py or add -- check qa for proofs."""
import bpy,bmesh,sys,os,numpy as np,math
from mathutils import Vector,Matrix
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
import model,rig
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for d in ('out','tmp'):os.makedirs(d,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=3
scene.cycles.use_denoising=False
scene.cycles.max_bounces=0
scene.render.film_transparent=True
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='Standard'
scene.render.filter_size=1.1
scene.render.fps=30
def raster(data,path,fmt='JPEG'):
 path=os.path.abspath(path);h,w=data.shape[:2]
 im=bpy.data.images.new('dye',w,h,alpha=False,float_buffer=False)
 pix=np.ones((h,w,4),np.float32);pix[:,:,:3]=data[::-1,:,:3]/255
 im.pixels.foreach_set(pix.ravel());im.update()
 im.filepath_raw=path;im.file_format=fmt
 scene.render.image_settings.quality=95
 im.save(quality=95)
 bpy.data.images.remove(im)
 return bpy.data.images.load(path)
def shader(im):
 m=bpy.data.materials.new('Bluing');m.use_nodes=True
 t=m.node_tree;t.nodes.clear()
 a=t.nodes.new('ShaderNodeTexImage');a.image=im
 e=t.nodes.new('ShaderNodeEmission');o=t.nodes.new('ShaderNodeOutputMaterial')
 t.links.new(a.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);return m
B=np.diag([-1,-1,1])
def mesh(name,V,F,U,M,check=True):
 me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update()
 uv=me.uv_layers.new()
 uv.data.foreach_set('uv',np.array([u for face in U for u in face],np.float32).ravel())
 if check:
  bm=bmesh.new();bm.from_mesh(me)
  assert all(e.is_manifold for e in bm.edges),name
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
  bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='EAR_CLIP')
  area=min(f.calc_area() for f in bm.faces)
  if area<1e-9:print('check area',name,area)
  for face in bm.faces:face.smooth=True
  for edge in bm.edges:
   edge.smooth=edge.calc_face_angle(0)<1.04
  bm.to_mesh(me);bm.free();me.update()
 ob=bpy.data.objects.new(name,me);scene.collection.objects.link(ob);me.materials.append(M)
 return ob
def build(world,M):
 parts,maps=model.build(world)
 objs=[]
 for p in parts:
  U=[[(u/4096,1-v/4096) for u,v in f] for f in p.U]
  ob=mesh(p.name,np.array(p.V)@B/1000,p.F,U,M)
  ob['bone']=p.bone;objs.append(ob)
 print('world' if world else 'vm',len(objs),sum(len(ob.data.polygons) for ob in objs),'triangles')
 return objs
cdata=bpy.data.cameras.new('press');cam=bpy.data.objects.new('press',cdata);scene.collection.objects.link(cam);scene.camera=cam
cdata.clip_start=.005;cdata.clip_end=20
def render(tag,w,h,eye=None,target=(0,102,-.5),size=.84):
 if eye is not None:
  cdata.type='ORTHO';cdata.ortho_scale=size
  v=Vector(B@np.asarray(eye));cam.location=Vector(B@np.asarray(target)/1000)+v;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 else:
  cdata.type='PERSP';cdata.sensor_fit='VERTICAL';cdata.sensor_height=24;cdata.lens=12/math.tan(math.radians(32.5))
  cam.location=(0,0,0);cam.rotation_euler=Vector((0,-1,0)).to_track_quat('-Z','Y').to_euler()
 scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.filepath=os.path.abspath('tmp/'+tag+'.png')
 bpy.ops.render.render(write_still=True)
def sideviews(prefix,review):
 render(prefix+'-left',1600,640,(-2,0,0))
 render(prefix+'-right',1600,640,(2,-.58,.48))
 if review:
  render(prefix+'-back',500,820,(.001,-2,.001),(0,100,3),.36)
  render(prefix+'-front',500,820,(0,2,0),(0,100,3),.36)
  render(prefix+'-angle',1600,830,(-.84,-1.7,.78),(0,100,10),.96)
  render(prefix+'-other',1600,710,(2,0,0))
if 'export' in args or 'sheet' in args:
 # The cached stages reuse only the new bake or rendered proofs.
 import release,motion,qa
 M=bpy.data.materials.new('Cage')
 vm=build(False,M);w=build(True,M);takes=motion.actions()
 if 'export' in args:
  if 'qa' in args:qa.check(vm);qa.check(w);qa.moving(vm,takes)
  release.encode('out/vm-rifle-bandit.glb',vm,takes)
  release.encode('out/w-rifle-bandit.glb',w)
 if 'sheet' in args:
  import press
  press.page(globals(),release.shots,takes,vm,w)
elif 'refresh' in args:
 import paint,high
 parts,charts=model.build()
 paint.layers(charts)
 high.sculpt(charts)
 high.trace(charts)
 high.bake(build(False,bpy.data.materials.new('cage')),raster)
elif 'high' in args or 'bake' in args or 'rays' in args:
 import high
 parts,charts=model.build()
 if 'high' in args:high.sculpt(charts)
 if "high" in args or "rays" in args:high.trace(charts)
 if 'bake' in args:high.bake(build(False,bpy.data.materials.new('cage')),raster)
elif 'relief' in args:
 import paint
 paint.layers(model.build()[1])
elif 'clay' in args:
 M=bpy.data.materials.new('clay');M.use_nodes=True
 scene.world=bpy.data.worlds.new('sky');scene.world.color=(.56,.56,.56);scene.cycles.samples=2
 # temporary emission from the geometry normal
 t=M.node_tree;a=t.nodes.new('ShaderNodeNewGeometry');d=t.nodes.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';d.inputs[1].default_value=(.38,.08,.62)
 e=t.nodes.new('ShaderNodeEmission');m=t.nodes.new('ShaderNodeMath');m.operation='ADD';m.inputs[1].default_value=.31
 t.links.new(a.outputs['Normal'],d.inputs[0]);t.links.new(d.outputs['Value'],m.inputs[0]);t.links.new(m.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],t.nodes.get('Material Output').inputs[0])
 vm=build(False,M)
 if "qa" in args:
  import qa
  qa.check(vm)
  import motion, release
  qa.moving(vm,motion.actions())
  w=build(True,M);qa.check(w)
  for ob in w:ob.hide_render=True
 sideviews('clay',True)
else:
 import release,paint,high,studio,qa
 surf=studio.surf
 if 'proof' not in args:
  parts,charts=model.build()
  paint.layers(charts)
  high.sculpt(charts)
  high.trace(charts)
 vm=build(False,bpy.data.materials.new('Master'))
 if 'proof' not in args:high.bake(vm,raster)
 names=['tmp/'+k+'.jpg' for k in ('base','normal','orm')]
 M=surf(names,'Canyon / Burnished')
 pigment=shader(bpy.data.images.load(os.path.abspath(names[0]),check_existing=True))
 def flat(objects,on):
  for ob in objects:ob.data.materials[0]=pigment if on else M
  scene.cycles.use_denoising=not on
  scene.cycles.samples=2 if on else 7
 def proofs(objects,key):
  flat(objects,True)
  sideviews(key,'check' in args)
  flat(objects,False)
  render(key+'-litL',1600,640,(-2,0,0) if key=='vm' else (-2,-.48,.41),size=.875)
  render(key+'-litR',1600,640,(2,-.5,.40) if key=='vm' else (2,0,0),size=.875)
  if key=='vm':
   render('crown',1050,750,(-1,-1.15,.91),(0,23,92),.217)
   render('cloth',1050,750,(1,-.48,.42),(0,-213,14),.219)
   render('furniture',1050,750,(-2,.85,.61),(0,241,79),.214)
 studio.lights(scene)
 if 'qa' in args:qa.check(vm)
 proofs(vm,'vm')
 if 'paint' not in args:release.finish(globals())
