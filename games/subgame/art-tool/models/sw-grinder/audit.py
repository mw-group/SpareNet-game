from mathutils import Vector
from collections import Counter,defaultdict
import numpy as np
from mathutils.bvhtree import BVHTree
from movement import *
from publish import deform
def scan(models):
 body,mk,st,bl,box=models
 def bt(v,m):return BVHTree.FromPolygons(v.tolist(),m.F,all_triangles=True)
 stone=bt(np.array(st.V),st);basket=bt(np.array(bl.V),bl)
 def group(t):
  if t.startswith(('thumb','hand','enddigit','endthumb','digit')):return 'L' if 'L' in t else 'R'
  return t
 def spans(h):
  return {k:(min(v),max(v),len(v)) for k,v in h.items() if len(v)>0}
 def pen(m,P,Q,i,j):
  return np.min(P[np.array(m.F)[[j]]][:,:,2])
 for name,N in lengths.items():
  hits=defaultdict(set);ink=defaultdict(set);selfhit=defaultdict(set)
  for t in range(0,N+1):
   V,K,S,D,H=deform(models,motion(name,t)[0])
   bod=bt(V,body);knife=bt(K,mk)
   for i,j in bod.overlap(stone):hits[group(body.tags[i])+' stone'].add(t)
   for i,j in bod.overlap(knife):
    hits[group(body.tags[i])+' steel'].add(t)
   for i,j in bod.overlap(basket):
    hits[group(body.tags[i])+' basket'].add(t)
   if knife.overlap(stone):ink['edge'].add(t)
   if name=='gives' and 15<=t<=67:
    for i,j in bod.overlap(bt(H,box)):hits[group(body.tags[i])+' box'].add(t)
   for i,j in bod.overlap(bod):
    if i>j or set(body.F[i])&set(body.F[j]):continue
    a,b=group(body.tags[i]),group(body.tags[j])
    selfhit[a+' '+b].add(t)
   if t in {'stay':[0,20,150],'stay2':[0,22],'flinch':[12],'gives':[16,36],'talk2':[64]}.get(name,[]):
    print(name,t,'steel center',K[16:20].mean(0).round(), 'edge gaps',np.round(K[12::4,2]-np.array([bed(p[1]) for p in K[12::4]]),1))
    for tag in ['handL','digitL0','digitL1','digitL2','digitL3','thumbL']:
     w=V[list(set(q for f,n in zip(body.F,body.tags) if n==tag for q in f))]
     print(tag,w.min(0).round().astype(int),w.max(0).round().astype(int),end=' ')
    print()
  print(name,'contact',spans(hits),spans(ink),'cross',spans(selfhit))
def report(models):
 total=0;shells=0
 for m in models:
  adj=defaultdict(set)
  for f in m.F:
   for j in f:adj[j].update(set(f)-{j})
  allp=set(adj)
  parts=[]
  while allp:
   p=[allp.pop()]
   for x in p:
    for q in adj[x]:
     if q in allp:allp.remove(q);p.append(q)
   parts.append(len(p))
  print('parts',m.name,parts)
  shells+=len(parts);total+=len(m.F)
  for space in ['pose','bind']:
   coordinates=m.bind[:,:3] if space=='bind' else np.array(m.V)
   norms=np.array(m.normal if space=='bind' else m.N)
   t=BVHTree.FromPolygons((coordinates*[1,-1,1]).tolist(),m.actual.tolist(),all_triangles=True)
   details=[]
   for i,v in enumerate(coordinates):
    for q,n,k,d in t.find_nearest_range(v*[1,-1,1],5.999):
     if d<6 and i not in m.F[k] and not adj[i].intersection(m.F[k]) and n.dot(Vector(norms[i]*[1,-1,1]))>.64:
      details.append((i,m.tags[k],round(d,2)))
   if details:print('close',space,m.name,len(details),details[:15])
  print('short edges',m.name,len([1 for i in adj for j in adj[i] if i<j and norm(m.V[i]-m.V[j])<11.999]))
 print('totals',total,shells)
