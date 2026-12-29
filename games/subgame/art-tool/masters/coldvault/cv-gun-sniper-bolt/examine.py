from mathutils.bvhtree import BVHTree
from mathutils import Vector
from itertools import combinations
import numpy as np
def examine(obs):
 vs=[[v.co*1000 for v in ob.data.vertices] for ob in obs]
 fs=[[list(f.vertices) for f in ob.data.polygons] for ob in obs]
 trees=[BVHTree.FromPolygons(v,f,all_triangles=True) for v,f in zip(vs,fs)]
 for k,T in enumerate(trees):
  col=[(a,b) for a,b in T.overlap(T) if a<b and not set(fs[k][a])&set(fs[k][b])]
  if col: print('SELF',obs[k].name,len(col),[(np.array([vs[k][j] for j in fs[k][a]]).mean(0).round(),np.array([vs[k][j] for j in fs[k][b]]).mean(0).round()) for a,b in col[:3]])
  for j in range(k):
   overlap=T.overlap(trees[j])
   if overlap:print('TOUCH',obs[j].name,obs[k].name,len(overlap))
def closefaces(obs):
 # Opposing mating faces accepted, small gaps between nearly parallel
 # faces visible from the same side are not
 v=[];key=[];centers=[]
 for ob in obs:
  for f in ob.data.polygons:
   centers.append(f.center*1000)
   v.append(f.normal)
   key.append(ob.name)
 from mathutils.kdtree import KDTree
 t=KDTree(len(centers))
 for i,c in enumerate(centers):t.insert(c,i)
 t.balance()
 for i,c in enumerate(centers):
  for loc,j,d in t.find_range(c,1):
   if j<i and v[i].dot(v[j])>.9:print('CLOSE',key[i],key[j],c,loc)
def gaps(obs):
 vs=[[v.co*1000 for v in ob.data.vertices] for ob in obs]
 fs=[[list(f.vertices) for f in ob.data.polygons] for ob in obs]
 trees=[BVHTree.FromPolygons(v,f,all_triangles=True) for v,f in zip(vs,fs)]
 for k,T in enumerate(trees):
  near=[]
  for j,V in enumerate(vs):
   if k==j:continue
   d=min(T.find_nearest(v)[3] for v in V)
   near.append((round(d,2),obs[j].name))
  print('near',obs[k].name,sorted(near)[:2])
