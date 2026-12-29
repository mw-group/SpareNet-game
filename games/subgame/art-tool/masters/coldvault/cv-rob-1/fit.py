def seating(last=False):
 # Apply local separation corrections for nearby co-oriented contact surfaces
 bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table();bm.verts.ensure_lookup_table()
 tags=['panel']*len(bm.faces) if last else [charts[i]['name'] for _,i,_ in F]
 sections=np.zeros(len(bm.verts),int)
 for v in bm.verts:
  if sections[v.index]:continue
  id=v.index+1;stack=[v];sections[v.index]=id
  while stack:
   here=stack.pop()
   for edge in here.link_edges:
    other=edge.other_vert(here)
    if not sections[other.index]:sections[other.index]=id;stack.append(other)
 sec=[sections[f.verts[0].index] for f in bm.faces]
 fixed={'coat','sleeve','skin','digit','thumb','yoke','face','leather','sole','tread'}
 initial=np.array([v.co[:] for v in bm.verts])
 edges=np.array([[v.index for v in e.verts] for e in bm.edges])
 a,b=np.concatenate((edges,edges[:,::-1])).T
 deg=np.bincount(a,minlength=len(initial))
 moving=[f for f in bm.faces if tags[f.index] not in fixed or tags[f.index] in ('coat','face','leather')]
 for it in range(19 if last else 18):
  bm.normal_update();tree=bvhtree.BVHTree.FromBMesh(bm)
  shift=np.zeros_like(initial);w=np.zeros(len(shift));tally=collections.Counter()
  for f in moving:
   n=f.normal.copy();cen=f.calc_center_median()
   for d in [n,-n]:
    loc,no,g,h=tree.ray_cast(cen+d*.000018,d,.00418 if last else .00462)
    if g is None or sec[g]==sec[f.index] or no.dot(n)<.905:continue
    if g==f.index:continue
    other=bm.faces[g]
    t1,t2=tags[f.index],tags[g]
    tally[t1+'-'+t2]+=1
    if t1 in fixed and t2 in fixed:continue
    k=0 if t1 in fixed else (1 if t2 in fixed else .49)
    delta=(.00428 if last else .00469)-h
    for face,factor in [(f,-k),(other,1-k)]:
     if factor:
      q=d*(delta*factor)
      for vert in face.verts:
       shift[vert.index]+=q;w[vert.index]+=1
  if not tally:break
  shift/=np.maximum(1,w[:,None])
  spread=np.zeros_like(shift)
  np.add.at(spread,a,shift[b])
  shift=.84*shift+.39*spread/np.maximum(1,deg[:,None])
  xyz=np.array([v.co[:] for v in bm.verts])
  diff=xyz+shift-initial
  diff/=np.maximum(1,np.linalg.norm(diff,axis=1,keepdims=True)/(.00445 if last else .00565))
  for v,pos in zip(bm.verts,initial+diff):v.co=pos
  if it in [0,17]:print('seating',it,sum(tally.values()),tally.most_common(12),flush=True)
 bm.normal_update();bm.to_mesh(me);bm.free();me.update()
seating()
def ground():
 lo=min(v.co.z for v in me.vertices);hi=max(v.co.z for v in me.vertices)
 for v in me.vertices:
  z=v.co.z
  v.co.z+=S(1.70,hi,z)*(1.78-hi)-lo*S(.05,lo,z)
 me.update()
