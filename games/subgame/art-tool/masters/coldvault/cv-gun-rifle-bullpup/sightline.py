"""Project the final GLB and the referenced sleeves at 30 fps. No GPU or dependency outside the rebuild toolkit."""
from rig import *
def ray_hits(p,f):
 x,y,z=p.T
 if x.min()>0 or x.max()<0 or z.min()>0 or z.max()<0: return False
 xx=x[f];zz=z[f]
 s=xx*np.roll(zz,1,axis=1)-zz*np.roll(xx,1,axis=1)
 return np.any(((s>=0).all(1)|(s<=0).all(1))&(y[f].min(1)>.005))
def check():
 vm,vb=read('out/vm-rifle-bullpup.glb')
 parts=[mesh(vm,vb,i) for i in range(len(vm['meshes']))]
 arms=[mesh(ag,ab,i) for i in range(2)]
 for act in vm['animations']:
  n=act['name'];streams={}
  for ch in act['channels']:
   target=ch['target'];values=get(vm,vb,act['samplers'][ch['sampler']]['output']).astype(float)
   streams[target['node'],target['path']]=values
  hits=[];sleeves=[]
  for j in range(len(values)):
   w=fk(np.stack([mat(streams[i,'translation'][j],streams[i,'rotation'][j]) for i in range(49)]))
   frames=A@w@inv(R)
   if any(ray_hits(trans(frames[m['JOINTS_0'][0,0]],m['POSITION']),m['tri']) for m in parts):hits.append(j)
   if any(ray_hits(trans(A,skin(m,w)),m['tri']) for m in arms):sleeves.append(j)
  print(n,len(values),'weapon over centre',hits,'sleeve over centre',sleeves,flush=True)
if __name__=='__main__':check()
