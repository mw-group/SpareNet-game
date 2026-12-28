import numpy as np,os,math,bpy
def finish(rig,orig,img,uv,cam,shot,args):
 me=orig.data
 mat=bpy.data.materials['solid']
 mat.use_nodes=True
 tree=mat.node_tree;tree.nodes.clear()
 p=tree.nodes.new('ShaderNodeBsdfPrincipled')
 t=tree.nodes.new('ShaderNodeTexImage')
 t.image=img;tree.nodes.active=t
 out=tree.nodes.new('ShaderNodeOutputMaterial')
 tree.links.new(t.outputs[0],p.inputs['Base Color'])
 tree.links.new(p.outputs[0],out.inputs['Surface'])
 me.materials.append(mat)
 layer=me.uv_layers.new(name='UVMap')
 layer.data.foreach_set('uv',(uv/1024).astype('f').ravel())
 me.update()
 if "setup" in args:return
 c=cam()
 sc=bpy.context.scene
 sc.display.shading.color_type='TEXTURE'
 sc.display.render_aa='16'
 sc.display.shading.show_backface_culling=True
 for i,(a,e) in enumerate([(0,3),(90,4),(180,4),(-90,3),(42,17),(-147,21)]):
  shot(c,a,e,1.98,760,680,file='tmp/art%d.png'%i)
 shot(c,0,5,.79,900,750,(0,.18,1.236),file='tmp/face.png')
def pose(rig,name,frame):
 rig.data.pose_position='POSE'
 ad=rig.animation_data;ad.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 act=bpy.data.actions[name]
 ad.action=act;ad.action_slot=act.slots[0]
 bpy.context.scene.frame_set(frame)
 bpy.context.view_layer.update()
def checkmotion(rig,orig,cam,shot,tags):
 import model
 from mathutils.bvhtree import BVHTree
 import collections
 c=cam()
 sc=bpy.context.scene
 sc.display.shading.color_type='TEXTURE';sc.display.render_aa='8'
 sc.display.shading.show_backface_culling=True
 F=np.array([p.vertices[:] for p in orig.data.polygons])
 def lengths(P):return np.linalg.norm(P[F]-P[np.roll(F,-1,axis=1)],axis=2)
 base=lengths(np.array([v.co[:] for v in orig.data.vertices]))
 with open('tmp/motion.txt','w') as log:
  for a in bpy.data.actions:
   for f in range(int(a.frame_range[0]),int(a.frame_range[1])+1):
    pose(rig,a.name,f)
    ob=orig.evaluated_get(bpy.context.evaluated_depsgraph_get())
    P=np.array([v.co[:] for v in ob.data.vertices])
    bvh=BVHTree.FromPolygons(P,F,all_triangles=True)
    inter=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(F[i])&set(F[j])]
    err=collections.Counter(tuple(sorted([str(tags[i]),str(tags[j])])) for i,j in inter)
    d=lengths(P)/base
    print(a.name,f,round(d.min(),2),round(d.max(),2),err,file=log)
 if "strain" in __import__("sys").argv or "output" in __import__("sys").argv:return
 for i,(name,f,a) in enumerate([('air',5,12),('cheer',9,-19),('hit',6,0),('lean',1,5),('lean',31,158),('cheer',17,120),('idle',15,66),('hit',18,-12)]):
  pose(rig,name,f)
  shot(c,a,12,2.1,610,540,ctr=(0,0,.92),file='tmp/motion%d.png'%i)
