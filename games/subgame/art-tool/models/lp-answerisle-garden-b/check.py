"""Read the delivered buffers themselves, including the UV splits that glTF creates."""
import hashlib
import io
import json
import struct
import numpy as np
from PIL import Image
from pathlib import Path
from read import read
from layout import atlas
limits={'x-pinwheels':1620,'x-pond':1310,'x-scarecrow':900,'x-signpost':910,'x-swing':500,'x-telescope':340}
def dot(a,b):return (a*b).sum(-1)
def near_tri(a,b):
    # Point to interior of opposite triangle
    h=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0])
    n=h/np.linalg.norm(h,axis=1)[:,None]
    d=abs(dot(a[:,0]-b[:,0],n))
    for j in range(3):
        proj=np.cross(b[:,(j+1)%3]-b[:,j],a[:,0]-b[:,j])
        d[dot(proj,n)<-1e-12]=1e6
    # Two finite segments, all interior and endpoint combinations
    u=a[:,1]-a[:,0];r=a[:,0]-b[:,0]
    for j in range(3):
        v=b[:,(j+1)%3]-b[:,j];r=a[:,0]-b[:,j]
        A=dot(u,u);B=dot(u,v);C=dot(v,v);D=dot(u,r);E=dot(v,r)
        t=np.clip((B*E-C*D)/np.maximum(A*C-B*B,1e-21),0,1)
        w=np.clip((t*B+E)/C,0,1)
        t=np.clip((w*B-D)/A,0,1)
        d=np.minimum(d,np.linalg.norm(r+t[:,None]*u-w[:,None]*v,axis=1))
    return d
def clearance(P,F):
    tris=P[F]
    l=tris.min(1);h=tris.max(1);pairs=[]
    for i in range(len(F)):
        j=np.where(np.all((l[:i]<h[i]+.005)&(h[:i]>l[i]-.005),axis=1))[0]
        pairs.extend([(i,k) for k in j if not set(F[i]).intersection(F[k])])
    a,b=[tris[t] for t in np.array(pairs).T]
    n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
    m=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0])
    d=np.minimum.reduce([near_tri(np.roll(x,i,axis=1),y) for i in range(3) for x,y in ((a,b),(b,a))])
    near=np.where((d<.005)&(dot(n,m)>0))[0]
    print('Min mm',round(1000*d.min(),3),'same-facing <5mm',len(near))
    for i in near[:4]:
        print(pairs[i],d[i],np.round(a[i],4),np.round(b[i],4))
    return len(near)
def load(p):
    b=p.read_bytes()
    i=20+struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:i]),b[i+8:]
def bounds(parts):
    pts=np.vstack([a['p'] for _,_,a,_ in parts])
    return np.stack([pts.min(0),pts.max(0)])
def names(parts):return [(obj,mat) for obj,mat,a,t in parts]
def topology(parts):
    P=[];F=[];count=0
    for _,_,a,t in parts:
        P.extend(a['p'])
        F.extend(t.astype(int)+count)
        count+=len(a['p'])
    P,ids=np.unique(P,axis=0,return_inverse=True)
    F=ids[np.array(F)]
    return P,F
def components(P,F):
    parent=np.arange(len(P))
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    for x,y,z in F:
        parent[root(x)]=root(y)
        parent[root(z)]=root(y)
    return len(set(root(i) for i in range(len(P))))
