"""Independent GLB readback, including UV containment and welded triangle boundaries.
Run with python3 verify.py after building the models.
"""
import json,hashlib,struct
from pathlib import Path
import numpy as np
from collections import Counter
files=sorted(Path('out').glob('*.glb'))
tiles=json.loads(Path('tmp/tiles.json').read_text())
names=set();hashes=set()
for f in files:
    b=f.read_bytes()
    j=int.from_bytes(b[12:16],'little')
    doc=json.loads(b[20:20+j])
    buf=b[28+j:]
    def extract(i):
        v=doc['bufferViews'][i];off=v.get('byteOffset',0)
        return buf[off:off+v['byteLength']]
    def read(k):
        t=doc['accessors'][k]
        return np.frombuffer(extract(t['bufferView']),dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[t['componentType']]).reshape(t['count'],-1)
    img=extract(doc['images'][0]['bufferView'])
    hashes.add(hashlib.sha256(img).hexdigest())
    assert len(doc['textures'])==len(doc['images'])==1
    assert img[:2]==b'\xff\xd8'
    edges=Counter();total=bad=0;minimum=1000;volume=0
    for node in doc['nodes']:
        mesh=doc['meshes'][node['mesh']]
        pos=node.get('translation',[0,0,0])
        for p in mesh['primitives']:
            attr=p['attributes']
            coord=read(attr['POSITION'])+pos
            tris=read(p['indices']).reshape(-1,3)
            total+=len(tris)
            t=coord[tris]
            areas=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)*.5
            volume+=np.einsum('ij,ij->i',np.cross(t[:,0],t[:,1]),t[:,2]).sum()/6
            minimum=min(areas.min(),minimum)
            u=read(attr['TEXCOORD_0'])[tris]*1024
            match=np.zeros(len(tris),dtype=bool)
            for name,(x,y,w,h) in tiles.items():
                hit=np.all((u>=[x,y])&(u<=[x+w,y+h]),axis=(1,2))
                if hit.any():names.add(name)
                match|=hit
            bad+=sum(~match)
            for row in np.round(t,6):
                a,b,c=[tuple(v) for v in row]
                edges.update([tuple(sorted((a,b))),tuple(sorted((b,c))),tuple(sorted((c,a)))])
    if f.stem=='np-window':
        # The separate two-triangle pane terminates at the four rebate edges.
        assert Counter(edges.values())[3]==4 and all(v in (2,3) for v in edges.values())
        assert node['name']=='pane' and len(tris)==2
        print('np-window has four shared edges at the pane perimeter.')
    else:assert set(edges.values())=={2}
    assert bad==0 and minimum>0 and volume>0
    print(f'{f.stem:13s} {total} tris, {sum(v!=2 for v in edges.values()):2d} open/irregular edges, {bad} outside, min {minimum*1000000:.1f} mm², signed volume {volume:.5f}')
print('Embedded JPEG hashes',hashes,'unused regions',set(tiles)-names)
assert len(hashes)==1 and len(files)==14
assert struct.unpack('>I',Path('out/sheet.png').read_bytes()[16:20])[0]==1600
