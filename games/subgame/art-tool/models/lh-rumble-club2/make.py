"""Build the model and sheet with node blender.mjs make.py
Inspection options after -- are ref, show, motion, scan, metrics, game.
"""
import bpy, os,sys,math,numpy as np
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
full=not set(args)-{'--'}
obj=None
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=root+'/refs/club2.glb')
rig=bpy.data.objects['club2']
old=bpy.data.objects['soft']
rig.data.pose_position='REST'
def reference():
 print('bounds',[v[:] for v in old.bound_box],old.matrix_world,rig.matrix_world,sc.render.fps)
 for b in rig.data.bones:
  print(b.name,*[tuple(round(f,4) for f in v) for v in (b.head_local,b.tail_local)])
 for a in bpy.data.actions:print(a.name,a.frame_range[:])
 print(old.data.color_attributes.keys())
 sc.render.engine='BLENDER_WORKBENCH'
 sh=sc.display.shading
 sh.light='FLAT'
 sh.color_type='VERTEX'
 sh.show_specular_highlight=False
 sh.show_object_outline=False
 sc.view_settings.view_transform='Standard'
 sc.world=bpy.data.worlds.new('World')
 sc.world.color=(.58,.61,.65)
 sh.background_type='WORLD'
 bpy.ops.object.camera_add(location=(0,-4,.79),rotation=(math.pi*.5,0,0))
 cam=bpy.context.object
 cam.data.type='ORTHO'
 cam.data.ortho_scale=4.6
 sc.camera=cam
 sc.render.resolution_x=1800
 sc.render.resolution_y=750
 sc.render.resolution_percentage=100
 for i,angle in enumerate([0,90,180,-90,42]):
  inst=old.copy()
  sc.collection.objects.link(inst)
  inst.rotation_mode='XYZ'; inst.rotation_euler.z=math.radians(angle)
  inst.location.x=(i-2)*.91
 old.hide_render=True
 sc.render.filepath=root+'/tmp/original.png'
 bpy.ops.render.render(write_still=True)
if 'ref' in args:reference()
import bmesh,collections
from mathutils.bvhtree import BVHTree
def inspect(pts,fs,groups,detail=False):
 tree=BVHTree.FromPolygons(pts,fs,all_triangles=True)
 overlap=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(fs[a]).intersection(fs[b])]
 hits=collections.Counter(tuple(sorted([groups[a],groups[b]])) for a,b in overlap)
 print('overlaps',len(overlap),hits.most_common(30))
 if detail:
  seen=set()
  for a,b in overlap:
   key=tuple(sorted([groups[a],groups[b]]))
   if key in seen:continue
   seen.add(key)
   print(*key,*[[[round(f) for f in pts[i]] for i in fs[k]] for k in [a,b]])
 return hits
def model():
 import sculpt as g
 g.build()
 old_mesh=old.data
 bpy.data.objects.remove(old,do_unlink=True)
 bpy.data.meshes.remove(old_mesh)
 used=sorted(set(i for f in g.F for i in f)); mapping={i:n for n,i in enumerate(used)}
 coords=np.array([g.P[i] for i in used])
 print('bounds',coords.min(0),coords.max(0))
 coords[:,2]=861-coords[:,2]
 global scale
 scale=1.442132052/coords[:,2].max()
 xyz=coords*scale
 mesh=bpy.data.meshes.new('soft')
 mesh.from_pydata(xyz,[],[[mapping[i] for i in f] for f in g.F])
 obj=bpy.data.objects.new('soft',mesh)
 sc.collection.objects.link(obj)
 for b in rig.data.bones:obj.vertex_groups.new(name=b.name)
 for i,n in mapping.items():
  for name,val in g.W[i].items():obj.vertex_groups[name].add([n],val,'REPLACE')
 obj.parent=rig
 obj.modifiers.new('club2','ARMATURE').object=rig
 uv=mesh.uv_layers.new(name='Paint')
 import paint
 paint.layout(g)
 for j,f in enumerate(mesh.polygons):
  for k,idx in enumerate(f.loop_indices):
   u,v=g.UV[j][k]
   uv.data[idx].uv=(u/1024,1-v/1024)
 matidx=mesh.attributes.new('region','INT','FACE')
 names=list(dict.fromkeys(g.group))
 for j,n in enumerate(g.group): matidx.data[j].value=names.index(n)
 bm=bmesh.new();bm.from_mesh(mesh)
 print('open edges',sum(1 for e in bm.edges if not e.is_manifold))
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
 print('signed volume',bm.calc_volume(signed=True))
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 bm.to_mesh(mesh);bm.free();mesh.update()
 for f in mesh.polygons:f.use_smooth=True
 fs=[list(f.vertices) for f in mesh.polygons]
 groups=[names[a.value] for a in mesh.attributes['region'].data]
 inspect(np.array([g.P[i] for i in used]),fs,groups,'test' in args)
 print('Shortest edge, mm',round(1000*min((mesh.vertices[a].co-mesh.vertices[b].co).length for a,b in mesh.edge_keys),3))
 if 'test' in args:return
 paint.bake(mesh,g,used,groups,root,args)
 return obj
