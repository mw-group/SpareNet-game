import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from collections import Counter
import form as f
from rigdata import *
def check(full=False):
    p=np.array(f.V)
    F=np.asarray(f.F)
    def overlap(P,rest=False):
        b=BVHTree.FromPolygons(P.tolist(),f.F,all_triangles=True)
        count=Counter()
        for i,j in b.overlap(b):
            if j<=i or any(x in f.F[i] for x in f.F[j]):continue
            count[f.grp[i],f.grp[j]]+=1
            if rest and count[f.grp[i],f.grp[j]]<4:print('X',f.grp[i],f.grp[j],f.F[i],f.F[j],np.round(P[F[i]].mean(axis=0)))
        print(count)
    overlap(p,True)
    ed=np.linalg.norm(p[F]-p[F[:,[1,2,0]]],axis=2)
    print('short',Counter(k for k,i in zip(f.grp,ed.min(1)) if i<7.99))
    if not full:return
    file=read(Path(__file__).parent / 'refs/friend.glb');j=file[0]
    names=[j['nodes'][k]['name'] for k in j['skins'][0]['joints']]
    w=np.array([[r.get(n,0.) for n in names] for r in f.W])
    for a in ['idle','down','help','walk','up']:
        t,b,m=motion(file,a)
        for d in ([3,9] if a=='walk' else [5] if a=='up' else [0]):
            pose=np.einsum('vb,bij,vj->vi',w,m[d],np.c_[xyz(p)*np.array([1,-1,-1]),np.ones(len(p))*1000])
            print(a, d)
            overlap(xyz(pose))

def offset_hits(faces):
    # Probe for surfaces hidden by a second, similarly oriented face.
    from mathutils import Vector
    b=BVHTree.FromPolygons(f.V,faces,all_triangles=True)
    p=np.asarray(f.V)
    conflict=Counter()
    for k,tri in enumerate(faces):
        a=p[list(tri)]
        n=Vector(np.cross(a[1]-a[0],a[2]-a[0])).normalized()
        for d in (1,-1):
            for start in np.vstack([a.mean(0),a*.82+a.mean(0)*.18]):
                _,normal,i,dist=b.ray_cast(Vector(start)+n*.004*d,n*d,3.996)
                if i is not None and n.dot(normal)>.5 and not set(tri)&set(faces[i]):
                    conflict[f.grp[k],f.grp[i]]+=1
    print('Close surfaces',conflict)
    return conflict
def handle(path):
    file=read(path('refs/friend.glb'))
    p=np.array(f.V[-48:]);P=np.c_[xyz(p)*np.array([1,-1,-1]),np.ones(len(p))*1000]
    m=np.concatenate([motion(file,a)[2] for a in ['idle','walk','help','fall','up','down']])
    a,b=m[:,11]@P.T,m[:,12]@P.T
    htri=[tuple(j-len(f.V)+48 for j in tri) for k,tri in enumerate(f.F) if f.grp[k]=='loop']
    hnd=np.array([k for k,key in enumerate(f.grp) if key=='handR'])
    hp=xyz((m[:,11]@np.c_[xyz(np.array(f.V))*np.array([1,-1,-1]),np.ones(len(f.V))*1000].T).transpose(0,2,1))
    used=list(range(len(m)))
    hands=[BVHTree.FromPolygons(v.tolist(),np.array(f.F)[hnd].tolist(),all_triangles=True) for v in hp[used]]
    v=np.array([w.get('handR',0.) for w in f.W[-48:]])
    q=xyz((a*v+b*(1-v)).transpose(0,2,1))
    flaws=hand=0
    for h,v0 in zip(hands,q[used]):
        tree=BVHTree.FromPolygons(v0.tolist(),htri,all_triangles=True)
        flaws+=sum(1 for i,j in tree.overlap(tree) if i<j and not set(htri[i])&set(htri[j]))
        hand+=len(tree.overlap(h))
    print('Handle for %d sampled poses: %d self, %d hand intersections'%(len(m),flaws,hand))
