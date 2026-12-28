from describe import load
import numpy as np
from collections import defaultdict
def geo(name):
 g,acc,b=load('out/'+name+'.glb')
 Q=[];parts=[]
 for mesh in g['meshes']:
  p=mesh['primitives'][0];a=p['attributes']
  I=acc(p['indices']).reshape(-1,3)
  P=acc(a['POSITION'])[:,[0,2,1]]*[1,-1,1]
  Q.extend(P[I]);parts.extend([mesh['name']]*len(I))
 Q=np.array(Q)
 V,F=np.unique(Q.reshape(-1,3),return_inverse=True,axis=0)
 F=F.reshape(-1,3)
 E=defaultdict(list)
 for i,(a,b,c) in enumerate(F):
  for u,v in [(a,b),(b,c),(c,a)]:E[min(u,v),max(u,v)].append((i,u<v))
 D=Q[:,1:]-Q[:,0:1]
 N=np.cross(D[:,0],D[:,1])
 A=np.linalg.norm(N,axis=1)
 N=N/A[:,None]
 adj=defaultdict(set)
 badedges=[]
 fold=[]
 L=[]
 for (a,b),c in E.items():
  L.append(np.linalg.norm(V[b]-V[a]))
  if len(c)!=2 or c[0][1]==c[1][1]:badedges.append(c);continue
  i,j=c[0][0],c[1][0]
  adj[i].add(j);adj[j].add(i)
  fold.append((np.dot(N[i],N[j]),i,j))
 seen=set();vol=[]
 for i in range(len(F)):
  if i in seen:continue
  group=[i];seen.add(i)
  for j in group:
   for q in adj[j]:
    if q not in seen:group.append(q);seen.add(q)
  vol.append((N[group]*A[group,None]*Q[group,0]).sum()/6)
 return V,F,E,N,Q,vol,badedges,L,sorted(fold)
if __name__=='__main__':
 for name in ['hut','isle','lighthouse','tide']:
  V,F,E,N,Q,vol,bad,L,fold=geo(name)
  print(name,len(vol),min(vol),'bad edges',len(bad),'min edge',min(L),'folds')
  for v,i,j in fold[:8]:
   print(round(float(v),4),i,j,Q[i].mean(0).round(3),Q[j].mean(0).round(3))
