"""Build with node blender.mjs make.py in this directory.
Inputs: refs/wick.glb (rig and animation), concept.png, portrait.png, tailoring.png.
Optional individual passes: ref, work, portrait, detail, arm, motions, sweep,
export, sheet, far. Sheet and far reimport the delivery GLB.
"""
import bpy, math, os, sys
import numpy as np
from mathutils import Vector
from math import radians
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
os.makedirs('out',exist_ok=True)
sys.path.insert(0,root)
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print(args,os.getcwd())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.view_settings.view_transform='Standard'
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/wick.glb"))
arm=next(o for o in sc.objects if o.type=='ARMATURE')
arm.data.pose_position='REST'
def info():
 for b in arm.data.bones:print(b.name,*(tuple(round(x,4) for x in v) for v in [b.head_local,b.tail_local]))
 for o in sc.objects:
  if o.type=='MESH':
   print(o.name,o.matrix_world,o.data.color_attributes.keys())
   for g in o.vertex_groups:
    vs=np.array([v.co for v in o.data.vertices if any(w.group==g.index and w.weight>.3 for w in v.groups)])
    if len(vs): print(g.name,len(vs),vs.min(0).round(3),vs.max(0).round(3))
 for a in bpy.data.actions:print(a.name,a.frame_range,a.slots[0].identifier)
def stage(w,h):
 sc.render.engine='CYCLES'
 sc.cycles.samples=2
 sc.cycles.use_denoising=False
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
 sc.view_settings.view_transform='Standard'
 sc.world=bpy.data.worlds.new("ground")
 sc.world.color=(.057,.067,.087)
 cam=bpy.data.objects.new('cam',bpy.data.cameras.new("cam"))
 sc.collection.objects.link(cam);sc.camera=cam
 cam.data.type='ORTHO'
 cam.location=(0,-8,1)
 cam.rotation_euler=(radians(90),0,0)
 cam.data.ortho_scale=w/h*2.2
