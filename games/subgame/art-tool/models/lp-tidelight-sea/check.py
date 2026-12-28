import numpy as np
from collections import Counter,defaultdict
from pathlib import Path
import mathutils
from mathutils.bvhtree import BVHTree
from mesh import parts
limits=[3680,3680,760,720,550,660,570]
def read(path):
    j,b=parts(path)
    def arr(i):
        a=j['accessors'][i]
        v=j['bufferViews'][a['bufferView']]
        n={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        return np.frombuffer(b,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=n*a['count'],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],n)
    p=[];tri=[];details=[];offset=0
    for no in j['nodes']:
        assert set(no.keys())=={'name','mesh'}
        m=j['meshes'][no['mesh']]
        for prim in m['primitives']:
            a=prim['attributes']
            pos=arr(a['POSITION']).astype('d')
            ids=arr(prim['indices']).reshape(-1,3).astype('i')
            if path.startswith('out'):
                assert set(a)=={'NORMAL','TEXCOORD_0','POSITION'}
                assert np.isfinite(pos).all()
                norm=arr(a['NORMAL'])
                assert np.max(abs(np.linalg.norm(norm,axis=1)-1))<.0001
                uv=arr(a['TEXCOORD_0'])
                assert uv.min()>=0 and uv.max()<=1
                t=uv[ids]
                ab=t[:,1]-t[:,0];ac=t[:,2]-t[:,0]
                assert np.min(abs(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]))>1e-10
                assert j['materials'][prim['material']]['pbrMetallicRoughness']['baseColorTexture']=={'index':0}
            details.append(((no['name'],m['name'],j['materials'][prim['material']]['name']),np.array([pos.min(0),pos.max(0)])))
            p.extend(pos);tri.extend(ids+offset)
            offset+=len(pos)
    if path.startswith('out'):
        assert not any(t in j for t in ['cameras','animations','skins','extensions'])
        assert len(j['images'])==1 and j['images'][0]['mimeType']=='image/jpeg'
        bv=j['bufferViews'][j['images'][0]['bufferView']]
        assert b[bv['byteOffset']:bv['byteOffset']+bv['byteLength']]==Path('atlas.jpg').read_bytes()
    return np.array(p),np.array(tri),details
def test(name):
    print('---',name)
    v,f,d=read('out/'+name+'.glb')
    _,_,ref=read('refs/'+name+'.glb')
    for a,b in zip(d,ref):
        print(a[0],np.round(a[1],5),'delta',np.max(abs(a[1]-b[1])))
        assert a[0]==b[0] and np.array_equal(a[1],b[1])
    assert len(ref)==len(d)
    # reconnect split uv seams in position space
    _,idx,inv=np.unique(v,axis=0,return_index=True,return_inverse=True)
    v=v[idx]
    f=inv.flatten()[f]
    edges=Counter();adj=defaultdict(set)
    for t in f:
        for i in range(3):
            a=t[i-1];b=t[i]
            edges[tuple(sorted((a,b)))]+=1;adj[a].add(b);adj[b].add(a)
    seen=set();parts=[];part=np.zeros(len(v),int)
    for i in range(len(v)):
        if i in seen:continue
        q=[i];K=set()
        while q:
            j=q.pop()
            if j in K:continue
            K.add(j);q.extend(adj[j]-K)
        seen|=K
        part[list(K)]=len(parts)
        parts.append(list(K))
    assert len(set((t[i-1],t[i]) for t in f for i in range(3)))==3*len(f)
    assert set(edges.values())=={2}
    T=v[f]
    L=np.linalg.norm(T-np.roll(T,1,1),axis=2)
    if np.min(L)<.01:print('short segments',T[np.where((L<.01).any(1))[0][:5]])
    print('min edge', np.min(L),'thin',np.sum(L<.01))
    cross=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    print('min area',np.linalg.norm(cross,axis=1).min()/2)
    for k,P in enumerate(parts):
        mask=part[f[:,0]]==k
        assert np.sum(cross[mask]*T[mask,0])>0
        print('shell',k,v[P].min(0).round(4),v[P].max(0).round(4),'volume',np.sum(cross[mask]*T[mask,0])/6)
    from compliance import clearances
    count=clearances(T,f)
    tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    over=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(f[i])&set(f[j])]
    print('intersections',len(over))
    for i,j in over[:5]:print(i,j,' '.join(map(str, np.vstack((T[i],T[j])).round(4).tolist())))
    assert len(over)==0 and count==0
    assert np.min(L)>=.01 and np.linalg.norm(cross,axis=1).min()>1e-10
    return d,len(f),len(parts),np.min(L)
def report(names):
    import bpy
    from paint import boxes
    import hashlib
    file=Path('atlas.jpg')
    size=tuple(bpy.data.images.load(str(file.resolve())).size)
    assert size==(1024,1024)
    for i,(x,y,w,h) in enumerate(boxes.values()):
        for X,Y,W,H in list(boxes.values())[i+1:]:
            assert max(X-x-w,x-X-W,Y-y-h,y-Y-H)>=10
    manifest=[]
    small=1
    for name,limit in zip(names,limits):
        info,tris,n,edge=test(name)
        small=min(edge,small)
        assert tris<=limit
        bounds=np.stack([b for _,b in info])
        mn=bounds[:,0,:].min(0)
        mx=bounds[:,1,:].max(0)
        bindings='<br>'.join('/'.join(k) for k,_ in info)
        def triple(t):return ', '.join('%g'%round(x,4) for x in t)
        manifest.append(f'| {name} | {tris} / {limit} | {n} | {bindings} | {triple(mn)} | {triple(mx)} | 0 | 0 |')
    rows='\n'.join(manifest)
    sheet=f"""# Tidelight sea

All seven files embed the same {size[0]} × {size[1]} JPEG at quality 98, with 10 px gutters between atlas regions. Mirrored parts, fabric backs and repeated trim reuse painted areas. The build compared every embedded image byte for byte.

## Export check

I compared the exported positions and node transforms against each original GLB. All object names, mesh names, material assignments, individual bounds and origins match exactly. Coordinates below are glTF X, Y, Z in metres, with +Y up. Each error column gives the largest absolute difference from the reference.

| File | Triangles / cap | Shells | Object / mesh / material | Minimum XYZ | Maximum XYZ | Box error | Origin error |
|---|---:|---:|---|---|---|---:|---:|
{rows}

Shell counts use connected surfaces after joining identical positions across UV and material seams. The two life rings and the pearl are separate pieces. The buoy lens and sail mast meet their adjoining objects on shared boundaries. Each of those two files has two mesh objects.

All shells closed with consistent winding. No intersections or same-facing clearances below 5 mm were found between nonadjacent triangles. The shortest edge measured {small*1000:.1f} mm. Normals and UVs are present throughout. The running decks sit at the original plank height of 1.095 m.

## Art review

The shell lip still looks angular close up. At 30 m the kite stitching fades first, but the compass and green panels remain legible. I checked at approximate screen sizes in Blender. The game's actual camera and mipmaps may differ.

Run `node blender.mjs make.py` from the project directory to regenerate the set, this report and the unlit sheet.
"""
    Path('out/notes.md').write_text(sheet)
    print('Verified',len(names),'files',hashlib.sha256(file.read_bytes()).hexdigest())
