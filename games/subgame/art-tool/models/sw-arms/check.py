"""Check the packed data, welding identical positions across the UV seams."""
from pose import read_glb
import numpy as np
from collections import defaultdict
from pathlib import Path
def examine(name):
    g,r,jpg=read_glb('out/'+name+'.glb')
    assert g['nodes']==[dict(name=name,mesh=0)] and g['meshes'][0]['name']==name
    pr=g['meshes'][0]['primitives'][0]
    assert len(g['meshes'])==len(g['meshes'][0]['primitives'])==len(g['images'])==len(g['materials'])==1
    assert pr['attributes']=={'POSITION':0,'NORMAL':1,'TEXCOORD_0':2}
    assert jpg==Path('tmp/ink.jpg').read_bytes() and jpg[:2]==b'\xff\xd8'
    V=r(0).astype(float);t=r(2).astype(float)*512
    assert np.allclose(np.linalg.norm(r(1),axis=1),1,atol=1e-4)
    assert np.isfinite(t).all() and t.min()>0 and t.max()<512
    p,ix=np.unique(V,axis=0,return_inverse=True)
    f=r(3).reshape(-1,3)
    print(name, len(f),'triangles',len(p),'welded',len(V),'packed vertices')
    assert len(f)<=700
    print('mm bounds',np.round(p.min(0)*1000,2),np.round(p.max(0)*1000,2))
    edges=defaultdict(list)
    for i,face in enumerate(ix[f]):
        for a,b in zip(face,np.roll(face,1)):
            edges[a,b].append(i)
    assert len(edges)==3*len(f) and all(len(face)==1 and (j,i) in edges for (i,j),face in edges.items())
    def groups(f):
        links=defaultdict(set)
        for j,face in enumerate(f):
            for i in face: links[i].add(j)
        parts=[]
        allF=set(range(len(f)))
        while allF:
            todo=[allF.pop()]
            out=[]
            while todo:
                a=todo.pop()
                out.append(a)
                for j in f[a]:
                    new=allF&links[j]
                    todo.extend(new)
                    allF-=new
            parts.append(out)
        return parts
    shells=groups(ix[f])
    print('shells',len(shells))
    for sh in shells:
        tri=V[f[sh]]
        vol=np.linalg.det(tri).sum()/6
        print('  triangles',len(sh),'volume',round(vol*1000000,2))
        assert vol>0
    ids=groups(f)
    print('islands',len(ids))
    # All pairs with intersecting UV bounding boxes. Separating axes of
    # the six triangle edges suffice to reject shared lines and points.
    lo=t[f].min(axis=1);hi=t[f].max(axis=1)
    a,b=np.where(np.triu(np.all((lo[:,None]<hi)&(hi[:,None]>lo),axis=-1),1))
    tri=t[f]
    U=tri[a];W=tri[b]
    e=np.concatenate([U-np.roll(U,1,axis=1),W-np.roll(W,1,axis=1)],axis=1)
    n=np.stack([e[:,:,1],-e[:,:,0]],axis=2)
    l=U@n.transpose(0,2,1);h=W@n.transpose(0,2,1)
    overlap=np.all((l.max(1)>h.min(1)+.0001)&(h.max(1)>l.min(1)+.0001),1)
    print('UV overlaps',int(overlap.sum()),list(zip(a[overlap],b[overlap]))[:10])
    assert not np.any(overlap)
    cover=np.abs(np.linalg.det(tri[:,1:]-tri[:,0:1])).sum()/2
    print('UV area',round(100*cover/512**2,2),'%')
    return [tri[part] for part in ids],len(f),len(shells)
def all_models():
    A,F,N=examine('sw-maul')
    B,G,M=examine('sw-pole')
    uv=A+B
    gap=np.inf
    for i,a in enumerate(uv):
        v=a.reshape(-1,2)
        for j,b in enumerate(uv):
            if i==j:continue
            p=b.reshape(-1,2)
            if np.any(v.min(0)-p.max(0)>gap) or np.any(p.min(0)-v.max(0)>gap):continue
            d=(np.roll(b,1,axis=1)-b).reshape(-1,2)
            w=v[:,None,:]-p
            z=np.clip((w*d).sum(-1)/(d*d).sum(-1),0,1)
            gap=min(gap,float(np.linalg.norm(w-z[:,:,None]*d,axis=-1).min()))
    print('UV min gap between islands',gap)
    assert gap>=8
    return F,N,G,M
if __name__=='__main__':all_models()
