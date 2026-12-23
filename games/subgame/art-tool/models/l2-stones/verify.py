"""Independent checks on the packed GLBs. Run with python3 verify.py."""
from measure import read
from stone import limits
import numpy as np,struct,json,io
from pathlib import Path
from collections import Counter
from PIL import Image
base=None
assert len(list(Path('out').glob('*.glb')))==len(limits)
for name,maximum in limits.items():
    path=Path('out/m2-'+name+'.glb')
    b=path.read_bytes()
    m,ver,size,n,code=struct.unpack_from('<4s4I',b)
    assert (m,ver,size,code)==(b'glTF',2,len(b),0x4e4f534a)
    j=json.loads(b[20:20+n])
    assert j['meshes'][0]['name']=='hard' and j['nodes']==[{'mesh':0,'name':'hard'}]
    assert len(j['materials'])==1 and j['materials'][0]['name']=='set'
    p=j['meshes'][0]['primitives'][0]
    assert p['mode']==4 and p['material']==0 and set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
    def raw(i):
        v=j['bufferViews'][i]
        s=28+n+v.get('byteOffset',0);return b[s:s+v['byteLength']]
    def attr(k,d):
        a=j['accessors'][p['attributes'][k]]
        return np.frombuffer(raw(a['bufferView']),'<f4').reshape(-1,d)
    jpeg=raw(j['images'][0]['bufferView'])
    if base is None:
        base=jpeg;img=Image.open(io.BytesIO(base));assert img.format=='JPEG' and img.size==(1024,1024);img.verify()
    assert base==jpeg and len(j['images'])==1
    v,f=read(path)
    assert len(f)<=maximum and np.isfinite(v).all()
    normals=attr('NORMAL',3);uv=attr('TEXCOORD_0',2)
    assert np.allclose(np.linalg.norm(normals,axis=1),1,atol=1e-5)
    assert uv.min()>.003 and uv.max()<.997
    near=name.removesuffix('-far')
    ref,t=read('refs/m2-'+near+'.glb')
    dev=abs(np.ptp(v,axis=0)/np.ptp(ref,axis=0)-1).max()
    assert dev<.05
    w,idx=np.unique(v,axis=0,return_inverse=True)
    tri=idx.ravel()[f]
    edges=Counter((x,y) for a,b,c in tri for x,y in [(a,b),(b,c),(c,a)])
    assert max(edges.values())==1
    bounds=[(x,y) for x,y in edges if (y,x) not in edges]
    assert not bounds or (not name.endswith('-far') and np.max(w[np.array(bounds),2])<.01)
    graph={i:set() for i in range(len(w))}
    for a,b in edges:graph[a].add(b);graph[b].add(a)
    seen=set();queue=[0]
    while queue:
        x=queue.pop()
        if x in seen:continue
        seen.add(x);queue.extend(graph[x]-seen)
    assert len(seen)==len(w)
    x=v[f];nrm=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])
    area=np.linalg.norm(nrm,axis=1)
    t=uv[f]*1024
    rate=np.sqrt(abs(np.linalg.det(t[:,1:]-t[:,:1]))/area)
    assert rate.min()>0 and (name.endswith('-far') or rate.min()>=70)
    assert np.min(np.linalg.norm(x-np.roll(x,1,axis=1),axis=2))>.06
    print(f'{name:17s}  {len(f):4d} tri    span error {dev:.2%}    {len(bounds):2d} open    min px/m {rate.min():.2f}')
    if near=='arch':
        for y in np.arange(-6,6.01,1. if name.endswith("-far") else .5):
            # Intersect the centreline at one metre intervals.
            zs=[]
            for q in x:
                d=(q[1:]-q[:1])[:,:2].T
                if abs(np.linalg.det(d))<1e-8:continue
                l,r=np.linalg.solve(d,[0,y]-q[0,:2])
                if l>=-1.e-6 and r>=-1.e-6 and l+r<=1.000001:zs.append(q[0,2]*(1-l-r)+q[1,2]*l+q[2,2]*r)
            measured=[]
            for q in ref[read('refs/m2-arch.glb')[1]]:
                d=(q[1:]-q[:1])[:,:2].T
                if abs(np.linalg.det(d))<1e-8:continue
                l,r=np.linalg.solve(d,[0,y]-q[0,:2])
                if l>=-1.e-6 and r>=-1.e-6 and l+r<=1.000001:measured.append(q[0,2]*(1-l-r)+q[1,2]*l+q[2,2]*r)
            assert abs(max(zs)-max(measured))<.05,(name,y,zs,measured)
            print(f'  {y:4.1f}m   delta {max(zs)-max(measured):+.3f}m')
print('Verified',len(limits),'files and identical embedded JPEG',len(base),'bytes')
assert Image.open('out/sheet.png').width==1600
