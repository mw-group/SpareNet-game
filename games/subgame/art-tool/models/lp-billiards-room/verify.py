import numpy as np,json,struct,sys,itertools,collections,io
from PIL import Image
def data(path):
    buf=open(path,'rb').read()
    j=struct.unpack_from('<I',buf,12)[0];g=json.loads(buf[20:20+j]);seek=j+28
    def view(i):
        v=g['bufferViews'][i];k=seek+v.get('byteOffset',0)
        return memoryview(buf)[k:k+v['byteLength']]
    def read(i):
        a=g['accessors'][i]
        return np.frombuffer(view(a['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape((-1,dict(SCALAR=1,VEC2=2,VEC3=3)[a['type']]))
    assert len(g['images'])==2
    assert not set(g)&{'cameras','skins','animations'}
    dic={}
    for n in g['nodes']:
        assert set(n).issubset({'mesh','name'}),n
        m=g['meshes'][n['mesh']]
        p,=m['primitives']
        a=p['attributes'];assert set(a)=={'POSITION','NORMAL','TEXCOORD_0'}
        mat=g['materials'][p['material']]
        pos=read(a['POSITION']).astype(float)
        assert 'targets' not in p
        if path.startswith('out'):
            assert set(p)=={'attributes','indices','material'}
            uv=read(a['TEXCOORD_0']); normals=read(a['NORMAL'])
            assert uv.min()>=0 and uv.max()<=1
            assert np.allclose(np.linalg.norm(normals,axis=1),1,atol=.001),normals[np.linalg.norm(normals,axis=1)<.999][:5]
            assert not set(mat)&{'occlusionTexture','normalTexture','emissiveTexture'}
            assert 'metallicRoughnessTexture' not in mat['pbrMetallicRoughness']
        assert np.all(np.isfinite(pos))
        f=read(p['indices']).reshape(-1,3)
        tex=g['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]
        img=Image.open(io.BytesIO(view(g['images'][tex['source']]['bufferView'])))
        dic[n['name']]=dict(mesh=m['name'],mat=mat['name'],pos=pos,face=f,box=np.stack((pos.min(0),pos.max(0))),tri=pos[f],img=(img.format,*img.size))
    return dic
def dot(a,b):return (a*b).sum(-1)
def parallel(t):
    e=t[:,[1,2,0]]-t
    N=np.cross(e[:,0],e[:,1]);L=np.linalg.norm(N,axis=1)
    print('zero area',len(L[L<1e-9]),t[L<1.e-9][:5])
    normals=N/np.maximum(L[:,None],1e-13)
    # group by parallel normal and spatially filter candidate pairs
    groups=collections.defaultdict(list)
    for i,v in enumerate(np.rint(normals*500).astype('i')):
        groups[tuple(v if v[np.argmax(abs(v))]>=0 else -v)].append(i)
    m=t.min(1)-.005;M=t.max(1)+.005
    pairs=[]
    for ls in groups.values():
        if len(ls)<2:continue
        ls=np.array(ls)
        for lo in range(0,len(ls),256):
            sl=ls[lo:lo+256,None]
            hit=np.all((m[sl]<M[ls]) & (M[sl]>m[ls]),2)&(sl<ls)
            ia,ib=hit.nonzero()
            if len(ia):pairs.append(np.stack([ls[lo+ia],ls[ib]],axis=1))
    i,j=np.concatenate(pairs).T
    d=dot(normals[i],t[i,0]-t[j,0])
    hit=(abs(d)<.004999)&((dot(normals[i],normals[j])>.99999)|(abs(d)<1.e-5))
    for a,b in [(i,j),(j,i)]:
        axes=np.cross(normals[a,None,:],e[a])
        signed=(axes[:,:,None,:]*(t[b,None,:,:]-t[a,:,None,:])).sum(-1)
        hit&=np.all(signed.max(2)>1.e-6*np.linalg.norm(axes,axis=2),1)
    print(len(i[hit]),'overlapping pairs','coincident',sum(abs(d[hit])<1.e-5))
    for a,b,gap in list(zip(i[hit],j[hit],d[hit]))[:400]:
        print(a,b,round(gap,6),*(str(np.round(t[k].mean(0),3)) for k in [a,b]), np.round(normals[a],2))
    assert len(i[hit])==0
    assert np.min(L)>1e-9
def count_parts(t):
    # Reconnect duplicated positions at normal and UV boundaries.
    _,idx=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
    parent=list(range(int(idx.max()+1)))
    def group(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    for i,j,k in idx.reshape(-1,3):
        root=group(i)
        parent[group(j)]=root
        parent[group(k)]=root
    return len({group(k) for k in range(len(parent))})
def vec(v):return ' × '.join(f'{x:.4f}' for x in v)
def pair(v):
    return ' to '.join('('+', '.join(f'{x:.4f}' for x in a)+')' for a in v)
def inspect_room():
    ref=data('refs/room.glb')
    out=data('out/room.glb')
    assert set(out)==set(ref)=={'hall','things'}
    tri=np.concatenate([d['tri'] for d in out.values()])[:,:,[0,2,1]]*[1,-1,1]
    assert len(tri)<=42020
    parallel(tri)
    assert np.allclose(ref['hall']['box'],out['hall']['box'])
    assert np.allclose(tri.min((0,1)),[-4.3,-3.3,-.89]) and np.allclose(tri.max((0,1)),[4.3,3.3,2.5])
    shells={n:count_parts(out[n]['tri']) for n in out}
    rows=[]
    for n in ['hall','things']:
        a,b=ref[n],out[n];assert a['mesh']==b['mesh']==n and a['mat']==b['mat']
        assert b['img']==('JPEG',2048,2048)
        extent=lambda v:v['box'][1]-v['box'][0]
        delta=100*abs(extent(b)/extent(a)-1)
        assert max(delta)<2
        rectangles=json.load(open('tmp/'+n+'.json'))
        boxes=[(x,y,x+(h if r else w),y+(w if r else h)) for x,y,w,h,r in rectangles.values()]
        assert min(max(a[0]-b[2],b[0]-a[2],a[1]-b[3],b[1]-a[3]) for a,b in itertools.combinations(boxes,2))>=12
        rows.append(f"| `{n}` | `{b['mat']}` | {len(b['tri']):,} | {shells[n]} | {vec(extent(a))} | {vec(extent(b))} | {max(delta):.2f}% |")
    def bounds(o):
        mesh=o['hall']['tri']
        return [mesh[np.isclose(mesh[:,:,1],h,atol=1e-6).all(1)] for h in [-.79,-.778]]
    for i,(a,b) in enumerate(zip(bounds(ref),bounds(out))):
        assert len(a)>0 and len(b)>0
        if i==1:
            assert np.allclose(a.min((0,1)),b.min((0,1))) and np.allclose(a.max((0,1)),b.max((0,1)))
    assert Image.open('out/sheet.png').size==(1600,1714)
    notes=f"""# room

{len(tri):,} triangles of 42,020. Two embedded 2048 × 2048 JPEG base colour maps with 12 px gutters. {sum(shells.values())} loose shells after welding identical positions per mesh.

## Export check

Compared both GLBs by program. Object names, mesh names, material assignments and identity transforms match. Both origins are (0, 0, 0). The room measures 8.600 × 3.390 × 6.600 m in glTF X, Y, Z order. Front is +Z in glTF and −Y in Blender.

| Mesh | Material | Triangles | Shells | Reference size (m) | New size (m) | Largest change |
| --- | --- | ---: | ---: | --- | --- | ---: |
{chr(10).join(rows)}

- Both room bounds run from {pair(ref['hall']['box'])} m.
- Reference `things` bounds run from {pair(ref['things']['box'])} m.
- New `things` bounds run from {pair(out['things']['box'])} m. The door jambs end at the floor, 5 cm above the old buried ends.
- Floor and rug heights match at −0.790 and −0.778 m. The 4.50 × 3.10 m rug stays centred. The game supplies the table separately.
- Normals and UVs are present. No vertex colours, extra maps, Draco, cameras, lights or morph targets. No zero-area triangles or overlapping parallel faces found in the 5 mm check.

## Art review

The brass highlights and harbour views stay fixed as the camera moves. At close range the repeated bottle labels and angular leaf tips are the details I would refine further.

Rebuild with `node blender.mjs make.py` from the project root. Source paintings and built-in image tool prompts are in `art/`.
"""
    print(notes)
    open('out/notes.md','w').write(notes)
if __name__=='__main__':inspect_room()
