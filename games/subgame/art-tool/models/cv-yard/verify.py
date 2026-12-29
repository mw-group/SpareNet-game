"""Independent checks of the actual embedded glTF data, using no Blender state."""
from pathlib import Path
from PIL import Image
import json,struct,io,hashlib
import numpy as np
stats=json.load(open('tmp/board.json'))[2]
png=Path('tmp/yard.png').read_bytes()
assert Image.open(io.BytesIO(png)).size==(1024,1024)
print('Atlas',len(png),'bytes',hashlib.sha256(png).hexdigest())
for name,(n,shells,dims,limit) in stats.items():
    buf=Path('out/'+name+'.glb').read_bytes()
    code,ver,length,jlen,jkind=struct.unpack_from('<4sIII4s',buf)
    assert code==b'glTF' and ver==2 and len(buf)==length and jkind==b'JSON'
    doc=json.loads(buf[20:20+jlen])
    blen,bkind=struct.unpack_from('<I4s',buf,20+jlen);data=buf[28+jlen:]
    assert blen==len(data)==doc['buffers'][0]['byteLength'] and bkind==b'BIN\0'
    assert len(doc['images'])==len(doc['textures'])==len(doc['meshes'])==len(doc['nodes'])==1
    assert set(doc['nodes'][0])=={'name','mesh'} and doc['extensionsUsed']==['KHR_materials_unlit']
    def view(i):
        d=doc['bufferViews'][i];pos=d['byteOffset'];return data[pos:pos+d['byteLength']]
    def accessor(i):
        d=doc['accessors'][i];a=np.frombuffer(view(d['bufferView']),'<u2' if d['componentType']==5123 else '<f4').reshape(d['count'],-1)
        assert np.all(np.isfinite(a))
        return a
    assert view(doc['images'][0]['bufferView'])==png
    pos=[];deg=0;zero=0;dupes=set();ntri=0;rates=[]
    for p in doc['meshes'][0]['primitives']:
        assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        attr=lambda k:accessor(p['attributes'][k])
        ix=accessor(p['indices']).reshape(-1,3)
        points=attr('POSITION')[ix];pos.extend(points.reshape(-1,3));ntri+=len(ix)
        norm=attr('NORMAL');tex=attr('TEXCOORD_0')
        assert 0<=tex.min() and tex.max()<=1
        assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=.0001)
        ab,ac=(points[:,1:]-points[:,:1]).transpose(1,0,2)
        cr=np.cross(ab,ac);areas=np.linalg.norm(cr,axis=1)
        assert np.all((cr*norm[ix[:,0]]).sum(1)>0)
        for g in points:
            key=tuple(sorted(map(tuple,g)))
            assert key not in dupes
            dupes.add(key)
        uv=tex[ix];u,v=(uv[:,1:]-uv[:,:1]).transpose(1,0,2)
        ua=abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])
        zero+=int(np.sum(ua<1e-11))
        for pt,uv0,a0 in zip(points,uv,ua):
            if a0<1.e-11 and 'debug' in __import__('sys').argv:
                print('zero',np.round(pt.mean(0),3),np.round(uv0.mean(0)*1024,2))
        rates.extend(zip(areas/2,np.sqrt(ua/areas)*10.24))
        deg+=int(np.sum(areas<1e-10))
    assert ntri==n<=limit and not deg and zero==0
    lo,hi=np.min(pos,axis=0),np.max(pos,axis=0)
    assert np.allclose(hi-lo,np.array(dims)[[0,2,1]]) and abs(lo[1])<1e-6 and np.allclose((hi+lo)[[0,2]],0,atol=1e-5)
    assert any(m['name'].endswith('_shine') for m in doc['materials'])==(name=='lamp-work')
    rates.sort(reverse=True)
    print(name,n,'tris',shells,'shells',zero,'collapsed uv',np.round([d for a,d in rates[:4]],2),'px/cm')
assert Image.open('out/sheet.png').size[0]==1600
order=['van-police','truck-robbers','car-wreck','gate','fence','lamp','lamp-work','rock-a','rock-b','scrub','barrier-arm','booth']
assert set(stats)==set(order)
report=['# Canyon Research Station · Yard','',
'All twelve GLBs embed the same 1024 × 1024 RGBA PNG. The fence, barbed wire and scrub use alpha cutouts. Only the tripod lamp glass uses `Depot_shine`.','',
'| Model | Triangles | Limit | Loose shells | Width × depth × height (m) |',
'|---|---:|---:|---:|---:|']
for name in order:
    n,q,dims,m=stats[name]
    size=' × '.join(f'{d:g}' for d in dims)
    report.append(f'| {name} | {n:,} | {m:,} | {q} | {size} |')
report+=['','Shells count connected geometry before splitting vertices for UVs and normals. The scrub measurement is its height. The two views on the sheet are scaled to fit.','',
'## Limitations','',
'The shared atlas falls short of 5 px/cm on many large faces. Vehicle sides average about 1 px/cm. Close up, the glass reflections stay fixed and the rock strata repeat. Fine cutouts may thin at distant mip levels.','',
'Separate fittings meet or intersect at their mounts. Visibility and 5 mm clearance checks use sampled rays, so small overlaps can remain.','',
'## Rebuild','',
'Run `node blender.mjs make.py` from the project folder. The build uses the two saved art plates and the installed Python 3 with Pillow and NumPy. Run `node blender.mjs make.py -- roundtrip` for the imported eye-height preview.']
Path('out/notes.md').write_text('\n'.join(report)+'\n')
