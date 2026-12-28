tree=BVHTree.FromPolygons(verts.tolist(),faces.tolist(),all_triangles=True)
near=[]
for p in np.unique(faces):
    for pos,n,f,d in tree.find_nearest_range(verts[p],4):
        if p in F[f]:continue
        near.append((float(d),int(p),CH[f],F[f],round(Vector(normals[p]).dot(n),2)))
assert not near, near[:10]
print('Rest mesh passed intersection and proximity checks')
