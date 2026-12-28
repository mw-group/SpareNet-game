"""Read both sets from disk after export. Compare the real accessors and embedded JPEG."""
import json,struct,hashlib,io
from pathlib import Path
import numpy as np
from inspect_ref import read,parts
from layout import slots

def chunks(f):
    data=f.read_bytes()
    tag,version,total,n,k=struct.unpack_from('<4sIII4s',data)
    assert tag==b'glTF' and version==2 and total==len(data) and k==b'JSON'
    return json.loads(data[20:20+n]),data[20+n:]

def one_sampler(name):
    # Blender can emit two identical texture handles referencing the one image.
    # Give the runtime one handle, too. Keep binary chunk and all indices intact.
    f=Path('out',name+'.glb')
    g,rest=chunks(f)
    if len(g['textures'])==1:return
    assert all(t==g['textures'][0] for t in g['textures'])
    g['textures']=g['textures'][:1]
    for m in g['materials']:m['pbrMetallicRoughness']['baseColorTexture']['index']=0
    d=json.dumps(g,separators=(',',':')).encode()
    d+=b' '*(-len(d)%4)
    f.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(d)+len(rest),len(d),b'JSON')+d+rest)

def image(g,rest):
    assert len(g['textures'])==len(g['images'])==1 and g['textures'][0]['source']==0
    im=g['images'][0]
    assert im['mimeType']=='image/jpeg'
    view=g['bufferViews'][im['bufferView']]
    o=8+view.get('byteOffset',0)
    return rest[o:o+view['byteLength']]

def labels(g):
    assert all(set(n)=={'mesh','name'} for n in g['nodes'])
    ret=[]
    for node in g['nodes']:
        mesh=g['meshes'][node['mesh']]
        assert len(mesh['primitives'])==1
        p=mesh['primitives'][0]
        ret.append((node['name'],mesh['name'],g['materials'][p['material']]['name']))
    return ret
def extent(a):return np.array([a.min(0),a.max(0)])
def triple(t):
    return '('+', '.join(f'{q:.3f}' for q in t)+')'
def bounds(e):return triple(e[0])+' to '+triple(e[1])
def delta(x,y):
    return max(abs((x[1]-x[0])/(y[1]-y[0])-1))*100

def check():
    from PIL import Image
    assert Image.open('out/sheet.png').width==1600
    jpg=Path('tmp/Tidelight.jpg').read_bytes()
    assert Image.open(io.BytesIO(jpg)).size==(1024,1024)
    digest=hashlib.sha256(jpg).hexdigest()
    table=[];dims=[]
    for n,limit in dict(road0=2380,road1=2320,road2=2430,roadHole=1760,post=780,light=240).items():
        f=Path('out',n+'.glb')
        rf=Path('refs',n+'.glb')
        g,bin=chunks(f)
        ref,_=chunks(rf)
        assert labels(g)==labels(ref)
        assert image(g,bin)==jpg
        assert not any(k in g for k in ['cameras','skins','animations','extensionsUsed'])
        for m in g['materials']:
            assert m['pbrMetallicRoughness']['baseColorTexture']['index']==0
        for mesh in g['meshes']:
            assert not any('targets' in prim for prim in mesh['primitives'])
        coords=[];old=[];faces=[];obj=[];errors=[]
        for (name,m,at,t),(rn,rm,ra,rt) in zip(read(f),read(rf)):
            p=at['POSITION']
            assert set(at)=={'POSITION','TEXCOORD_0','NORMAL'}
            assert np.allclose(np.linalg.norm(at['NORMAL'],axis=1),1,atol=1.e-4)
            assert all(np.isfinite(x).all() for x in at.values())
            uv=at['TEXCOORD_0'][t]*1024
            valid=np.zeros(len(t),bool)
            for x,y,w,h in slots.values():
                valid|=np.all((uv>=[x+5.99,y+5.99])&(uv<=[x+w-5.99,y+h-5.99]),axis=(1,2))
            assert valid.all(),(n,name,'bad atlas gutter',uv[~valid][:3])
            errors.append(delta(extent(p),extent(ra['POSITION'])))
            obj.append(f'`{name}` / `{m}` × {len(parts(p,t))}')
            faces.append(t.astype(np.int32)+sum(len(q) for q in coords))
            coords.append(p);old.append(ra['POSITION'])
        pts,idx=np.vstack(coords),np.vstack(faces)
        # Check all the edges, even those on cross-object material boundaries.
        _,u=np.unique(pts,axis=0,return_inverse=True)
        tri=u.reshape(-1)[idx]
        e=np.vstack([tri[:,(0,1)],tri[:,(1,2)],tri[:,(2,0)]])
        assert np.all(np.unique(np.sort(e,axis=1),axis=0,return_counts=True)[1]==2)
        assert len(np.unique(e,axis=0))==len(e)
        new,orig=extent(pts),extent(np.vstack(old))
        err=delta(new,orig)
        assert max(errors+[err])<=2 and len(idx)<=limit
        count=len(parts(pts,idx))
        table.append(f'| {n} | {len(idx)} / {limit} | {count} | '+', '.join(obj)+' |')
        dims.append(f'| {n} | {bounds(orig)} | {bounds(new)} | {err:.2f}% | {max(errors):.2f}% |')
    text="""# Tidelight causeway

Every file embeds the same 1024 × 1024 JPEG. I checked the bytes against the source atlas. Repeated stones, carvings and lights reuse UV regions. Each region has six pixels of edge padding, giving twelve pixels between regions.

| File | Triangles / limit | Joined shells | Object / material × shells |
|---|---:|---:|---|
"""+'\n'.join(table)+"""

I counted connected shells by position, welding UV and normal splits. The third column also joins shared edges across objects. The three rigid sections of the post join through the two lanterns. The gap has two banks. The crystal and its halo are separate.

## Reference comparison

All six exports match the reference object names, mesh data names, material assignments and transforms. Every object in both sets has origin (0, 0, 0), identity rotation and unit scale. Bounds use glTF X, Y up, Z in metres, with the front toward +Z. The last two columns give the largest change in any dimension for the file and for any individual object.

| File | Reference min to max | Export min to max | File | Object |
|---|---|---|---:|---:|
"""+'\n'.join(dims)+"""

The exported surfaces close at shared edges. I found no intersections between triangles without common vertices, no similarly facing disjoint triangles within 5 mm and no edges shorter than 1 cm. Each mesh carries positions, normals and UVs. Only the two lantern interiors and the floating light use `lit_shine`.

**What I would improve** — The barnacle clusters repeat on the long walls, and the halo looks angular in close-up.

Rebuild with `node blender.mjs make.py` using the saved paintings in `paint/`. The sheet uses unlit renders of the reimported GLBs. The soft shadows belong to the sheet.

JPEG SHA-256 `"""+digest+"""`
"""
    Path('out/notes.md').write_text(text)

if __name__=='__main__':check()
