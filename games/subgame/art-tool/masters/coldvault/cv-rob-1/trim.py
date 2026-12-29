# discard textile hidden behind the panels and inaccessible interior faces after baking
bm=bmesh.new();bm.from_mesh(me)
bm.faces.ensure_lookup_table()
tree=bvhtree.BVHTree.FromBMesh(bm)
def name(face):return charts[F[face.index][1]]['name']
def buried(f):
 x,y,z=f.calc_center_median()*1000
 k=name(f)
 if k=='coat':
  if abs(x)<89 and abs(y)>73 and 1157<z<1362:return True
  if abs(x)<54 and 1033<z<1118 and y<-80:return True
 if k not in ('lock','hair','plate','cuff','skin','web','canvas','leather','scarf','waist','collar','welt','belt','tie','face','metal','horn'):return False
 n=f.normal;c=f.calc_center_median()
 if k in ('plate','face','scarf','leather','skin','collar'):return False
 if k=='hair' and z<1595:return False
 if n.length<.85:return False
 u=n.orthogonal().normalized();v=n.cross(u)
 for d in [n,n+u*3,n-u*3,n+v*3,n-v*3,n+u*2+v*2,n-u*2-v*2,n-u*2+v*2,n+u*2-v*2]:
  loc,h,g,dist=tree.ray_cast(c+.0001*d,d,.049)
  if g==None or g==f.index:return False
  if F[g][1]==F[f.index][1]:return False
  if k in ('lock','hair') and name(bm.faces[g]) not in ('lock','hair','ear'):return False
  if k in ('metal','canvas','web') and name(bm.faces[g]) not in ('metal','canvas','web','plate'):return False
 for vert in f.verts:
  g=tree.ray_cast(vert.co.lerp(c,.2)+.0002*n,n,.046)[2]
  if g==None or g==f.index:return False
 return True
hidden=[f for f in bm.faces if buried(f)]
print('trim',len(hidden),collections.Counter(name(f) for f in hidden),flush=True)
# Maintain intact strips. Do not leave islands of one or two faces.
remove=set(hidden)
for f in hidden:
 for v in f.verts:
  if not v.is_boundary and sum(1 for face in v.link_faces if face not in remove)==1:remove.discard(f)
bmesh.ops.delete(bm,geom=list(remove),context='FACES')
bm.to_mesh(me);bm.free();me.update()
bm=bmesh.new();bm.from_mesh(me)
bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
bm.to_mesh(me);bm.free();me.update()
