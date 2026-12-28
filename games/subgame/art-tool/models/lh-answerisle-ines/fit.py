import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
import numpy as np,sculpt as m
from collections import Counter
def pose(rig,name,frame):
 rig.data.pose_position='POSE'
 rig.animation_data.use_nla=False;rig.animation_data.action=None
 for p in rig.pose.bones:p.matrix_basis=Matrix.Identity(4)
 rig.animation_data.action=bpy.data.actions[name]
 bpy.context.scene.frame_set(frame);bpy.context.view_layer.update()
def survey(rig,obj,quick=False):
 p=[list(f.vertices) for f in obj.data.polygons]
 g=bpy.context.evaluated_depsgraph_get()
 for a in bpy.data.actions:
  low,high=map(round,a.frame_range)
  pose(rig,a.name,low)
  worst=0;counts=Counter();frames=[]
  for frame in range(low,high+1,5 if quick else 1):
   bpy.context.scene.frame_set(frame)
   me=obj.evaluated_get(g).data
   tree=BVHTree.FromPolygons([v.co for v in me.vertices],p)
   pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(p[i]).intersection(p[j])]
   if len(pairs)>worst:
    worst=len(pairs);worstf=frame
    with open('tmp/'+a.name+'.cross','w') as f:
     for i,j in pairs:
      print(m.C[i],i,m.D[i][0],m.C[j],j,m.D[j][0],*(np.round(np.array(me.polygons[k].center)*1000) for k in (i,j)),file=f)
   if pairs:frames.append(frame)
   counts.update(set((m.C[i].replace('-','').replace('+',''),m.C[j]) for i,j in pairs))
  print('survey',a.name,'max',worst,'at',worstf if worst else '-',counts)
