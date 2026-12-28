import numpy as np,math,struct,collections
from inspect_glb import read_glb
from mathutils import Vector,geometry
from mathutils.bvhtree import BVHTree
def label(j):
    return [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
def animations(j,read):
    out={}
    for a in j['animations']:
        times=np.concatenate([read(s['input']) for s in a['samplers']])
        out[a['name']]=[float(times.min()),float(times.max())]
    return out
def shells(fac):
    links=collections.defaultdict(set)
    for tri in fac:
        for k in tri:links[k].update(tri)
    pieces=0
    while links:
        pieces+=1
        stack=[next(iter(links))]
        while stack:
            k=stack.pop()
            stack.extend(links.pop(k,set()))
    return pieces
def nearcheck(v,faces):
    tree=BVHTree.FromPolygons(v,faces,all_triangles=True)
    assert not any(i<j and not set(faces[i]).intersection(faces[j]) for i,j in tree.overlap(tree))
    points=[Vector(p) for p in v]
    short=[]
    mind=10
    # Use padded AABBs as well, since some versions of BVH overlap perform
    # an exact narrow-phase intersection even with a nonzero epsilon.
    lo=v[faces].min(1);hi=v[faces].max(1)
    candidates=set()
    for i,(l,u) in enumerate(zip(lo,hi)):
        for k in np.flatnonzero(((lo[i+1:]<=u+.0041)&(hi[i+1:]>=l-.0041)).all(axis=1)):
            candidates.add((i,i+k+1))
    for i,j in candidates:
        if i>=j or set(faces[i]).intersection(faces[j]):continue
        a,b=[[points[k] for k in f] for f in [faces[i],faces[j]]]
        # point / facet and interior edge / edge minima
        d=min((p-geometry.closest_point_on_tri(p,*q)).length for r,q in [(a,b),(b,a)] for p in r)
        for a0,a1 in zip(a,a[1:]+a[:1]):
            for b0,b1 in zip(b,b[1:]+b[:1]):
                h=geometry.intersect_line_line(a0,a1,b0,b1)
                if h:
                    p,q=h
                    if (p-a0).dot(p-a1)<0 and (q-b0).dot(q-b1)<0:d=min(d,(p-q).length)
        mind=min(d,mind)
        if d<.004:short.append((d,faces[i],faces[j],(np.mean(a,axis=0)*1000).round(),(np.mean(b,axis=0)*1000).round()))
    print('Close pairs',len(short),'minimum in candidates',mind)
    for pair in sorted(short,key=lambda l:l[0])[:10]:print(pair)
    return short
def verify(ref,path):
    old,a,_=read_glb(ref)
    j,read,d=read_glb(path)
    assert old['nodes']==j['nodes'] and old['skins'][0]['joints']==j['skins'][0]['joints']
    assert np.array_equal(a(old['skins'][0]['inverseBindMatrices']),read(j['skins'][0]['inverseBindMatrices']))
    before=animations(old,a)
    after=animations(j,read)
    assert before==after
    for o,t in zip(old['animations'],j['animations']):
        assert o['name']==t['name'] and o['channels']==t['channels']
        for s,u in zip(o['samplers'],t['samplers']):
            assert s.get('interpolation','LINEAR')==u.get('interpolation','LINEAR')
            for k in ['input','output']:assert np.array_equal(a(s[k]),read(u[k]))
    print('Matching animation samples',after)
    names=lambda g:[m['name'] for m in g['meshes']]
    assert names(old)==names(j)
    assert len(j['images'])==1
    im=j['images'][0]
    bv=j['bufferViews'][im['bufferView']]
    img=d[bv['byteOffset']:bv['byteOffset']+bv['byteLength']]
    assert im['mimeType']=='image/jpeg' and img[:2]==b'\xff\xd8'
    k=img.index(b'\xff\xc0')
    h,w=struct.unpack('>HH',img[k+5:k+9])
    assert max(h,w)<=1024
    print('JPEG',w,h,len(img))
    ps=[];ts=[];parts=[];ws=[];maxin=0
    for i,me in enumerate(j['meshes']):
        pr=me['primitives'][0];at=pr['attributes']
        assert set(at)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        assert old['materials'][i]['name']==j['materials'][pr['material']]['name']
        assert j['materials'][pr['material']]['pbrMetallicRoughness']['baseColorTexture']['index']==0
        wts=read(at['WEIGHTS_0']);ids=read(at['JOINTS_0'])
        assert np.allclose(wts.sum(1),1) and wts.min()>=0 and ids.max()<5
        maxin=max(maxin,int(np.sum(wts>0,axis=1).max()))
        assert np.allclose(np.linalg.norm(read(at['NORMAL']),axis=1),1,atol=.0001)
        tex=read(at['TEXCOORD_0'])
        assert tex.min()>=0 and tex.max()<=1
        pos=read(at['POSITION']);f=read(pr['indices']).reshape(-1,3)
        du=tex[f[:,1:]]-tex[f[:,0],None,:]
        assert np.min(abs(np.linalg.det(du)))>1e-10
        ps.extend(pos);ws.extend(np.column_stack([ids,wts]))
        ts.append(f.astype(int)+len(ps)-len(pos))
        parts.append(shells(np.unique(pos,axis=0,return_inverse=True)[1].reshape(-1)[f]))
    p,inv=np.unique(ps,axis=0,return_inverse=True)
    inv=inv.reshape(-1);fac=inv[np.vstack(ts)]
    weights={}
    for k,wts in zip(inv,ws):
        if k in weights:assert np.array_equal(wts,weights[k])
        weights[k]=wts
    edges=collections.Counter((t[k-1],t[k]) for t in fac for k in range(3))
    assert all(edges[a,b]==edges[b,a]==1 for a,b in edges)
    print('Minimum edge',min(np.linalg.norm(p[a]-p[b]) for a,b in edges))
    count=shells(fac)
    assert len(fac)<=3500
    assert count==1 and not nearcheck(p,fac)
    bounds=lambda ar:(min(ar[:,1]),max(ar[:,1]))
    rlo,rhi=bounds(np.vstack([a(m['primitives'][0]['attributes']['POSITION']) for m in old['meshes']]))
    lo,hi=bounds(p)
    assert abs(lo-rlo)<1e-6 and abs(hi-rhi)<1e-6
    print('welded shells',count,'per mesh',parts,'actual height',hi-lo)
    return before,after,label(j),names(j),parts,count,len(fac),maxin,float(lo),float(hi),*uvcheck(j,read)

def uvcheck(j,read):
    # Test actual chart boundaries in the file, including the window nested
    # inside the bezel. Keep the two material assignments independent.
    adj=collections.defaultdict(set)
    edge=collections.Counter()
    area=0
    pts=[]
    for m in j['meshes']:
        pr=m['primitives'][0]
        t=read(pr['indices']).reshape(-1,3)
        uv=read(pr['attributes']['TEXCOORD_0']).astype(float)*1024
        area+=abs(np.linalg.det(uv[t[:,1:]]-uv[t[:,0],None,:])).sum()*.5
        for tri in t.astype(int)+len(pts):
            for k in range(3):
                a,b=sorted((tri[k-1],tri[k]))
                adj[a].add(b);adj[b].add(a)
                edge[a,b]+=1
        pts.extend(uv)
    group=np.full(len(pts),-1)
    cnt=0
    while adj:
        stack=[next(iter(adj))]
        while stack:
            x=stack.pop()
            group[x]=cnt
            stack.extend(adj.pop(x,[]))
        cnt+=1
    outer=np.array([e for e,n in edge.items() if n==1])
    pts=np.array(pts)
    a,b=pts[outer.T]
    delta=b-a
    lengths=(delta**2).sum(1)
    gap=1024.
    for i in np.unique(outer):
        fraction=np.clip(((pts[i]-a)*delta).sum(1)/lengths,0,1)
        dist=((a+fraction[:,None]*delta-pts[i])**2).sum(1)
        gap=min(gap,np.sqrt(dist[group[outer[:,0]]!=group[i]].min()))
    print('Atlas',cnt,'charts, gutter',gap,'px, area',area/1024**2)
    assert gap>=8
    return gap,area/1024**2

def notes(report):
    before,after,bones,meshes,parts,count,n,maxin,lo,hi,gap,area=report
    def names(items):return ', '.join('`'+k+'`' for k in items)
    assert parts==[1,4] and count==1
    text=f"""# Blotter

{n:,} triangles · one 1024 × 1024 RGB JPEG · {maxin} weights maximum per vertex  
{gap:.1f} px minimum UV gap · {area:.1%} atlas coverage before padding

One continuous welded shell. Counted per mesh, `body` has {parts[0]} shell and `cart-light` has {parts[1]} inserts (display, two headlamps and aerial tip). Their boundary positions and weights match. The wheels stay external.

## Comparison with `refs/kart-bolt.glb`

- Bone names match in both files — {names(bones)}.
- Mesh names match in both files — {names(meshes)}.
- Both use `solid` and `lit_shine` for those meshes. The hierarchy, rest transforms, inverse bind matrices, animation channels, interpolation and all sample times and values match.
- Both span {lo:.6f} to {hi:.6f} m vertically in the rest pose, including the same clearance for the wheels.

| Action | kart-bolt length (s) | lh-blotter length (s) | First to last key (s), both |
|---|---:|---:|---:|
"""
    for name,(a,b) in before.items():
        x,y=after[name]
        text+=f"| {name} | {b-a:.6f} | {y-x:.6f} | {x:.6f} – {y:.6f} |\n"
    text+="""
## Art review

The hands lift less than I'd like in `cheer`. I blended the glove weights toward the kart to avoid clipping the head and steering wheel.
"""
    open('out/notes.md','w').write(text)
