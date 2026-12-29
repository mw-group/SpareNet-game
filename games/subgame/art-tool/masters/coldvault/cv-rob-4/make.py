import bpy,sys,os,time
import numpy as np
from mathutils import Vector,Matrix
from math import *
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
sys.path.insert(0,root)
for folder in ['tmp','out']:os.makedirs(folder,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[s for s in args if s!='--']
print(root,args,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def rig():
 bpy.ops.import_scene.gltf(filepath=os.path.join(root,'refs/cv-moves.glb'),bone_heuristic='BLENDER')
 for obj in list(sc.objects):
  if obj.type=='MESH':bpy.data.objects.remove(obj,do_unlink=True)
 return next(x for x in sc.objects if x.type=='ARMATURE')
if 'info' in args:
 a=rig()
 print(a.name,a.matrix_world,[(b.name,tuple(round(x,4) for x in b.head_local)) for b in a.data.bones])
 print(len(bpy.data.actions),[(x.name,x.frame_range[:],x.slots[0].name_display) for x in bpy.data.actions][:10],sc.render.fps)
 print([t.name for t in a.animation_data.nla_tracks],a.animation_data.action)
 print([o.name for o in sc.objects])
from surface import *
def form():
 global V,W,C,F,L,body,me,rigobj
 V,W,C,F,L=assemble();pack(C)
 print('bind cage',len(V),len(F),flush=True)
 rigobj=rig()
 rigobj.data.pose_position='REST'
 me=bpy.data.meshes.new('Driver')
 me.from_pydata((V*.001).tolist(),[],F);me.update()
 body=bpy.data.objects.new('body',me);sc.collection.objects.link(body)
 names={b.name:body.vertex_groups.new(name=b.name) for b in rigobj.data.bones}
 for i,w in enumerate(W):
  for b,v in w.items():names[b].add([i],v/sum(w.values()),'REPLACE')
 body.parent=rigobj;body.modifiers.new('Bind','ARMATURE').object=rigobj
 for m in ('body','head'):me.materials.append(bpy.data.materials.new(m+'.paint'))
 uvlay=me.uv_layers.new()
 for p,(ci,T) in zip(me.polygons,L):
  p.material_index=C[ci]['material'];p.use_smooth=True
  for j,t in zip(p.loop_indices,T):uvlay.data[j].uv=uv(C[ci],*t)
 me.update()
 bpy.context.view_layer.objects.active=body;body.select_set(True)
def camera():
 cam=bpy.data.cameras.new('Camera');ob=bpy.data.objects.new('Camera',cam);sc.collection.objects.link(ob);sc.camera=ob;cam.type='ORTHO'
 sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
 sc.render.film_transparent=True
 sc.view_settings.view_transform='Standard'
 sc.render.engine='BLENDER_WORKBENCH'
 st=sc.display.shading
 st.color_type='MATERIAL';st.light='STUDIO';st.show_cavity=True;st.cavity_type='WORLD';st.show_shadows=True;st.show_specular_highlight=False
 sc.display.render_aa='FXAA'
def shoot(name,a,w,h,scale,at=(0,0,.90),pitch=0):
 cam=sc.camera
 v=Vector((sin(radians(a))*cos(pitch),-cos(radians(a))*cos(pitch),sin(pitch)))
 cam.location=Vector(at)+v*5;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=scale
 sc.render.resolution_x=w;sc.render.resolution_y=h
 sc.render.filepath=os.path.join(root,'tmp/'+name+'.png')
 bpy.ops.render.render(write_still=True)
def draft():
 camera()
 for i,a in enumerate([0,90,180,42]):shoot('d%d'%i,a,520,1100,1.92)
 shoot('d4',25,700,800,.47,(0,-.012,1.592))
if 'draft' in args:
 form();draft()
def visibility():
 from mathutils.bvhtree import BVHTree
 P=[];tri=[];hi=[]
 for c in C:
  a,b=c['ids'].shape
  q=sculpt(c,np.arange(2*a-1)*.5,np.arange(2*b-1)*.5)
  hi.append(q)
  ids=np.arange(q.shape[0]*q.shape[1]).reshape(q.shape[:2])+len(P)
  P.extend(q.reshape(-1,3).tolist())
  tri.extend(np.stack([ids[:-1,:-1],ids[:-1,1:],ids[1:,1:]],-1).reshape(-1,3).tolist())
  tri.extend(np.stack([ids[:-1,:-1],ids[1:,1:],ids[1:,:-1]],-1).reshape(-1,3).tolist())
 tree=BVHTree.FromPolygons(P,tri,all_triangles=True)
 print('high visibility mesh',len(P),len(tri),flush=True)
 rays=[]
 for j in range(72):
  z=1-2*(j+.5)/72
  rays.append(Vector((sqrt(1-z*z)*cos(j*2.39996),sqrt(1-z*z)*sin(j*2.39996),z)))
 results=[]
 for c,q in zip(C,hi):
  n=np.cross(np.gradient(q,axis=1),np.gradient(q,axis=0))*(-1 if c['flip'] else 1)
  out=[]
  for p,t in zip(q.reshape(-1,3),n.reshape(-1,3)):
   N=Vector(t).normalized()
   x=Vector(p)+N*.55
   oc=0.
   for ray in rays:
    cosine=N.dot(ray)
    if cosine<.07:continue
    dist=tree.ray_cast(x,ray,100)[3]
    if dist!=None:oc+=cosine*(1-dist/100)**1.8
   out.append(max(.20,1-oc/18))
  results.append(np.array(out,dtype='f').reshape(q.shape[:2]))
 np.savez('tmp/rays.npz',*results)
if 'ao' in args:
 form();visibility()
def materials(allmaps=False):
 for i,mat in enumerate(me.materials):
  mat.use_nodes=True;t=mat.node_tree;t.nodes.clear()
  def add(k):return t.nodes.new('ShaderNode'+k)
  def link(a,o,b,j):t.links.new(a.outputs[o],b.inputs[j])
  def img(n):
   p=add('TexImage');p.image=bpy.data.images.load(os.path.join(root,'tmp/%s%d.jpg'%(n,i)))
   if n!='color':p.image.colorspace_settings.name='Non-Color'
   return p
  out=add('OutputMaterial');col=img('color')
  if allmaps:
   shader=add('BsdfPrincipled')
   link(col,0,shader,'Base Color')
   mix=add('SeparateColor');link(img('orm'),0,mix,0)
   link(mix,1,shader,'Roughness');link(mix,2,shader,'Metallic')
   bump=add('NormalMap');link(img('normal'),0,bump,'Color');link(bump,0,shader,'Normal')
   link(shader,0,out,0)
  else:
   em=add('Emission');link(col,0,em,0);link(em,0,out,0)
  t.nodes.active=col
def flat():
 sc.render.engine='BLENDER_WORKBENCH'
 st=sc.display.shading;st.show_shadows=False;st.show_cavity=False;st.color_type='TEXTURE';st.light='FLAT';st.show_specular_highlight=False
if 'test' in args:
 form();camera();materials();flat()
 for i,a in enumerate([0,90,180,42]):shoot('u%d'%i,a,510,1090,1.91)
 shoot('u4',20,740,830,.51,(0,-.012,1.56))
def activate(a,t):
 rigobj.data.pose_position='POSE'
 ad=rigobj.animation_data;ad.use_nla=False
 ad.action=bpy.data.actions[a];ad.action_slot=ad.action.slots[0]
 for p in rigobj.pose.bones:p.matrix_basis=Matrix.Identity(4)
 f=ad.action.frame_range[1]*t;sc.frame_set(int(f),subframe=f%1)
 bpy.context.view_layer.update()
def socket():
 return rigobj.pose.bones['hold.R'].matrix @ rigobj.data.bones['hold.R'].matrix_local.inverted()
if 'poses' in args:
 form()
 for a in ['rifle-hold','rifle-fire','work','walk-f','stand-1','run-f']:
  activate(a,.25)
  print(a,'hand',rigobj.pose.bones['hand.R'].head,'support',rigobj.pose.bones['hold.L'].head)
  print('hold axis',socket()@Matrix.Translation((-.3328,-.0827,.8606)))
from motion import rifle
def poseframe(prop,act,t,hidden=False):
 activate(act,t)
 prop.hide_render=hidden
 prop.matrix_world=socket() @ Matrix.Translation((-.3328,-.0827,.8606))
 bpy.context.view_layer.update()
def fitshot(name,angle,w,h,objects,pitch=.08,margin=1.1):
 dep=bpy.context.evaluated_depsgraph_get();P=[]
 for o in objects:
  if o.hide_render:continue
  b=o.evaluated_get(dep)
  data=np.empty(3*len(b.data.vertices),'f')
  b.data.vertices.foreach_get('co',data)
  M=np.array(b.matrix_world)
  P.append(data.reshape(-1,3)@M[:3,:3].T+M[:3,3])
 P=np.concatenate(P)
 d=Vector((sin(radians(angle))*cos(pitch),-cos(radians(angle))*cos(pitch),sin(pitch)))
 M=np.array((-d).to_track_quat('-Z','Y').to_matrix())
 R=P@M;lo=R.min(0);hi=R.max(0);delta=hi-lo
 center=M@((hi+lo)*.5)
 shoot(name,angle,w,h,margin*max(delta[0]/w,delta[1]/h)*max(w,h),center,pitch)
if 'review' in args:
 import json
 form();camera();materials();flat()
 prop=rifle()
 acts=[a.name for a in bpy.data.actions]
 json.dump(acts,open('tmp/actions.json','w'))
 for i,a in enumerate(acts):
  for t in [0.31,.75]:
   poseframe(prop,a,t)
   fitshot('act%02d-%d'%(i,int(t*10)),(-49 if t<.4 else 130),260,330,[body,prop],.10)
def studio():
 sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True;sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1
 sc.world=bpy.data.worlds.new('Cyclorama');sc.world.color=(.48,.52,.61)
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 def box(location,target,energy,size,color):
  light=bpy.data.lights.new('Softbox','AREA');light.shape='DISK';light.energy=energy;light.size=size;light.color=color
  o=bpy.data.objects.new('Softbox',light);sc.collection.objects.link(o);o.location=location;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 box((1.9,-2.4,3.2),(0,0,1.22),185,2,(1,.83,.71))
 box((-2.6,-1.7,1.7),(0,0,1.1),92,1.9,(.70,.80,1))
 box((-.78,1.5,2.5),(0,0,1.20),107,1.65,(1,.83,.70))
 box((1.67,1.4,1.1),(0,0,1),46,1.55,(.71,.85,1))
if 'look' in args:
 form();camera();materials(True);studio()
 shoot('full',-15,640,1320,1.88)
 shoot('close',26,760,860,.50,(0,-.012,1.56))
 shoot('rear',151,640,1270,1.91)
import transmit
from clearance import ease
def trim(obj,remove):
 import bmesh
 bm=bmesh.new();bm.from_mesh(obj.data)
 bm.faces.ensure_lookup_table()
 bmesh.ops.delete(bm,geom=[bm.faces[i] for i in remove],context='FACES')
 bm.to_mesh(obj.data);bm.free();obj.data.update()
def obscured():
 # Stratified outward visibility test. Only trim static occlusion. Never
 # remove a torso or joint face on account of a passing limb.
 from mathutils.bvhtree import BVHTree
 tree=BVHTree.FromPolygons(V.tolist(),F,all_triangles=True)
 reject=[];keys=Counter()
 for p,(ci,tt) in zip(me.polygons,L):
  c=C[ci];key=c['key']
  if key in ('jeans','hips','jacket','sleeve','hand','finger','skin','silk','turnup','belt','tread','sole','boot'):continue
  n=p.normal.copy();u=n.orthogonal().normalized();v=n.cross(u)
  a,b,d=[Vector(V[j]) for j in p.vertices]
  center=(a+b+d)/3
  def seen():
   for point in [center,a.lerp(center,.08),b.lerp(center,.08),d.lerp(center,.08)]:
    x=point+.025*n
    for dx,dy in [(0,0),(.76,0),(-.76,0),(0,.76),(0,-.76),(2,2),(2,-2),(-2,2),(-2,-2)]:
     ray=n+u*dx+v*dy
     hit=tree.ray_cast(x,ray,60)
     if hit[0] is None:return True
   return False
  if not seen():reject.append(p.index);keys[key]+=1
 print('trimmed',len(reject),keys,flush=True)
 return reject
def farobj():
 D=distant(C)
 ob=body.copy();ob.data=me.copy();sc.collection.objects.link(ob)
 ob.name='distance'
 mesh=ob.data;uvlay=mesh.uv_layers.active
 remove=[]
 for p,(ci,T) in zip(mesh.polygons,L):
  p.material_index=0
  if C[ci]['key'] in ('wisp','chrome','eyelet','welt','gasket','zip','loop') or (C[ci]['key']=='brass' and np.mean(C[ci]['xyz'][:,:,2])>1000):remove.append(p.index)
  for j,t in zip(p.loop_indices,T):uvlay.data[j].uv=uv(D[ci],*t)
 trim(ob,remove)
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
 mod=ob.modifiers.new('Simplify','DECIMATE');mod.ratio=8860/len(mesh.polygons);mod.use_collapse_triangulate=True
 # bias simplification towards the interiors so that UV boundaries stay put
 vg=ob.vertex_groups.new(name='simplify')
 seams=set();seen={}
 for loop in mesh.loops:
  i=loop.vertex_index;st=tuple(mesh.uv_layers.active.data[loop.index].uv)
  if i in seen and st!=seen[i]:seams.add(i)
  seen[i]=st
 vg.add(list(set(seen)-seams),1,'REPLACE')
 mod.vertex_group=vg.name;mod.vertex_group_factor=.16
 bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0)
 bpy.ops.object.modifier_apply(modifier=mod.name)
 ob.vertex_groups.remove(ob.vertex_groups['simplify'])
 return ob
if 'write' in args:
 import json
 form()
 ob=farobj();ob.hide_render=True
 trim(body,obscured())
 ease(body);ease(ob)
 stats=[transmit.glb(body,False),transmit.glb(ob,True)]
 json.dump(stats,open('tmp/stats.json','w'))
def loadasset(far=False):
 global rigobj,body,me
 bpy.ops.import_scene.gltf(filepath=os.path.join(root,'out/cv-rob-4'+('-far' if far else '')+'.glb'),bone_heuristic='BLENDER')
 rigobj=next(x for x in sc.objects if x.type=='ARMATURE')
 rigobj.data.pose_position='REST'
 body=next(x for x in sc.objects if x.type=='MESH')
 me=body.data
 for mat in me.materials:
  mat.node_tree.nodes.active=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB')
if 'read' in args:
 for far in [True,False]:
  bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
  loadasset(far);camera();flat()
  for i,a in enumerate([0,148]):
   shoot(('lod' if far else 'near')+str(i),a,515,1050,1.91)
  if not far:
   shoot('zoom',-24,675,750,.408,(0,-.02,1.592))
   activate('rifle-fire',.32)
   fitshot('fire',-44,690,930,[body])
def sheet():
 loadasset();camera()
 # reproduce from the delivered GLB. Auxiliary objects are only in the render scene.
 angles=[0,90,180,-39]
 flat();sc.display.render_aa='16'
 for i,a in enumerate(angles):shoot('flat%d'%i,a,584,1280,1.94,(0,0,.886))
 shoot('flat4',0,864,1280,.547,(0,-.018,1.54))
 studio()
 sc.cycles.samples=8
 for i,a in enumerate(angles):shoot('light%d'%i,a,584,1280,1.94,(0,0,.886))
 shoot('light4',28,864,1280,.536,(0,-.018,1.545))
 prop=rifle()
 for i,(a,t,yaw,pitch) in enumerate([
  ('run-f',.30,-51,.075),('crouch-f',.31,53,.12),('rifle-fire',.27,-54,.08),('rifle-reload',.41,-34,.11),
  ('work',.52,68,.095),('out-back',.46,-58,.25),('glad',.40,-19,.055),('stand-1',.52,-31,.065)]):
  poseframe(prop,a,t,hidden=i not in (2,3,7))
  fitshot('pose%d'%i,yaw,800,890,[body,prop],pitch,1.13)
if 'sheet' in args:sheet()
# Complete rebuild from the supplied rig and original painted inputs.
# Same stages can also be resumed separately as documented in BUILD.md.
if not args or args==['all']:
 import subprocess,shutil
 python='/opt/homebrew/bin/python3' if os.path.isfile('/opt/homebrew/bin/python3') else shutil.which('python3')
 def helper(name):
  subprocess.run([python,'-B',name+'.py'],cwd=root,check=True)
 form();visibility()
 helper('bake');helper('far')
 ob=farobj()
 trim(body,obscured())
 ease(body);ease(ob)
 transmit.glb(body,False);transmit.glb(ob,True)
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
 sheet()
 helper('board');helper('verify')
def proximity():
 from mathutils.bvhtree import BVHTree
 tree=BVHTree.FromPolygons([q.co for q in me.vertices],[tuple(p.vertices) for p in me.polygons],all_triangles=True)
 counts=Counter();area=0;total=0
 for p in me.polygons:
  total+=p.area
  a,n,i,d=tree.ray_cast(p.center+p.normal*.00001,p.normal,.00399)
  if i is None or i==p.index or n.dot(p.normal)<.95:continue
  if set(p.vertices).intersection(me.polygons[i].vertices):continue
  x,y,z=p.center
  counts['head' if z>1.46 else 'boots' if z<.22 else 'torso' if z>1.0 else 'hips or hands' if z>.77 else 'legs']+=1
  area+=p.area
 print('4mm, within 18 degrees, triangle centre spot check',counts,'area',area,total)
if 'audit' in args:
 import json
 loadasset();camera();flat()
 proximity()
 prop=rifle()
 acts=[a.name for a in bpy.data.actions]
 json.dump(acts,open('tmp/actions.json','w'))
 for i,a in enumerate(acts):
  for t in [0.31,.75]:
   poseframe(prop,a,t)
   fitshot('act%02d-%d'%(i,int(t*10)),(-49 if t<.4 else 130),260,330,[body,prop],.10)
if 'spacing' in args:
 from clearance import ease
 form()
 ob=farobj();ob.hide_render=True
 trim(body,obscured());ease(body);proximity()
 mainme=me
 me=ob.data;ease(ob);proximity();me=mainme
 camera();materials();flat()
 shoot('adjusted',0,610,1280,1.94,(0,0,.886))
 shoot('adjusted4',-26,634,780,.44,(0,-.012,1.586))
if 'distance' in args:
 for far in [False,True]:
  bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
  loadasset(far);camera();flat();proximity()
  if not far:activate('stand-1',.45)
  cam=sc.camera;cam.data.type='PERSP';cam.data.lens=20.5
  sc.render.resolution_x=1600;sc.render.resolution_y=1000
  sc.display.render_aa='8'
  for metres in ([15,40] if far else [2,15,40]):
   v=Vector((.435,-.90,0));target=Vector((0,0,.895))
   cam.location=target+metres*v;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
   sc.render.filepath=os.path.join(root,'tmp/check-%s-%d.png'%('far' if far else 'main',metres))
   bpy.ops.render.render(write_still=True)
