"""Non-adjacent triangle crossing checks for a seam-split glTF mesh."""
import numpy as np
from mathutils.bvhtree import BVHTree
def check_crossings(verts,polys,labels):
 # Verify proper crossings. Keep contacts at welded vertices and across sectors.
 pts,idx=np.unique(np.asarray(verts,'f'),axis=0,return_inverse=True)
 f=idx.ravel()[np.array(polys)]
 bvh=BVHTree.FromPolygons(pts.tolist(),f.tolist(),all_triangles=True)
 pairs=np.asarray(bvh.overlap(bvh),np.int32)
 pairs=pairs[pairs[:,0]<pairs[:,1]]
 bad=[]
 for part in np.array_split(pairs,20):
  a,b=f[part[:,0]],f[part[:,1]]
  keep=~np.any(a[:,:,None]==b[:,None,:],axis=(1,2))
  for x,y in [part[keep].T,part[keep].T[::-1]]:
   p,q=pts[f[x]].astype('d'),pts[f[y]].astype('d')
   n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
   n/=np.linalg.norm(n,axis=1)[:,None]
   dist=np.sum((p-q[:,:1])*n[:,None,:],2)
   for d in range(3):
    m=(d+1)%3
    valid=(dist[:,d]<-1.e-5)&(dist[:,m]>1.e-5)|(dist[:,d]>1.e-5)&(dist[:,m]<-1.e-5)
    for k in np.nonzero(valid)[0]:
     loc=p[k,d]+(p[k,m]-p[k,d])*(dist[k,d]/(dist[k,d]-dist[k,m]))
     if np.min(np.cross(np.roll(q[k],-1,axis=0)-q[k],loc-q[k])@n[k])>1.e-6:
      bad.append((x[k],y[k],labels[x[k]],labels[y[k]],loc.tolist(),p[k].tolist(),q[k].tolist()))
 print('Surface crossings',len(bad),bad[:1],flush=True)
 open('tmp/crossings','w').write('\n'.join(map(str,bad)))
 del bvh,pairs
 assert not bad
