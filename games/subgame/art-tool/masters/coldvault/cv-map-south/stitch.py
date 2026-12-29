"""Collapse lighting samples that land within 3 cm of an existing patch endpoint.
Allow collapse only along the intersection of all adjacent face planes."""
import math
from collections import defaultdict
def clean(v,tr):
 def vec(a,b):return tuple(x-y for x,y in zip(a,b))
 def dot(a,b):return sum(x*y for x,y in zip(a,b))
 def normal(f):
  a,b,c=[v[k] for k in f]
  u,w=vec(b,a),vec(c,a)
  return (u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0])
 faces=defaultdict(set);pending=set();original=defaultdict(dict)
 for j,(ix,uv,m,t) in enumerate(tr):
  for k,w in zip(ix,uv):
   faces[k].add(j);original[k].setdefault(m,w)
  for a,b in zip(ix,ix[1:]+ix[:1]):
   d=math.dist(v[a],v[b])
   if d<.03-1.e-6:pending.add((d,min(a,b),max(a,b)))
 def can(a,b):
  du=vec(v[a],v[b])
  count=len(faces[a]&faces[b])
  if count==1:
   adj=set()
   for j in faces[a]:
    for k in tr[j][0]:
     if k!=a:adj.symmetric_difference_update([k])
   if len(adj)!=2:return False
   for k in adj:
    dv=vec(v[k],v[a])
    if dot(dv,du)**2<dot(dv,dv)*dot(du,du)*.99999:return False
  elif count!=2:return False
  for j in faces[a]:
   ix=tr[j][0]
   n=normal(ix)
   if abs(dot(n,du))>.00002*math.sqrt(dot(n,n)):return False
   if b in ix:continue
   n2=normal([b if k==a else k for k in ix])
   if dot(n,n2)<dot(n,n)*.02:return False
  return True
 for d,a,b in sorted(pending):
  if not can(a,b):
   if not can(b,a):continue
   a,b=b,a
  for j in list(faces[a]):
   ix,uv,m,t=tr[j]
   if b in ix:
    for k in ix:faces[k].discard(j)
    tr[j]=None
   else:
    w=ix.index(a)
    ix[w]=b
    if m in original[b] and math.dist(original[b][m],uv[w])<.01:uv[w]=original[b][m]
    faces[b].add(j)
  faces[a].clear()
 ids=sorted(k for k in faces if faces[k]);lookup={k:j for j,k in enumerate(ids)}
 return [v[k] for k in ids],[([lookup[k] for k in f[0]],*f[1:]) for f in tr if f]
