"""Verify the actual GLB rather than relying on source geometry counters."""
from collections import Counter
from inspectglb import read
from preserve import stream
import numpy as np
def connectivity(faces):
    links={}
    for i,j,k in faces.tolist():
        for a,b in [(i,j),(j,k),(k,i)]:
            links.setdefault(a,set()).add(b)
            links.setdefault(b,set()).add(a)
    groups=[]
    while links:
        root=next(iter(links))
        stack=[root];group=set()
        while stack:
            i=stack.pop()
            if i in group:continue
            group.add(i)
            stack.extend(links.pop(i)-group)
        groups.append(sorted(group))
    return groups
def surface():
    g,b=read('out/odila.glb')
    p,normal,uv,joints,weights,idx=[stream(g,b,i) for i in range(6)]
    uv=uv.astype(float)*1024
    idx=idx.reshape(-1,3)
    # Remove only UV splits. Bind and shading values must agree at each seam.
    unique,ix,re=np.unique(p,axis=0,return_index=True,return_inverse=True)
    re=re.flatten()
    for attribute in [normal,joints,weights]:assert np.allclose(attribute,attribute[ix][re],atol=2e-5)
    f=re[idx]
    groups=connectivity(f)
    print('Welded shells',list(map(len,groups)))
    assert len(groups)==2
    e=Counter((a,b) for i,j,k in f.tolist() for a,b in [(i,j),(j,k),(k,i)])
    assert all(e[i,j]==e[j,i]==1 for i,j in e)
    # One genus-zero character and one genus-two frame. Ensure that
    # both shells are wound outwards for backface-culling renderers.
    for ids,chi in zip(sorted(groups,key=len,reverse=True),[2,-2]):
        part=f[np.isin(f[:,0],ids)]
        assert len(ids)-len(part)//2==chi
        a,b,c=unique[part].astype(float).transpose(1,0,2)
        volume=np.sum(a*np.cross(b,c))/6
        print('component',len(ids),'vertices',len(part),'faces',round(volume*1e6,2),'cm3')
        assert volume>0
    # The atlas has rectangular footprints so we can use the minimum
    # separation between bounding boxes as a conservative lower bound.
    charts=connectivity(idx)
    bounds=[(uv[c].min(0),uv[c].max(0)) for c in charts]
    gap=min(np.linalg.norm(np.maximum(0,np.maximum(a-d,c-b))) for i,(a,b) in enumerate(bounds) for c,d in bounds[:i])
    corners=uv[idx]
    a=corners[:,1]-corners[:,0];b=corners[:,2]-corners[:,0]
    size=abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])/2
    print('Islands',len(charts),'separation',gap,'utilization',size.sum()/1024**2)
    assert gap>=8 and size.min()>1.e-5
    return len(groups),len(charts),gap,size.sum()/1024**2
