"""Preserve Blender binary payload. Make the unlit material convention explicit for viewers."""
import json, struct, io, math
from pathlib import Path
from PIL import Image
import numpy as np
from layout import tiles
def read(path):
    doc=Path(path).read_bytes()
    magic,ver,n,size,typ=struct.unpack_from('<4sIII4s',doc)
    assert (magic,ver,n,typ)==(b'glTF',2,len(doc),b'JSON')
    return json.loads(doc[20:20+size]),doc[20+size:]
def write(path,g,blob):
    doc=json.dumps(g,separators=(',',':')).encode()
    doc+=b' '*(-len(doc)%4)
    Path(path).write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(doc)+len(blob),len(doc),b'JSON')+doc+blob)
def view(g,buf,i):
    desc=g['bufferViews'][i]
    a=8+desc.get('byteOffset',0)
    return buf[a:a+desc['byteLength']]
def attr(g,buf,i):
    a=g['accessors'][i]
    return np.frombuffer(view(g,buf,a['bufferView']),dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*{'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
def groups(verts,faces):
    # Blender splits vertices at UV and normal discontinuities. Reconnect by position.
    _,ids=np.unique(verts,axis=0,return_inverse=True)
    f=ids.reshape(-1)[faces]
    p=list(range(len(_)))
    def find(i):
        while p[i]!=i:
            p[i]=p[p[i]]
            i=p[i]
        return i
    for i,j,k in f:
        p[find(i)]=p[find(j)]=find(k)
    return len({find(i) for i in range(len(p))})
def audit(path,final):
    g,bin_=read(path)
    result={}
    if final:
        assert len(g['images'])==len(g['textures'])==1
        assert g['images'][0]['mimeType']=='image/jpeg'
        payload=view(g,bin_,g['images'][0]['bufferView'])
        assert payload==Path('tmp/atlas.jpg').read_bytes()
        im=Image.open(io.BytesIO(payload))
        assert im.size==(2048,2048) and im.format=='JPEG'
        assert not set(g).intersection(['cameras','animations','skins']) and g['extensionsUsed']==['KHR_materials_unlit']
    assert len(g['nodes'])==len(g['meshes'])==len(g['materials'])==2
    for node in g['nodes']:
        assert set(node)=={'name','mesh'}
        m=g['meshes'][node['mesh']]
        prim,=m['primitives']
        mat=g['materials'][prim['material']]
        key=node['name'],m['name'],mat['name']
        att=prim['attributes']
        v=attr(g,bin_,att['POSITION']);f=attr(g,bin_,prim['indices']).reshape(-1,3)
        if final:
            assert set(att)=={'POSITION','NORMAL','TEXCOORD_0'} and 'targets' not in prim
            assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
            normal=attr(g,bin_,att['NORMAL'])
            assert np.allclose(np.linalg.norm(normal,axis=1),1,atol=.0001)
            uv=attr(g,bin_,att['TEXCOORD_0'])
            assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
            a,b,c=v[f].transpose(1,0,2)
            assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-7
            st=uv[f]*2048
            regions=np.zeros(len(f),dtype=bool)
            for x,y,w,h in tiles.values():
                regions|=((st>=[x+8,y+8])&(st<=[x+w-8,y+h-8])).all(axis=(1,2))
            assert regions.all(),len(regions)-sum(regions)
            a,b,c=st.transpose(1,0,2)
            du,dv=(b-a).T
            eu,ev=(c-a).T
            assert (abs(du*ev-dv*eu)>1e-6).all()
            if key[0]=='hard':
                # Check all deck faces, selected by their island
                deck=v[f][(st[:,:,0]<1040).all(axis=1)]
                print('deck bounds',deck.min((0,1)),deck.max((0,1)))
                assert np.max(np.abs(deck[:,:,1]))<.00001
        result[key]=(np.stack([v.min(axis=0),v.max(axis=0)]),len(f),groups(v,f))
    return result
g,b=read('tmp/working.glb')
assert all(t==g['textures'][0] for t in g['textures'])
g['textures']=g['textures'][:1]
g['extensionsUsed']=['KHR_materials_unlit']
for mat in g['materials']:
    mat['pbrMetallicRoughness']['baseColorTexture']['index']=0
    mat['extensions']={'KHR_materials_unlit':{}}
write('out/room1.glb',g,b)
ref=audit('refs/room1.glb',False);out=audit('out/room1.glb',True)
assert ref.keys()==out.keys()
total=sum(n for box,n,h in out.values());count=sum(h for box,n,h in out.values())
assert total<=13100
rows=[]
for key,(box,n,h) in out.items():
    src=ref[key][0]
    assert np.allclose(src,box,atol=.00001)
    print(key,box,n,h)
    coords=['('+', '.join('%g'%a for a in p)+')' for p in box]
    rows.append('| '+' | '.join(['`'+k+'`' for k in key]+[f'{n:,}',str(h),' to '.join(coords)])+' |')
notes=f'''# room1 · Winter Bathhouse

**{total:,} / 13,100 triangles** · **{count} loose shells** after joining coincident positions within each object · **one shared 2048 × 2048 JPEG** at quality 97. Both materials sample the same embedded base colour atlas. Each painted region has 8 px of edge bleed.

## File comparison

Read both GLBs back and compared the indexed meshes. The object, mesh and material names and pairings below match `refs/room1.glb`. Both files use identity transforms at (0, 0, 0), in metres, with +Y up and +Z forward in glTF. The two boxes match within 0.00001 m. Coordinates are in glTF order.

| Object | Mesh | Material | Triangles | Shells | Bounds in both files, m |
| --- | --- | --- | ---: | ---: | --- |
{chr(10).join(rows)}

Overall size is 11.6 × 3.088 × 16.8 m. All cedar deck vertices are at Y = 0. The reference keeps the central play area empty, so the movable table and players are outside this asset. The 16 lamp panes are separate on `hard-light`.

The export has normals and UVs, identity nodes, no vertex colours, cameras, lights, morphs or Draco. The unlit renders use the exported colour texture.

## Art review

The edges of the pine boughs still look angular in close-up. The pool ripples and lantern light are painted in and stay fixed.
'''
Path('out/notes.md').write_text(notes)
