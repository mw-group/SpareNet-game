import numpy as np,json
def normalize(a):return a/np.maximum(1e-12,np.linalg.norm(a,axis=-1,keepdims=True))
def planar(v,f,n):
 # Limit gradients near the boundary of broad machined flats.
 tri=v[f];c=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
 area=np.linalg.norm(c,axis=1)
 face=normalize(c)
 E=normalize(np.roll(tri,-1,axis=1)-tri)
 A=np.arccos(np.clip(-(E*np.roll(E,1,axis=1)).sum(2),-1,1))
 influences=[[] for _ in v]
 for i,row in enumerate(f):
  for j,x in enumerate(row):influences[x].append((i,j))
 res=n.copy()
 for x,links in enumerate(influences):
  ii,jj=np.array(links).T
  F=face[ii]
  d=np.clip((F@F.T-.24)*3,0,1)
  target=normalize((d*(np.power(area[ii],.85)*A[ii,jj])[None,:])@F)
  importance=np.clip((area[ii]-1)/15,0,.84)[:,None]
  res[ii,jj]=normalize((1-importance)*(.35*n[ii,jj]+.65*target)+importance*F)
 return res
def refine():
 data=dict(np.load('tmp/world.npz'))
 for i,(_,m,*_) in enumerate(json.load(open('tmp/parts.json'))):
  if m in ['frame','silver','satin','slide','sight','rear','catch','lever','foot']:
   data[str(i)+'n']=planar(*(data[str(i)+k] for k in 'vfn'))
 np.savez('tmp/world.npz',**data)
if __name__=='__main__':refine()
