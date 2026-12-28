import numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter
def report(v,F,detail=False):
    v=np.array(v)
    idx=np.array([q[1] for q in F])
    tree=BVHTree.FromPolygons(v.tolist(),idx.tolist(), all_triangles=True)
    pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(idx[i])&set(idx[j])]
    print('intersections',len(pairs),Counter((F[i][0],F[j][0]) for i,j in pairs))
    assert not pairs
    if detail:
        a,b,c=v[idx].transpose(1,0,2)
        ds=np.min([np.linalg.norm(i-j,axis=1) for i,j in [(a,b),(b,c),(c,a)]],axis=0)
        print('short edges',ds.min(),Counter(F[i][0] for i in np.where(ds<.008)[0]))
        u,v,w=np.array([q[2] for q in F]).transpose(1,0,2)
        areas=(v-u)[:,0]*(w-u)[:,1]-(v-u)[:,1]*(w-u)[:,0]
        print('UV',np.abs(areas).sum()/2097152,'positive',Counter(F[i][0] for i in np.where(areas>0)[0]))
        for i in np.where(ds<.008)[0]:print(F[i][0],idx[i],np.round([a[i],b[i],c[i]],4).tolist())
def anim(g,rig,pose):
    import bpy
    vp=np.array(g.V)
    pts=np.column_stack((vp,np.ones(len(vp))))
    bones=[rig.pose.bones[n] for n in ['cart','body','head','armL','armR']]
    wt=np.array([[w.get(i,0) for i in range(5)] for w in g.W])
    idx=np.array([q[1] for q in g.F])
    tests=0
    for act in bpy.data.actions:
        lo,hi=act.frame_range
        counter=Counter()
        for f in np.arange(int(lo),int(hi)+.01,.25):
            pose(act.name,f/24)
            matrices=np.array([b.matrix@b.bone.matrix_local.inverted() for b in bones])
            v=(wt@matrices.reshape(5,16)).reshape(-1,4,4)
            p=np.einsum('ijk,ik->ij',v,pts)[:,:3]
            tree=BVHTree.FromPolygons(p.tolist(),idx.tolist(),all_triangles=True)
            pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(idx[i])&set(idx[j])]
            if pairs:
                counter.update(set((g.F[i][0],g.F[j][0]) for i,j in pairs))
                if f in [1,8,17,26,35] or f!=int(f):
                    print(act.name,f,Counter((g.F[i][0],g.F[j][0]) for i,j in pairs))
                    for i,j in [q for q in pairs if g.F[q[0]][0] in ('arm','body') and g.F[q[1]][0] in ('ear','wool')][:1]:
                        print(g.F[i][0],idx[i],g.F[j][0],idx[j],vp[idx[i]].mean(0).round(3),vp[idx[j]].mean(0).round(3))
            tests+=1
        print(act.name,'frames overlap by part',counter)
        assert not counter
    print('Deformations checked', tests)
def gaps(g):
    faces=np.array([q[1] for q in g.F]);v=np.array(g.V)
    a,b,c=v[faces].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    n/=np.linalg.norm(n,axis=1,keepdims=True)
    tree=BVHTree.FromPolygons(v.tolist(),faces.tolist(),all_triangles=True)
    counts=Counter()
    for i,(f,normal) in enumerate(zip(faces,n)):
        for p in [v[f].mean(0),*v[f],*((v[f]+v[np.roll(f,1)])*.5)]:
            for pt,n2,j,d in tree.find_nearest_range(p,.004):
                if not set(f)&set(faces[j]) and n2.dot(normal)>.5:
                    counts[(g.F[i][0],g.F[j][0])]+=1
    print('Vertex and midpoint proximity warnings',counts)
    assert not counts
