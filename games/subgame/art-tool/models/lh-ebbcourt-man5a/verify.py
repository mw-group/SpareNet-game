from collections import Counter,defaultdict
import numpy as np
import bpy, math
from mathutils.bvhtree import BVHTree
def geometry(me,g):
 f=np.array([t.vertices[:] for t in me.loop_triangles])
 v=np.array(g.P)
 ids=np.array([g.parts[t.polygon_index] for t in me.loop_triangles])
 neighbors=defaultdict(set)
 for t in f:
  for i in t:neighbors[i].update(t)
 a,b,c=v[f].transpose(1,0,2)
 area=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
 print('tri min',area.min(),Counter(ids[area<10]))
 edgeL={(i,j):np.linalg.norm(v[i]-v[j]) for i in neighbors for j in neighbors[i] if i<j}
 print('shortest',[(i,j,round(edgeL[(i,j)],2),v[i].round(1)) for i,j in sorted(edgeL,key=edgeL.get)[:8]])
 bv=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
 for d in [4.0,8.0]:
  prox=Counter()
  worst=defaultdict(list)
  for i,p in enumerate(v):
   for hit,n,j,dist in bv.find_nearest_range(p,d):
    if any(k in neighbors[i] for k in f[j]): continue
    if np.dot(n,me.vertices[i].normal)<.4:continue
    prox[ids[j]]+=1
    worst[ids[j]].append((i,j,dist))
  print('near',d,prox)
  for k,u in worst.items():
   i,j,dist=min(u,key=lambda e:e[2])
   print(k,'min',dist,'pt',v[i].round(2),'tri',v[f[j]].round(2))
def animations(sc,rig,soft,me,g):
 rig.data.pose_position='POSE'
 rig.animation_data.use_nla=False
 f=np.array([t.vertices[:] for t in me.loop_triangles])
 ids=np.array([g.parts[t.polygon_index] for t in me.loop_triangles])
 def area(v):
  a,b,c=v[f].transpose(1,0,2)
  return np.linalg.norm(np.cross(b-a,c-a),axis=1)
 area0=area(np.array(g.P))
 frames=[];names=[b.name for b in rig.data.bones]
 for act in bpy.data.actions:
  for bone in rig.pose.bones:bone.matrix_basis=__import__("mathutils").Matrix.Identity(4)
  rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
  ratios=[];hits=Counter()
  for frame in range(int(act.frame_range[0]),int(act.frame_range[1])+1):
   sc.frame_set(frame)
   frames.append([np.array(b.matrix@b.bone.matrix_local.inverted()) for b in rig.pose.bones])
   o=soft.evaluated_get(bpy.context.evaluated_depsgraph_get())
   v=np.empty(len(me.vertices)*3,dtype='f')
   o.data.vertices.foreach_get('co',v)
   v=v.reshape(-1,3)*1000
   ratios.append(area(v)/area0)
   if frame%3==0:
    bvh=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    for i,j in bvh.overlap(bvh):
     if i<j and not set(f[i])&set(f[j]):hits[(ids[i].item(),ids[j].item())]+=1
  m=np.min(ratios,axis=0)
  print(act.name,len(ratios),round(m.min(),3),Counter(ids[m<.2].tolist()),'hits',hits.most_common(6))
 np.savez('tmp/motion.npz',frames=frames,names=names,f=f,ids=ids)
 rig.data.pose_position='REST'
