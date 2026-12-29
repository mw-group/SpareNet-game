"""Inspect the delivered binary buffers independently of Blender's in-memory data."""
from pathlib import Path
from PIL import Image
import numpy as np
import json,struct,io,hashlib
stats=json.load(open('tmp/board.json'))[2]
order=['van-police','truck-robbers','car-wreck','gate','fence','lamp','lamp-work','rock-a','rock-b','scrub','barrier-arm','booth']
assert set(stats)==set(order)
from layouts import pages
from survey import keys
from itertools import combinations
packed=json.load(open('tmp/pages.json'))
for rects in packed.values():
    for (x,y,w,h),(X,Y,W,H) in combinations(rects.values(),2):
        assert max(x-X-W,X-x-w,y-Y-H,Y-y-h)>=16
import sys
checksums={};density={};panel={};lows={};worst={}

for name,(n,shells,dims,limit) in stats.items():
    buf=Path('out/'+name+'.glb').read_bytes()
    code,ver,length,jlen,jkind=struct.unpack_from('<4sIII4s',buf)
    assert code==b'glTF' and ver==2 and len(buf)==length and jkind==b'JSON'
    doc=json.loads(buf[20:20+jlen])
    blen,bkind=struct.unpack_from('<I4s',buf,20+jlen);data=buf[28+jlen:]
    assert blen==len(data)==doc['buffers'][0]['byteLength'] and bkind==b'BIN\0'
    groups=pages(name)
    used=set()
    assert len(doc['images'])==len(doc['textures'])==3*len(groups) and len(doc['meshes'])==len(doc['nodes'])==1
    assert doc['nodes']==[{'name':name,'mesh':0}]
    assert not any(k in doc for k in ['animations','extensionsUsed','skins','cameras'])
    def view(i):
        d=doc['bufferViews'][i];pos=d['byteOffset'];return data[pos:pos+d['byteLength']]
    def accessor(i):
        d=doc['accessors'][i];a=np.frombuffer(view(d['bufferView']),'<u2' if d['componentType']==5123 else '<f4').reshape(d['count'],-1)
        assert np.all(np.isfinite(a))
        return a
    for i,img in enumerate(doc['images']):
        contents=view(img['bufferView']);im=Image.open(io.BytesIO(contents));assert im.size==(4096,4096)
        page=groups[i//3]
        png=(page=='yard' and i%3==0)
        assert img['mimeType']==('image/png' if png else 'image/jpeg')
        if not png:assert im.format=='JPEG' and im.quantization[0][0]==2
        else:assert im.format=='PNG' and im.mode=='RGBA'
        digest=hashlib.sha256(contents).hexdigest()
        checksums.setdefault((page,i%3),digest)
        assert digest==checksums[page,i%3] and doc['textures'][i]['source']==i
    pos=[];deg=0;zero=0;dupes=set();ntri=0;rates=[];wrong=0
    for p in doc['meshes'][0]['primitives']:
        m=doc['materials'][p['material']];P=m['pbrMetallicRoughness']
        first=P['baseColorTexture']['index']
        assert first%3==0 and m['normalTexture']['index']==first+1
        assert P['metallicRoughnessTexture']['index']==m['occlusionTexture']['index']==first+2
        used.update([first,first+1,first+2])
        assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','TANGENT'}
        attr=lambda k:accessor(p['attributes'][k])
        ix=accessor(p['indices']).reshape(-1,3)
        points=attr('POSITION')[ix].astype(float);pos.extend(points.reshape(-1,3));ntri+=len(ix)
        norm=attr('NORMAL');tex=attr('TEXCOORD_0');tan=attr('TANGENT')
        assert 0<=tex.min() and tex.max()<=1
        assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=.0001)
        assert np.allclose(np.linalg.norm(tan[:,:3],axis=1),1,atol=.0001) and np.all(np.abs(tan[:,3])==1)
        ab,ac=(points[:,1:]-points[:,:1]).transpose(1,0,2)
        cr=np.cross(ab,ac);areas=np.linalg.norm(cr,axis=1)
        wrong+=int(np.sum((cr*norm[ix].mean(1)).sum(1)<=0))
        for g in points:
            key=tuple(sorted(map(tuple,g)))
            assert key not in dupes
            dupes.add(key)
        uv=tex[ix].astype(float);u,v=(uv[:,1:]-uv[:,:1]).transpose(1,0,2)
        ua=abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])
        if first==0 and len(groups)==2:
            tiles={k:window+[None] for k,window in packed[groups[0]].items()}
            regions=keys(uv*4096,tiles)
            for k in tiles:
                if not k.endswith(('.L','.R')):continue
                # Centre-spanning top rails may have x=0. No side panel
                # should ever sample the other side's dirt.
                centres=points[regions==k,:,0].mean(1)
                assert len(centres) and np.all(centres*(-1 if k.endswith('.L') else 1)>=0)
        zero+=int(np.sum(ua<1e-12))
        rates.extend(zip(areas/2,np.sqrt(ua/areas)*40.96))
        deg+=int(np.sum(areas<1e-10))
    print(name,ntri,'/',limit,'tris',shells,'shells',zero,'collapsed uv',wrong,'reversals',deg,'zero area')
    assert used==set(range(len(doc['images'])))
    assert ntri<=limit and not deg and zero==0 and not wrong
    if 'test' not in sys.argv:assert n==ntri
    lo,hi=np.min(pos,axis=0),np.max(pos,axis=0)
    assert np.allclose(hi-lo,np.array(dims)[[0,2,1]]) and abs(lo[1])<1e-6 and np.allclose((hi+lo)[[0,2]],0,atol=1e-5)
    assert any(m['name'].endswith('_shine') for m in doc['materials'])==(name=='lamp-work')
    assert any(m.get('alphaMode')=='MASK' for m in doc['materials'])==(name in ('scrub','fence','gate'))
    area,dens=np.array(rates).T
    ids=np.argsort(dens);mid=np.searchsorted(np.cumsum(area[ids]),area.sum()/2)
    density[name]=dens[ids[mid]]
    worst[name]=dens.min()
    panel[name]=min(dens[area>=.01],default=None)
    lows[name]=round(float(area[dens<8].sum()/area.sum())*100,2)
    print('  measured',round(density[name],3),'min on 100 cm²+',panel[name],'% area below 8',lows[name])
    assert density[name]>=12 and (panel[name] is None or panel[name]>=8)
