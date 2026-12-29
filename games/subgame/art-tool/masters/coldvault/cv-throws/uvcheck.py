"""Independent separating-axis test over all UV triangles in the four view assets."""
from verify import load,acc
import numpy as np
def run():
 pp=[]
 for n in ['blast','smoke','stun','fire']:
  glb=load('out/vm-nade-'+n)
  for p in glb[0]['meshes'][0]['primitives']:
   t=acc(glb,p['indices']).reshape(-1,3)
   uv=acc(glb,p['attributes']['TEXCOORD_0'])*4096
   pp.append(uv[t].astype('d'))
 pp=np.concatenate(pp,axis=0)
 edge=np.roll(pp,-1,axis=1)-pp
 area=(edge[:,0,0]*edge[:,1,1]-edge[:,0,1]*edge[:,1,0])*.5
 print('UV coverage %.1f%%, min triangle %.3f px²'%(abs(area).sum()*100/4096**2,abs(area).min()))
 assert abs(area).min()>1.e-5
 bounds=np.concatenate((pp.min(axis=1),pp.max(axis=1)),axis=1)
 order=bounds[:,0].argsort()
 x,y,r,b=bounds[order].T
 cand=[]
 for i in range(len(pp)):
  end=np.searchsorted(x,r[i]-1.e-5)
  tail=slice(i+1,end)
  subj=np.where((b[tail]>y[i]+1.e-5)&(y[tail]<b[i]-1.e-5))[0]+i+1
  cand.extend((order[i],j) for j in order[subj])
 a,b=np.array(cand).T
 normals=edge[:,:,::-1]*[1,-1]
 normals=normals/np.linalg.norm(normals,axis=2)[:,:,None]
 axes=np.concatenate((normals[a],normals[b]),axis=1)
 pa=pp[a]@axes.transpose(0,2,1);pb=pp[b]@axes.transpose(0,2,1)
 sep=np.maximum(pa.min(1)-pb.max(1),pb.min(1)-pa.max(1)).max(1)
 print('UV pairs intersecting',sum(sep<-.00001),'of',len(cand),'bounding box pairs')
 assert not np.any(sep<-.00001)
if __name__=='__main__':run()
