"""Offline independent QA of the delivered binary glTF files and their reference envelopes."""
from collections import Counter
import hashlib,io
from pathlib import Path
from PIL import Image
from measure import glb,parts
from clearance import section
import numpy as np
limits={'tree':250,'tree-far':32,'sapling':80,'grass':40,'root-a':760,'root-a-far':90,'root-b':260,'root-b-far':40,'root-c':640,'root-c-far':60,'oldest':1100,'rose':210}
textures=set()
for name,limit in limits.items():
    path=Path('out/m5-'+name+'.glb');near=name.removesuffix('-far')
    v,f,g,uv=glb(path)
    data=path.read_bytes()
    size=int.from_bytes(data[12:16],byteorder='little')
    def get(i):
        b=g['bufferViews'][i];p=28+size+b['byteOffset']
        return data[p:p+b['byteLength']]
    assert len(g['nodes'])==len(g['meshes'])==len(g['materials'])==len(g['textures'])==len(g['images'])==1
    assert g['materials'][0]['name']=='set' and g['meshes'][0]['name']=='hard'
    assert g['materials'][0].get('alphaMode','OPAQUE')=='OPAQUE'
    assert not set(g['nodes'][0]).intersection({'translation','rotation','scale','matrix','weights'})
    assert 'extensionsUsed' not in g and 'animations' not in g
    p=g['meshes'][0]['primitives'][0]
    assert set(p['attributes'])=={'POSITION','TEXCOORD_0','NORMAL'}
    n=np.frombuffer(get(g['accessors'][p['attributes']['NORMAL']]['bufferView']),'<f4').reshape(-1,3)
    assert np.max(np.abs(np.linalg.norm(n,axis=1)-1))<.001
    im=get(g['images'][0]['bufferView']);textures.add(hashlib.sha256(im).hexdigest())
    img=Image.open(io.BytesIO(im))
    assert img.size==(1024,1024) and img.format=='JPEG'
    assert uv.min()>0 and uv.max()<1
    a,b,c=uv[f].transpose(1,0,2);d=b-a;e=c-a;areas=abs(d[:,0]*e[:,1]-d[:,1]*e[:,0])
    assert len(f)<=limit
    ref,*_=glb(Path('refs/m5-'+near+'.glb'))
    assert np.max(abs(np.ptp(v,0)/np.ptp(ref,0)-1))<.05
    assert np.max(abs(v.min(0)-ref.min(0)))<.101 and np.max(abs(v.max(0)-ref.max(0)))<.101
    a,ix=np.unique(v.round(6),axis=0,return_inverse=True)
    ix=ix.ravel()
    E=Counter((i,j) for tri in ix[f] for i,j in zip(tri,np.roll(tri,-1)))
    assert max(E.values())==1
    border=[(i,j) for i,j in E if (j,i) not in E]
    pieces=parts(v,f)
    if name.endswith('-far'):assert len(pieces)==1 and not border and len(a)-len(E)//2+len(f)==2
    if name!='grass' and border:assert a[np.array(border),2].max()<0
    volume=[]
    for points,tris in pieces:
        p,q,r=v[tris].transpose(1,0,2)
        volume.append(np.einsum('ij,ij->',p,np.cross(q,r))/6)
    print(f'{name:12s}',len(f),len(pieces),'borders',len(border),'vol',np.round(volume,6),'uvmin',round(areas.min()*1024**2,2))
    assert name=='grass' or min(volume)>0
assert len(textures)==1
print('JPEG',len(im),textures.pop())
for file in ['out/m5-root-a.glb','out/m5-root-a-far.glb']:
    def scan(path,z):
        x=section(path,z)
        return x[x<0].max(),x[x>0].min()
    heights=np.arange(.25,3.001,.01)
    delta=np.array([np.subtract(scan(file,z),scan('refs/m5-root-a.glb',z)) for z in heights])
    print(file,abs(delta).max(axis=0))
print('Review board',Image.open('out/sheet.png').size)
