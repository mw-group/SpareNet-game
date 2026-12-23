"""Check projected overlaps within 20 mm for faces within 15 degrees of parallel."""
from pathlib import Path
from inspect_glb import read
import numpy as np

def project(a,b):
 return np.einsum('ij,ij->i',a,b)
def find(v,f):
 t=v[f].astype(float)
 L,H=t.min(1),t.max(1)
 n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 n=n/np.linalg.norm(n,axis=1,keepdims=True)
 i,j=np.triu_indices(len(f),1)
 for k in (2,0,1):
  q=(H[i,k]+.02>L[j,k])&(H[j,k]+.02>L[i,k])
  i=i[q];j=j[q]
 q=project(n[i],n[j])>np.cos(np.radians(15))
 i=i[q];j=j[q]
 for a in range(3):
  for b in range(3):
   q=np.any(t[i,a]!=t[j,b],axis=1)
   i=i[q];j=j[q]
 # Clip the second triangle against the projected footprint of the first.
 hits=[]
 for a,b in zip(i,j):
  polygon=t[b]
  N=n[a]+n[b];N/=np.linalg.norm(N)
  for x,y in zip(t[a],np.roll(t[a],-1,axis=0)):
   normal=np.cross(N,y-x)
   w=(polygon-x)@normal
   if w.max()<1e-9:polygon=[];break
   if w.min()>=0:continue
   cut=[]
   for q,(P,d) in enumerate(zip(polygon,w)):
    if (d>=0)!=(w[q-1]>=0):cut.append(P+(polygon[q-1]-P)*d/(d-w[q-1]))
    if d>=0:cut.append(P)
   polygon=np.array(cut)
  if len(polygon)<3:continue
  area=abs(np.cross(polygon-polygon[0],np.roll(polygon,-1,axis=0)-polygon[0]).sum(0)@N)*.5
  distance=np.abs((polygon-t[a,0])@n[a])/(N@n[a])
  if area>1e-7 and distance.min()<.019999:
   hits.append((a,b,round(area,5),round(distance.min(),5),polygon.mean(0).round(3)))
 return hits
if __name__=='__main__':
 for file in sorted(Path('out').glob('*.glb')):
  hits=find(*read(file)[:2]);print(file,len(hits),hits[:3])