assert len(checksums)==len(set(checksums.values()))==27
if 'test' in sys.argv:sys.exit()
assert Image.open('out/sheet.png').size[0]==1600
cameras=json.load(open('tmp/cameras.json'))
for nm in ['van-police','truck-robbers','car-wreck','rock-a','rock-b','booth']:
    eye,hit,lens=cameras[nm]
    assert abs(np.linalg.norm(np.array(eye)-hit)-1)<.00001
report=['# Canyon Research Station · Yard','',
'Each texture set has three 4096 × 4096 maps. Base colour is sRGB, normals are tangent space (+Y), and ORM packs occlusion, roughness and metallic in RGB. JPEG quality is 95 with 4:4:4 sampling. The yard set uses RGBA PNG for the cutouts. Only the work lamp glass uses `Depot_shine`.','',
'The two sides of each vehicle have independent body paint and wear. The two rocks share the bluff set. Yard and bluff images are byte-identical within their respective groups.','',
'| Model | Triangles | Limit | Shells | Width × depth × height (m) | Texture sets | Median px/cm | Panel min px/cm |',
'|---|---:|---:|---:|---:|---|---:|---:|']
for name in order:
    n,q,dims,m=stats[name]
    size=' × '.join(f'{d:g}' for d in dims)
    groups=' + '.join(pages(name))
    floor=f'{panel[name]:.1f}' if panel[name] is not None else '—'
    report.append(f'| {name} | {n:,} | {m:,} | {q} | {size} | {groups} | {density[name]:.1f} | {floor} |')
if min(worst.values())>=8:
    report+=['',f'The lowest individual triangle measures {min(worst.values()):.2f} px/cm.']
else:
    report+=['','A few small folded edges fall below 8 px/cm.']
report+=['','Density is measured from exported UV and triangle areas, weighted by surface area. Area density does not measure stretching along individual axes. The panel minimum covers individual triangles of at least 100 cm². Shell counts precede UV and normal splits. Each close view measures one metre along the lens axis to the first surface.','',
'## Close-up limits','',
'Repeated trim, tyre moulds and some sandstone layers are visible up close. Glass reflections are fixed. The mounting hardware retains some intersections at joins.','',
'## Rebuild','',
'Run `node blender.mjs make.py` here. Add `-- masters` to save the high meshes to `tmp/high.blend`. Use `-- roundtrip` to reimport all twelve and `python3 check_mesh.py` for sampled clearance checks. The source art and prompts are in `art/`.']
Path('out/notes.md').write_text('\n'.join(report)+'\n')
