def audit(vs=V):
 tri=vs[[f[1] for f in F]]
 norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
 areas=np.linalg.norm(norm,axis=1)
 norm/=np.maximum(areas[:,None],.0001)
 edges=np.linalg.norm(tri-np.roll(tri,1,axis=1),axis=2)
 close=Counter()
 print('edge min',edges.min(),'tri least',areas.min()*.5,'below8',Counter(F[i][0] for i in np.where(edges.min(axis=1)<7.99)[0]))
 tree=BVHTree.FromPolygons(vs,[r for n,r,u in F],all_triangles=True)
 near=defaultdict(list);clash=defaultdict(list)
 for i,j in tree.overlap(tree):
  if i>=j or set(F[i][1])&set(F[j][1]):continue
  f,g=F[i][0],F[j][0]
  if 'L'==f[-1] or 'L'==g[-1]:continue
  mid=(tri[i].mean(0)+tri[j].mean(0))*.5
  if mid[0]<0 and not "lock" in f+g:continue
  clash[f,g].append(mid)
 for i,a in enumerate(tri.mean(axis=1)):
  for location,normal,j,distance in tree.find_nearest_range(a,4):
   if set(F[i][1])&set(F[j][1]) or norm[i]@norm[j]<.65:continue
   near[F[i][0],F[j][0]].append((i,j,tuple(np.rint(a).astype(int).tolist())))
 for k,v in sorted(clash.items()):
  print(k,len(v),np.round(np.min(v,0)).astype(int),np.round(np.max(v,0)).astype(int))
 print('same facing near',dict(near))
 for triid in np.where(edges.min(axis=1)<7.99)[0][:15]:
  print(F[triid][0],np.round(tri[triid]).astype(int).tolist())
audit()
