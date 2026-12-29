from shared import *
def test_islands(file,parts=None):
 if parts:return inspect([t for m in parts for t in m.coords],file)
 d,read,get=readgl(file)
 data=[]
 for mesh in d['meshes']:
  p=mesh['primitives'][0];uv=read(p['attributes']['TEXCOORD_0'])*4096;idx=read(p['indices']).astype(int).reshape(-1,3)
  data.extend(uv[idx])
 inspect(data,file)
def inspect(data,file):
 v,f=np.unique(np.asarray(data).reshape(-1,2).round(4),axis=0,return_inverse=True)
 f=f.reshape(-1,3);labels=np.arange(len(v))
 for i in range(200):
  prev=labels.copy()
  for t in f:labels[t]=labels[t].min()
  if np.all(prev==labels):break
 tri=v[f];a=tri[:,1]-tri[:,0];b=tri[:,2]-tri[:,0]
 det=a[:,0]*b[:,1]-a[:,1]*b[:,0]
 flips=[(k,len(t),v[k]) for k in set(labels) if np.min(t:=det[labels[f[:,0]]==k])*max(t)<0]
 print(file,len(set(labels)),flips,'flips; min UV area',min(abs(det))*.5)
 edges=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
 ed,c=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
 ed=ed[c==1]
 best=10000;coords=None
 boundary=np.unique(ed)
 v2=v[boundary]
 for i,j in ed:
  a,b=v[i],v[j]
  close=boundary[(np.abs(v2-(a+b)*.5)<abs(a-b)*.5+best**.5).all(1)&(labels[boundary]!=labels[i])]
  if len(close)==0:continue
  dp=v[close]-a
  t=np.clip(np.sum(dp*(b-a),axis=1)/sum((b-a)**2),0,1)
  vv=np.sum((dp-t[:,None]*(b-a))**2,axis=1)
  k=np.argmin(vv)
  if vv[k]<best:best=vv[k];coords=[v[i],v[j],v[close[k]]]
 print('minimum chart distance',np.sqrt(best),coords)
 assert not flips and best>=256
if __name__=='__main__':
 for n in ['vm','w']:test_islands('out/'+n+'-pistol-duty.glb')
