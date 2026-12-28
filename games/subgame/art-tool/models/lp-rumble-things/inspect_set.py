"""Independent checks on the final GLB streams, in glTF axes (Y up)."""
import hashlib
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from glb import GLB

def components(idx,count):
    adj=[set() for _ in range(count)]
    for f in idx:
        for i in f:
            adj[i].update(f)
    pool=set(range(count))
    groups=[]
    while pool:
        todo=[pool.pop()]
        group=[]
        while todo:
            i=todo.pop()
            group.append(i)
            grow=adj[i]&pool
            pool.difference_update(grow)
            todo.extend(grow)
        groups.append(group)
    return groups

def index(tris):
    pts,ix=np.unique(tris.reshape(-1,tris.shape[-1]),axis=0,return_inverse=True)
    idx=ix.reshape(-1,3)
    return pts,idx,components(idx,len(pts))

def solid(tris):
    from mathutils.bvhtree import BVHTree
    v,f,islands=index(tris)
    assert len(islands)==1
    edges=Counter((a,b) for p in f for a,b in zip(p,(p[1],p[2],p[0])))
    assert all(n==1 and a!=b and edges[b,a]==1 for (a,b),n in edges.items())
    assert len(v)-len(edges)//2+len(tris)==2
    assert (np.cross(tris[:,0],tris[:,1])*tris[:,2]).sum()>0
    tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if not set(f[i])&set(f[j])]
    assert not hits,hits
    return len(islands)

def dist(p,q):
    a=q[None,:,0]
    d=q[None,:,1]-a
    delta=p[:,None]-a
    alpha=np.clip((d*delta).sum(-1)/(d*d).sum(-1),0,1)
    return float(np.sqrt(((delta-alpha[:,:,None]*d)**2).sum(-1).min()))

