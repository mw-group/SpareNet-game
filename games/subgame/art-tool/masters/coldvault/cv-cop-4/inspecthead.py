from mathutils.bvhtree import BVHTree
import numpy as np
for name in ('low','far','high'):
    g=dict(np.load('tmp/'+name+'.npz'))
    t=g['ids'][g['tri']][g['mat']==1]
    v=g['vert']
    tree=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
    cross=np.array([i for i,j in tree.overlap(tree) if not set(t[i])&set(t[j])],int)
    cent=v[t[cross]].mean(1)
    print(name,'crossings',len(cross))
    if len(cross):print('sites',np.unique((cent[::2]/10).round().astype(int),axis=0)[:60])
