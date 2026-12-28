"""Rebuild in the project directory with node blender.mjs make.py.
The concept is a source asset, stored alongside the scripts.
Optional passes after -- include ref, clay, detail, close, motions, audit,
distance and export. No arguments runs the full quality bake, export,
readback and reimported presentation sheet.
"""
import bpy, os, sys, math, mathutils, numpy as np
from mathutils import Vector
from math import radians
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
for folder in ("out","tmp"): (base/folder).mkdir(exist_ok=True)
sys.path.insert(0, str(base))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print(args)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=24
bpy.ops.import_scene.gltf(filepath=str(base/'refs/bakery0.glb'))
arm=bpy.data.objects['bakery0']
body=bpy.data.objects['body']
arm.data.pose_position='REST'
bpy.context.view_layer.update()
def fmt(v):
 return tuple(round(q,4) for q in v)
def render_setup(ref=False):
 scene.render.engine='BLENDER_WORKBENCH'
 scene.display.render_aa='16'
 sh=scene.display.shading
 sh.light='FLAT'
 sh.color_type='VERTEX' if ref else 'TEXTURE'
 sh.show_specular_highlight=False
 sh.show_object_outline=False
 scene.render.film_transparent=True
 scene.view_settings.view_transform='Standard'
 scene.render.resolution_percentage=100
 cam=bpy.data.cameras.new('proof')
 scene.camera=bpy.data.objects.new('proof',cam)
 scene.collection.objects.link(scene.camera)
 cam.type='ORTHO'
def pic(yaw,tilt,width,height,size,center):
 cam=scene.camera
 scene.render.resolution_x=width
 scene.render.resolution_y=height
 cam.rotation_euler=(radians(90-tilt),0,radians(yaw))
 cam.location=Vector(center)+cam.rotation_euler.to_matrix()@Vector((0,0,8))
 cam.data.ortho_scale=size
 scene.render.filepath=str(base/'tmp/frame.png')
 bpy.ops.render.render(write_still=True)
 im=bpy.data.images.load(scene.render.filepath,check_existing=False)
 array=np.empty(width*height*4,np.float32)
 im.pixels.foreach_get(array)
 bpy.data.images.remove(im)
 return array.reshape((height,width,4))[::-1]
def save(arr,name):
 h,w=arr.shape[:2]
 im=bpy.data.images.new('sheet',w,h,alpha=True)
 im.pixels.foreach_set(np.ascontiguousarray(arr[::-1],dtype=np.float32).reshape(-1))
 im.filepath_raw=str(base/name)
 im.file_format='PNG'
 im.save()
 bpy.data.images.remove(im)
def paper(array,c=(.78,.83,.84)):
 array[:,:,:3]=array[:,:,:3]*array[:,:,3:]+np.array(c)*(1-array[:,:,3:])
 array[:,:,3]=1
 return array
if 'ref' in args:
 print(arm.matrix_world,body.matrix_world,body.dimensions[:], [fmt(k) for k in body.bound_box])
 for b in arm.data.bones: print(b.name,fmt(b.head_local),fmt(b.tail_local))
 print([(a.name,a.frame_range[:]) for a in bpy.data.actions])
 print([k.name for k in body.data.attributes])
 render_setup(True)
 size=body.dimensions.z*1.10
 save(paper(np.hstack([pic(yaw,0,410,680,size,(0,0,body.dimensions.z/2)) for yaw in [0,90,180,-90]])),'tmp/orig.png')
