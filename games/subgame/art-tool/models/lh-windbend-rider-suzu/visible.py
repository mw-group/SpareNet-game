def exposure():
 dirs=[Vector((cos(q*2.4)*np.sqrt(1-z*z),sin(q*2.4)*np.sqrt(1-z*z),z)) for q,z in enumerate(np.linspace(-.997,.997,243))]
 for tag in ['frame','fork','rider']:
  def family(f):
   bone=next(iter(W[f[1][0]]));return bone if bone in ('frame','fork') else 'rider'
  fs=[f for f in F if family(f)==tag]
  tree=BVHTree.FromPolygons(P,[r for n,r,u in fs],all_triangles=True)
  occluded=defaultdict(list)
  def covered(tri):
   a,b,c=map(Vector,tri)
   normal=(b-a).cross(c-a).normalized()
   for p in [(a+b+c)/3,a*.94+(b+c)*.03,b*.94+(a+c)*.03,c*.94+(a+b)*.03]:
    if any(normal.dot(d)>.01 and tree.ray_cast(p+normal*.02,d,5000)[0] is None for d in dirs):return False
   return True
  for i,(n,r,u) in enumerate(fs):
   tri=V[list(r)]
   if covered(tri):occluded[n].append((i,np.round(tri.mean(0)).astype(int).tolist()))
  print('occluded',tag,dict(occluded))
exposure()
