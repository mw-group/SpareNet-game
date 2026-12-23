"""Read the final files from disk. Check geometry, UV packing and the embedded JPEG."""
from pathlib import Path
from itertools import combinations
import json, struct, hashlib
import numpy as np

root=Path(__file__).resolve().parent
def read(path):
    b=path.read_bytes()
    magic,version,size,n,kind=struct.unpack_from('<4sIII4s',b)
    assert magic==b'glTF' and version==2 and size==len(b) and kind==b'JSON'
    doc=json.loads(b[20:20+n])
    def data(i):
        view=doc['bufferViews'][i]
        start=28+n+view.get('byteOffset',0)
        return b[start:start+view['byteLength']]
    def acc(i):
        a=doc['accessors'][i]
        typ={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
        return np.frombuffer(data(a['bufferView']),typ,offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    return doc,acc,data

def parts(f):
    parts=[]
    for row in f:
        pieces=set(row)
        others=[]
        for sub in parts:
            if sub.isdisjoint(pieces):others.append(sub)
            else: pieces|=sub
        parts=others+[pieces]
    return len(parts)

def audit(p,f,name):
    p=np.asarray(p);f=np.array(f)
    e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    unique=set(map(tuple,e))
    boundary=[(i,j) for i,j in unique if (j,i) not in unique]
    assert len(unique)==len(e)
    assert len(boundary)=={'fir':5,'fir-far':0,'tuft':45,'drift':16}[name]
    if name in ('drift','fir'):
        assert p[boundary,1].max()<0
    a,b,c=p[f].transpose(1,0,2)
    norm=np.cross(b-a,c-a)
    sizes=np.linalg.norm(norm,axis=1)
    altitude=sizes/np.max(np.linalg.norm(p[f]-np.roll(p[f],1,axis=1),axis=2),axis=1)
    norm/=sizes[:,None]
    print(f'  {len(boundary)} boundary edges, smallest triangle altitude {altitude.min()*100:.2f} cm')
    assert altitude.min()>.04
    for i,j in unique:
        if j<i and (j,i) in unique:continue
        v=p[j]-p[i]
        d=np.sum(norm*(a-p[i]),axis=1)
        # A grass root lies on its snow triangle. Allow for float32 storage.
        coincident=(np.abs(d)<1.e-7)&(np.abs(d-norm@v)<1.e-7)
        t=d/np.where(np.abs(norm@v)>1e-10,norm@v,1e-20)
        r=p[i]+v*t[:,None]
        # Allow end contacts, e.g. the edge where a reed grows from snow.
        inside=(~coincident)&(t>1e-5)&(t<1-1e-5)&(~np.any((f==i)|(f==j),axis=1))
        for x,y in [(a,b),(b,c),(c,a)]:
            inside &= np.sum(norm*np.cross(y-x,r-x),axis=1)>1e-9
        assert not inside.any(),(i,j,f[inside])
    return norm

def check_uv(uv):
    # Separating-axis test for every pair of UV triangles sharing pixel space.
    edges=uv-np.roll(uv,1,axis=1)
    ax=edges[:,:,[1,0]]*[-1,1]
    ax/=np.linalg.norm(ax,axis=2)[:,:,None]
    lo=uv.min(axis=1);hi=uv.max(axis=1)
    for i,u in enumerate(uv):
        ids=np.where(np.all((lo<hi[i])&(hi>lo[i]),axis=1)&(np.arange(len(uv))>i))[0]
        if not len(ids): continue
        axes=np.concatenate([np.broadcast_to(ax[i],ax[ids].shape),ax[ids]],axis=1)
        a=axes@u.T; b=axes@uv[ids].transpose(0,2,1)
        overlap=np.minimum(a.max(axis=2),b.max(axis=2))-np.maximum(a.min(axis=2),b.min(axis=2))
        assert np.all(np.min(overlap,axis=1)<.0001),(i,ids[overlap.min(1)>.0001])
    assert uv.min()>=0 and uv.max()<=512
    from shapes import RECT
    boxes=np.array(list(RECT.values()))
    placed=((lo[:,None,:]>=boxes[None,:,:2]-.0001)&(hi[:,None,:]<=boxes[None,:,2:]+.0001)).all(axis=2)
    assert np.all(placed.sum(1)==1)
    assert np.all(placed.sum(0)>0)
    gap=min(np.max(np.maximum(a[:2]-b[2:],b[:2]-a[2:])) for a,b in combinations(boxes,2))
    area=abs(np.linalg.det(uv[:,1:]-uv[:,:1])).sum()/2
    assert gap>=8
    print(f'UV coverage {100*area/512**2:.1f}%, chart separation at least {gap} px, no overlaps')

def check():
    texture=None;charts=[];rows=[]
    for name,limit,shells in [('fir',230,1),('fir-far',36,1),('drift',70,1),('tuft',44,7)]:
        path=root/'out'/('m4-'+name+'.glb')
        doc,acc,data=read(path)
        assert not set(doc)&{'animations','extensionsRequired','extensionsUsed','cameras','skins'}
        assert doc['nodes']==[{'name':'hard','mesh':0}]
        assert len(doc['meshes'])==len(doc['materials'])==len(doc['images'])==len(doc['textures'])==1
        mesh=doc['meshes'][0]
        assert mesh['name']=='hard' and len(mesh['primitives'])==1
        prim=mesh['primitives'][0]
        assert 'targets' not in prim and prim.get('mode',4)==4 and prim['material']==0
        a=prim['attributes']
        assert set(a)=={'POSITION','NORMAL','TEXCOORD_0'}
        mat=doc['materials'][0]
        assert mat['name']=='set' and mat.get('alphaMode','OPAQUE')=='OPAQUE' and mat['doubleSided']
        assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0 and doc['textures'][0]['source']==0
        img=doc['images'][0]
        assert img['mimeType']=='image/jpeg' and 'uri' not in img
        jpg=data(img['bufferView'])
        if texture is None: texture=jpg
        assert texture==jpg and jpg[:2]==b'\xff\xd8' and jpg[-2:]==b'\xff\xd9'
        start=jpg.index(b'\xff\xc0')
        assert struct.unpack_from('>HHB',jpg,start+5)==(512,512,3)
        p,n,uv=(acc(a[s]).astype('d') for s in ['POSITION','NORMAL','TEXCOORD_0'])
        assert np.allclose(np.linalg.norm(n,axis=1),1,atol=1e-4)
        f=acc(prim['indices']).reshape(-1,3)
        assert len(f)<=limit
        charts.append(uv[f]*512)
        ref,_,_=read(root/'refs'/('m4-'+name.replace('-far','')+'.glb'))
        role=ref['accessors'][ref['meshes'][0]['primitives'][0]['attributes']['POSITION']]
        ratio=np.ptp(p,axis=0)/(np.array(role['max'])-role['min'])
        assert np.max(abs(ratio-1))<.05 and abs(p[:,1].min()-role['min'][1])<.001
        assert abs(p[:,1].max()-role['max'][1])<.05
        pp,weld=np.unique(p,axis=0,return_inverse=True)
        ff=weld.reshape(-1)[f]
        k=parts(ff)
        assert k==shells
        print(f'{name}   {len(f)} triangles, {k} shell(s), reference ratio XYZ',ratio.round(4))
        audit(pp,ff,name)
        rows.append((path.stem,len(f),k))
    check_uv(np.vstack(charts))
    print('Shared 512 x 512 JPEG, SHA-256',hashlib.sha256(texture).hexdigest())
    sheet=(root/'out'/'sheet.png').read_bytes()
    assert struct.unpack_from('>I',sheet,16)[0]==1600
    return rows
if __name__=='__main__':
    check()