if 'ref' not in args:obj=model()
def draw(obj,views,scale,w,h,path,z=.725):
 rig.data.pose_position='REST';bpy.context.view_layer.update()
 sc.render.engine='BLENDER_WORKBENCH'
 sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
 sh.show_specular_highlight=False;sh.show_object_outline=False
 sc.view_settings.view_transform='Standard'
 sc.world=bpy.data.worlds.new('Studio');sc.world.color=(.75,.76,.71)
 sh.background_type='WORLD'
 bpy.ops.object.camera_add(location=(0,-4,z),rotation=(math.pi*.5,0,0))
 cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=scale;sc.camera=cam
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
 obs=[]
 for i,angle in enumerate(views):
  inst=bpy.data.objects.new('turn',obj.data)
  sc.collection.objects.link(inst)
  inst.rotation_euler.z=math.radians(angle)
  inst.location.x=(i-(len(views)-1)/2)*scale/len(views)
  obs.append(inst)
 obj.hide_render=True
 sc.render.filepath=root+'/tmp/'+path+'.png'
 bpy.ops.render.render(write_still=True)
 for o in obs+[cam]:bpy.data.objects.remove(o,do_unlink=True)
 obj.hide_render=False
if obj:
 if 'show' in args:
  draw(obj,[0,90,180,-90,43],4.65,2400,835,'review')
  draw(obj,[0,-38,69],1.98,2000,660,'face',1.18)
def pose(a,f,ob):
 rig.data.pose_position='POSE'
 anim=rig.animation_data
 anim.use_nla=False
 act=bpy.data.actions[a]
 anim.action=act;anim.action_slot=act.slots[0]
 sc.frame_set(f)
 dep=bpy.context.evaluated_depsgraph_get()
 gen=ob.evaluated_get(dep)
 va=np.empty(3*len(gen.data.vertices),dtype=np.float32)
 gen.data.vertices.foreach_get('co',va)
 return va.reshape(-1,3)
if obj:
 import flex
 flex.relax(obj,rig,pose)
def sequence(ob,acts,path,scale=.99,width=352):
 obs=[];me=ob.data
 for j,(a,f,d) in enumerate(acts):
  xyz=pose(a,f,ob)
  copy=me.copy()
  copy.vertices.foreach_set('co',xyz.ravel());copy.update()
  m=bpy.data.objects.new('pose',copy)
  sc.collection.objects.link(m)
  m.rotation_euler.z=math.radians(d)
  points=xyz@np.array(m.rotation_euler.to_matrix()).T
  m.location.x=(j+.5-len(acts)/2)*scale-(points[:,0].max()+points[:,0].min())/2
  m.location.z=.02-points[:,2].min()
  obs.append(m)
 draw(ob,[],len(acts)*scale,int(len(acts)*width),round(width*1.65/scale),path,z=.805)
 for o in obs:bpy.data.objects.remove(o,do_unlink=True)
if 'motion' in args:
 sequence(obj,[('cheer',11,0),('glad',19,0),('clap',8,0),('idle',16,-30),('ready',39,170),('sad',23,16)],'motion',1.04)
 sequence(obj,[('throw',1,180),('throw',14,125),('throw',24,90),('throw',32,60),('throw',39,0),('throw',48,-40)],'motion2',1.14)
