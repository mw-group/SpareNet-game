"""Rebuild the character and the sheet with node blender.mjs make.py
Optional inspections after -- include ref, clay, verify, pose, sheet and game.
The default build always creates fresh UVs, texture, mesh, sampled GLB and sheet.
"""
import bpy, os, sys, math, mathutils, numpy as np, json, struct
from mathutils import Vector
from math import *
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
for folder in ("tmp","out"):os.makedirs(folder,exist_ok=True)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[-1] if args else 'build'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/man5a.glb"))
rig=next(o for o in sc.objects if o.type=='ARMATURE')
soft=bpy.data.objects['soft']
rig.data.pose_position='REST'
bpy.context.view_layer.update()
def setup():
 sc.render.engine='BLENDER_WORKBENCH'
 sh=sc.display.shading
 sh.light='FLAT'
 sh.show_specular_highlight=False
 sh.show_object_outline=False
 sh.show_cavity=False
 sh.show_shadows=False
 sh.background_type='WORLD'
 sc.world=bpy.data.worlds.new('Sky')
 sc.world.color=(.63,.74,.78)
 sc.display.render_aa='16'
 sc.view_settings.view_transform='Standard'
 sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG'
 bpy.ops.object.camera_add()
 sc.camera=bpy.context.object
 sc.camera.data.type='ORTHO'
def shot(file,a=0,b=3,w=440,h=680,span=2.1,center=(0,0,.96)):
 cam=sc.camera
 cam.rotation_euler=(radians(90-b),0,radians(a))
 cam.location=Vector(center)+cam.rotation_euler.to_matrix()@Vector((0,0,6))
 cam.data.ortho_scale=span*max(w/h,1)
 sc.render.resolution_x=w
 sc.render.resolution_y=h
 sc.render.filepath=os.path.abspath('tmp/'+file+'.png')
 bpy.ops.render.render(write_still=True)
if mode=='ref':
 print(rig,rig.matrix_world,soft.matrix_world,soft.bound_box[:])
 for b in rig.data.bones: print(b.name,tuple(round(i,5) for i in rig.matrix_world@b.head_local),tuple(round(i,5) for i in rig.matrix_world@b.tail_local))
 print(soft.data.color_attributes[:],soft.data.uv_layers[:],len(soft.data.polygons))
 print([(a.name,a.frame_range[:]) for a in bpy.data.actions])
 setup()
 sc.display.shading.color_type='VERTEX'
 for i,a in enumerate([0,90,180,-90,35]):shot('ref'+str(i),a,0)
def build():
 import shape as g, bmesh
 from mathutils.bvhtree import BVHTree
 g.model()
 me=bpy.data.meshes.new('Swell')
 me.from_pydata(np.array(g.P)*.001,[],g.F)
 me.update()
 soft.data=me
 for b in rig.data.bones:soft.vertex_groups.new(name=b.name)
 bm=bmesh.new()
 bm.from_mesh(me)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 print('closed',all(e.is_manifold for e in bm.edges),'volume',bm.calc_volume(signed=True))
 for e in bm.edges:e.seam=tuple(sorted([v.index for v in e.verts])) in g.cuts
 bm.to_mesh(me);bm.free()
 for p in me.polygons:p.use_smooth=True
 me.calc_loop_triangles()
 if mode in ['verify','build','test','pose','export']:
  import binding
  binding.optimize(g,np.array([t.vertices[:] for t in me.loop_triangles]),np.array([g.parts[t.polygon_index] for t in me.loop_triangles]),*binding.get_frames(sc,rig))
 for i,w in enumerate(g.W):
  for name,value in w.items():
   if value>0:soft.vertex_groups[name].add([i],value,'REPLACE')
 bpy.context.view_layer.objects.active=soft
 soft.select_set(True)
 rig.select_set(False)
 me.calc_loop_triangles()
 bvh=BVHTree.FromPolygons([v.co for v in me.vertices], [list(t.vertices) for t in me.loop_triangles],all_triangles=True)
 from collections import Counter
 hits=Counter()
 bad=[]
 for i,j in bvh.overlap(bvh):
  if i>=j:continue
  a,b=me.loop_triangles[i],me.loop_triangles[j]
  if not set(a.vertices)&set(b.vertices):
   pair=g.parts[a.polygon_index]+' '+g.parts[b.polygon_index]
   hits[pair]+=1
   bad.append([pair,[np.round(g.P[k]).astype(int).tolist() for k in list(a.vertices)+list(b.vertices)]])
 print('self hits',hits)
 open('tmp/hits','w').write('\n'.join(map(str,bad)))
 print('bounds',np.min(g.P,axis=0),np.max(g.P,axis=0))
 return me,g
