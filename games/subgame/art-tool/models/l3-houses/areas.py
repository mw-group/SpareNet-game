from inspectrefs import *
from collections import defaultdict
def orient(n,verbose=False):
 path='out/m3-'+n+'.glb'
 g,b,x,tri,col=read(path)
 xx,t=np.unique(x.round(5),axis=0,return_inverse=True)
 parent=list(range(len(xx)))
 def find(i):
  while parent[i]!=i:i=parent[i]
  return i
 for a,b,c in t[tri]:
  for j in (b,c):parent[find(j)]=find(a)
 groups=defaultdict(list)
 for i,f in enumerate(tri):
  groups[find(t[f[0]])].append(i)
 print(path,len(groups))
 for ids in groups.values():
  p=x[tri[ids]]
  size=p.ptp((0,1)) if hasattr(p,'ptp') else np.ptp(p,(0,1))
  ctr=(p.max((0,1))+p.min((0,1)))/2
  a,b,c=(p-ctr).transpose(1,0,2)
  vol=(np.cross(b-a,c-a)*a).sum()/6
  if verbose or vol<0 or len(ids)>300:print(len(ids),round(vol,4),np.round(ctr,2),size.round(2))
if __name__=='__main__':
 for f in sorted(glob.glob('out/*.glb')):orient(f[7:-4])
