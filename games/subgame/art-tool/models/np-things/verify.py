"""Read back each GLB and validate raw buffers, topology, bounds, and shared image."""
import json, struct, hashlib, collections
import numpy as np
from pathlib import Path
mesh_limits=dict(lantern=900,hand=1100,key=200,watch=300,glove=400,train=500,glasses=250,score=200,ticket=150,photo=200,sign=100,ball=200,shoes=500,hat=300)
boxes=[(170,170,340),(0,0,0),(0,160,0),(90,0,0),(0,280,0),(0,200,0),(140,0,0),(300,220,0),(160,100,0),(140,60,180),(100,0,240),(200,200,200),(240,300,130),(320,280,140)]
def glb(path):
    data=path.read_bytes()
    assert struct.unpack_from('<4sII',data)==(b'glTF',2,len(data))
    n=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+n])
    binary=data[28+n:]
    def view(i):
        a=doc['bufferViews'][i];offset=a.get('byteOffset',0)
        return binary[offset:offset+a['byteLength']]
    def read(i):
        a=doc['accessors'][i]
        return np.frombuffer(view(a['bufferView']),{5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
    assert not any(i in doc for i in ['cameras','lights','extensions','animations','skins'])
    assert all(set(nd.keys())=={'name','mesh'} for nd in doc['nodes'])
    assert len(doc['images'])==1
    im=doc['images'][0]
    assert im['mimeType']=='image/jpeg'
    jpg=view(im['bufferView'])
    assert jpg[:2]==b'\xff\xd8'
    assert struct.unpack_from('>HH',jpg,jpg.index(b'\xff\xc0')+5)==(1024,1024)
    for mat in doc['materials']:
        assert mat['pbrMetallicRoughness']['baseColorTexture']['index']>=0
        assert not any(q.endswith('Texture') for q in mat)
    faces=[];uv=[];normals=[]
    for m in doc['meshes']:
        for p in m['primitives']:
            assert p.get('mode',4)==4 and not p.get('targets')
            att=p['attributes']
            assert set(att)=={'POSITION','TEXCOORD_0','NORMAL'}
            idx=read(p['indices']).ravel().reshape(-1,3)
            faces.append(read(att['POSITION'])[idx])
            normals.append(read(att['NORMAL'])[idx])
            uv.append(read(att['TEXCOORD_0'])[idx])
    return doc,np.concatenate(faces).astype(float)*1000,np.concatenate(normals),np.concatenate(uv),jpg

def stats(faces,uv):
    # UV/material splits in glTF duplicate vertices. Rejoin only identical positions.
    _,idx=np.unique(faces.reshape(-1,3),axis=0,return_inverse=True)
    idx=idx.reshape(-1,3)
    pairs=collections.Counter((int(t[j-1]),int(t[j])) for t in idx for j in range(3))
    bad=sum(count!=1 or pairs[(b,a)]!=1 for (a,b),count in pairs.items())
    nodes=collections.defaultdict(set)
    for a,b in pairs:nodes[a].add(b)
    vols=[]
    seen=set()
    for p in nodes:
        if p in seen:continue
        shell=set();todo={p}
        while todo:
            v=todo.pop();shell.add(v)
            todo|=nodes[v]-shell
        seen.update(shell)
        t=faces[np.isin(idx[:,0],list(shell))]
        vols.append(round(np.sum(t[:,0]*np.cross(t[:,1],t[:,2]))/6,1))
    def area3(t):
        return np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)*.5
    ar=area3(faces);tar=area3(np.pad(uv*1024,((0,0),(0,0),(0,1))))
    print('    unmatched edges',bad,' min area',round(min(ar),4),' UV degens',sum(tar<.0001),' UV bounds',np.round([uv.min(),uv.max()],3),'volumes',vols)
    return len(vols),bad,sum(ar<.0001),sum(tar<.0001)
def checkset(strict):
    ids=set();rows=[]
    for (n,limit),dims in zip(mesh_limits.items(),boxes):
        name='np-'+n
        doc,t,ns,uv,jpg=glb(Path('out',name+'.glb'))
        ids.add(hashlib.sha256(jpg).hexdigest())
        size=np.ptp(t.reshape(-1,3),axis=0)[[0,2,1]]
        print(name,len(t),np.round(size,1))
        shells,bad,deg,uvdeg=stats(t,uv)
        if strict:
            assert len(t)<=limit and bad+deg+uvdeg==0 and np.isfinite(t).all()
            assert all(d==0 or abs(x-d)<.03*d for d,x in zip(dims,size))
            assert np.allclose(np.linalg.norm(ns,axis=-1),1,atol=.001)
            assert uv.min()>=0 and uv.max()<=1
            if n=='lantern':
                assert abs(t[:,:,1].max())<.0001 and any(m['name']=='glass' for m in doc['meshes'])
            elif n not in ('sign','hand'):assert abs(t[:,:,1].min())<.001
        rows.append('| '+name+' | '+str(len(t))+' / '+str(limit)+' | '+str(shells)+' |')
    assert len(ids)==1
    print('shared JPEG SHA-256',next(iter(ids)))
    return rows
if __name__=='__main__':checkset(False)