if mode not in ('ref','sheet','game'):
 me,g=build()
 if mode=='verify':
  import verify
  verify.geometry(me,g)
  verify.animations(sc,rig,soft,me,g)
 if mode=='clay':
  setup()
  sh=sc.display.shading
  sh.color_type='SINGLE'
  sh.light='STUDIO'
  sh.show_cavity=True
  sh.cavity_type='BOTH'
  for i,a in enumerate([0,90,180,-35]):shot('clay'+str(i),a,3,510,950,1.86,(0,0,.88))
  for i,a in enumerate([0,65,160,-50]):shot('bust'+str(i),a,9,600,600,.62,(0,0,1.49))
 if mode not in ('clay','ref','verify'):
  import surface
  sc.view_settings.view_transform='Standard'
  surface.unwrap(me,g,mode in ('paint','pose','export'))
  if mode=='uv':
   surface.bake(me,g,lambda k,x,y,z,nx,ny,nz,ao,*args:np.stack([x*.2+155,y*.3+100,z*.1+36],axis=1))
  else:
   import paint
   surface.bake(me,g,paint.shader)
   setup()
   sc.display.shading.color_type='TEXTURE'
   for i,a in enumerate([0,90,180,-35,-90]):shot('p'+str(i),a,2,470,900,1.86,(0,0,.865))
   for i,a in enumerate([0,52,160,-40]):shot('h'+str(i),a,3,640,640,.55,(0,-.01,1.49))
   if mode=='pose':
    print(rig.animation_data,[(t.name,t.mute) for t in rig.animation_data.nla_tracks],soft.modifiers[:])
    rig.data.pose_position='POSE'
    rig.animation_data.use_nla=False
    for act in bpy.data.actions:
     for bone in rig.pose.bones:bone.matrix_basis=mathutils.Matrix.Identity(4)
     rig.animation_data.action=act
     rig.animation_data.action_slot=act.slots[0]
     for j in range(4):
      z=round(act.frame_range[0]+(act.frame_range[1]-act.frame_range[0])*(j+.15)/4)
      sc.frame_set(z)
      shot(act.name+str(j),[0,45,-80,169][j],5,360,420,2.58,(0,0,1))
    for i,(action,frame,az) in enumerate([('block',9,0),('block',9,114),('cheer',6,0),('cheer',6,-42),('dive',9,75),('serve',13,22),('glad',12,45),('run',6,47)]):
     act=bpy.data.actions[action]
     for bone in rig.pose.bones:bone.matrix_basis=mathutils.Matrix.Identity(4)
     rig.animation_data.action=act
     rig.animation_data.action_slot=act.slots[0]
     sc.frame_set(frame)
     shot('study'+str(i),az,5,580,740,2.4,(0,0,1.14))
   if mode in ['build','export']:
    import asset
    asset.write(me,soft)
    asset.compare()
if mode in ('build','export','sheet','game'):
 import asset,presentation
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 bpy.ops.import_scene.gltf(filepath=os.path.abspath(asset.output))
 rig=next(o for o in sc.objects if o.type=='ARMATURE')
 soft=bpy.data.objects['soft']
 setup()
 if mode=='game':presentation.distance(sc,rig,soft)
 else:presentation.create(sc,rig,soft,shot)
