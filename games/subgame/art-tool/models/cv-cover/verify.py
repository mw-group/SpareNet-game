"""Validate embedded glTF streams, dimensions, geometric connectivity and surface density."""
import json, struct, hashlib
from pathlib import Path
import numpy as np
from collections import defaultdict,Counter
from layout import sizes,pack
rects=pack()
def streams(path):
    raw=path.read_bytes()
    tag,v,total,size,kind=struct.unpack_from('<4sIII4s',raw)
    assert (tag,v,total,kind)==(b'glTF',2,len(raw),b'JSON')
    root=json.loads(raw[20:20+size])
    start=28+size
    assert len(root['nodes'])==len(root['materials'])==len(root['textures'])==len(root['meshes'])==len(root['images'])==1
    assert not ({'scale','matrix','translation','rotation'} & set(root['nodes'][0]))
    assert not ({'cameras','animations','skins'}&set(root))
    assert 'KHR_draco_mesh_compression' not in root.get('extensionsUsed',[])
    assert root['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']==0
    assert root['images'][0]['mimeType']=='image/jpeg'
    def buffer(i):
        info=root['bufferViews'][i]
        pos=start+info.get('byteOffset',0)
        return raw[pos:pos+info['byteLength']]
    jpeg=buffer(root['images'][0]['bufferView'])
    assert jpeg[:2]==b'\xff\xd8'
    def arr(i):
        info=root['accessors'][i]
        return np.frombuffer(buffer(info['bufferView']),dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[info['componentType']],offset=info.get('byteOffset',0)).reshape(info['count'],-1)
    a=root['meshes'][0]['primitives']
    assert len(a)==1 and 'targets' not in a[0]
    t=a[0]['attributes']
    assert set(t)=={'POSITION','NORMAL','TEXCOORD_0'}
    return jpeg,arr(t['POSITION']),arr(t['NORMAL']),arr(t['TEXCOORD_0']),arr(a[0]['indices']).reshape(-1,3)
def audit(path,spec=None,verbose=False):
    img,p,n,t,f=streams(path)
    xyz=p[f].astype(float);uv=t[f].astype(float)*1024
    assert np.isfinite(p).all() and np.isfinite(n).all() and np.isfinite(t).all()
    assert np.max(abs(np.linalg.norm(n,axis=1)-1))<.001 and t.min()>0 and t.max()<1
    dims=np.ptp(p,axis=0)[[0,2,1]]
    mid=(p.max(0)+p.min(0))*.5
    assert abs(p[:,1].min())<.00001 and max(abs(mid[0]),abs(mid[2]))<.02
    if spec:
        assert (np.abs(dims/np.array(spec[:3])-1)<.05).all() and len(f)<=spec[3],(path,dims,len(f))
    # Split normals and UV seams in a GLB duplicate vertices. Test closed surfaces in position space.
    pts,ids=np.unique(p,axis=0,return_inverse=True)
    ff=ids.reshape(-1)[f]
    edge=Counter()
    adj=defaultdict(set)
    for a,b,c in ff:
        edge.update([(a,b),(b,c),(c,a)])
        for x,y in [(a,b),(b,c),(c,a)]:
            adj[x].add(y);adj[y].add(x)
    bad=[(a,b) for (a,b),k in edge.items() if k!=1 or edge[b,a]!=1]
    assert not bad,(path,'open or nonmanifold',len(bad),bad[:5])
    seen=set();shells=0
    for i in adj:
        if i in seen:continue
        shells+=1
        todo=[i]
        while todo:
            k=todo.pop();seen.add(k)
            todo.extend(adj[k]-seen)
    cp=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    area=np.linalg.norm(cp,axis=1)/2
    assert area.min()>1.e-10
    du,dv=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
    uvarea=abs(du[:,0]*dv[:,1]-du[:,1]*dv[:,0])/2
    density=np.sqrt(uvarea/area)/100
    tags=np.empty(len(f),'U12');tags[:]='?'
    uu=uv.mean(1);uu[:,1]=1024-uu[:,1]
    for k,(x,y,rotate) in rects.items():
        w,h=sizes[k]
        if rotate:w,h=h,w
        select=(uu[:,0]>=x)&(uu[:,0]<x+w)&(uu[:,1]>=y)&(uu[:,1]<y+h)
        tags[select]=k
    print(path.stem,len(f),shells,np.round(dims,3),'uvzero',sum(uvarea<.001),'large faces below 5',sum((area>.042)&(density<5)),flush=True)
    if verbose:
        for k in sorted(set(tags)):
            sel=tags==k
            near=sel & (density<4.999)
            print(' ',k,'%.2f m2, low-res %.2f max %.3f'%(area[sel].sum(),area[near].sum(),max(area[near],default=0)), 'density',np.round(np.percentile(density[sel],[0,50,100]),2))
    return hashlib.sha256(img).hexdigest(),len(f),shells,dims
if __name__=='__main__':
    rows=[audit(p,verbose=True) for p in sorted(Path('out').glob('*.glb'))]
    assert len(set(row[0] for row in rows))==1
    print('Shared JPEG SHA256',rows[0][0])
