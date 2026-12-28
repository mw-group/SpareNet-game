import bpy,os,numpy as np,glb,export
def draw(cam,shot,args):
 # Fresh Blender import of the released binary, including its packed JPEG.
 for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
 for a in list(bpy.data.actions):bpy.data.actions.remove(a)
 bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb.target),merge_vertices=True)
 rig=next(ob for ob in bpy.context.scene.objects if ob.type=='ARMATURE')
 ob=next(ob for ob in bpy.context.scene.objects if ob.type=='MESH')
 print("Imported",ob.name,rig.name,len(ob.data.vertices),bpy.data.actions.keys())
 from mathutils.bvhtree import BVHTree
 # Measure the actual export at every integer frame, including between sampled keys.
 tri=np.array([p.vertices[:] for p in ob.data.polygons])
 stats=[];count=0
 for act in bpy.data.actions:
  for n in range(int(act.frame_range[0]),int(act.frame_range[1])+1):
   export.pose(rig,act.name,n)
   dep=bpy.context.evaluated_depsgraph_get()
   mesh=ob.evaluated_get(dep).data
   v=np.array([p.co[:] for p in mesh.vertices])
   bvh=BVHTree.FromPolygons(v,tri,all_triangles=True)
   inter=[(a,b) for a,b in bvh.overlap(bvh) if a<b and not set(tri[a])&set(tri[b])]
   if len(inter):stats.append((act.name,n,len(inter)))
   count+=1
 print('Frame checks',count,'contacts',stats[:20])
 assert not stats and count==170
 sc=bpy.context.scene
 rig.data.pose_position='REST'
 c=cam()
 sc.display.shading.color_type='TEXTURE'
 sc.display.render_aa='16'
 sc.display.shading.show_backface_culling=True
 for m in ob.data.materials:
  for node in m.node_tree.nodes:
   if node.type=='TEX_IMAGE':m.node_tree.nodes.active=node
 for i,(a,e) in enumerate([(0,3),(90,3),(180,3),(38,17),(-90,4),(-146,17)]):
  shot(c,a,e,2.1,1360,1230,file='tmp/card%d.png'%i)
 samples=[('idle',21,158,16),('lean',1,28,11),('air',5,-39,12),('hit',5,8,9),('lean',31,-136,20),('cheer',20,-15,8)]
 for i,(act,f,a,e) in enumerate(samples):
  export.pose(rig,act,f)
  shot(c,a,e,2.3,880,770,ctr=(0,0,.92),file='tmp/pose%d.png'%i)
 c.data.type='PERSP';c.data.lens=36
 for i,(act,f,a,e,dist) in enumerate([('idle',14,180,25,3),('idle',15,180,20,5),('lean',2,179,22,4)]):
  export.pose(rig,act,f)
  shot(c,a,e,dist,530,420,file='tmp/race%d.png'%i)
 import layout
 layout.sheet()
