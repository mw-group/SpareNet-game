# Resolve T-junctions in the triangulation, retaining the UV interpolation on each side.
import numpy as np
def stitch():
 from collections import Counter
 edges=Counter((a,b) for f in F for a,b in pairs(f))
 bd=[e for e in edges if (e[1],e[0]) not in edges]
 candidates=sorted(set(k for edge in bd for k in edge))
 v=np.array(V)
 split={}
 if not candidates:return
 for a,b in bd:
  d=v[b]-v[a]
  if np.dot(d,d)<.0001:continue
  t=(v[candidates]-v[a])@d/(d@d)
  valid=np.flatnonzero((t>.00001)&(t<.99999))
  if not len(valid):continue
  err=np.sum((v[np.asarray(candidates)[valid]]-v[a]-d*t[valid,None])**2,axis=1)
  knots=sorted((float(t[k]),candidates[k]) for k in valid[err<1.e-9])
  if knots:split[a,b]=knots
 for i,(f,uv) in enumerate(zip(F,U)):
  q=[];t=[]
  for j,e in enumerate(pairs(f)):
   q.append(e[0]);t.append(uv[j])
   for k,n in split.get(e,[]):
    q.append(n);t.append(inter(uv[j],uv[(j+1)%len(f)],k))
  F[i]=q;U[i]=t
def denser(mat,uvs,area):
 # Maintain a 70 texel/metre minimum on the isolated return faces and soffits
 a,b,c=np.array(uvs)*1024
 proj=abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))*.5
 if proj>area*4901:return uvs
 if proj<1.e-7:raise ValueError((mat,area))
 x,y,w,h=tiles[mat]
 d=np.array(uvs)*[1024,-1024]+[0,1024]
 r=math.sqrt(area*5060/proj)
 start=(x+.38,y+.38)
 if np.all(np.ptp(d,axis=0)*r<[w-.81,h-.81]):
  d=(d-d.mean(0))*r+d.mean(0)
  d+=np.maximum(0,start-d.min(0))
  d-=np.maximum(0,d.max(0)-[x+w-.4,y+h-.4])
  return (d-[0,1024])/[1024,-1024]
 # Expand one axis for long thin borders
 for i,sz in [(1,h),(0,w)]:
  if np.ptp(d,axis=0)[i]*r*r<sz-1:
   d[:,i]=(d[:,i]-d[:,i].mean())*r*r+d[:,i].mean()
   d[:,i]+=max(0,start[i]-d[:,i].min())
   d[:,i]-=max(0,d[:,i].max()-start[i]-sz+1)
   return (d-[0,1024])/[1024,-1024]
 raise ValueError((mat,round(area,3),r,d))
