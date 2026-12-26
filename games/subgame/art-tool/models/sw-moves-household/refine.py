"""Subdivide intervals when interpolation of the scaled joint chain would
move a planted caster. The new keys preserve linear game travel in world space.
"""
import numpy as np
from ledger import matrices,feetlist
from mathutils import Matrix
def lock(name,t,v,plants,bones):
    names=list(bones)
    ix={n:i for i,n in enumerate(names)}
    parents=[ix[bones[n][0]] if bones[n][0] else None for n in names]
    cs=[ix[n+'c'] for n in feetlist]
    bs=[ix[n+'b'] for n in feetlist]
    scale=1
    paths=('translation','rotation','scale')
    arrays=[np.array([v[n,k] for n in names]).transpose(1,0,2).copy() for k in paths]
    def world(arr):
        m=matrices(*arr)
        for i,j in enumerate(parents):
            if j is not None:m[:,i]=m[:,j]@m[:,i]
        return m
    keep=np.array([[k in pl for k in feetlist] for pl in plants])
    if name=='collapse':keep[t>61]=False
    for rep in range(6):
        mid=[(ar[1:]+ar[:-1])*.5 for ar in arrays]
        mid[1]/=np.linalg.norm(mid[1],axis=-1,keepdims=True)
        actual=world(mid);ends=world(arrays)[:,cs]
        goal=(ends[1:]+ends[:-1])*.5
        fixed=keep[1:]&keep[:-1]
        diff=np.linalg.norm((actual[:,cs]-goal)[:,:,:3,3],axis=-1)
        delta=(np.linalg.norm((actual[:,cs]-goal)[:,:,:3,:3],axis=(-1,-2))*.43+diff)
        need=np.any((delta>.0038)&fixed,axis=1)
        if not need.any():break
        for j,(b,c) in enumerate(zip(bs,cs)):
            q=need&fixed[:,j]
            if not q.any():continue
            local=np.linalg.inv(actual[q,b])@goal[q,j]
            mid[0][q,c]=local[:,:3,3]
            mid[2][q,c]=np.linalg.norm(local[:,:3,:3],axis=1)
            for i,R in zip(np.where(q)[0],local):
                r=Matrix(R[:3,:3]).to_quaternion()
                quat=np.array([r.x,r.y,r.z,r.w])
                mid[1][i,c]=quat if quat@mid[1][i,c]>=0 else -quat
        m=(t[:-1]+t[1:])*.5
        order=np.argsort(np.concatenate((t,m[need])))
        t=np.concatenate((t,m[need]))[order]
        keep=np.concatenate((keep,fixed[need]))[order]
        arrays=[np.concatenate((ar,x[need]))[order] for ar,x in zip(arrays,mid)]
    return t,{(n,k):ar[:,i] for i,n in enumerate(names) for k,ar in zip(paths,arrays)},[[n for n,q in zip(feetlist,row) if q] for row in keep]
