"""Fit each cut of the original painting to cloth, plaster or rope.
Constrain the two principal texture scales on every finished triangle.
"""
import numpy as np

def relax(ob,form):
    m=ob.data
    pos=np.array([v.co[:] for v in m.vertices])
    uv=m.uv_layers.active.data
    tris=np.array([p.vertices[:] for p in m.polygons])
    groups=[[] for _ in form.faces]
    owners=[set() for _ in pos]
    for i,(verts,_) in enumerate(form.faces):
        for v in verts:owners[v].add(i)
    for j,(u,v,w) in enumerate(tris):
        idx,=owners[u]&owners[v]&owners[w]
        groups[idx].append(j)
    def solve(ids,maps,faces):
        tri=tris[faces]
        lookup={v:i for i,v in enumerate(ids)}
        ref=np.array([[lookup[j] for j in row] for row in tri])
        world=pos[tri]
        tang=world[:,1:]-world[:,:1]
        def good(coords):
            q=coords[ref]
            delta=q[:,1:]-q[:,:1]
            if np.any(np.abs(np.linalg.det(delta))<.001):return False
            B=np.linalg.solve(delta,tang)
            S=B@B.transpose(0,2,1)
            # trace / sqrt(det) equals the ratio plus its reciprocal
            return np.all(np.trace(S,axis1=1,axis2=2)**2<=4.665*np.linalg.det(S))
        maps=np.array(maps,dtype=float)
        if good(maps):return
        center=maps.mean(0)
        p=pos[ids]
        p=p-p.mean(0)
        # Rigid UV basis in the best fitting tangent plane. Use the original grain as guide.
        q=maps-center
        u,s,vt=np.linalg.svd(p.T@q,full_matrices=False)
        flat=p@u@vt
        plane=flat*(np.sum(s)/np.sum(flat*flat))
        if not good(plane):
            if len(faces)>1:
                for face,polygon,sub in zip(faces,tri,ref):solve(list(polygon),maps[sub],[face])
                return
            raise ValueError('Singular basis')
        lo,hi=0.,1.
        for _ in range(12):
            alpha=(hi+lo)*.5
            if good(plane+(q-plane)*alpha):lo=alpha
            else:hi=alpha
        result=plane+(q-plane)*lo
        # A crop can shrink or shift, but can never sample a neighbouring painting.
        low=maps.min(0);high=maps.max(0)
        scale=min(1.,np.min((high-low)/np.maximum(1.e-7,np.ptp(result,axis=0))))
        result*=scale
        result+=np.clip(center,low-result.min(0),high-result.max(0))
        assert good(result)
        for j,row in zip(faces,ref):
            for k,i in zip(m.polygons[j].loop_indices,row):
                x,y=result[i]
                uv[k].uv=x/1024,1-y/1024
    handled=set()
    for key,seq in form.panels.items():
        if len(seq)<2:continue
        sel=[i for j in seq for i in groups[j]]
        coords={k:r for j in seq for k,r in zip(*form.faces[j])}
        ids=list(coords)
        p=pos[ids]
        q=np.array(list(coords.values()),dtype=float)
        rows=np.array([[ids.index(k) for k in tri] for tri in tris[sel]])
        ref=p[rows]
        T=ref[:,1:]-ref[:,:1]
        D=np.linalg.cholesky(T@T.transpose(0,2,1))
        # Alternately remove local skew and stitch the shared edges. In a curved
        # pleat the width may vary freely but the painted fold must stay intact.
        for repeat in range(96):
            Q=q[rows]
            J=np.linalg.solve(D,Q[:,1:]-Q[:,:1])
            U,S,V=np.linalg.svd(J)
            r=S[:,0]/S[:,1]
            if r.max()<1.482: break
            mid=np.sqrt(S.prod(axis=1))
            s=np.stack([mid*1.18,mid/1.18],axis=1)
            s=np.where((r>1.406)[:,None],s,S)
            A=D@((U*s[:,None,:])@V)
            anchor=Q.mean(axis=1)-A.sum(axis=1)/3
            pred=np.concatenate((anchor[:,None,:],A+anchor[:,None,:]),axis=1)
            out=np.zeros_like(q)
            np.add.at(out,rows,pred)
            q=out/np.bincount(rows.ravel())[:,None]
        if r.max()>1.49: continue
        orig=np.array(list(coords.values()))
        low=orig.min(0);high=orig.max(0)
        y=orig[0][1]
        low[1],high[1]=next((lo,hi) for lo,hi in [(627,687),(947,1011),(344,398),(274,326)] if lo<=y<=hi)
        q-=q.mean(0)
        scale=min(1.,np.min((high-low)/np.maximum(1.e-7,np.ptp(q,axis=0))))
        q*=scale
        q+=np.clip(orig.mean(0),low-q.min(0),high-q.max(0))
        for j,row in zip(sel,rows):
            for k,i in zip(m.polygons[j].loop_indices,row):
                x,y=q[i]
                uv[k].uv=x/1024,1-y/1024
        handled.update(seq)
    for j,((ids,maps),faces) in enumerate(zip(form.faces,groups)):
        if j not in handled:solve(ids,maps,faces)
