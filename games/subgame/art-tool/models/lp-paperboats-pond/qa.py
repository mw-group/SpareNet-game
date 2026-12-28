from inspect_glb import read,connected
from mathutils.bvhtree import BVHTree
from collections import Counter
from pathlib import Path
import hashlib
import bpy
import numpy as np
def validate_mesh(n):
    _,objects,_=read('out/'+n+'.glb')
    P=np.concatenate([d['POSITION'][faces] for d,faces,k in objects.values()])
    v,f=np.unique(P.reshape(-1,3),axis=0,return_inverse=True)
    f=f.reshape(-1,3)
    ed=Counter((x,y) for row in f for x,y in zip(row,np.roll(row,-1)))
    num=sum(e!=1 or ed[y,x]!=1 for (x,y),e in ed.items())
    edge=min(np.linalg.norm(v[x]-v[y]) for x,y in ed)
    tr=BVHTree.FromPolygons(v,f,all_triangles=True)
    inter=[(x,y) for x,y in tr.overlap(tr) if x<y and not set(f[x])&set(f[y])]
    parts=connected(v,f)
    volumes=[]
    for faces in parts:
        a,b,c=v[faces].transpose(1,0,2)
        volumes.append(np.sum(a*np.cross(b,c))/6)
    print(n,num,'open/non-manifold edges,',len(inter),'intersections,',round(1000*float(edge),2),'mm min edge,',len(parts),'shells,',sum(1 for q in volumes if q<0),'inverted')
    clearance(n,v,f,True)
    return num,inter,edge,volumes
def clearance(n,v,f,strict=False):
    import mathutils as mu
    a,b,c=v[f].transpose(1,0,2)
    N=np.cross(b-a,c-a)
    N/=np.linalg.norm(N,axis=-1,keepdims=True)
    lower=np.min(v[f],1)-.005
    upper=np.max(v[f],1)
    def candidates():
        for i in range(len(f)):
            ok=(upper[:,0]>=lower[i,0]) & (lower[:,0]<=upper[i,0])
            ok&=(upper[:,1]>=lower[i,1]) & (lower[:,1]<=upper[i,1])
            ok&=(upper[:,2]>=lower[i,2]) & (lower[:,2]<=upper[i,2])
            for idx in np.where(ok[i+1:])[0]:yield i,i+1+idx
    flagged=[]
    for i,j in candidates():
        if j<=i or set(f[i])&set(f[j]) or np.dot(N[i],N[j])<.01:continue
        t,u=[[mu.Vector(point) for point in v[f[x]]] for x in (i,j)]
        ds=[(k-mu.geometry.closest_point_on_tri(k,*p)).length for r,p in ((t,u),(u,t)) for k in r]
        for a,b in zip(t,t[1:]+t[:1]):
            for c,d in zip(u,u[1:]+u[:1]):
                pair=mu.geometry.intersect_line_line(a,b,c,d)
                if pair is None:continue
                p,q=pair
                if (p-a).dot(p-b)<=0 and (q-c).dot(q-d)<=0:ds.append((p-q).length)
        if min(ds)<.005:flagged.append((round(min(ds)*1000,2),round(float(np.dot(N[i],N[j])),2),i,j,[round(float(x),3) for x in v[f[i]].mean(0)]))
    if flagged:print(n,"clearance",len(flagged),flagged[:3])
    if strict:assert not flagged
    return flagged

