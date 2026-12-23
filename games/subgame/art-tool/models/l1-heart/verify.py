"""Read the delivered GLBs independently of Blender and compare their actual vertex streams."""
from pathlib import Path
import json,struct,hashlib
from collections import Counter,defaultdict
from check import diagnose
from spacing import clearance
from forms import Mesh
import numpy as np
def read(path):
    raw=Path(path).read_bytes()
    magic,v,total,n,tag=struct.unpack_from('<4sIII4s',raw,0)
    assert (magic,v,total,tag)==(b'glTF',2,len(raw),b'JSON')
    g=json.loads(raw[20:20+n])
    length,kind=struct.unpack_from('<I4s',raw,n+20)
    assert length+28+n==total and kind==b'BIN\0'
    def view(k):
        d=g['bufferViews'][k]
        off=n+28+d.get('byteOffset',0)
        return raw[off:off+d['byteLength']]
    def data(k):
        a=g['accessors'][k]
        t={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        size={'VEC2':2,'VEC3':3,'SCALAR':1}[a['type']]
        return np.frombuffer(view(a['bufferView']),t,count=a['count']*size,offset=a.get('byteOffset',0)).reshape(-1,size)
    return g,data,view
def shells(m):
    adjacency=defaultdict(set)
    directed=Counter()
    for face in m.f:
        for a,b in zip(face,face[1:]+face[:1]):
            adjacency[a].add(b)
            adjacency[b].add(a)
            directed[a,b]+=1
    assert max(directed.values())==1
    boundary=Counter()
    for a,b in directed:
        if (b,a) not in directed:
            boundary[a]+=1;boundary[b]+=1
    assert all(n==2 for n in boundary.values())
    seen=set()
    count=0
    for i in range(len(m.p)):
        if i in seen:continue
        count+=1
        stack=[i]
        while stack:
            j=stack.pop()
            if j not in seen:
                seen.add(j)
                stack.extend(adjacency[j]-seen)
    return count,len(boundary)
def verify():
    picture=None
    for key,budget in [('heart',1500),('heart-far',120),('bird',90),('wing',24)]:
        g,data,view=read('out/'+key+'.glb')
        ref,target,_=read('refs/'+key.split('-')[0]+'.glb')
        assert not set(g).intersection({'skins','animations','cameras','extensions','extensionsUsed'})
        assert len(g['nodes'])==len(g['meshes'])==len(g['materials'])==1+(key=='heart')
        assert len(g['textures'])==len(g['images'])==1
        image=g['images'][0]
        assert image['mimeType']=='image/jpeg'
        jpg=view(image['bufferView'])
        assert jpg[:2]==b'\xff\xd8' and jpg[-2:]==b'\xff\xd9'
        if picture is None:picture=jpg
        assert picture==jpg
        j=jpg.index(b'\xff\xc0')
        assert struct.unpack_from('>HH',jpg,j+5)==(512,512)
        parts=[]
        for i,mesh in enumerate(g['meshes']):
            label=['hard','hard-light'][i]
            assert mesh['name']==label and g['nodes'][i]==dict(mesh=i,name=label)
            assert len(mesh['primitives'])==1
            prim=mesh['primitives'][0]; attr=prim['attributes']
            assert set(attr)=={'POSITION','NORMAL','TEXCOORD_0'} and prim.get('mode',4)==4
            mat=g['materials'][prim['material']]
            assert mat['name']==['set','lit_shine'][i] and mat.get('alphaMode','OPAQUE')=='OPAQUE'
            assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
            coords=data(attr['POSITION']); uv=data(attr['TEXCOORD_0']); n=data(attr['NORMAL'])
            assert len(uv)==len(n)==len(coords)
            assert np.allclose(np.linalg.norm(n,axis=1),1,atol=1e-4)
            assert uv.min()>=0 and uv.max()<=1
            indices=data(prim['indices']).reshape(-1,3)
            points,idx=np.unique(coords,axis=0,return_inverse=True)
            m=Mesh(label);m.p=points.astype(float);m.f=list(map(tuple,idx.reshape(-1)[indices]));m.uv=uv[indices]*512
            count,bound=shells(m)
            assert count==1 and (bound==0 or key=='heart' and not i)
            parts.append(m)
            p0=target(ref['meshes'][i]['primitives'][0]['attributes']['POSITION'])
            a=np.ptp(coords,axis=0)/np.ptp(p0,axis=0)
            assert np.max(abs(1-a))<=.05
            for op in (np.min,np.max):assert abs(op(coords,axis=0)-op(p0,axis=0)).max()<.05
            print(key,label,'shells',count,'boundary edges',bound,'size/reference',np.round(a,4))
        assert sum(len(m.f) for m in parts)<=budget
        diagnose(parts)
        clearance(parts)
    print('Shared 512 x 512 JPEG',len(picture),'bytes, SHA256',hashlib.sha256(picture).hexdigest())
    header=Path('out/sheet.png').read_bytes()[:24]
    assert struct.unpack_from('>II',header,16)==(1600,1272)
if __name__=='__main__':verify()
