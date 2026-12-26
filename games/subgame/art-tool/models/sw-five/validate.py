from readglb import Glb
from checks import inspect
from collections import defaultdict
import numpy as np
spec={'greatrule':('great',620,-360,1500),'minutehand':('great',520,-340,1420),
      'hookaxe':('axe',560,-160,630),'ropeknife':('knife',360,-70,500)}
def components(f):
    linked=defaultdict(list)
    for i,row in enumerate(f):
        for j in range(3):
            edge=tuple(sorted([row[j],row[(j+1)%3]]))
            linked[edge].append(i)
    near=[set() for t in f]
    for edge,a in linked.items():
        for i in a:near[i].update(a)
    pending=set(range(len(near)))
    parts=[]
    while pending:
        reach=[pending.pop()]
        for i in reach:
            p=near[i]&pending
            pending-=p;reach.extend(p)
        parts.append(reach)
    return parts
def margins(tex):
    # UV-island distances, measured from boundary segments, in native pixels.
    v,w=np.unique(tex.reshape(-1,2).round(4),axis=0,return_inverse=True)
    f=w.reshape(-1,3)
    parts=components(f)
    minD=1000
    for part in parts:
        friends=np.unique(f[part])
        pts=v[np.setdiff1d(np.arange(len(v)),friends)]
        edges=np.concatenate((f[part,:2],f[part,1:],f[part,::2]))
        a=v[edges[:,0]];d=v[edges[:,1]]-a
        b=pts[:,None]-a
        dot=(b*d).sum(2)/(d*d).sum(1)
        minD=min(minD,np.linalg.norm(b-np.clip(dot,0,1)[:,:,None]*d,axis=2).min())
    return len(parts),minD
def verify(k,g):
    print(k)
    name,budget,low,high=spec[k]
    d=g.d
    assert d['nodes']==[{'name':name,'mesh':0}] and list(d['meshes'][0])[0]=='name'
    assert len(d['meshes'])==len(d['materials'])==len(d['textures'])==len(d['images'])==1
    assert len(d['meshes'][0]['primitives'])==1 and d['meshes'][0]['name']==name
    assert d['images'][0]['mimeType']=='image/jpeg' and g.tex.size==(512,512)
    assert g.view(d['images'][0]['bufferView'])[:2]==b'\xff\xd8'
    assert not any(t in d for t in ['animations','skins','cameras'])
    assert d['extensionsUsed']==['KHR_materials_unlit']
    a,f=g.mesh[0]
    assert set(a)=={'POSITION','NORMAL','TEXCOORD_0'} and len(f)<=budget
    assert np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1,atol=.0001)
    p=np.array(a['POSITION'],float)*1000
    assert abs(p[:,1].min()-low)<.02 and abs(p[:,1].max()-high)<.02
    assert not inspect(p,f,a['TEXCOORD_0'][f])
    v,i=np.unique(p,axis=0,return_inverse=True)
    assert len(components(i.reshape(-1)[f]))==1
    uv=a['TEXCOORD_0'][f].astype(float)*512
    charts,gap=margins(uv)
    tri=p[f]
    n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    normal=np.einsum('ij,ikj->ik',n,a['NORMAL'][f])
    u,v,w=uv.transpose(1,0,2)
    area=np.linalg.det(np.stack([v-u,w-u],axis=1))*.5
    print(len(f),'triangles;',charts,'UV islands;',round(gap,2),'px margin;',round(abs(area).sum()/2621.44,1),'% coverage;',np.sum(normal<0),'reverse loop normals')
    print('bounds in mm',p.min(0).round(1),p.max(0).round(1))
    assert gap>=7.999 and abs(area).min()>0.0001
if __name__=='__main__':
    for k in spec: verify(k,Glb('out/sw-'+k+'.glb'))