def compare(limits):
    from paint import regions,M
    rows=[]
    # Atlas-level spacing. Repeated motifs deliberately share UVs.
    gap=1024
    rectangles=[]
    for x,y,w,h in regions.values():
        for x2,y2,w2,h2 in rectangles:
            gap=min(gap,2*M+max(x-x2-w2,x2-x-w,y-y2-h2,y2-y-h))
        rectangles.append((x,y,w,h))
    assert gap>=8
    image=Path('tmp/pond.jpg').read_bytes()
    assert image[:2]==bytes.fromhex('ffd8')
    path=Path('tmp/pond.jpg').resolve()
    w,h=bpy.data.images.load(str(path)).size
    assert (w,h)==(1024,1024)
    notes=['# Paperboats  /  Garden pond','',
        f'One {w} × {h} JPEG at quality 98. All eight embedded copies are byte-identical. The atlas reserves {gap} px between distinct painted regions. Repeated motifs reuse UVs.','',
        '| File | Triangles / limit | Shells | glTF size in m (X × Y × Z) | Max box error | Object and material | Origin |',
        '|---|---:|---:|---|---:|---|---|']
    def aabb(p):return np.array([p.min(0),p.max(0)])
    for n,budget in limits.items():
        old,O,_=read('refs/'+n+'.glb')
        new,N,pic=read('out/'+n+'.glb')
        assert pic==image and len(new['images'])==len(new['textures'])==1
        assert new['images'][0]['mimeType']=='image/jpeg'
        assert new['nodes']==old['nodes'] and list(O)==list(N)
        assert all(set(i)=={'name','mesh'} for i in new['nodes'])
        assert [m['name'] for m in new['meshes']]==[m['name'] for m in old['meshes']]
        assert [m['name'] for m in new['materials']]==[m['name'] for m in old['materials']]
        assert not any(k in new for k in ('skins','animations','cameras','extensions','extensionsUsed'))
        assert all(len(m['primitives'])==1 and 'targets' not in m['primitives'][0] for m in new['meshes'])
        assert all(m['pbrMetallicRoughness']['baseColorTexture']=={'index':0} for m in new['materials'])
        V1=np.concatenate([d['POSITION'] for d,t,k in N.values()])
        V0=np.concatenate([d['POSITION'] for d,t,k in O.values()])
        err=abs(aabb(V1)-aabb(V0)).max()
        parts=[]
        total=0
        for node,(d,f,mat) in N.items():
            assert mat==O[node][2]
            assert set(d)=={'POSITION','NORMAL','TEXCOORD_0'}
            assert np.allclose(np.linalg.norm(d['NORMAL'],axis=1),1,atol=1e-5)
            assert np.all(np.isfinite(d['POSITION']))
            assert int(f.max())<len(d['POSITION'])
            err=max(err,abs(aabb(d['POSITION'])-aabb(O[node][0]['POSITION'])).max())
            uv=d['TEXCOORD_0'][f]
            assert uv.min()>0 and uv.max()<1
            u,v,z=uv.transpose(1,0,2)
            assert abs(np.linalg.det(np.stack([v-u,z-u],1))).min()>1e-8
            # Each triangle has all its corners inside one guarded region.
            pix=(uv*[1,-1]+[0,1])*1024
            lo=pix.min(1)
            hi=pix.max(1)
            used=np.zeros(len(f),bool)
            for x,y,dx,dy in rectangles:
                used|=((lo>=[x+M-.01,y+M-.01])&(hi<=[x+dx-M+.01,y+dy-M+.01])).all(1)
            assert used.all(),(node,n,lo[~used],hi[~used])
            parts.append(f'`{node}` → `{mat}`')
            total+=len(f)
        assert err<1e-6 and total<=budget
        num,cross,edge,vol=validate_mesh(n)
        assert not num and not cross and edge>=.01 and min(vol)>0
        dims=' × '.join('%.4f'%k for k in np.ptp(V1,axis=0))
        notes.append(f'| {n}.glb | {total} / {budget} | {len(vol)} | {dims} | {err:.6f} m | {"<br>".join(parts)} | Match |')
    notes.extend(['','All eight comparisons passed. Mesh and node names, assignments, full material lists and identity transforms match the references. Box error includes both corners of every object. The unused `solid` slot is preserved where present.','',
        'Shells count connected surfaces after welding equal positions across UV and object boundaries. The lantern spans two objects. The flower has 20 separate petals. The gate includes 16 cloth flags and 12 leaves. All shells are closed, with no detected intersections or same-facing nonadjacent faces within 5 mm.','',
        '## Art review','',
        'The smallest pebble edges and the side of the thought bubble still show facets up close. At 20 m the little boat emblems on the flags read as coloured dots.','',
        '## Rebuild','',
        'Run `node blender.mjs make.py` here. Add `-- proof` for the extra unlit turnarounds in `tmp/turns.png`.','',
        'JPEG SHA-256  `'+hashlib.sha256(image).hexdigest()+'`',''])
    Path('out/notes.md').write_text('\n'.join(notes))
