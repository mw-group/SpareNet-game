"""Check exported GLBs against the originals, without Blender scene metadata."""
import numpy as np,struct
from pathlib import Path
from survey import read,components
from layout import cells
def image_bytes(path,g):
    buf=Path(path).read_bytes()
    assert len(g['images'])==len(g['textures'])==1
    im=g['images'][0]
    assert im['mimeType']=='image/jpeg'
    v=g['bufferViews'][im['bufferView']]
    p=28+struct.unpack_from('<I',buf,12)[0]+v.get('byteOffset',0)
    data=buf[p:p+v['byteLength']]
    assert data[:2]==b'\xff\xd8'
    sof=data.index(b'\xff\xc0')
    assert struct.unpack_from('>HH',data,sof+5)==(1024,1024)
    return data
def labels(g):
    meshes=g['meshes']
    return [(n['name'],meshes[n['mesh']]['name'],[g['materials'][p['material']]['name'] for p in meshes[n['mesh']]['primitives']]) for n in g['nodes'] if 'mesh' in n]
def fmt(v):
    return ' × '.join(f'{n:.4f}' for n in v)
def audit(limit):
    lines=[];boxes=[];atlas=Path('tmp/shore.jpg').read_bytes()
    alluv=[];used=set()
    for name,maximum in limit.items():
        path='out/'+name+'.glb'
        g,v,f,access=read(path)
        old,ref,_,_=read('refs/'+name+'.glb')
        assert len(f)<=maximum and labels(g)==labels(old)==[('hard','hard',['solid'])]
        assert g['nodes']==old['nodes']==[{'mesh':0,'name':'hard'}]
        assert len(g['materials'])==1 and 'baseColorTexture' in g['materials'][0]['pbrMetallicRoughness']
        assert not any(key in g for key in ['cameras','skins','animations','extensionsUsed'])
        p=g['meshes'][0]['primitives'][0]
        assert 'targets' not in p and p.get('mode',4)==4
        assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        uv=access(p['attributes']['TEXCOORD_0'])
        norms=access(p['attributes']['NORMAL'])
        assert abs(np.linalg.norm(norms,axis=1)-1).max()<.0001
        assert np.isfinite(uv).all() and np.isfinite(v).all()
        assert image_bytes(path,g)==atlas
        lo=v.min(0);hi=v.max(0)
        err=max(abs(lo-ref.min(0)).max(),abs(hi-ref.max(0)).max())
        assert err<.00001
        # Check every face against the registered atlas swatches, including
        # all repeated and reflected uses of the same strip.
        low=uv[f].min(1)*1024;high=uv[f].max(1)*1024
        matched=np.zeros(len(f),int)
        for key,(x,y,w,h) in cells.items():
            inside=((low>=[x+5.999,y+5.999]).all(1)&(high<=[x+w-5.999,y+h-5.999]).all(1))
            if inside.any():used.add(key)
            matched+=inside
        assert np.all(matched==1)
        a,b,c=v[f].transpose((1,0,2))
        shortest=min(np.linalg.norm(e,axis=1).min() for e in [b-a,c-a,c-b])
        assert shortest>.01
        assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-8
        cs=components(v,f)
        if name=='canoe':canoe=(v,f,uv)
        if name=='canoe2':
            assert (canoe[0]==v).all() and (canoe[1]==f).all()
            assert np.isclose(canoe[2][:,0],uv[:,0]).all()
            assert np.allclose((canoe[2]-uv)[:,1]%1,0,atol=1e-5) or np.allclose(np.minimum(abs(canoe[2]-uv),abs(abs(canoe[2]-uv)-94/1024)),0,atol=1e-5)
        print('PASS',name,len(f),'triangles',len(cs),'shells, max AABB difference',err)
        lines.append(f'| {name} | {len(f)} / {maximum} | {len(cs)} | {fmt(hi-lo)} | {err*1000:.3f} | match | match |')
    assert used==set(cells)
    notes="""# Ebbcourt at low tide

The build read each exported GLB and its counterpart in `refs/`. Dimensions are in metres along Blender X, Y and Z. The error column gives the largest change among all six bounding planes in millimetres. Shells count connected surfaces after welding coincident positions to ignore UV and normal splits.

| Asset | Triangles / limit | Shells | Dimensions | Box error (mm) | Names | Origin |
| --- | ---: | ---: | --- | ---: | --- | --- |
""" + '\n'.join(lines)+"""

All eight pairs have the same single object and mesh `hard`, material `solid` and identity node transform at (0, 0, 0). The GLBs use +Y up. Each contains positions, normals and one UV set. The two canoe meshes are identical. Only the hull paint coordinates change.

The embedded 1024 × 1024 base color JPEG matches byte for byte across the set. The atlas uses a 6 px bleed on each side of each swatch, leaving 12 px between distinct designs. Repeated boards, foliage and mirrored surfaces reuse UV space. The models have no vertex colors, morph targets, compression extensions, lights or cameras.

## Review

I checked unlit views of the exported files from both sides, the ends, three-quarter angles and at projected game sizes through 80 m. The sheet adds soft shadows on the backdrop. Embedded joints have open ends where covered, and a visibility pass removes fully buried triangles. The spacing check samples four points per triangle, so it cannot rule out every small contact along a joint.

The arch foliage looks angular up close, and the rope and sail markings lose definition at the far end of the range.

Rebuild from the project folder with `node blender.mjs make.py`.
"""
    Path('out/notes.md').write_text(notes)
