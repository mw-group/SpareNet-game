"""Rebuild from local reference, concept and portrait with node blender.mjs make.py.
Pass -- ref to inspect the proxy. -- poses and -- detail render extra pose studies.
Use -- export sheet clearance for a production run with explicit flags.
"""
import os, sys, json, math, struct, bpy, numpy as np
from mathutils import Vector,Matrix,Euler
from math import sin,cos,pi
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
sys.dont_write_bytecode=True
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[a for a in args if a!='--']
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
print(args)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/bakery2.glb'))
obj=bpy.data.objects['body']
rig=obj.parent
rig.data.pose_position='REST'
bpy.context.view_layer.update()
def report():
 print('world',obj.matrix_world,rig.matrix_world,sc.render.fps)
 for b in rig.data.bones:print(b.name,b.head_local[:],b.tail_local[:])
 for a in bpy.data.actions: print(a.name,a.frame_range)
 print(obj.bound_box[:],len(obj.data.vertices),obj.data.color_attributes.keys())
 print(obj.data.materials[:])
 for i,g in enumerate(obj.vertex_groups):
  v=np.array([v.co[:] for v in obj.data.vertices if any(s.group==i and s.weight>.1 for s in v.groups)])
  if len(v):print(g.name,len(v),v.min(0),v.max(0))
def setup():
 sc.render.engine='BLENDER_WORKBENCH'
 d=sc.display.shading
 d.light='FLAT';d.color_type='VERTEX';d.show_specular_highlight=False
 sc.view_settings.view_transform='Standard'
 sc.world=bpy.data.worlds.new('BG');sc.world.color=(.4,.42,.45)
 sc.render.film_transparent=True
 sc.render.image_settings.file_format='PNG'
 sc.display.render_aa='8'
 bpy.ops.object.camera_add()
 cam=bpy.context.object
 sc.camera=cam
 cam.data.type='ORTHO'
def render(name,w,h,center,scale,az=0,elev=0):
 cam=sc.camera
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
 cam.data.ortho_scale=scale*max(1,w/h)
 cam.rotation_euler=Euler((pi/2-elev,0,az))
 cam.location=Vector(center)+cam.rotation_euler.to_matrix()@Vector((0,0,6))
 sc.render.filepath=os.path.abspath(name+'.png')
 bpy.ops.render.render(write_still=True)
def refsheet():
 report()
 setup()
 for i,a in enumerate([0,pi/2,pi,-pi/2,.7]):
  q=obj.copy();sc.collection.objects.link(q)
  q.parent=None;q.matrix_world=Matrix.Translation(((i-2)*1.12,0,0))@Matrix.Rotation(-a,4,'Z')
 obj.hide_render=True
 render('tmp/ref',2000,620,(0,0,.80),1.8)
if 'ref' in args:refsheet()
import bmesh
from mathutils.bvhtree import BVHTree
import model as M
def geometry():
 M.build(); M.compact()
 old=obj.data
 mesh=bpy.data.meshes.new('fresh')
 obj.data=mesh;bpy.data.meshes.remove(old);mesh.name='body'
 obj.vertex_groups.clear()
 for b in rig.data.bones: obj.vertex_groups.new(name=b.name)
 pos=np.array(M.V)
 print('extents',pos.min(0),pos.max(0))
 pos[:,2]*=1580.351/pos[:,2].max()
 mesh.from_pydata((pos*.001).tolist(),[],[f[0] for f in M.F])
 for i,w in enumerate(M.weights):
  for g,k in w.items():
   if k>.0001:obj.vertex_groups[g].add([i],k,'REPLACE')
 mesh.update()
 bm=bmesh.new();bm.from_mesh(mesh)
 bm.faces.ensure_lookup_table()
 print('nonmanifold',[(e.verts[0].index,e.verts[1].index) for e in bm.edges if not e.is_manifold][:20])
 for e in bm.edges:
  a,b=e.verts
  tags=set(M.F[f.index][1].rstrip('RL') for f in e.link_faces)
  shared=any(tags.issubset(v) for v in [{'boot','sole'},{'hem','pant','trim'},{'sleeve','cuff','arm'},{'shirt','belt'},{'band','puff'},{'scarf','neck'}])
  if tuple(sorted((a.index,b.index))) in M.cuts or (not shared and len(tags)!=1):e.seam=True
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 bm.to_mesh(mesh); bm.free()
 mesh.update()
 for poly in mesh.polygons:poly.use_smooth=True
 mesh.calc_loop_triangles()
 print('min length',min((mesh.vertices[a].co-mesh.vertices[b].co).length for a,b in mesh.edge_keys))
 for a,b in mesh.edge_keys:
  if (mesh.vertices[a].co-mesh.vertices[b].co).length<.008:print('short',a,b,np.round(M.V[a],1),np.round(M.V[b],1))
 ls=mesh.loop_triangles
 bvh=BVHTree.FromPolygons([v.co for v in mesh.vertices],[l.vertices for l in ls],all_triangles=True)
 pairs=set()
 for i,j in bvh.overlap(bvh):
  if j<=i or set(ls[i].vertices)&set(ls[j].vertices):continue
  a,b=ls[i].polygon_index,ls[j].polygon_index
  pairs.add((a,b))
 print('collisions',len(pairs))
 for a,b in sorted(pairs)[:35]:print(M.F[a][:2],M.F[b][:2])
 bpy.context.view_layer.objects.active=obj
 bpy.ops.object.select_all(action='DESELECT');obj.select_set(True)
 return mesh
