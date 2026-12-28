def report_intersection():
 tree2=BVHTree.FromPolygons(V,[f[1] for f in F],all_triangles=True)
 co=collections.Counter()
 for i,j in tree2.overlap(tree2):
  if i<j and not set(F[i][1]).intersection(F[j][1]):
   co[(F[i][0],F[j][0])]+=1
   if 'details' in args and 'L' not in F[i][0]:print(i,j,F[i][0],np.round(P[list(F[i][1])].mean(0),3),np.round(P[list(F[j][1])].mean(0),3))
 print('crossings',co)
 co=collections.Counter()
 for f in F:
  r=P[list(f[1])]
  e=np.linalg.norm(r-np.roll(r,1,axis=0),axis=1)
  if e.min()<.008:co[f[0]]+=1
 print('short',co)
report_intersection()
if 'geo' in args:
 for k in ['legR','armR','handR','suit']:
  print('geo',k)
  idx=collections.defaultdict(dict)
  for n,i,uv,tag,l in F:
   if n==k:
    for a,b in zip(i,uv):
     idx[round(b[1],4)][round(b[0],3)]=(a,*np.rint(P[a]*1000).astype(int).tolist())
  for key,rv in idx.items():print(key,*[rv[uv] for uv in sorted(rv)][:8])
def topology():
 from collections import Counter
 e=Counter(tuple(sorted([a,b])) for f in F for a,b in zip(f[1],f[1][1:]+f[1][:1]))
 print('Edge incidence',Counter(e.values()))
 for a,b in e:
  if e[a,b]>2:print('abnormal',a,b)
topology()
def clearance():
 # Disjoint triangles. Check vertex/face and edge/edge minima within padded bounds.
 t=P[np.array([f[1] for f in F])]
 low,high=t.min(1),t.max(1)
 co=collections.Counter()
 for i in range(len(t)):
  j=np.where(((low[i+1:]<high[i]+.004)&(high[i+1:]>low[i]-.004)).all(1))[0]+i+1
  for k in j[FN[j]@FN[i]>.7]:
   if set(F[i][1]).intersection(F[k][1]):continue
   a,b=[list(map(Vector,t[l])) for l in (i,k)]
   dist=min((p-mathutils.geometry.closest_point_on_tri(p,*other)).length for x,other in [(a,b),(b,a)] for p in x)
   for m in range(3):
    for n in range(3):
     p,q,r,s=a[m-1],a[m],b[n-1],b[n]
     pair=mathutils.geometry.intersect_line_line(p,q,r,s)
     if not pair:continue
     c,d=pair
     if (c-p).dot(c-q)<=0 and (d-r).dot(d-s)<=0:dist=min(dist,(c-d).length)
   if dist<.004:
    co[(F[i][0],F[k][0])]+=1
    print('near',i,k,round(dist,6),F[i][0],F[k][0],a,b)
 print('close',co)
clearance()
