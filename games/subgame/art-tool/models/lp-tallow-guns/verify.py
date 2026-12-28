"""Checks are run on exported buffers after all Blender transforms/conversions."""
from collections import defaultdict,Counter
import numpy as np
import hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
limits=(3650,1890,2090,680,1130,630)
def topology(tris):
    # Reunite vertices on hard edges, UV seams and material boundaries.
    points,idx=np.unique(tris.reshape(-1,3),axis=0,return_inverse=True)
    faces=idx.reshape(-1,3)
    seen=defaultdict(list)
    for i,face in enumerate(faces):
        for f,g in zip(face,np.roll(face,-1)):
            seen[min(f,g),max(f,g)].append((i,f<g))
    adj=defaultdict(list)
    errors=0
    for e,fi in seen.items():
        if len(fi)!=2 or fi[0][1]==fi[1][1]:
            errors+=1
            continue
        a,b=[f for f,_ in fi]
        adj[a].append(b);adj[b].append(a)
    components=0
    visited=set()
    for i in range(len(faces)):
        if i in visited:continue
        components+=1
        work=[i]
        while work:
            j=work.pop()
            if j in visited:continue
            visited.add(j)
            work.extend(adj[j])
    return components,errors,points,faces
def checkspacing(P,F):
    bvh=BVHTree.FromPolygons(P,F,all_triangles=True)
    bad=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(F[i])&set(F[j])]
    if bad:print('self-intersections',len(bad),P[F[bad[0][0]]],P[F[bad[0][1]]])
    assert not bad
    close=[]
    for i,(a,b,c) in enumerate(P[F]):
        p=Vector((a+b+c)/3)
        n=Vector(np.cross(b-a,c-a)).normalized()
        for d in [n,-n]:
            nearest,n2,j,l=bvh.ray_cast(p+d*.000001,d,.004999)
            if nearest is not None and n.dot(n2)>.7 and j!=i:
                close.append([p,n,l])
    print('check spacing',len(close),close[:2])
    return len(close)
def data(file,read):
    scene,b,access=read(file)
    entries={}
    shellcount=0
    for ob in scene['nodes']:
        assert not {'rotation','translation','matrix','scale','children','light','camera'}&ob.keys()
        m=scene['meshes'][ob['mesh']]
        pr,=m['primitives']
        assert pr.get('mode',4)==4
        name=scene['materials'][pr['material']]['name']
        a=pr['attributes']
        key=(ob['name'],m['name'],name)
        pos=access(a['POSITION'])
        ind=access(pr['indices']).reshape(-1,3)
        entries[key]=pos[ind]
        if file.startswith('out/'):
            assert set(a)=={'NORMAL','POSITION','TEXCOORD_0'}
            assert 'targets' not in pr and 'extensions' not in pr
            assert np.all(np.isfinite(pos))
            assert np.allclose(np.linalg.norm(access(a['NORMAL']),axis=1),1,atol=.001)
            uv=access(a['TEXCOORD_0'])
            assert uv.min()>=0 and uv.max()<=1
            area=np.linalg.det(uv[ind[:,1:]]-uv[ind[:,:1]])
            assert np.min(abs(area))>1e-12
            shellcount+=topology(pos[ind])[0]
    return scene,b,entries,np.vstack(list(entries.values())),shellcount
def audit(names,read):
    rows=[];shared=None
    for n,t in zip(names,limits):
        a,b,old,R,_=data('refs/'+n+'.glb',read)
        g,B,new,T,pieces=data('out/'+n+'.glb',read)
        print(n,len(T),new.keys())
        assert new.keys()==old.keys() and len(new)==len(g['meshes'])==len(g['nodes'])
        assert sorted(m['name'] for m in a['materials'])==sorted(m['name'] for m in g['materials'])
        assert len(T)<=t and not {'animations','cameras','skins','extensionsUsed'}&g.keys()
        assert len(g['images'])==len(g['textures'])==1
        im=g['images'][0]
        assert im['mimeType']=='image/jpeg'
        vi=g['bufferViews'][im['bufferView']]
        x=vi.get('byteOffset',0)
        raw=bytes(B[x:x+vi['byteLength']])
        assert raw[:2]==b'\xff\xd8'
        fmt=raw.index(b'\xff\xc0')
        assert raw[fmt+5:fmt+9]==b'\x04\x00\x04\x00'
        if shared is None:shared=raw
        assert raw==shared
        for m in g['materials']:
            p=m['pbrMetallicRoughness']
            assert p['baseColorTexture']['index']==0 and 'baseColorFactor' not in p
            assert not {'normalTexture','occlusionTexture','emissiveTexture'}&m.keys()
        def box(A):
            v=A.reshape(-1,3).astype(np.float64)
            return np.array([v.min(0),v.max(0)])
        def mm(B):return ' / '.join('('+', '.join(f'{q:.1f}' if abs(q)>.01 else '0' for q in p)+')' for p in B*1000)
        dims=box(T);ref=box(R)
        delta=np.abs(np.diff(dims,axis=0)/np.diff(ref,axis=0)-1)
        assert np.max(delta)<.02 and np.max(abs(dims-ref))<.00001
        total,errors,P,F=topology(T)
        assert total==1 and errors==0
        checkspacing(P,F)
        rows.append(f"| `{n}` | {len(T):,} / {t:,} | {total} ({pieces}) | {mm(dims)} | {np.max(delta)*100:.3f}% | match |")
    report="""# Tallow · armoury

The six files use one byte-identical 1024 × 1024 JPEG in Base Color. Mirrored parts and repeated fittings share UVs. The atlas leaves 10 pixels between packed panels and extends the edge colours into those gutters.

## Export checks

The figures below come from reading both sets of GLBs. Boxes give minimum / maximum XYZ in millimetres, in glTF coordinates with Y up and +Z forward. Each reported box matches the reference to the precision shown. Size error is the largest relative change on any axis.

Shells count connected surfaces after welding coincident seam vertices. The parenthesised count keeps the solid and glow objects separate.

| File | Triangles / limit | Shells | Reference and export box | Size error | Names, materials, origin |
|---|---:|---:|---|---:|---|
"""+'\n'.join(rows)+"""

Each node has its original identity transform and origin (0, 0, 0). Guns retain their grip-relative offsets. The coach pack keeps its 5 mm ground clearance.

- All guns pair `gun` / `gun` / `solid` with `gun-light` / `gun.001` / `lit_shine` (node / mesh / material).
- The pickups use `hard` / `hard` / `solid`. The lantern also has `hard-light` / `hard.001` / `lit_shine`.
- All six have normals and UVs, closed edges across material seams, and no intersecting nonadjacent triangles. The shared JPEG SHA-256 is `"""+hashlib.sha256(shared).hexdigest()+"""`.

## Artist's notes

The coil and lantern loop still show facets up close. Mirrored engravings and the repeated shell stamps are the clearest compromises for one atlas. I widened the pistol sight to keep its luminous tip legible and at least 1 cm thick.

Rebuild with `node blender.mjs make.py` from the project folder. The unlit sheet uses the exported GLBs, framed separately to show detail.
"""
    Path('out/notes.md').write_text(report)
