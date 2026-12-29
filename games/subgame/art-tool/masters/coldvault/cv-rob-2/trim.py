# Keep the parts visible from any angle across a set of divergent poses.
def hidden():
 prop=ob.data
 tris=getarr(prop.loop_triangles,'vertices',3,np.int32).tolist()
 fids=getarr(prop.loop_triangles,"polygon_index",1,np.int32)
 probe=[Vector((sin(j*2.4)*sqrt(1-k*k),cos(j*2.4)*sqrt(1-k*k),k)) for j,k in enumerate(np.linspace(-.992,.992,58))]
 test=set(range(len(prop.polygons)))
 for name in [None,'crouch-f','glad','work','ladder','out-back','run-f']:
  if name:pose(name,.33)
  mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
  tree=BVHTree.FromPolygons(getarr(mesh.vertices,'co',3).tolist(),tris,all_triangles=True)
  points=getarr(mesh.vertices,'co',3)[tris]
  centers=points.mean(1)
  normals=unit(np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0]))
  def inside(j):
   no=Vector(normals[j]);pt=Vector(centers[j])+no*.00027
   for d in [no]+probe:
    if d.dot(no)<.04:continue
    if tree.ray_cast(pt,d,.24)[3]==None:return False
   return True
  for j,idx in enumerate(fids):
   if idx in test and not inside(j):test.remove(idx)
  stamp(name,len(test),'enclosed')
 rig.data.pose_position='REST'
 bpy.context.view_layer.update()
 bm=bmesh.new();bm.from_mesh(prop)
 bm.faces.ensure_lookup_table()
 faces=set(bm.faces[i] for i in test)
 # retain a guard loop at occlusion boundaries
 main={'vest','yoke','seat','wrap','sole','trouser','boot','arm','digit','thumb','palm','face','hair','belt'}
 cid=bm.faces.layers.int.get('tailor')
 remove=[]
 for f in faces:
  nbr=[other for e in f.edges for other in e.link_faces if other!=f]
  nseen=sum(k not in faces for k in nbr)
  key=C[f[cid]][0]
  if key in {"hair","gstrap","face","pocket","flap","pouch","snap"}:continue
  if nseen==0 or (nseen<2 and key not in main):remove.append(f)
 stamp('culled',len(remove))
 bmesh.ops.delete(bm,geom=remove,context='FACES')
 bm.to_mesh(prop);bm.free();prop.update()
fullbase=ob.data.copy()
hidden()