def lineup(name,elev=0):
 others=[]
 for i,a in enumerate([0,pi/2,pi,-pi/2,.7]):
  q=obj.copy();sc.collection.objects.link(q)
  q.parent=None;q.matrix_world=Matrix.Translation(((i-2)*1.12,0,0))@Matrix.Rotation(-a,4,'Z')
  others.append(q)
 obj.hide_render=True
 render('tmp/'+name,2260,724,(0,0,.79),1.79,0,elev)
 obj.hide_render=False
 for q in others:bpy.data.objects.remove(q,do_unlink=True)
if 'ref' not in args:
 mesh=geometry()
 setup()
 sc.display.shading.light='STUDIO';sc.display.shading.color_type='SINGLE';sc.display.shading.show_cavity=True
 lineup('clay')
 if 'clay' not in args:
  import atlas
  if 'cache' in args:
   mesh.uv_layers.new(name='Canvas')
   UV=np.load('tmp/UV.npy')
   mesh.uv_layers.active.data.foreach_set('uv',UV.astype('f').ravel())
   mesh.calc_loop_triangles()
  else:
   UV=atlas.unwrap(obj)
   np.save('tmp/UV.npy',UV)
def material():
 rgba=np.ones((1024,1024,4),dtype='f')
 rgba[:,:,:3]=atlas.bake(mesh,UV,ss=1 if 'quick' in args else 2)
 img=bpy.data.images.new('paint',1024,1024,float_buffer=True)
 img.pixels.foreach_set(rgba.ravel())
 img.update()
 sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=98
 path=os.path.abspath('tmp/biscuit.jpg')
 img.save_render(path,scene=sc)
 sc.render.image_settings.file_format='PNG'
 tex=bpy.data.images.load(path)
 mat=bpy.data.materials['wax']
 nt=mat.node_tree
 nt.nodes.clear()
 p=nt.nodes.new('ShaderNodeBsdfPrincipled')
 t=nt.nodes.new('ShaderNodeTexImage');t.image=tex
 nt.links.new(t.outputs[0],p.inputs['Base Color'])
 nt.links.new(p.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
 nt.nodes.active=t
 mesh.materials.append(mat)
 sc.display.shading.show_cavity=False;sc.display.shading.light='FLAT';sc.display.shading.color_type='TEXTURE'
if not set(args).intersection({'ref','uv','clay'}):
 material()
 lineup('turn')
 render('tmp/portrait',720,700,(0,0,1.3),.67,.39,.02)
 render('tmp/far',640,450,(0,0,.8),4.1,.75,.65)
def action(name,fr):
 rig.data.pose_position='POSE'
 ad=rig.animation_data
 ad.use_nla=False
 ad.action=bpy.data.actions.get(name)
 ad.action_slot=ad.action.slots[0]
 sc.frame_set(fr)
 bpy.context.view_layer.update()
def posepreview():
 sc.display.render_aa='8'
 for who in bpy.data.actions:
  name=who.name;first,last=map(int,who.frame_range)
  count=7;others=[]
  for k in range(count):
   fr=round(first+(last-first)*k/count)
   action(name,fr)
   m=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
   q=bpy.data.objects.new(name,m);sc.collection.objects.link(q)
   rot=Matrix.Rotation(-.55 if k%2==0 else .44,4,'Z')
   q.matrix_world=Matrix.Translation(((k-3)*1.37,0,0))@rot
   others.append(q)
   print(name,fr, ' '.join('%3d'%int(v) for v in (np.array([v.co for v in m.vertices]).max(0)*100)))
  obj.hide_render=True
  render('tmp/'+name,1930,432,(0,0,.74),2.145,0,.13)
  obj.hide_render=False
  for q in others:bpy.data.objects.remove(q,do_unlink=True)
if not args or set(args).intersection({'fit','audit','detail','poses','export'}):
 import fit
 fit.relax(obj,rig,action)
if 'poses' in args:posepreview()
def audit():
 import collections
 ls=mesh.loop_triangles
 indices=np.array([list(l.vertices) for l in ls])
 tags=[M.F[t.polygon_index][1].rstrip('LR') for t in ls]
 def area(v):
  a,b,c=v[indices].transpose(1,0,2)
  return np.linalg.norm(np.cross(b-a,c-a),axis=1)
 def points(m):
  v=np.empty(len(m.vertices)*3,dtype='f');m.vertices.foreach_get('co',v);return v.reshape(-1,3)
 rest=area(points(mesh))
 for who in bpy.data.actions:
  name=who.name;first,last=map(int,who.frame_range)
  counts=collections.Counter()
  worst={}
  for fr in range(first,last+1):
   action(name,fr)
   m=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
   v=points(m)
   ratio=area(v)/rest
   tree=BVHTree.FromPolygons(v.tolist(),indices.tolist(),all_triangles=True)
   for i,j in tree.overlap(tree):
    if i<j and not (set(indices[i])&set(indices[j])):counts[tags[i],tags[j]]+=1
   for j in np.where((ratio<.19)|(ratio>3))[0]:
    k=tags[j]
    if k not in worst or ratio[j]<worst[k][0]:worst[k]=(round(float(ratio[j]),2),fr,indices[j].tolist())
  print(name,counts.most_common(12),worst)
if 'audit' in args or not args:audit()
def detail():
 for name,fr,az,elev in [('cheer',17,0,.08),('kick',6,1.2,.15),('slide',8,-1,.10),('sprint',10,.95,.0),('idle',10,0,0)]:
  action(name,fr)
  rot=rig.pose.bones
  for b in ['armL','legR','foreL','shinR','neck','head']:
   print(name,b, [round(q*57.2958,1) for q in rot[b].matrix_basis.to_euler()])
  render('tmp/test'+name,910,800,rot['chest' if name in ['cheer','idle'] else 'hips'].head,1.15,az,elev)
if 'detail' in args:detail()
def export():
 rig.data.pose_position='POSE'
 bpy.ops.object.select_all(action='DESELECT')
 bpy.context.view_layer.objects.active=rig
 rig.select_set(True);obj.select_set(True)
 bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/actions.glb'),export_format='GLB',
     use_selection=True,export_image_format='AUTO',export_animations=True,
     export_force_sampling=True,export_animation_mode='ACTIONS',export_frame_range=False,
     export_optimize_animation_size=False,export_cameras=False,export_lights=False)
if 'export' in args or not args:
 export()
 import deliver
 deliver.publish()
 deliver.verify()
if 'sheet' in args or not args:
 import folio
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 bpy.ops.import_scene.gltf(filepath=os.path.abspath(folio.product))
 obj=bpy.data.objects['body'];rig=obj.parent;rig.data.pose_position='REST'
 setup()
 sc.display.shading.color_type='TEXTURE';sc.display.render_aa='16'
 bpy.context.view_layer.update()
 folio.draw(sc,obj,rig,render,action)
if 'clearance' in args or not args:
 import deliver
 deliver.clearance()
