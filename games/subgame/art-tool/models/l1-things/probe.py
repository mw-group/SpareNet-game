from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
def probe(name,me):
 pts=[x.co.copy() for x in me.vertices]
 tris=[tuple(f.vertices) for f in me.loop_triangles]
 g=list(range(len(pts)))
 for t in tris:
  s=set(g[v] for v in t);v=min(s)
  g=[v if x in s else x for x in g]
 tree=BVHTree.FromPolygons(pts,tris,all_triangles=True)
 issues=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(tris[i])&set(tris[j])]
 it=Counter(tuple(sorted((g[tris[i][0]],g[tris[j][0]]))) for i,j in issues)
 same=[(i,j) for i,j in issues if g[tris[i][0]]==g[tris[j][0]]]
 print(name,sorted(set(g)),it)
 if same:
  def middle(i):return tuple(round(x,3) for x in sum((pts[p] for p in tris[i]),Vector())/3)
  print('self',len(same),[(middle(i),middle(j)) for i,j in same[:6]])
def closefaces(name,me):
 from mathutils.geometry import closest_point_on_tri
 pts=[x.co.copy() for x in me.vertices];tri=[tuple(f.vertices) for f in me.loop_triangles]
 t=BVHTree.FromPolygons(pts,tri,all_triangles=True,epsilon=.008)
 norms=[f.normal.copy() for f in me.loop_triangles]
 cnt=0;cent=[];pairs=[]
 for i,j in t.overlap(t):
  if i==j or norms[i].dot(norms[j])<.88 or set(tri[i])&set(tri[j]):continue
  pa,pb=[[pts[v] for v in tri[k]] for k in (i,j)]
  p=sum(pa,Vector())/3
  q=closest_point_on_tri(p,*pb)
  if (p-q).length<.008:
   cnt+=1;cent.append(tuple(round(v,3) for v in p));pairs.append((i,j))
 if cnt:print('NEAR',name,cnt,cent[:20],pairs[:8])
def hidden(name,me):
 from math import cos,sin
 pts=[x.co.copy() for x in me.vertices]
 tri=[tuple(f.vertices) for f in me.loop_triangles]
 tree=BVHTree.FromPolygons(pts,tri,all_triangles=True)
 directions=[]
 for i in range(128):
  t=2.39996323*i;z=(i+.5)/64-1;r=(1-z*z)**.5
  directions.append(Vector((r*cos(t),r*sin(t),z)))
 hidden=[]
 for i,t in enumerate(tri):
  n=me.loop_triangles[i].normal
  p=sum((pts[v] for v in t),Vector())/3
  def sees(x):
   for d in [n]+directions:
    if d.dot(n)>.022 and tree.ray_cast(x+d*.0001,d)[0] is None:return True
   return False
  if sees(p):continue
  if any(sees(pts[v]*.978+.022*p) for v in t):continue
  hidden.append(i)
 print(name,'occluded',len(hidden),[(i,tuple(round(a,3) for a in sum((pts[v] for v in tri[i]),Vector())/3)) for i in hidden[:20]])
