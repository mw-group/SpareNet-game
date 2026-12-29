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
    assert len(root['nodes'])==len(root['materials'])==len(root['meshes'])==1 and len(root['images'])==len(root['textures'])==3
    assert not ({'scale','matrix','translation','rotation'} & set(root['nodes'][0]))
    assert not ({'cameras','animations','skins'}&set(root))
    assert 'KHR_draco_mesh_compression' not in root.get('extensionsUsed',[])
    assert root['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']==0
    assert root['images'][0]['mimeType']=='image/jpeg'
    def buffer(i):
        info=root['bufferViews'][i]
        pos=start+info.get('byteOffset',0)
        return raw[pos:pos+info['byteLength']]
    m=root['materials'][0];assert m['name']=='Station'
    assert m['normalTexture']['index']==1 and m['occlusionTexture']['index']==2
    assert m['pbrMetallicRoughness']['metallicRoughnessTexture']['index']==2
    jp=[buffer(root['images'][root['textures'][i]['source']]['bufferView']) for i in range(3)]
    for s,k in zip(jp,['albedo','normal','orm']):
        assert s==Path('hd/'+k+'.jpg').read_bytes()
        j=s.index(b'\xff\xc0')
        assert struct.unpack_from('>HH',s,j+5)==(4096,4096)
    jpeg=b''.join(jp)
    assert jpeg[:2]==b'\xff\xd8'
    def arr(i):
        info=root['accessors'][i]
        return np.frombuffer(buffer(info['bufferView']),dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[info['componentType']],offset=info.get('byteOffset',0)).reshape(info['count'],-1)
    a=root['meshes'][0]['primitives']
    assert len(a)==1 and 'targets' not in a[0]
    t=a[0]['attributes']
    assert set(t)=={'POSITION','NORMAL','TEXCOORD_0','TANGENT'}
    tang=arr(t['TANGENT'])
    assert np.isfinite(tang).all() and (abs(tang[:,3])==1.).all()
    assert abs(np.linalg.norm(tang[:,:3],axis=1)-1).max()<.001
    assert root['nodes'][0]['name']==path.stem
    return jpeg,arr(t['POSITION']),arr(t['NORMAL']),arr(t['TEXCOORD_0']),arr(a[0]['indices']).reshape(-1,3)
def audit(path,spec=None,verbose=False):
    img,p,n,t,f=streams(path)
    xyz=p[f].astype(float);uv=t[f].astype(float)*4096
    assert np.isfinite(p).all() and np.isfinite(n).all() and np.isfinite(t).all()
    assert np.max(abs(np.linalg.norm(n,axis=1)-1))<.001 and t.min()>0 and t.max()<1
    dims=np.ptp(p,axis=0)[[0,2,1]]
    mid=(p.max(0)+p.min(0))*.5
    assert abs(p[:,1].min())<.00001 and max(abs(mid[0]),abs(mid[2]))<.00001
    if spec:
        assert (np.abs(dims/np.array(spec[:3])-1)<.0001).all() and len(f)<=spec[3],(path,dims,len(f))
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
    assert uvarea.min()>.00001,(path,"collapsed UVs",uvarea.min())
    tags=np.empty(len(f),'U12');tags[:]='?'
    uu=uv.mean(1);uu[:,1]=4096-uu[:,1]
    for k,(x,y,rotate) in rects.items():
        w,h=sizes[k]
        if rotate:w,h=h,w
        select=(uu[:,0]>=x)&(uu[:,0]<x+w)&(uu[:,1]>=y)&(uu[:,1]<y+h)
        tags[select]=k
    print(path.stem,len(f),shells,np.round(dims,3),'uvzero',sum(uvarea<.001),'large faces below 12',sum((area>.042)&(density<12)),flush=True)
    assert '?' not in tags
    if verbose:
        for k in sorted(set(tags)):
            sel=tags==k
            near=sel & (density<11.999)
            if area[near].sum()>.01:print(' ',k,'%.2f m2, low-res %.2f max %.3f'%(area[sel].sum(),area[near].sum(),max(area[near],default=0)), 'density',np.round(np.percentile(density[sel],[0,50,100]),2))
    return hashlib.sha256(img).hexdigest(),len(f),shells,dims
def report(specs,stats):
    rows=['# Canyon Research Station · Cover', '',
        'Each GLB embeds the same three 4096 × 4096 JPEGs at quality 95. Base colour is sRGB. The tangent normal uses +Y. The linear ORM channels are occlusion, roughness and metallic, in that order. The shared material is Station.',
        '', '| Model | Triangles | Budget | Loose shells | Width × depth × height (m) |',
        '| --- | ---: | ---: | ---: | --- |']
    images=set()
    for name,limits in specs.items():
        sha,n,count,dims=audit(Path('out')/(name+'.glb'),limits)
        assert stats[name]==(n,count,0,0),(name,n,count,stats[name])
        images.add(sha)
        size=' × '.join(f'{u:.2f}' for u in dims)
        rows.append(f'| {name} | {n:,} | {limits[3]:,} | {count} | {size} |')
    assert len(images)==1
    assert struct.unpack_from('>I',Path('out/sheet.png').read_bytes(),16)[0]==1600
    rows+=['','Shells count connected surfaces after joining UV splits by position. The trolley contains 100 individual ingots. Each pallet is one connected piece with open fork channels. All ten are static and stand on their bottom centres.',
           '', '## Close-up limits','',
           'The 20-pixel gutters separate reusable material strips. Grain, chips and sack folds repeat. Contact shade is averaged across shared surfaces. A few narrow bevels, cloth ends and undersides fall below 12 px/cm.',
           '', 'Rebuild with `node blender.mjs make.py` from the project root. The high meshes are saved in `hd/masters.blend`. The per-texel relief, curvature and occlusion sources are in `hd/relief/`.']
    Path('out/notes.md').write_text('\n'.join(rows)+'\n')
    print('Checked all ten GLBs. Shared JPEG set SHA256',images.pop())
if __name__=='__main__':
    rows=[audit(p,verbose=True) for p in sorted(Path('out').glob('*.glb'))]
    assert len(set(row[0] for row in rows))==1
    print('Shared JPEG SHA256',rows[0][0])
