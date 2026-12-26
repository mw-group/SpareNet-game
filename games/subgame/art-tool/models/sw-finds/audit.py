"""Read back the GLBs, independent of Blender's mesh and UV representations.
Run with python3 audit.py, or as part of make.py in Blender."""
import struct, json, hashlib
from pathlib import Path
import numpy as np
from collections import defaultdict
ROOT=Path(__file__).resolve().parent
JPG=(ROOT/'refs/parts.jpg').read_bytes()
HASH=hashlib.sha256(JPG).hexdigest()
CAPS={'sw-find':(150,24),'sw-find-sword':(120,24),'sw-find-lid':(110,24),
      'sw-find-scrap':(140,20),'sw-find-paper':(70,14),'sw-find-stud':(130,24)}
def readback(stem,cap,far):
    name=stem+('-far' if far else '')+'.glb'
    file=(ROOT/'out'/name).read_bytes()
    magic,v,total,n,typ=struct.unpack_from('<4sIII4s',file)
    assert (magic,v,total,typ)==(b'glTF',2,len(file),b'JSON')
    d=json.loads(file[20:20+n]);payload=file[28+n:]
    assert struct.unpack_from('<I4s',file,20+n)==(len(payload),b'BIN\0')
    assert d['buffers']==[dict(byteLength=len(payload))]
    def block(i):
        r=d['bufferViews'][i];start=r.get('byteOffset',0)
        assert start%4==0 and r['buffer']==0
        part=payload[start:start+r['byteLength']]
        assert len(part)==r['byteLength']
        return part
    assert d['nodes']==[dict(name='hard',mesh=0)]
    assert len(d['meshes'])==len(d['materials'])==len(d['textures'])==len(d['images'])==1
    assert d['meshes'][0]['name']=='hard' and d['materials'][0]['name']=='set'
    assert d['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']==0
    assert d['textures'][0]['source']==0 and d['images'][0]['mimeType']=='image/jpeg'
    jpg=block(d['images'][0]['bufferView'])
    sha=hashlib.sha256(jpg).hexdigest()
    assert jpg==JPG and sha==HASH
    def data(i):
        a=d['accessors'][i]
        r=np.frombuffer(block(a['bufferView']),{5126:'<f4',5123:'<u2'}[a['componentType']])
        assert np.all(np.isfinite(r))
        return r.reshape(a['count'],dict(SCALAR=1,VEC2=2,VEC3=3)[a['type']])
    prim,=d['meshes'][0]['primitives']
    assert prim['material']==0 and prim.get('mode',4)==4 and 'targets' not in prim
    assert set(prim['attributes'])=={'POSITION','TEXCOORD_0','NORMAL'}
    p,uv,normals=[data(prim['attributes'][k]).astype(float) for k in ('POSITION','TEXCOORD_0','NORMAL')]
    assert np.allclose(np.linalg.norm(normals,axis=1),1,atol=.0001)
    assert 0<=uv.min()<=uv.max()<=1
    assert np.isclose(p[:,1].min(),0)
    assert np.allclose((p.min(0)+p.max(0))[[0,2]],0,atol=1e-6)
    t=data(prim['indices']).reshape(-1,3)
    assert len(t)<=cap and t.max()<len(p)
    a,b,c=p[t].transpose(1,0,2)
    X=b-a;Y=c-a
    cross=np.cross(X,Y)
    area2=np.linalg.norm(cross,axis=1)
    assert area2.min()>1.e-8
    assert np.allclose(cross/area2[:,None],normals[t[:,0]],atol=.0001)
    # Derivative of the actual affine map on each triangle, in pixels per metre.
    length=np.linalg.norm(X,axis=1)
    B=np.zeros((len(t),2,2));B[:,0,0]=length
    B[:,1,0]=(X*Y).sum(1)/length;B[:,1,1]=area2/length
    J=np.linalg.solve(B,(uv[t[:,1:]]-uv[t[:,0:1]])*1024)
    s=np.linalg.svd(J,compute_uv=False)
    ratio=(s[:,0]/s[:,1]).max()
    assert s.min()>=100 and s.max()<=300 and ratio<1.5
    # Weld exactly coincident positions at UV cuts and split normals.
    pos,index=np.unique(p,axis=0,return_inverse=True)
    edges=defaultdict(list)
    for j,f in enumerate(index.reshape(-1)[t]):
        for l,r in zip(f,np.roll(f,-1)):edges[min(l,r),max(l,r)].append((j,l<r))
    linked=defaultdict(list)
    for faces in edges.values():
        assert len(faces)==2 or (len(faces)==1 and not far)
        if len(faces)==2:
            (i,fw),(j,bw)=faces
            assert fw!=bw
            linked[i].append(j);linked[j].append(i)
    rest=set(range(len(t)));shells=0
    while rest:
        comp=[rest.pop()];shells+=1
        for f in comp:
            for j in linked[f]:
                if j in rest:rest.remove(j);comp.append(j)
        if far:assert (a[comp]*cross[comp]).sum()>0
    print(name,len(t),shells,'shells',round(s.min(),2),round(s.max(),2),round(ratio,4),sha)
    return len(t),shells,np.ptp(p,0)[[0,2,1]],s.min(),s.max(),ratio
def audit():
    rows=[];stats=[]
    for stem,(near,far) in CAPS.items():
        x=readback(stem,near,False);y=readback(stem,far,True)
        assert np.max(np.abs(x[2]-y[2])/x[2])<.05
        stats.extend([x,y])
        rows.append(f'| {stem} | {x[0]} | {x[1]} | {y[0]} | {y[1]} | '+ ' × '.join('%.3f'%z for z in x[2])+' |')
    body='''# Ground finds

| Model | Triangles | Shells | Far triangles | Far shells | Width × depth × height (m) |
| --- | ---: | ---: | ---: | ---: | --- |
'''+'\n'.join(rows)+f'''

Each GLB contains one 1024 × 1024 JPEG. All 12 embedded image buffers match `refs/parts.jpg` byte for byte ({len(JPG):,} bytes).

SHA-256  `{HASH}`

Shells count connected surfaces after welding positions at UV and normal seams. All far shells are closed. UV scale spans {min(x[3] for x in stats):.1f}–{max(x[4] for x in stats):.1f} px/m with {max(x[5] for x in stats):.3f}× maximum stretch. Repeated trims share pixels, so an 8 px gap between every island is not present.

The brief supplied dimensions and images only. Each far model stays within 5% of its near model on every axis. The sheet uses the near meshes at 4 m and far meshes at 12 m.

I’d most like to keep the paper fan and separate scraps clearer at distance. Their far silhouettes merge the small pieces. The sword also narrows sharply when seen end-on.
'''
    (ROOT/'out/notes.md').write_text(body)
if __name__=='__main__':audit()
