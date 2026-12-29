from mathutils.bvhtree import BVHTree
def test(mesh,bm,shells):
    bm.faces.index_update()
    bm.verts.index_update()
    bm.faces.ensure_lookup_table()
    vv=[v.co for v in bm.verts]
    face_ids={f.index:i for i,chunk in enumerate(shells) for f in chunk}
    tree=BVHTree.FromPolygons(vv,[[v.index for v in f.verts] for f in bm.faces],all_triangles=True)
    overlap=Counter()
    for i,j in tree.overlap(tree):
        if i>=j or set(bm.faces[i].verts)&set(bm.faces[j].verts):continue
        pair=tuple(sorted((face_ids[i],face_ids[j])))
        overlap[pair]+=1
        if pair[0]==pair[1]:
            print('CROSS',mesh.name,pair,*(key(bm.faces[t].calc_center_median()) for t in (i,j)))
    for i,chunk in enumerate(shells):
        v=[v.co for f in chunk for v in f.verts]
        print('chunk',i,len(chunk),np.round(np.mean(v,axis=0),3))
    print('intersect',overlap)
    near=[]
    for f in bm.faces:
        a=f.calc_center_median()
        for sign in (-1,1):
            d=f.normal*sign
            p,n,j,length=tree.ray_cast(a+d*.00001,d,.004989)
            if j!=None and j!=f.index and n.dot(f.normal)>.98:
                near.append((key(a),key(p)))
    print('parallel within 5mm',mesh.name,len(near),near[:4])
    assert len(overlap)==0