def atlas(tris):
    v,f,groups=index(tris)
    assert v.min()>=0 and v.max()<=1024
    e=Counter(tuple(sorted((a,b))) for p in f for a,b in zip(p,(p[1],p[2],p[0])))
    sides=[k for k,n in e.items() if n==1]
    assert max(e.values())==2
    border=[]
    labels=np.empty(len(v),int)
    for i,g in enumerate(groups):
        labels[g]=i
        ids=set(g)
        line=v[[k for k in sides if k[0] in ids]]
        border.append((np.unique(line.reshape(-1,2),axis=0),line))
    # Every chart has consistent signed area. Check crossings among its edges.
    ds=tris[:,1:]-tris[:,0,None]
    signs=ds[:,0,0]*ds[:,1,1]-ds[:,0,1]*ds[:,1,0]
    for i in range(len(groups)):
        d=signs[labels[f[:,0]]==i]
        assert d.min()>0 or d.max()<0
    def det(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
    lines=v[sides].astype('d')
    a=lines[:,0,None];b=lines[:,1,None]
    d1=det(b-a,a[:,0]-a)
    d2=det(b-a,b[:,0]-a)
    crossed=(d1*d2<-1e-10)
    assert not (crossed&crossed.T).any()
    gap=100
    for i,(p,q) in enumerate(border):
        for pp,qq in border[i+1:]:
            if np.any(np.maximum(p.min(0)-pp.max(0),pp.min(0)-p.max(0))>gap):continue
            gap=min(gap,dist(pp,q),dist(p,qq))
    assert gap>=8
    coverage=100*abs(signs).sum()*.5/(1024**2)
    print(len(groups),'charts',gap,'px minimum',coverage,'% occupancy')
    return gap,coverage,len(groups)

def bounds(f):
    names={}
    for node,me,mat,a,idx in f.meshes():
        assert not any(k in node for k in ['translation','rotation','scale','matrix','children'])
        names[(node['name'],me,mat)]=a['POSITION'].astype('d')
    return names
def box(p):return np.stack([p.min(0),p.max(0)])
def size(b):return b[1]-b[0]
def pt(v):return '('+', '.join(f'{x:.2f}' if abs(x)>.0049 else '0' for x in v*1000)+')'
def boxstr(b):return pt(b[0])+' to '+pt(b[1])

def verify(names):
    import bpy
    jpg=Path('tmp/alley.jpg').read_bytes()
    image=bpy.data.images.load(str(Path('tmp/alley.jpg').resolve()))
    assert tuple(image.size)==(1024,1024) and jpg[:2]==b'\xff\xd8'
    check=[]; boxes=[]; uv=[]; ballgeom=[]
    for name in names:
        old=GLB('refs/'+name+'.glb')
        f=GLB('out/'+name+'.glb')
        assert len(f.m['images'])==len(f.m['textures'])==1
        assert f.m['textures'][0]['source']==0
        assert not any(key in f.m for key in ('cameras','animations','skins','extensionsRequired','extensionsUsed'))
        assert not any('targets' in p for m in f.m['meshes'] for p in m['primitives'])
        im=f.m['images'][0]
        assert im['mimeType']=='image/jpeg' and f.view(im['bufferView'])==jpg
        for mat in f.m['materials']:
            pbr=mat['pbrMetallicRoughness']
            assert pbr['baseColorTexture']['index']==0 and 'metallicRoughnessTexture' not in pbr
            assert pbr.get('baseColorFactor',[1]*4)==[1]*4
        ref=bounds(old); out=bounds(f)
        assert len(f.m['nodes'])==len(old.m['nodes']) and ref.keys()==out.keys()
        for k in ref:
            assert np.max(abs(np.ptp(out[k],axis=0)/np.ptp(ref[k],axis=0)-1))<.02
        bb=box(np.vstack(list(out.values())))
        orig=box(np.vstack(list(ref.values())))
        err=np.max(abs(size(bb)/size(orig)-1))
        assert err<.02
        meshes=[]
        parts=[]
        for n,me,mat,a,idx in f.meshes():
            assert set(a)=={'NORMAL','POSITION','TEXCOORD_0'}
            assert all(np.isfinite(b).all() for b in a.values())
            p=a['POSITION'][idx].astype('d')
            uv.append(1024*a['TEXCOORD_0'][idx].astype('d'))
            assert np.max(abs(np.linalg.norm(a['NORMAL'],axis=1)-1))<1e-5
            face=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            assert (face[:,None]*a['NORMAL'][idx]).sum(-1).min()>0
            meshes.append(p)
            parts.append(len(index(p)[2]))
        allpts=np.concatenate(meshes)
        whole=solid(allpts)
        if name.startswith('ball'):ballgeom.append(allpts)
        cap={'pin':750,'bar':280}.get(name,1540)
        assert len(allpts)<=cap
        labels='<br>'.join(f'`{ob}` → `{mt}`' for ob,me,mt in ref)
        check.append(f'| {name} | {labels} | {len(allpts)} / {cap} | {" + ".join(str(i) for i in parts)} | {whole} |')
        boxes.append(f'| {name} | {boxstr(orig)} | {boxstr(bb)} | {100*err:.2f}% | (0, 0, 0) |')
        print('Verified',name,len(allpts),parts,boxstr(bb))
    assert all(np.array_equal(ballgeom[0],x) for x in ballgeom[1:])
    gap,coverage,num=atlas(np.concatenate(uv))
    notes=f"""# Alley equipment

The build compared each exported GLB with its namesake in `refs/`. All mesh node, mesh data and material names match, including the exact suffix on the ball grips. All origins and axes match. Each node has an identity transform.

| File | Object → material, matched | Triangles / limit | Shells by object | Joined shells |
| --- | --- | ---: | ---: | ---: |
{chr(10).join(check)}

Shell counts join equal positions across UV and normal splits. Each ball has one outer skin and three recessed grip cups on `hard`. They meet edge to edge at the rims. The assembled surface of each file is closed, with no loose pieces or self-intersections detected.

## Bounds

The boxes below give minimum and maximum coordinates in millimetres, in glTF X, Y, Z order with Y up. Error is the largest change in overall length on any axis. Origin is the same in both files.

| File | Reference box | Exported box | Error | Origin |
| --- | --- | --- | ---: | --- |
{chr(10).join(boxes)}

## Colour and finish

All six GLBs embed the same 1024 × 1024 JPEG as their only base colour texture. The {num} UV islands cover {coverage:.1f}% of the atlas with more than {int(gap)} pixels between them. All four balls share identical geometry. Each uses its own colour region. The sheet shows the imported files with emission shading and separate presentation shadows.

JPEG SHA-256 `{hashlib.sha256(jpg).hexdigest()}`

The weakest detail is the grip depth at a grazing angle. The recesses are shallow to keep the original grip bounds, so the painted shadow does much of the work. The painted window reflections roll with the balls.

Run `node blender.mjs make.py` here to rebuild the atlas, models, renders and report.
"""
    Path('out/notes.md').write_text(notes)
