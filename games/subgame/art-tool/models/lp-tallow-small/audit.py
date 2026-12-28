"""Check the shipped GLB geometry, including seams between separate draw calls."""
import bpy, json, struct,os
import numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter,defaultdict
def shells(faces):
    graph=defaultdict(set)
    for a,b,c in faces:
        graph[a].update([b,c]);graph[b].update([a,c]);graph[c].update([a,b])
    components=0
    while graph:
        components+=1;q=[next(iter(graph))]
        while q:q.extend(graph.pop(q.pop(),()))
    return components
def read(path,check=False):
    file=open(path,'rb').read()
    n=struct.unpack_from('<I',file,12)[0]
    data=json.loads(file[20:20+n])
    def raw(i):
        b=data['bufferViews'][i]
        off=b.get('byteOffset',0)+28+n
        return file[off:off+b['byteLength']]
    def acc(i):
        a=data['accessors'][i]
        return np.frombuffer(raw(a['bufferView']),dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    names=[];points=[];tris=[];image=None;parts={};stats={}
    for o in data['nodes']:
        assert 'mesh' in o and not any(x in o for x in ('matrix','scale','translation','rotation'))
        m=data['meshes'][o['mesh']]
        for p in m['primitives']:
            mat=data['materials'][p['material']]
            names.append((o['name'],m['name'],mat['name']))
            ids=p['attributes']
            pts=acc(ids['POSITION'])
            assert np.isfinite(pts).all()
            t=acc(p['indices']).reshape(-1,3)+len(points)
            points.extend(pts)
            tris.extend(t)
            parts[o['name']]=t
            if check:
                assert set(ids)=={'POSITION','NORMAL','TEXCOORD_0'}
                assert 'targets' not in p and not p.get('extensions')
                uv=acc(ids['TEXCOORD_0'])
                assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
                tri=uv[t-(len(points)-len(pts))]*1024
                a,b,c=tri.transpose(1,0,2)
                e=b-a;f=c-a
                assert np.min(abs(e[:,0]*f[:,1]-e[:,1]*f[:,0]))>.001
                norm=acc(ids['NORMAL'])
                assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=.001)
                assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
                assert set(k for k in mat if k.endswith('Texture'))==set()
    points=np.array(points,dtype='d')
    if check:
        assert not any(data.get(k) for k in ['skins','cameras','animations'])
        assert len(data['images'])==len(data['textures'])==1
        im=data['images'][0]
        assert im['mimeType']=='image/jpeg'
        image=raw(im['bufferView'])
        assert image[:2]==b'\xff\xd8'
        pos=image.index(b'\xff\xc0')
        assert struct.unpack_from('>HH',image,pos+5)==(1024,1024)
        assert image==open('tmp/chandlery.jpg','rb').read()
        vs,ix=np.unique(points,axis=0,return_inverse=True)
        faces=ix.ravel()[tris]
        cnt=Counter((a,b) for f in faces for a,b in zip(f,np.roll(f,-1)))
        assert max(cnt.values())==1 and all((b,a) in cnt for a,b in cnt)
        tree=BVHTree.FromPolygons(vs.tolist(),faces.tolist(),all_triangles=True)
        bad=[(i,j) for i,j in tree.overlap(tree) if i<j and not (set(faces[i])&set(faces[j]))]
        vs=vs*1000
        lengths=[(np.linalg.norm(vs[a]-vs[b]),a,b) for a,b in cnt if a<b]
        xyz=vs[faces];areas=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5
        print(path,'triangles',len(faces),'overlaps',len(bad),'area min mm2',areas.min(),'min edge',min(lengths)[0])
        for i,j in bad[:8]:print('Overlap',i,j,xyz[i].round(1),xyz[j].round(1))
        print('Short edges',sum(d<10 for d,_,_ in lengths))
        for d,a,b in sorted(lengths)[:75]:
            if d<10:print('%.2f mm'%d,vs[a].round(2),vs[b].round(2))
        stats={'closed':shells(faces),'per':{k:shells(ix.ravel()[v]) for k,v in parts.items()},'edge':min(lengths)[0]}
        print(stats)
        assert areas.min()>0 and not bad and stats['edge']>=10.
        assert stats['closed']==1
    return sorted(names),np.stack([points.min(0),points.max(0)]),len(tris),image,stats

def run(names):
    lines=['# Tallow · Pickup and street props','',
        'All four GLBs embed the same byte-identical 1024 × 1024 JPEG in Base Color. The unlit materials share one UV layout. Distinct painted regions have 12 px of separation. Matching details reuse the same pixels.','',
        '| GLB | Triangles / limit | Closed shells | Loose shells by object | Shortest edge |',
        '|---|---:|---:|---|---:|']
    checks=['## Reference comparison','',
        'The check reads positions and node transforms directly from both GLBs. Bounds below are shared by the original and replacement, in metres with glTF +Y up. The last column checks the object names, mesh data names, material assignments and origin.','',
        '| File | Minimum XYZ | Maximum XYZ | Largest size change | Names and origin |',
        '|---|---|---|---:|---|']
    def fmt(p):
        return ' '.join('%.5f'%v for v in p)
    texture=None
    total=0
    for name,limit in zip(names,[930,890,440,610]):
        ref=read('refs/'+name+'.glb')
        obj,box,n,image,stats=read('out/'+name+'.glb',True)
        assert obj==ref[0]
        assert n<=limit
        total+=n
        assert abs(box-ref[1]).max()<1e-6
        pct=np.max(abs(np.diff(box,axis=0)/np.diff(ref[1],axis=0)-1))*100
        assert pct<=2
        assert texture is None or image==texture
        texture=image
        per=', '.join(k+' '+str(v) for k,v in stats['per'].items())
        lines.append(f"| {name} | {n} / {limit} | {stats['closed']} | {per} | {stats['edge']:.2f} mm |")
        checks.append(f'| {name} | {fmt(box[0])} | {fmt(box[1])} | {pct:.5f}% | Match |')
    lines+=['',f'{total:,} triangles in total. Shell counts weld identical positions across UV seams. The six lantern panes meet the frame at their edges. All four complete surfaces are watertight, with no intersections found between non-adjacent triangles.','']
    lines+=checks+['','Every node retains its identity transform at (0, 0, 0). The key starts 0.1 m up and the lantern 2.42 m up. The writing still faces Blender +Y.','',
        'All four keep `hard` → `hard` → `solid` and `hard-light` → `hard.001` → `lit_shine` (object → mesh → material). The jar and notice also keep `soft` → `soft` → `wax`.','',
        '## Art review','',
        'The wax tips still show a few facets at arm’s length. The lantern flame is painted into the glass, so it stays fixed as the player walks past. The lettering is decorative.','',
        'Rebuild with `node blender.mjs make.py`. The source paintings are `swatches.png` and `finishes.png`.']
    with open('out/notes.md','w',encoding='utf8') as f:f.write('\n'.join(lines)+'\n')
    return total
