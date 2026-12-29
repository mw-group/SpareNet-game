import numpy as np,io
from package import read
from collections import defaultdict,Counter
def data(g,b,i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 return np.frombuffer(b,dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]).reshape(a['count'],-1)
def geo(g,b):
 pts=[];ff=[]
 for p in g['meshes'][0]['primitives']:
  X=data(g,b,p['attributes']['POSITION']);F=data(g,b,p['indices']).reshape(-1,3)
  ff.append(F+len(pts));pts.extend(X)
 P,idx=np.unique(np.round(np.array(pts),6),return_inverse=True,axis=0)
 return P,idx[np.concatenate(ff)]
def count(P,F,verbose=False):
 edges=defaultdict(list);components={};nv=len(P);ids=list(range(nv))
 def root(i):
  while i!=ids[i]:
   ids[i]=ids[ids[i]];i=ids[i]
  return i
 for tri in F.tolist():
  for a,b in zip(tri,tri[1:]+tri[:1]):
   edges[(min(a,b),max(a,b))].append(a<b)
   ids[root(a)]=root(b)
 comps=Counter(root(i) for i in range(nv))
 borders=[k for k,v in edges.items() if len(v)==1]
 flipped=[k for k,v in edges.items() if len(v)==2 and v[0]==v[1]]
 many=[k for k,v in edges.items() if len(v)>2]
 if verbose:
  print(len(P),len(F),len(comps),sorted(comps.values(),reverse=True),len(borders),'borders',len(flipped),'flips',len(many),'nonmanifold')
  main=comps.most_common()[0][0]
  for tag,q in [('open',borders),('flips',flipped),('forks',many)]:
   v=[a for a,b in q if root(a)==main]
   print(tag,len(v),(P[v[:12]]*1000).round().astype(int))
 return len(comps)
if __name__=='__main__':
 for n in ['','-far']:
  g,b=read('out/cv-rob-3'+n+'.glb');count(*geo(g,b),True)
