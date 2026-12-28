"""Compare the serialized GLB pairs. Run by make.py after final export."""
import numpy as np
import json,struct,hashlib
from pathlib import Path
from collections import Counter
from layout import tiles
limits={'door':[930,870,820],'home':[880,830,780],'parcel':[470,420,380]}

def chunks(path):
    data=path.read_bytes()
    h,version,size,n,typ=struct.unpack_from('<4sIII4s',data)
    assert h==b'glTF' and version==2 and size==len(data) and typ==b'JSON'
    return json.loads(data[20:20+n]),data[20+n:]

def coalesce(path):
    # Blender duplicates sampler references for different material slots.
    j,tail=chunks(path)
    assert all(t==j['textures'][0] for t in j['textures'])
    j['textures']=j['textures'][:1]
    for m in j['materials']:m['pbrMetallicRoughness']['baseColorTexture']['index']=0
    b=json.dumps(j,separators=(',',':')).encode()
    b+=b' '*(-len(b)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(tail)+len(b),len(b),b'JSON')+b+tail)

def read(path,verify):
    g,raw=chunks(path)
    def view(idx):
        v=g['bufferViews'][idx];a=8+v.get('byteOffset',0)
        return raw[a:a+v['byteLength']]
    def data(idx):
        a=g['accessors'][idx]
        return np.frombuffer(view(a['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    parts={};tex=None
    if verify:
        assert not any(q in g for q in ['cameras','animations','skins','extensionsUsed','extensionsRequired'])
        assert len(g['images'])==len(g['textures'])==1 and g['images'][0]['mimeType']=='image/jpeg'
        tex=view(g['images'][0]['bufferView'])
        assert tex.startswith(b'\xff\xd8') and tex.endswith(b'\xff\xd9')
        assert tex==Path('tmp/postal.jpg').read_bytes()
        marker=tex.find(b'\xff\xc0')
        if marker<0:marker=tex.find(b'\xff\xc2')
        assert marker>0 and struct.unpack_from('>HH',tex,marker+5)==(1024,1024)
        assert len(g['materials'])==len(g['meshes'])==2 and len(g['nodes'])==2
        for m in g['materials']:
            assert m['pbrMetallicRoughness']['baseColorTexture']['index']==0
            assert not set(m).intersection(['normalTexture','occlusionTexture','emissiveTexture'])
    for node in g['nodes']:
        assert set(node)=={'name','mesh'}
        mesh=g['meshes'][node['mesh']]
        assert len(mesh['primitives'])==1
        p=mesh['primitives'][0];a=p['attributes']
        signatures=(node['name'],mesh['name'],g['materials'][p['material']]['name'])
        v=data(a['POSITION']).astype('d');faces=data(p['indices']).reshape(-1,3)
        if verify:
            assert set(a)=={'POSITION','NORMAL','TEXCOORD_0'} and 'targets' not in p and p.get('mode',4)==4
            assert np.allclose(np.linalg.norm(data(a['NORMAL']),axis=1),1,atol=1e-4)
            uv=data(a['TEXCOORD_0'])*1024
            ok=np.zeros(len(faces),bool)
            for x,y,w,h in tiles.values():
                inside=((uv>=[x+4.99,y+4.99])&(uv<=[x+w-4.99,y+h-4.99])).all(1)
                ok|=inside[faces].all(1)
            assert ok.all(),(path,'atlas gutter violated',uv[faces[~ok]][:2])
            a,b,c=uv[faces].transpose(1,0,2)
            area=abs((b-a)[:,0]*(c-a)[:,1]-(c-a)[:,0]*(b-a)[:,1])
            assert area.min()>.001
        parts[signatures]=v[faces]
    return parts,tex

def shell_count(f,closed=False):
    vertices,ids=np.unique(f.reshape(-1,3),axis=0,return_inverse=True)
    ids=ids.reshape(-1,3)
    graph=[set() for _ in vertices]
    edges=[]
    for i,j,k in ids:edges.extend([(i,j),(j,k),(k,i)])
    for i,j in edges:graph[i].add(j);graph[j].add(i)
    if closed:
        C=Counter(edges)
        assert all(count==1 and C[(j,i)]==1 for (i,j),count in C.items())
        assert len(set(tuple(sorted(t)) for t in ids))==len(ids)
        lengths=np.linalg.norm(f-f[:,[1,2,0]],axis=-1)
        assert lengths.min()>=.009999
        ranges(vertices,ids)
    unseen=set(range(len(vertices)));n=0
    while unseen:
        active=[unseen.pop()];n+=1
        while active:
            for j in graph[active.pop()]:
                if j in unseen:
                    active.append(j);unseen.remove(j)
    return n

def ranges(points,faces):
    # Closest feature tests across non-incident triangles, after a 5 mm AABB cull.
    tris=points[faces]; low=tris.min(1); high=tris.max(1);gap=.005
    keep=np.triu(np.ones((len(faces),len(faces)),bool),1)
    for axis in range(3):
        test=high[:,axis,None]+gap>low[None,:,axis]
        keep &= test & test.T
    i,j=np.where(keep)
    sel=~(faces[i,:,None]==faces[j,None,:]).any((1,2))
    a,b=tris[i[sel]],tris[j[sel]]
    if not len(a):return
    def dot(x,y):return (x*y).sum(-1)
    def check_vertex(p,f):
        a=f[:,0];n=np.cross(f[:,1]-a,f[:,2]-a)
        n/=np.linalg.norm(n,axis=-1)[:,None]
        d=abs(dot(n,p-a))
        v=f[:,[1,2,0]]-f
        inside=(dot(np.cross(v,p[:,None]-f),n[:,None])>=0).all(1)
        assert not np.any(inside&(d<gap)),('surface clearance',d[inside].min())
    for r in range(3):
        check_vertex(a[:,r],b);check_vertex(b[:,r],a)
        p=a[:,r];v=a[:,(r+1)%3]-p
        for s in range(3):
            q=b[:,s];w=b[:,(s+1)%3]-q
            d=p-q
            uu=dot(v,v);vv=dot(w,w);uv=dot(v,w)
            D=uu*vv-uv*uv
            u=np.clip((uv*dot(w,d)-vv*dot(v,d))/np.maximum(D,1e-23),0,1)
            t=np.clip((dot(w,d)+uv*u)/vv,0,1)
            u=np.clip((uv*t-dot(v,d))/uu,0,1)
            delta=d+u[:,None]*v-t[:,None]*w
            dist=np.linalg.norm(delta,axis=-1)
            if dist.min()<gap:
                h=dist.argmin()
                raise ValueError(('edge clearance',dist[h],a[h],b[h]))

def box(f):
    p=f.reshape(-1,3)
    return np.array([p.min(0),p.max(0)])
def coord(x):return ' '.join(f'{a:.3f}' for a in x)
def write():
    rows=[];boxes=[];texture=None
    for kind in ('door','home','parcel'):
        for k,c in enumerate('abc'):
            name=kind+'-'+c+'.glb'
            before,_=read(Path('refs')/name,False)
            after,tex=read(Path('out')/name,True)
            if texture is None:texture=tex
            assert tex==texture and after.keys()==before.keys()
            old=box(np.concatenate(list(before.values())))
            tris=np.concatenate(list(after.values()))
            new=box(tris); n=shell_count(tris,True)
            parts=' + '.join(str(shell_count(t)) for key,t in sorted(after.items()))
            err=abs((new[1]-new[0])/(old[1]-old[0])-1)
            assert err.max()<.02 and abs(new-old).max()<.002
            for key,t in after.items():
                a=box(before[key]); b=box(t)
                assert abs((b[1]-b[0])/(a[1]-a[0])-1).max()<.02,(name,key,a,b)
            limit=limits[kind][k];assert len(tris)<=limit
            rows.append(f'| {name} | {len(tris)} / {limit} | {n} | {parts} | match | match | match | {100*err.max():.3f}% |')
            boxes.append(f'| {name} | {coord(old[0])} | {coord(old[1])} | {coord(new[0])} | {coord(new[1])} |')
    digest=hashlib.sha256(texture).hexdigest()
    memo=f"""# Six Town · Postal set

All nine GLBs use the same embedded 1024 × 1024 quality-99 JPEG ({len(texture):,} bytes). Both materials sample the one Base Color texture. Repeated fabric, paper, folds and motifs reuse UVs. The atlas reserves five pixels per side for a ten-pixel gap between charts.

`SHA-256 {digest}`

## Export check

The script reads the finished GLBs and their references. Object `hard` uses mesh `hard` and material `solid`. Object `hard-light` uses mesh `hard.001` and material `lit_shine`. Each origin remains at (0, 0, 0) with identity transforms. The largest difference is measured across the three overall dimensions.

| File | Tris / cap | Shells | Solid + glow | Mesh names | Materials | Origin | Max size change |
| --- | ---: | ---: | --- | --- | --- | --- | ---: |
{chr(10).join(rows)}

Shells count connected surfaces after joining matching positions across UV and material seams. Solid + glow counts each object separately. The mat and weighted balloon are separate, as are the wrapped box and its tied bow. The marks share edges with the surrounding surface. Every assembled edge has two oppositely wound faces. No triangle intersections, duplicate triangles, sub-centimetre edges or clearances under 5 mm between non-adjacent triangles were found.

## Bounds in metres

These are the exported glTF X Y Z coordinates with Y up, rounded to millimetres. Each mesh object's dimensions were also checked separately against the 2% limit.

| File | Reference min | Reference max | Export min | Export max |
| --- | --- | --- | --- | --- |
{chr(10).join(boxes)}

## Art review

The balloon cord can get faint at a distance. The bow partly covers the tip of the yellow triangle at low front angles. The stitches and postmarks read best up close.

Rebuild with `node blender.mjs make.py`. The sheet uses the reimported assets in emission. Soft contact shadows and captions belong to the sheet only.
"""
    Path('out/notes.md').write_text(memo)
    print(*rows,sep='\n')
