# Check unconnected triangles with similar normals for potential z fighting.
from sculpt import *
from pack import limits
def pairs(s):
 p=np.array(s.p)
 f=np.array(s.f)
 t=p[f]
 e=np.roll(t,-1,1)-t
 normal=np.cross(e[:,0],e[:,1]);normal/=np.linalg.norm(normal,axis=1,keepdims=True)
 l=t.min(1);h=t.max(1)
 i,j=np.nonzero(np.triu(np.all((h[:,None]+.03>l[None])&(l[:,None]-.03<h[None]),axis=2),1))
 good=~(f[i,:,None]==f[j,None,:]).any((1,2))&((normal[i]*normal[j]).sum(1)>.55)
 i,j=i[good],j[good]
 def sep(ax):
  d=(t[i]*ax[:,None]).sum(2);e=(t[j]*ax[:,None]).sum(2)
  gap=.03*np.linalg.norm(ax,axis=1)
  return (d.min(1)>e.max(1)+gap)|(d.max(1)<e.min(1)-gap)
 dis=sep(normal[i])|sep(normal[j])
 for a in range(3):
  for b in range(3):
   dis|=sep(np.cross(e[i,a],e[j,b]))
   delta=t[i,a]-t[j,b]
   dis|=sep(delta)
   for edge in [e[i,a],e[j,b]]:dis|=sep(np.cross(edge,np.cross(delta,edge)))
  for k in (i,j):dis|=sep(np.cross(e[k,a],normal[k]))
 return list(zip(i[~dis].tolist(),j[~dis].tolist()))
if __name__=='__main__':
 for name in limits:
  s=build(name)
  q=pairs(s)
  print(name,len(q),[(s.f[i],s.f[j]) for i,j in q[:5]])