def reference():
 info()
 stage(2300,680)
 for ob in list(sc.objects):
  if ob.type!='MESH':continue
  if ob.name not in ('body','glow'):ob.hide_render=True;continue
  for m in ob.data.materials:
   tree=m.node_tree;nodes=tree.nodes
   p=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
   print('col',p.inputs[0].links[:])
   emit=nodes.new('ShaderNodeEmission')
   if p.inputs[0].links: tree.links.new(p.inputs[0].links[0].from_socket,emit.inputs[0])
   tree.links.new(emit.outputs[0],next(n for n in nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
  for x,r in zip([-2.91,-1.93,-.97,.42,1.54,2.65],[0,90,180,145,-90,-35]):
   cp=ob.copy();sc.collection.objects.link(cp)
   cp.modifiers.clear();cp.parent=None;cp.location.x=x;cp.rotation_mode='XYZ';cp.rotation_euler.z=radians(r)
  ob.hide_render=True
 sc.render.filepath=os.path.abspath('ref.png')
 bpy.ops.render.render(write_still=True)
if 'ref' in args: reference()
from sculpt import *
import paint, bmesh
def build():
 for o in list(sc.objects):
  if o!=arm:bpy.data.objects.remove(o,do_unlink=True)
 for m in list(bpy.data.materials):bpy.data.materials.remove(m)
 # Ensure consistently oriented winding on the joined manifold, then split by material
 me=bpy.data.meshes.new('surface')
 me.from_pydata(np.array(V)/1000,[],F)
 bm=bmesh.new();bm.from_mesh(me)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bm.to_mesh(me);bm.free();me.update()
 print('verts',len(V),'tris',len(F),'lit',sum(G),'faces by part',{k:PART.count(k) for k in set(PART)})
 tex=paint.bake()
 objs=[]
 for g,name,mat in [(0,'body','wax'),(1,'glow','eyes_shine')]:
  sel=[i for i,h in enumerate(G) if h==g]
  used=sorted(set(j for i in sel for j in F[i]))
  lookup={j:i for i,j in enumerate(used)}
  faces=[[lookup[j] for j in me.polygons[i].vertices] for i in sel]
  data=bpy.data.meshes.new(name)
  data.from_pydata([me.vertices[i].co[:] for i in used],[],faces);data.update()
  obj=bpy.data.objects.new(name,data)
  sc.collection.objects.link(obj);objs.append(obj)
  uv=data.uv_layers.new()
  for p,i in zip(data.polygons,sel):
   p.use_smooth=True
   for l,v in zip(p.loop_indices,p.vertices):
    u,h=UV[i][F[i].index(used[v])]
    uv.data[l].uv=(u/1024,1-h/1024)
  m=bpy.data.materials.new(mat);data.materials.append(m)
  tree=m.node_tree;nodes=tree.nodes
  texnode=nodes.new('ShaderNodeTexImage');texnode.image=tex
  principled=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
  tree.links.new(texnode.outputs[0],principled.inputs[0])
  for b in arm.data.bones:
   vg=obj.vertex_groups.new(name=b.name)
   for j,i in enumerate(used):
    if b.name in W[i]:vg.add([j],W[i][b.name],'REPLACE')
  obj.parent=arm
  obj.modifiers.new('Wick','ARMATURE').object=arm
 return objs
def emitmode(objs):
 for obj in objs:
  tree=obj.data.materials[0].node_tree;nodes=tree.nodes
  tex=next(n for n in nodes if n.type=='TEX_IMAGE')
  emit=nodes.new('ShaderNodeEmission')
  tree.links.new(tex.outputs[0],emit.inputs[0])
  tree.links.new(emit.outputs[0],next(n for n in nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
def shot(objs,positions,size,center,file,w=2000,h=640,pitch=0):
 from mathutils import Matrix
 stage(w,h)
 sc.cycles.samples=4
 sc.camera.location.z=center
 sc.camera.data.ortho_scale=size*w/h
 sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.031,.05,.081,1)
 for o in objs:
  for x,a in positions:
   dup=o.copy();sc.collection.objects.link(dup);dup.modifiers.clear();dup.parent=None
   dup.matrix_world=Matrix.Translation((x,0,center))@Matrix.Rotation(radians(pitch),4,'X')@Matrix.Rotation(radians(a),4,'Z')@Matrix.Translation((0,0,-center))
  o.hide_render=True
 sc.render.filepath=os.path.abspath(file)
 bpy.ops.render.render(write_still=True)
if 'portrait' in args:
 head()
 objs=build();emitmode(objs)
 shot(objs,[(-.79,0),(-.39,41),(.01,90),(.413,-130),(.819,180)],.635,1.724,'portrait-test.png',2112,640)
if 'work' in args:
 body(head());fissures()
 import inspect_mesh;inspect_mesh.check(V,True)
 objs=build();emitmode(objs)
 shot(objs,[(-2.32,0),(-1.27,90),(-.29,180),(.98,37),(2.18,-57)],2.105,.99,'work.png',2440,820,3)
def pose(a,f):
 arm.data.pose_position='POSE'
 arm.animation_data.action=a
 arm.animation_data.action_slot=a.slots[0]
 sc.frame_set(f)
 bpy.context.view_layer.update()
def points(objs):
 ev=bpy.context.evaluated_depsgraph_get()
 out=np.zeros((len(V),3))
 for g,o in enumerate(objs):
  ob=o.evaluated_get(ev)
  co=np.empty(len(ob.data.vertices)*3,np.float32)
  ob.data.vertices.foreach_get('co',co)
  used=sorted(set(j for i,h in enumerate(G) if h==g for j in F[i]))
  out[used]=co.reshape((-1,3))*1000
 return out
def animgrid(objs):
 from mathutils import Matrix
 emitmode(objs)
 stage(2100,2100)
 sc.camera.data.ortho_scale=16.4
 sc.camera.location.z=0
 sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.031,.05,.081,1)
 sc.cycles.samples=3
 for row,a in enumerate(sorted(bpy.data.actions,key=lambda a:a.name)):
  fr=round(a.frame_range[1])
  print(a.name,'frames',fr)
  for col,t in enumerate(np.linspace(1,fr,8)):
   pose(a,round(t))
   p=points(objs)
   for o in objs:
    ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    dup=bpy.data.objects.new('pose',bpy.data.meshes.new_from_object(ob));sc.collection.objects.link(dup)
    dup.matrix_world=Matrix.Translation(((col-3.5)*1.92,0,(3-row)*2.3-1))@Matrix.Rotation(radians([18,-31,42,0,64,-22,26,0][col]),4,'Z')
 for o in objs:o.hide_render=True
 sc.render.filepath=os.path.abspath('gestures.png');bpy.ops.render.render(write_still=True)
if 'motions' in args:
 body(head());fissures();objs=build()
 import inspect_mesh;inspect_mesh.check(V,True)
 animgrid(objs)
def sweep(objs):
 from mathutils.bvhtree import BVHTree
 from collections import Counter
 for a in bpy.data.actions:
  totals=Counter()
  for f in range(1,round(a.frame_range[1])+1):
   pose(a,f);p=points(objs)
   b=BVHTree.FromPolygons(p,F,all_triangles=True)
   ov=[(i,j) for i,j in b.overlap(b) if i<j and set(F[i]).isdisjoint(F[j])]
   if ov:
    detail=Counter((PART[i],PART[j],("cross" if sum(V[v][0] for v in F[i])*sum(V[v][0] for v in F[j])<0 else "same")) for i,j in ov)
    assert a.name in ('melt','rise') and all(k[2]=='cross' and k[0] in ('legs','sole') and k[1] in ('legs','sole') for k in detail)
    totals.update(detail)
  print(a.name,totals)
if 'sweep' in args:
 body(head());fissures()
 objs=build()
 sweep(objs)
def detail(objs):
 from mathutils import Matrix
 emitmode(objs)
 stage(1950,1350)
 sc.camera.data.ortho_scale=2.7
 sc.camera.location.z=0
 sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.031,.05,.081,1)
 sc.cycles.samples=5
 for i,(an,f,ang,target) in enumerate([
    ('idle',14,0,(0,-.09,1.69)),('attack',15,18,(0,0,1.64)),('burst',29,-36,(0,.12,1.64)),
    ('melt',16,40,(0,-.53,.73)),('walk',9,75,(0,0,1.39)),('hit',6,155,(0,.14,1.66)),
    (None,0,-19,(.6,-.04,.82)),(None,0,145,(.60,-.04,.82)),(None,0,65,(.6,-.04,.82))]):
  if an:pose(bpy.data.actions[an],f)
  else:arm.data.pose_position='REST';bpy.context.view_layer.update()
  for o in objs:
   ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
   d=bpy.data.meshes.new_from_object(ev)
   # crop to a patch for the studies
   bm=bmesh.new();bm.from_mesh(d)
   m=Matrix.Rotation(radians(ang),4,'Z')@Matrix.Translation(Vector(target)*-1)
   bmesh.ops.delete(bm,geom=[v for v in bm.verts if abs((m@v.co).x)>.42 or abs((m@v.co).z)>.30],context='VERTS')
   bm.to_mesh(d);bm.free()
   dup=bpy.data.objects.new('detail',d);sc.collection.objects.link(dup)
   dup.matrix_world=Matrix.Translation(((i%3-1)*.90,0,(1-i//3)*.62))@m
 for o in objs:o.hide_render=True
 sc.render.filepath=os.path.abspath('detail.png');bpy.ops.render.render(write_still=True)
if 'detail' in args:
 body(head());fissures();detail(build())
def lineup(objs,views,filename,w,h,scale,center):
 from mathutils import Matrix
 emitmode(objs)
 stage(w,h)
 sc.camera.data.ortho_scale=scale*w/h;sc.camera.location.z=center
 sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.031,.05,.081,1)
 sc.cycles.samples=5
 for x,an,f,ang in views:
  pose(bpy.data.actions[an],f)
  for o in objs:
   ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
   d=bpy.data.meshes.new_from_object(ev)
   dup=bpy.data.objects.new('detail',d);sc.collection.objects.link(dup)
   dup.matrix_world=Matrix.Translation((x,0,0))@Matrix.Rotation(radians(ang),4,'Z')
 for o in objs:o.hide_render=True
 sc.render.filepath=os.path.abspath(filename);bpy.ops.render.render(write_still=True)
if 'arm' in args:
 body(head());fissures();lineup(build(),[(-1.42,'attack',15,0),(-.44,'attack',13,124),(.51,'attack',12,-59),(1.55,'burst',23,14)],'arm.png',2000,650,1.29,1.526)
if not args or 'final' in args or 'export' in args:
 import delivery,inspect_mesh
 body(head());fissures()
 assert not inspect_mesh.check(V,True)
 objs=build()
 assert inspect_mesh.clearance(bpy.data.meshes["surface"])>=4.0
 assert inspect_mesh.margins(np.array(UV))>=8
 delivery.export(objs)
 delivery.validate()
 sweep(objs)
def reopen():
 global arm,sc
 import delivery
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.render.fps=24
 bpy.ops.import_scene.gltf(filepath=os.path.abspath(delivery.dst))
 arm=next(o for o in sc.objects if o.type=='ARMATURE')
 arm.data.pose_position='REST'
 return [bpy.data.objects[k] for k in ('body','glow')]
def sheet(objs):
 from mathutils import Matrix
 emitmode(objs)
 stage(1600,1210)
 sc.camera.data.ortho_scale=1600
 sc.camera.location=(800,-2500,605);sc.camera.data.clip_end=6000
 sc.cycles.samples=14;sc.render.filter_size=1.16
 def emission(name,rgb):
  m=bpy.data.materials.new(name)
  nodes=m.node_tree.nodes
  emit=nodes.new('ShaderNodeEmission')
  emit.inputs[0].default_value=(*rgb,1)
  m.node_tree.links.new(emit.outputs[0],next(n for n in nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
  return m
 gold=emission('foil',(1.,.57,.175));silver=emission('stone',(.51,.61,.69))
 def label(text,x,y,sz,spacing,mat=gold,align='CENTER'):
  cu=bpy.data.curves.new(text,'FONT');cu.body=text;cu.align_x=align;cu.align_y='CENTER'
  cu.space_character=spacing;cu.size=sz
  obj=bpy.data.objects.new(text,cu);sc.collection.objects.link(obj);obj.location=(x,0,1210-y);obj.rotation_euler.x=pi/2;cu.materials.append(mat)
 def setpose(name,f):
  if name:pose(bpy.data.actions[name],f)
  else:arm.data.pose_position='REST';bpy.context.view_layer.update()
 # The slate board is a backdrop in the presentation scene only.
 yy,xx=np.ogrid[:1210,:1600]
 def soft(x,y,sx,sy):return np.exp(-((xx-x)/sx)**2-((yy-y)/sy)**2)
 hue=soft(768,446,1240,362)*.875+soft(792,996,1420,191)*.64
 background=np.array([36,46,61])+hue[...,None]*np.array([37,44,49])
 def lineup_sheet(x,y,ang,px,an=None,f=1,tilt=0):
  setpose(an,f)
  mat=Matrix.Rotation(radians(tilt),4,'X')@Matrix.Rotation(radians(ang),4,'Z')
  ev=bpy.context.evaluated_depsgraph_get()
  group=[];bounds=[]
  for o in objs:
   me=bpy.data.meshes.new_from_object(o.evaluated_get(ev))
   dup=bpy.data.objects.new(an or 'Form',me);sc.collection.objects.link(dup)
   group.append(dup);bounds.extend([mat@v.co for v in me.vertices])
  bx,by,bz=np.array(bounds).T
  mid=(bx.min()+bx.max())*.5
  print(an,ang,round(x+(bx.min()-mid)*px),round(x+(bx.max()-mid)*px),round(y-(bz.max()-bz.min())*px))
  for d in group:d.matrix_world=Matrix.Translation((x-px*mid,0,1210-y-px*bz.min()))@Matrix.Scale(px,4)@mat
  feet=bx[bz<bz.min()+.075]
  center=x+(np.mean(feet)-mid)*px
  background[:]*=1-.48*soft(center,y,px*.355,px*.028)[...,None]-.28*soft(center,y,px*.209,px*.012)[...,None]
 label('WICK',46,29,32,1.5,gold,'LEFT')
 count=sum(len(o.data.polygons) for o in objs)
 label(f'{count:,} TRIANGLES     /     1024 x 1024     /     UNLIT',1551,30,16,1.11,silver,'RIGHT')
 background[29:30,195:1110]=[131,111,75];background[763:764,38:1562]=[122,110,94]
 for x,angle in [(252,0),(574,90),(890,180),(1352,-37)]:lineup_sheet(x,726,angle,318,tilt=2)
 for x,n,t,angle in [(128,'idle',32,0),(382,'walk',8,-17),(665,'attack',14,16),(931,'hit',6,-19),(1200,'melt',12,68),(1450,'rise',28,-37)]:
  lineup_sheet(x,1136,angle,164,n,t)
  label(n.upper(),x,1174,20,1.28)
 for o in objs:o.hide_render=True
 rgb=np.clip(background[::-1]/255.,0.,1.)
 pixels=np.ones((1210,1600,4),np.float32)
 pixels[:,:,:3]=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
 back=bpy.data.images.new('slate',width=1600,height=1210,float_buffer=True,alpha=False)
 back.pixels.foreach_set(pixels.ravel());back.update()
 board=emission('Paper',(0,0,0))
 tree=board.node_tree
 pic=tree.nodes.new('ShaderNodeTexImage');pic.image=back;pic.interpolation='Closest'
 tree.links.new(pic.outputs[0],next(n for n in tree.nodes if n.type=='EMISSION').inputs[0])
 mesh=bpy.data.meshes.new('board')
 mesh.from_pydata([(0,500,0),(1600,500,0),(1600,500,1210),(0,500,1210)],[],[[0,1,2,3]])
 tex=mesh.uv_layers.new()
 for l,pt in enumerate([(0,0),(1,0),(1,1),(0,1)]):tex.data[l].uv=pt
 mesh.materials.append(board)
 sc.collection.objects.link(bpy.data.objects.new('board',mesh))
 sc.render.filepath=os.path.abspath('out/sheet.png')
 bpy.ops.render.render(write_still=True)
if not args or 'final' in args or 'sheet' in args:sheet(reopen())
if 'legs' in args:
 lineup(reopen(),[(-1.54,'melt',11,0),(-.67,'melt',16,0),(.63,'melt',16,85),(1.63,'rise',28,-25)],'legs.png',1940,910,2,.69)
if 'far' in args:
 lineup(reopen(),[(-6,'walk',1,-10),(-4,'walk',19,10),(-2,'idle',49,-16),(0,'attack',9,25),(2,'attack',12,0),(4,'hit',4,0),(6,'burst',20,-20)],'far.png',952,168,2.52,1.025)
