# Spot co-oriented near neighbours across separate components, in the rest pose
B=bmesh.new();B.from_mesh(me);B.faces.ensure_lookup_table()
parent=list(range(len(B.verts)))
def root(i):
 while i!=parent[i]:
  parent[i]=parent[parent[i]];i=parent[i]
 return i
for e in B.edges:
 u,v=e.verts;parent[root(u.index)]=root(v.index)
tree=bvhtree.BVHTree.FromBMesh(B)
close=collections.Counter()
pieces=collections.Counter()
for f in B.faces:
 ci=root(f.verts[0].index)
 pieces[ci]+=len(f.verts)-2
 n=f.normal
 for d in [n,-n]:
  _,no,g,h=tree.ray_cast(f.calc_center_median()+d*.00001,d,.00399)
  if g is not None and no.dot(n)>.93 and root(B.faces[g].verts[0].index)!=ci:
   close[f.material_index]+=1
   if sum(close.values())<15:print('contact',tuple(round(x*1000,1) for x in f.calc_center_median()),h*1000,no.dot(n))
   break
print('near parallel face samples by material',close,'smallest components',sorted(pieces.values())[:25])
B.free()
