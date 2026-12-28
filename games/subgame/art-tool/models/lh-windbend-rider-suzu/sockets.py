# Fit the open ends of the hardware to their mounting surfaces.
def sockets():
 for a,b in [('pegR','swingR'),('pegL','swingL'),('swingR','tank'),('swingL','tank'),('plate','tail'),('barR','nose'),('barL','nose'),('mirrorR','barR'),('mirrorL','barL'),('pipe','tank'),('forkR','nose'),('forkL','nose')]:
  inside=1 if a.startswith('fork') else 0
  tree=BVHTree.FromPolygons(P,[r for n,r,u in F if n==b],all_triangles=True)
  table={}
  for n,r,u in F:
   if n!=a:continue
   for i,(x,y) in zip(r,u):
    link=table.setdefault(round(x%1,5),{})
    link[y]=i
  for link in table.values():
   i,k=sorted(link,reverse=bool(inside))[:2]
   root,outer=link[i],link[k]
   d=Vector(P[outer]-P[root])
   hit,_,_,dist=tree.ray_cast(Vector(P[outer]),-d.normalized(),d.length+2.)
   if hit and dist>11:
    P[root]=np.array(hit-d.normalized()*1.3)
sockets()
V=np.array(P)
