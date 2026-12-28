"""Run with node blender.mjs make.py. Optional studies after -- are ref, clay, fit, uv, draft and cache."""
import os,sys,bpy,math
from mathutils import Vector
from math import sin,cos,pi
root=os.path.dirname(os.path.realpath(__file__))
os.chdir(root)
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
sys.path.insert(0,root)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=root+'/refs/ines.glb',bone_heuristic='BLENDER')
obj=next(o for o in sc.objects if o.type=='MESH')
rig=next(o for o in sc.objects if o.type=='ARMATURE')
rig.data.pose_position='REST'
bpy.context.view_layer.update()
print(obj,rig,rig.matrix_world,obj.matrix_world,obj.dimensions)
print([(b.name,tuple(b.head_local),tuple(b.tail_local)) for b in rig.data.bones])
print([a.name for a in bpy.data.actions],obj.data.color_attributes.keys(),sc.render.fps)
def prep(mode):
 sc.render.engine='BLENDER_WORKBENCH'
 s=sc.display.shading
 s.light='FLAT';s.color_type=mode;s.show_specular_highlight=False
 sc.view_settings.view_transform='Standard'
 sc.render.film_transparent=True
 sc.render.resolution_percentage=100
 sc.display.render_aa='16'
 bpy.ops.object.camera_add()
 sc.camera=bpy.context.object
 sc.camera.data.type='ORTHO'
def view(name,az,el,w,h,size,center):
 c=sc.camera
 c.data.ortho_scale=size*max(w/h,1)
 a,b=math.radians(az),math.radians(el)
 offset=Vector((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))*5
 c.location=Vector(center)+offset;c.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
 sc.render.resolution_x=w;sc.render.resolution_y=h
 sc.render.filepath=root+'/tmp/'+name+'.png'
 bpy.ops.render.render(write_still=True)
if 'ref' in sys.argv:
 prep('VERTEX')
 for i,a in enumerate([0,90,180,270,40]):
  view('ref%d'%i,a,4 if i==4 else 0,480,640,obj.dimensions.z*1.12,(0,0,obj.dimensions.z/2))
else:
 import sculpt as m,numpy as np,bmesh
 from mathutils.bvhtree import BVHTree
 me=bpy.data.meshes.new('Ines')
 me.from_pydata(np.array(m.V)/1000,[],m.F)
 obj.data=me
 obj.vertex_groups.clear()
 for n in rig.data.bones.keys():
  g=obj.vertex_groups.new(name=n)
  for i,w in enumerate(m.W):
   if w.get(n,0)>0:g.add([i],w[n],'REPLACE')
 bm=bmesh.new();bm.from_mesh(me)
 print('loose',sum(not v.link_faces for v in bm.verts),'boundary',[(tuple(v.index for v in e.verts)) for e in bm.edges if not e.is_manifold][:40])
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bm.to_mesh(me);bm.free()
 for p in me.polygons:p.use_smooth=True
 def intersections(mesh):
  from collections import Counter
  polys=[list(f.vertices) for f in mesh.polygons]
  tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],polys)
  pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(polys[i]) & set(polys[j])]
  print('overlaps',len(pairs),Counter((m.C[i],m.C[j]) for i,j in pairs).most_common(30))
  with open('tmp/cross.txt','w') as f:
   for i,j in pairs:print(m.C[i],i,m.C[j],j,*(np.round(np.array(p.center)*1000,1) for p in (mesh.polygons[i],mesh.polygons[j])),file=f)
 intersections(me)
 stats=[p.area for p in me.polygons];print('area',sum(stats))
 def shoot():
  for i,a in enumerate([0,90,180,270,38,-126,0]):
   view('pose%d'%i,a,[0,0,0,0,7,28,76][i],760,854,1.72,(0,0,.78))
 if "fit" in sys.argv:
  import fit
  fit.survey(rig,obj)
 if 'clay' in sys.argv:
  prep('SINGLE')
  s=sc.display.shading;s.light='STUDIO';s.studio_light='paint.sl';s.show_cavity=True;s.cavity_type='BOTH'
  shoot()
 if 'clay' not in sys.argv and 'fit' not in sys.argv:
  import atlas
  if 'cache' in sys.argv:
   layer=me.uv_layers.new();layer.data.foreach_set('uv',np.load('tmp/uv.npy').astype('f').ravel())
  else:atlas.uvmap(obj)
  if 'cache' not in sys.argv: atlas.raster(me,1024 if 'draft' in sys.argv else 2048)
  if 'uv' not in sys.argv:
   atlas.finish(me)
   prep('TEXTURE');shoot()
   if 'anim' in sys.argv or 'cache' not in sys.argv and 'draft' not in sys.argv:
    import delivery
    delivery.export(obj,rig)
    print('animdata',rig.animation_data.action,[(t.name,t.mute) for t in rig.animation_data.nla_tracks])
    print([(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
    rig.animation_data.use_nla=False
    for name,frame,yaw in [('cheer',21,0),('wave',17,0),('walk',5,159),('sit',12,23),('fish',8,49),('pick',9,-30),('reel',11,37),('work',15,-14),('talk',7,34),('stand',5,5)]:
     import fit
     fit.pose(rig,name,frame)
     sc.frame_set(frame);bpy.context.view_layer.update()
     dg=bpy.context.evaluated_depsgraph_get()
     posed=obj.evaluated_get(dg)
     print(name,'bones',[tuple(round(x,2) for x in b.tail) for b in rig.pose.bones])
     intersections(posed.data)
     view(name,yaw,17 if name in ('pick','walk') else 6,540,630,1.86,(0,0,.79))
    import board,checks
    checks.verify(delivery.path)
    if 'cache' not in sys.argv:
     bpy.ops.wm.read_factory_settings(use_empty=True)
     sc=bpy.context.scene
     bpy.ops.import_scene.gltf(filepath=os.path.join(root,delivery.path),bone_heuristic='BLENDER')
     obj=next(o for o in sc.objects if o.type=='MESH')
     rig=next(o for o in sc.objects if o.type=='ARMATURE')
     prep('TEXTURE')
    board.board(root,sc,obj,rig,view)