def check(obj):
 from mathutils.bvhtree import BVHTree
 me=obj.data
 tree=BVHTree.FromPolygons([v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
 def label(i):
  return (i,sc.parts[i],tuple(me.polygons[i].vertices),fmt(me.polygons[i].center))
 overlaps=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(me.polygons[i].vertices)&set(me.polygons[j].vertices)]
 print('Crossings',len(overlaps))
 for i,j in overlaps[:90]: print(label(i),label(j))
 me.calc_loop_triangles()
 lengths=[((me.vertices[e.vertices[0]].co-me.vertices[e.vertices[1]].co).length,tuple(e.vertices)) for e in me.edges]
 print('shortest',sorted(lengths)[:10])
 print('min area',min(t.area for t in me.loop_triangles))
def model():
 import bmesh
 me=bpy.data.meshes.new('retopo')
 co=sc.V.copy()
 co[:,2]=996-co[:,2]
 co*=body.dimensions.z/co[:,2].max()
 me.from_pydata(co.tolist(),[],sc.F)
 me.update()
 uv=me.uv_layers.new(name='Paint')
 for p,a in zip(me.polygons,sc.UV):
  for i,(x,y) in zip(p.loop_indices,a): uv.data[i].uv=x/1024,1-y/1024
 bm=bmesh.new()
 bm.from_mesh(me)
 print('nonmanifold',len([e for e in bm.edges if not e.is_manifold]))
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 bm.to_mesh(me)
 bm.free()
 for p in me.polygons:p.use_smooth=True
 me.update()
 old=body.data
 body.data=me
 bpy.data.meshes.remove(old)
 me.name='body'
 body.vertex_groups.clear()
 for b in arm.data.bones:
  body.vertex_groups.new(name=b.name)
 for i,weights in enumerate(sc.W):
  for name,w in weights.items():
   if w>0:body.vertex_groups[name].add([i],w,'REPLACE')
 me.materials.append(bpy.data.materials['wax'])
 bpy.context.view_layer.update()
 check(body)
 return me

if 'ref' not in args:
 import sculpt as sc
 me=model()
 if 'clay' in args:
  render_setup()
  sh=scene.display.shading
  sh.light='STUDIO';sh.color_type='SINGLE';sh.single_color=(.74,.54,.32)
  sh.show_cavity=True
  sh.cavity_type='BOTH'
  save(paper(np.hstack([pic(y,4,500,820,2.02,(0,0,.93)) for y in [0,65,180,-120]])),'tmp/cage.png')
 if 'clay' not in args:
  import paint
  if 'reuse' not in args:paint.bake(me,1 if 'draft' in args else 2)
  mat=body.data.materials[0]
  mat.node_tree.nodes.clear()
  n=mat.node_tree.nodes
  bs=n.new('ShaderNodeBsdfPrincipled')
  tex=n.new('ShaderNodeTexImage')
  tex.image=bpy.data.images.load(str(base/'tmp/wax.jpg'))
  n.active=tex
  mat.node_tree.links.new(tex.outputs[0],bs.inputs[0])
  mat.node_tree.links.new(bs.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0])
  render_setup()
  save(paper(np.hstack([pic(y,0,470,798,2.01,(0,0,.93)) for y in [0,90,180,-44]]),(.936,.927,.88)),'tmp/proof.png')
  if 'close' in args:
   save(paper(np.hstack([pic(y,1,525,636,.89,(0,-.015,1.47)) for y in [25,84,-115]]),(.72,.8,.8)),'tmp/close.png')
   save(paper(np.hstack([pic(y,32,395,608,2.04,(0,-.015,.94)) for y in [0,-70,140,-162]]),(.60,.74,.62)),'tmp/play.png')
  def pose(name,f):
   a=bpy.data.actions[name]
   arm.data.pose_position='POSE'
   ad=arm.animation_data
   ad.use_nla=False
   ad.action=a
   ad.action_slot=a.slots[0]
   scene.frame_set(int(f))
  def coords():
   m=body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
   pts=np.zeros(len(m.vertices)*3,np.float32)
   m.vertices.foreach_get('co',pts)
   return pts.reshape((-1,3))
  def actionpic(name,f,y,tilt,w,h,border=1.12):
   pose(name,f)
   verts=coords()
   r=mathutils.Euler((radians(90-tilt),0,radians(y))).to_matrix()
   pts=verts@np.array(r)
   center=Vector((pts.min(axis=0)+pts.max(axis=0))*.5)
   size=max((pts[:,0].max()-pts[:,0].min())/w,(pts[:,1].max()-pts[:,1].min())/h)*max(w,h)*border
   return pic(y,tilt,w,h,size,r@center)
  if 'motions' in args:
   for i,names in enumerate([['run','pass','kick','slide','sprint','cheer'],['ready','diveL','draw','sad','fall','throw'],['step','catch','idle','hold','diveR']]):
    frames=[np.linspace(1,bpy.data.actions[n].frame_range[1],6,dtype=int) for n in names]
    save(paper(np.vstack([np.hstack([actionpic(n,f,25,10,225,250) for f in ff]) for n,ff in zip(names,frames)])),f'tmp/action{i}.png')
  if 'fit' in args:
   import fitting
   fitting.solve(body,arm,pose)
  if 'distance' in args:
   # Match perspective scale for a 45 degree field of view on a 720p display
   pics=[]
   for i,(name,frame) in enumerate([('run',13),('catch',3),('kick',6),('idle',2),('ready',6),('sprint',4),('run',3),('cheer',8)]):
    pose(name,frame)
    distance=i+8
    size=250*2*distance*math.tan(radians(22.5))/720
    v=coords()
    pics.append(pic([-24,15,55,0,112,-73,175,23][i],34,168,250,size,(v.max(axis=0)+v.min(axis=0))*.5))
   save(paper(np.hstack(pics),(.41,.69,.44)),'tmp/distance.png')
  if 'audit' in args:
   from collections import Counter
   from mathutils.bvhtree import BVHTree
   inds=[tuple(tr.vertices) for tr in me.loop_triangles]
   sets=list(map(set,inds))
   tris=np.array(inds)
   def areas(pts):
    a,b,c=pts[tris].transpose(1,0,2)
    return np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
   rest=areas(np.array([tuple(v.co) for v in me.vertices]))
   regions=[sc.parts[tr.polygon_index] for tr in me.loop_triangles]
   with open('tmp/collisions.txt','w') as data:
    for a in bpy.data.actions:
     cmap=Counter()
     minimum=1.0
     peak=0
     pmap=Counter()
     rmap=Counter()
     for f in range(1,int(a.frame_range[1])+1):
      pose(a.name,f)
      verts=coords()
      ratio=areas(verts)/rest
      if ratio.min()<minimum:
       minimum=ratio.min()
       worst=(f,inds[ratio.argmin()])
      peak=max(peak,ratio.max())
      tree=BVHTree.FromPolygons(verts.tolist(),inds,all_triangles=True)
      for i,j in tree.overlap(tree):
       if i<j and not sets[i]&sets[j]:
        cmap[regions[i],regions[j]]+=1
        pmap[max(sets[i]),max(sets[j])]+=1
        rmap[f]+=1
     print("motion",a.name,"min area ratio",round(minimum,4),worst,"max",round(peak,3))
     print(a.name,cmap.most_common(8),pmap.most_common(6),rmap.most_common(3),file=data)
  if "pose" in args:
   rows=[[('idle',14,0),('hold',27,-32),('cheer',10,10),('diveL',9,0)],[('sprint',7,65),('sad',7,-30),('kick',5,70),('slide',6,77)]]
   save(paper(np.vstack([np.hstack([actionpic(n,f,y,0,440,620) for n,f,y in line]) for line in rows])),'tmp/pose.png')
   for n,f in [('diveL',9),('idle',15),('sad',7),('kick',5),('slide',6),('sprint',7)]:
    pose(n,f)
    verts=coords()/.00191
    print(n)
    bones=arm.pose.bones
    for b,c in [('chest','armR'),('armR','foreR'),('hips','legR'),('legL','shinL')]:
     q=(bones[b].matrix@bones[b].bone.matrix_local.inverted()).inverted()@bones[c].matrix@bones[c].bone.matrix_local.inverted()
     print(c,round(q.to_quaternion().angle*57.3),fmt(q.to_quaternion().axis))
  if 'twist' in args:
   for a in bpy.data.actions:
    values=[]
    for f in range(1,int(a.frame_range[1])+1,2):
     pose(a.name,f)
     bb=arm.pose.bones
     q=(bb['chest'].matrix@bb['chest'].bone.matrix_local.inverted()).inverted()@bb['armR'].matrix@bb['armR'].bone.matrix_local.inverted()
     q=q.to_quaternion()
     # shaft of sleeve, from right in image, towards glove
     twist=math.degrees(2*math.atan2(q.x*.618-q.z*.786,q.w))
     values.append((twist+180)%360-180)
    print(a.name,round(min(values)),round(max(values)))
  if 'detail' in args:
   pose('hold',11)
   save(paper(np.hstack([pic(y,13,460,560,1.20,(0,-.18,.99)) for y in [0,67,110,-36]])),'tmp/hold.png')
   pose('kick',5)
   save(paper(np.hstack([pic(y,3,450,510,1.1,(.1,-.22,.66)) for y in [0,95,153,-38]])),'tmp/leg.png')
   arm.data.pose_position='REST'
   save(paper(np.hstack([pic(y,-2,410,572,.75,(.47,-.02,.74)) for y in [0,59,118,178]])),'tmp/glove.png')
  if not args or 'export' in args:
   import glb_io
   glb_io.export(body)
   glb_io.verify()
  if not args or 'export' in args or 'sheet' in args:
   import sheet,glb_io
   bpy.ops.wm.read_factory_settings(use_empty=True)
   scene=bpy.context.scene
   scene.render.fps=24
   bpy.ops.import_scene.gltf(filepath=str(base/glb_io.TARGET))
   body=bpy.data.objects['body']
   arm=bpy.data.objects['bakery0']
   mt=body.data.materials[0]
   mt.node_tree.nodes.active=next(n for n in mt.node_tree.nodes if n.type=='TEX_IMAGE')
   render_setup()
   sheet.compose(pic,save,pose,coords,arm,body)
