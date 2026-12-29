# generate geometry from existing atlas by conservative quadric collapse
levels=[]
for j,(ob,mat,w,n,bone,a) in enumerate(parts):
 t=ob.copy();t.data=ob.data.copy();C.collection.objects.link(t)
 m=t.modifiers.new('coarse','DECIMATE');m.decimate_type='COLLAPSE'
 m.ratio=dict(frame=.39,silver=.279,slide=.269,panel=.62,rear=.56,lever=.48,hammer=.56,oxide=.45).get(mat,.4)
 m.use_collapse_triangulate=True;app(t,m)
 mesh=t.data
 v,f,cn=data(t);uv=np.array([p.vector[:] for p in mesh.uv_layers[0].uv]).reshape(-1,3,2)
 b=bmesh.new();b.from_mesh(mesh)
 print(mat,len(f),sum(not e.is_manifold for e in b.edges));b.free()
 levels.append([v,f,cn,uv])
print('WORLD',sum(len(e[1]) for e in levels))
np.savez('tmp/world.npz',**{str(j)+k:val for j,t in enumerate(levels) for k,val in zip('vfnu',t)})
for ob in [o for o in C.collection.objects if o.name.endswith('.002')]:
 hits=crossing(ob)
 if hits:print('LOD fold',ob.name,len(hits))
py('normals.py')
