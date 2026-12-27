from pathlib import Path
import struct, json, hashlib, io, math,sys
import numpy as np
from PIL import Image,ImageDraw
from collections import Counter
root=Path(__file__).resolve().parent
out=root/'out'
original=(root/'refs/high.jpg').read_bytes()
digest=hashlib.sha256(original).hexdigest()
names=['robe-a','robe-b','knot-taut','knot-slack','mat','window-shut','lamphook']
limits=[(400,50),(400,50),(120,14),(120,24),(120,24),(220,44),(100,20)]
def load(name):
    b=(out/('sw-'+name+'.glb')).read_bytes()
    magic,ver,size,js=struct.unpack_from('<4s3I',b)
    assert magic==b'glTF' and size==len(b) and ver==2
    j=json.loads(b[20:20+js])
    def data(i):
        view=j['bufferViews'][i]
        pos=28+js+view.get('byteOffset',0)
        return b[pos:pos+view['byteLength']]
    jpeg=data(j['images'][0]['bufferView'])
    assert len(j['images'])==1 and hashlib.sha256(jpeg).hexdigest()==digest and jpeg==original
    assert len(j['materials'])==1 and j['materials'][0]['name']=='set' and j['meshes'][0]['name']=='hard'
    def read(a):
        ac=j['accessors'][a]
        return np.frombuffer(data(ac['bufferView']),dtype={5126:'<f4',5123:'<u2'}[ac['componentType']]).reshape(ac['count'],-1)
    obj=j['meshes'][0]['primitives'][0]
    idx=read(obj['indices']).flatten()
    p,uv,n=[read(obj['attributes'][k])[idx] for k in ('POSITION','TEXCOORD_0','NORMAL')]
    p=p[:,[0,2,1]]*[1,-1,1]
    assert (uv>=0).all() and (uv<=1).all()
    assert np.allclose(np.linalg.norm(n,axis=1),1,atol=.001)
    v,inv=np.unique(p,axis=0,return_inverse=True)
    f=inv.reshape(-1,3)
    edges=Counter((a,b) for tri in f for a,b in zip(tri,np.roll(tri,-1)))
    assert max(edges.values())==1
    boundary=[(a,b) for a,b in edges if (b,a) not in edges]
    assert len(boundary)==(3 if 'taut' in name else 0)
    if boundary:assert np.all(v[boundary,2]==2)
    seen={0}
    while 1:
        z=seen|{b for a,b in edges if a in seen}
        if len(z)==len(seen):break
        seen=z
    assert len(seen)==len(v)
    t=v[f]
    q=uv.reshape(-1,3,2).astype('float64')
    J=np.linalg.solve(q[:,1:]-q[:,:1],t[:,1:]-t[:,:1])
    scales=np.linalg.svd(J,compute_uv=False)
    assert np.max(scales[:,0]/scales[:,1])<=1.50
    assert np.linalg.det(t).sum()>0
    return v,f,q,jpeg
def project(vec):
    f=np.array(vec,dtype=float)
    f/=np.linalg.norm(f)
    u=np.cross([0,0,1] if abs(f[2])<.999 else [0,1,0],f)
    u/=np.linalg.norm(u)
    return np.stack([u,np.cross(f,u)]).T
views=[[1,0,0],[0,1,0],[0,0,1],[1,1,0],[-1,1,0],[1,0,1],[1,0,-1],[0,1,1],[0,1,-1],[1,1,1],[1,1,-1],[-1,1,1],[-1,1,-1]]
def measure(a,b,r=630):
    result=[]
    for vec in views:
        rot=project(vec)
        low=a[0]@rot
        s=r*.82/np.ptp(low,axis=0).max()
        mid=(low.min(0)+low.max(0))*.5
        def mask(mesh):
            y=Image.new('1',(r,r))
            d=ImageDraw.Draw(y)
            for tri in ((mesh[0]@rot-mid)*s+r*.5)[mesh[1]]:
                d.polygon(tri.ravel().tolist(),fill=1)
            return np.asarray(y)
        i,j=mask(a),mask(b)
        result.append((i&j).sum()/(i|j).sum())
    return np.array(result)
def color(a):
    v,f,uv,jpeg=a
    tex=np.asarray(Image.open(io.BytesIO(jpeg))).mean(-1)
    t=v[f]
    area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
    w=np.random.default_rng(72).dirichlet([1,1,1],size=2048)
    q=(np.einsum('sn,tnd->tsd',w,uv)*1024).astype(int)
    return np.average(tex[q[:,:,1],q[:,:,0]].mean(1),weights=area)
if __name__=='__main__':
    print(digest)
    views +=[[math.cos(i*2.39996)*math.sqrt(1-(i/100)**2),math.sin(i*2.39996)*math.sqrt(1-(i/100)**2),i/100] for i in range(100)]
    for name,(near,far) in zip(names,limits):
        a,b=load(name),load(name+'-far')
        assert len(a[1])<=near and len(b[1])<=far
        iou=measure(a,b,560)
        print(name,len(a[1]),len(b[1]),'L',round(color(a),1),round(color(b),1),'IoU',round(iou.min(),4),'mean',round(iou.mean(),3))

def orientations(name):
    ext=list(views)
    for i in range(62):
        t=i*2.39996
        v=(i+.36)/62
        if name=='lamphook':v=v**1.7*.55
        ext.append([math.cos(t)*math.sqrt(1-v*v),math.sin(t)*math.sqrt(1-v*v),v])
    return ext+[[.75,.64,.16],[-.33,-.71,.62],[-.49,-.77,.41],[-.92,-.29,.25],[.75,.64,-.16],[.69,-.72,.18],[-.83,.56,.15]]