def sweep(obj):
 from collections import Counter
 import sculpt as g
 me=obj.data; names=list(dict.fromkeys(g.group))
 groups=[names[a.value] for a in me.attributes['region'].data]
 fs=[list(f.vertices) for f in me.polygons]
 ff=np.array(fs)
 def ar(x):
  a,b,c=x[ff].transpose(1,0,2)
  return np.linalg.norm(np.cross(b-a,c-a),axis=-1)
 base=ar(np.array([v.co[:] for v in me.vertices]))
 for a in bpy.data.actions:
  pairs=Counter();bad=Counter();mx={'n':0};min_ratio=1.
  for f in range(1,round(a.frame_range[1])+1,1):
   points=pose(a.name,f,obj)
   tree=BVHTree.FromPolygons(points,fs,all_triangles=True)
   hit=[(i,k) for i,k in tree.overlap(tree) if i<k and not set(fs[i]).intersection(fs[k])]
   if len(hit)>mx['n']:mx={'n':len(hit),'f':f}
   for i,k in hit:
    key=' '.join(sorted([groups[i],groups[k]]))
    pairs[key]+=1
   ratios=ar(points)/base
   min_ratio=min(min_ratio,ratios.min())
   for k in np.flatnonzero(ratios<.18):bad[groups[k]]+=1
  print(a.name,'worst contact frame',mx,pairs.most_common(4),'min area ratio',round(min_ratio,4))
if 'scan' in args or full:sweep(obj)
if 'metrics' in args:
 import sculpt as g
 me=obj.data; names=list(dict.fromkeys(g.group))
 groups=[names[a.value] for a in me.attributes['region'].data]
 fs=[list(f.vertices) for f in me.polygons]
 xyz=np.array([v.co[:] for v in me.vertices])/scale
 xyz[:,2]=861-xyz[:,2]
 for i in range(1):
  tree=BVHTree.FromPolygons([v.co[:] for v in me.vertices],fs,all_triangles=True)
  from collections import Counter
  seen=Counter();near=Counter();touch=Counter()
  for v in me.vertices:
   ds=tree.find_nearest_range(v.co,.004)
   for p,n,k,d in ds:
    if not v.index in fs[k] and v.normal.dot(n)>.65:
     near[groups[k]]+=1
     if near[groups[k]]<2: print(groups[k],xyz[v.index],xyz[fs[k]],d)
  print(near)
 uv=np.array([l.uv[:] for l in me.uv_layers.active.data]).reshape(-1,3,2)*1024
 x,y,z=uv.transpose(1,0,2)
 a=y-x;b=z-x;c=a[:,0]*b[:,1]-a[:,1]*b[:,0]
 print('total area',abs(c).sum()/2/1024**2)
 for n in set(groups):
  A=c[np.array(groups)==n]
  if A.min()*A.max()<=0:print(n,(A<0).sum(),(A>0).sum())
if 'export' in args or full:
 import deliver
 deliver.write(obj)
 deliver.check()
if 'sheet' in args or 'game' in args or full:
 import sheet,deliver
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(deliver.DEST.absolute()))
 sc=bpy.context.scene;rig=bpy.data.objects['club2'];obj=bpy.data.objects['soft']
 if 'game' in args:
  # Centre-line cameras at actual game distances, looking at the actor from front and rear.
  sc.render.engine='BLENDER_WORKBENCH'
  sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_specular_highlight=False
  sc.world=bpy.data.worlds.new('Studio');sc.world.color=(.72,.74,.72);sh.background_type='WORLD'
  sc.view_settings.view_transform='Standard'
  sc.render.resolution_x=760;sc.render.resolution_y=660;sc.render.resolution_percentage=100
  bpy.ops.object.camera_add()
  cam=bpy.context.object;sc.camera=cam;cam.data.lens=36
  for s,d,act,f in [(-1,2,'glad',17),(1,3,'ready',37)]:
   pose(act,f,obj)
   cam.location=(0,d*s,.79)
   cam.rotation_euler=(math.pi*.5,0,0 if s<0 else math.pi)
   sc.render.filepath=root+f'/tmp/game{d}.png'
   bpy.ops.render.render(write_still=True)
  bpy.data.objects.remove(cam,do_unlink=True)
 if 'sheet' in args or full:sheet.render(sc,obj,pose,root)
if 'actioncheck' in args:
 sequence(obj,[('ready',5,0),('ready',26,56),('cheer',11,52),('glad',9,-54),('throw',32,0)],'touch',1.06,410)
