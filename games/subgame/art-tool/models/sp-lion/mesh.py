for o in list(sc.objects):
    if o!=rig:bpy.data.objects.remove(o,do_unlink=True)
for t in rig.animation_data.nla_tracks:t.mute=True
rig.animation_data.action=None
for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update()
P=np.array(P);F=np.array(F);T=np.array(T);G=np.array(G);C=np.array(C)
assert set(range(len(P)))==set(F.ravel())
bm=bmesh.new()
vs=[bm.verts.new(p*.001) for p in P]
ff=[bm.faces.new(tuple(vs[i] for i in f)) for f in F]
bm.verts.index_update()
bmesh.ops.recalc_face_normals(bm,faces=ff)
bm.normal_update()
assert bm.calc_volume(signed=True)>0 and all(e.is_manifold for e in bm.edges)
N=np.array([vtx.normal[:] for vtx in vs])
for k,f in enumerate(ff):
    a,b,c=[i.index for i in f.verts]
    if tuple([a,b]) not in list(zip(F[k],np.roll(F[k],-1))): F[k]=F[k,::-1];T[k]=T[k,::-1]
bm.free()
pack()
UV=np.array([atlas(c,t) for c,t in zip(C,T)])
print('Coverage',np.abs(np.linalg.det(UV[:,1:]-UV[:,:1])).sum()*.5)
assert T.max()<1.000001 and T.min()>-.000001
