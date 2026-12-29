"""Check the exported skin weights at every UV split and measure deformation at the throat."""
from verify import read,grab
from motion import matrices
import numpy as np
import json
from mathutils.bvhtree import BVHTree
def check(name):
    g,b=read('out/cv-cop-4'+name+'.glb')
    p=[];j=[];w=[];t=[];mat=[];offset=0
    for m,prim in enumerate(g['meshes'][0]['primitives']):
        a={k:grab(g,b,idx) for k,idx in prim['attributes'].items()}
        idx=grab(g,b,prim['indices']).reshape(-1,3)
        p.append(a['POSITION']);j.append(a['JOINTS_0']);w.append(a['WEIGHTS_0'])
        mat.append((a['TEXCOORD_0'][idx][:,:,1].mean(1)>.75) if name else np.full(len(idx),m,dtype=bool))
        t.append(idx+offset)
        offset+=len(p[-1])
    P=np.vstack(p);J=np.vstack(j);W=np.vstack(w);T=np.vstack(t)
    M=np.concatenate(mat)
    x,v,iv=np.unique(P,axis=0,return_index=True,return_inverse=True)
    assert np.array_equal(W[v][iv],W) and np.array_equal(J[v][iv],J)
    idx=iv[T];seam=np.intersect1d(idx[M],idx[~M])
    assert np.all(x[seam,1]>1.38)
    # Each edge along the shirt/head material boundary must have two incident triangles.
    e=np.sort(np.vstack([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]]),axis=1)
    neck=e[np.all(np.isin(e,seam),axis=1)]
    edges,c=np.unique(neck,axis=0,return_counts=True)
    assert np.all(c==2)
    print(name,'shared vertices at collar',len(seam))
    if name:return dict(seam=len(seam))
    t=idx[M];t=t[x[t,1].min(1)<1.553]
    v2,ti=np.unique(t,return_inverse=True)
    P=np.c_[x[v2],np.ones(len(v2),'f')]
    J=J[v[v2]];W=W[v[v2]]
    def area(q):
        tri=q[:,ti.reshape(-1,3)]
        return np.linalg.norm(np.cross(tri[:,:,1]-tri[:,:,0],tri[:,:,2]-tri[:,:,0]),axis=-1)
    base=area(P[None,:,:3]);limits={}
    count=0;crossings={}
    triangles=ti.reshape(-1,3).tolist()
    for act in g['animations']:
        skin=matrices(g,b,act)
        pos=np.zeros((len(skin),len(P),3),'f')
        for k in range(4):
            pos+=np.einsum('naij,aj,a->nai',skin[:,J[:,k]],P,W[:,k])
        ratio=area(pos)/base
        count+=len(pos)
        for frame,points in enumerate(pos):
            tree=BVHTree.FromPolygons(points.tolist(),triangles,all_triangles=True)
            pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and set(triangles[i]).isdisjoint(triangles[j])]
            if pairs:
                crossings.setdefault(act['name'],[]).append([frame,len(pairs)])
                if len(crossings[act['name']])==1:print('crossed',act['name'],frame,P[triangles[pairs[0][0]]].mean(0))
        limits[act['name']]=[float(ratio.min()),float(ratio.max())]
    smallest=min((a[0],k) for k,a in limits.items())
    print('minimum neck area ratio',smallest)
    print('crossings',sum(map(len,crossings.values())))
    return dict(seam=len(seam),smallest=smallest,triangles=len(t),frames=count,crossings=crossings)
json.dump(dict(master=check(''),far=check('-far')),open('tmp/neckcheck.json','w'))
