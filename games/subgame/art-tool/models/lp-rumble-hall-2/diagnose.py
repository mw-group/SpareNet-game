import bpy, collections,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def scan():
 v=[]; t=[];uv=[]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  me=o.data
  m=len(v)
  v.extend([p.co[:] for p in me.vertices])
  t.extend([tuple(i+m for i in p.vertices) for p in me.polygons])
  uv.extend([[me.uv_layers[0].data[j].uv[:] for j in p.loop_indices] for p in me.polygons])
 tree=BVHTree.FromPolygons(v,t,all_triangles=True)
 a=np.array(v);indices=np.array(t);pts=a[indices]
 ab=pts[:,1]-pts[:,0];ac=pts[:,2]-pts[:,0]
 ar=np.linalg.norm(np.cross(ab,ac),axis=1)
 ut=np.array(uv)
 uva=np.abs(np.linalg.det(ut[:,1:]-ut[:,0:1]))
 print('Tiny triangles',sum(ar<1e-7),'UV',sum(uva<1e-11))
 print('short edges',sum(np.linalg.norm(ab,axis=1)<.0099))
 print('UV min max',ut.min(),ut.max())
 print('Flat',pts[ar<1e-7][:5])
 print('bad mapping',pts[uva<1e-11][:5])
 xyz=[set(v[j] for j in ti) for ti in t]
 bad=[(i,j) for i,j in tree.overlap(tree) if i<j and not xyz[i].intersection(xyz[j])]
 print('Potential intersections',len(bad))
 with open('tmp/overlap.txt','w') as f:
  for i,j in sorted(bad):
   f.write('%6d %6d %s %s\n'%(i,j,np.round(pts[i].mean(axis=0),4),np.round(pts[j].mean(axis=0),4)))
 # collect issues by region
 print(collections.Counter(tuple(np.round(pts[i].mean(axis=0)).astype(int).tolist()) for i,j in bad).most_common(20))
 short=[]
 for t1 in pts:
  for i,a in enumerate(t1):
   b=t1[i-1]
   if np.linalg.norm(a-b)<.00999:
    short.append((tuple(a),tuple(b)))
 with open('tmp/short.txt','w') as f:
  for a,b in short:
   f.write('%6.4f %s %s\n'%(np.linalg.norm(np.array(a)-b),np.round(a,5),np.round(b,5)))
 # For triangles close enough to stack, test overlap in the first triangle's plane.
 tree=BVHTree.FromPolygons(v,t,all_triangles=True,epsilon=.00251)
 nn=np.cross(ab,ac)/ar[:,None]
 pairs=np.array([(i,j) for i,j in tree.overlap(tree) if i<j and xyz[i].isdisjoint(xyz[j])],dtype=int)
 if len(pairs):
  A,B=pairs.T
  pairs=pairs[np.sum(nn[A]*nn[B],axis=1)>.97]
  A,B=pairs.T
  flags=[]
  for i,j in pairs:
   x=pts[i]; y=pts[j]
   if np.min(np.abs((y-x[0])@nn[i]))>.005:continue
   for p,q in [(x,y),(y,x)]:
    r=np.cross(np.roll(p,1,axis=0)-p,nn[i])
    if np.any(np.max(np.einsum('ijk,ik->ij',q[None,:,:]-p[:,None,:],r),axis=1)<1e-8):break
   else:flags.append((i,j))
  print('Near parallels with overlapping projections',len(flags))
  for i,j in flags[:6]:print(i,j,pts[i].mean(axis=0),pts[j].mean(axis=0))