def verify():
    digest=None;stats=[]
    for name,limit in limits.items():
        f=name+'.glb'
        out=Path('out')/f;ref=Path('refs')/f
        src=list(read(ref));dst=list(read(out))
        print(name,names(dst))
        assert names(src)==names(dst)
        rj,_=load(ref)
        j,b=load(out)
        assert sorted(n['name'] for n in j['nodes'])==sorted(n['name'] for n in rj['nodes'])
        for js in (rj,j):
            for n in js['nodes']:
                assert set(n)<=set(['mesh','name'])
        assert all(key not in j for key in ('animations','skins','cameras','extensions','extensionsUsed'))
        assert len(j['textures'])==1 and len(j['images'])==1 and j['images'][0]['mimeType']=='image/jpeg'
        for m in j['materials']:
            slot=m['pbrMetallicRoughness']['baseColorTexture']['index']
            assert j['textures'][slot]['source']==0
        view=j['bufferViews'][j['images'][0]['bufferView']]
        p=view.get('byteOffset',0)
        data=b[p:p+view['byteLength']]
        assert Image.open(io.BytesIO(data)).size==(1024,1024)
        if digest is None:digest=hashlib.sha256(data).hexdigest()
        assert hashlib.sha256(data).hexdigest()==digest
        assert data==Path('tmp/orchard.jpg').read_bytes()
        for _,_,a,faces in dst:
            assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','p'}
            assert np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1)
            assert a['TEXCOORD_0'].min()>=0 and a['TEXCOORD_0'].max()<=1
            Q=a['TEXCOORD_0'][faces].astype(float)
            assert abs(np.linalg.det(Q[:,1:,:]-Q[:,:1,:])).min()>1e-10
        new=bounds(dst);old=bounds(src)
        delta=abs(new-old).max()
        assert delta<.0001
        P,F=topology(dst)
        assert len(F)<=limit and len(F)>0
        lengths=np.linalg.norm(P[F]-P[np.roll(F,1,axis=1)],axis=2)
        print('Tris',len(F),'min edge mm',lengths.min()*1000)
        edges=np.concatenate([F[:,[i,(i+1)%3]] for i in range(3)])
        assert len(np.unique(edges,axis=0))==len(edges)
        ea,ec=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
        border=ea[ec==1]
        if len(border):assert name=='x-pond' and P[border,2].max()<0
        nears=clearance(P,F)
        assert nears==0 and lengths.min()>.01
        shells=[components(*topology([item])) for item in dst]
        stats.append((name,len(F),limit,shells,old,new,delta,names(src),nears))
    return digest,stats
def report():
    digest,rows=verify()
    assert Image.open('out/sheet.png').size==(1600,1386)
    rects=list(atlas.values())
    gap=min(max(x-X-W,X-x-w,y-Y-H,Y-y-h) for i,(x,y,w,h,_) in enumerate(rects) for X,Y,W,H,_ in rects[:i])
    assert gap>=8
    lines=['# Island garden','',
        'All six files use the same embedded 1024 × 1024 base colour JPEG (quality 98, 4:4:4). Reused details share UVs. Packed regions have at least %d px between them.' % gap,
        '', '## Export checks','',
        'The dimensions below are width × height × depth in metres, in glTF coordinates. The last column compares all six sides of each file’s bounding box with its reference. All mesh, object and material names match. All origins match at (0, 0, 0) with identity transforms.',
        '', '| File | Tris / limit | Shells | Mesh → material | Dimensions | Max difference |',
        '|---|---:|---:|---|---|---:|']
    for name,tris,limit,shells,ref,out,delta,pairs,near in rows:
        size=' × '.join(f'{x:.4f}' for x in (out[1]-out[0])[[0,2,1]])
        names='<br>'.join(f'`{obj}` → `{mat}`' for obj,mat in pairs)
        lines.append(f'| {name}.glb | {tris} / {limit} | {sum(shells)} | {names} | {size} | {1000*delta:.4f} mm |')
    lines+=['',
        'Shells are counted per object after welding UV splits. Each pinwheel has its own stake. The pond has four solid shells (rim and three pads) and one water surface. The water meets their edges without hidden faces. The buried bottom of the rim is open.',
        '',
        'The GLBs contain normals and UVs with no vertex colours, cameras, lights, shape keys or Draco. No same-facing triangles without shared vertices were found within 5 mm.',
        '',
        '## Art review','',
        'The brim still partly hides the scarecrow’s eyes at steep angles. The swing flowers and telescope rim look faceted in close-up.',
        '',
        '## Rebuild','',
        'Run `node blender.mjs make.py` from the project folder. The sheet uses unlit renders of the reimported GLBs. Contact shadows belong to the sheet only.',
        '',
        'Shared JPEG SHA-256 `'+digest+'`','']
    Path('out/notes.md').write_text('\n'.join(lines))
if __name__=='__main__':report()
