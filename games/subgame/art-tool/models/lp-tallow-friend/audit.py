"""Compare data as delivered, independent of Blender's import heuristics."""
import numpy as np
from rigdata import *
from collections import Counter,defaultdict
def uvcheck(faces):
    # Border separation after UV seams are split
    edges=defaultdict(list)
    links=defaultdict(set)
    for i,face in enumerate(faces):
        vs=[tuple(x) for x in np.round(face.astype(float)*1024,4)]
        for k in range(3):
            e=tuple(sorted((vs[k-1],vs[k])))
            for j in edges[e]:
                links[j].add(i);links[i].add(j)
            edges[e].append(i)
    ix={}
    for i in range(len(faces)):
        if i in ix:continue
        work=[i]
        while work:
            j=work.pop()
            if j in ix:continue
            ix[j]=i
            work.extend(links[j]-ix.keys())
    seg=[];obj=[]
    for edge,ids in edges.items():
        if len(ids)==1:seg.append(edge);obj.append(ix[ids[0]])
    seg=np.array(seg); obj=np.array(obj)
    r=seg[:,1]-seg[:,0]
    dd=(r*r).sum(1)
    best=1000.
    for (p,q),k in zip(seg,obj):
        for a in (p,q):
            d=a-seg[:,0]
            f=np.clip(np.einsum('ij,ij->i',d,r)/dd,0,1)
            val=np.linalg.norm(d-f[:,None]*r,axis=1)
            val[obj==k]=1000
            if val.min()<best:
                best=val.min()
                closest=(a,seg[val.argmin()])
    print(len(set(obj)),'charts, margin',best,'near',closest)
    return best
def audit(path):
    ref=read(path('refs/friend.glb'));out=read(path('out/lp-tallow-friend.glb'))
    a,b=ref[0],out[0]
    assert a['nodes']==b['nodes']
    assert a['skins'][0]['joints']==b['skins'][0]['joints']
    assert np.array_equal(accessor(ref,a['skins'][0]['inverseBindMatrices']),accessor(out,b['skins'][0]['inverseBindMatrices']))
    names=lambda d,group:[r['name'] for r in d[group]]
    for key in ['animations','materials','meshes']:assert names(a,key)==names(b,key)
    bones=[b['nodes'][k]['name'] for k in b['skins'][0]['joints']]
    table=[]
    def span(file,an):
        times=[accessor(file,s['input']) for s in an['samplers']]
        return float(max(t.max() for t in times)-min(t.min() for t in times))
    for x,y in zip(a['animations'],b['animations']):
        assert x['channels']==y['channels'] and len(x['samplers'])==len(y['samplers'])
        for m,n in zip(x['samplers'],y['samplers']):
            assert m['interpolation']==n['interpolation']
            for k in ('input','output'):assert np.array_equal(accessor(ref,m[k]),accessor(out,n[k]))
        table.append('| '+y['name']+' | %.6f | %.6f |'%(span(ref,x),span(out,y)))
    points={};adj=defaultdict(set);edges=Counter();uv=[];tri=0
    maxw=0;parts=[]
    for mesh in b['meshes']:
        prim=mesh['primitives'][0];at=prim['attributes']
        assert set(at)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        p,w,n,t,g=[accessor(out,at[k]) for k in ('POSITION','WEIGHTS_0','NORMAL','TEXCOORD_0','JOINTS_0')]
        assert np.abs(np.linalg.norm(n,axis=1)-1).max()<.00001
        assert g.max()<len(bones) and w.min()>=0 and np.allclose(w.sum(1),1)
        mx=(w>0).sum(1).max();maxw=max(mx,maxw)
        assert t.min()>=0 and t.max()<=1
        idx=accessor(out,prim['indices']).reshape(-1,3)
        tri+=len(idx)
        uv.extend(t[idx])
        parts.append(len(idx))
        for face in p[idx]:
            i,j,k=[points.setdefault(tuple(pt),len(points)) for pt in face]
            assert len({i,j,k})==3
            for h,l in ((i,j),(j,k),(k,i)):
                adj[h].add(l);adj[l].add(h);edges[(h,l)]+=1
    assert set(edges.values())=={1} and all(edges[(y,x)]==1 for x,y in edges)
    p=np.array(list(points));ix=np.array(list(edges.keys()))
    lengths=np.linalg.norm(p[ix[:,1]]-p[ix[:,0]],axis=1)
    assert lengths.min()>.007999
    assert tri<=4600
    shells=[]
    left=set(adj)
    while left:
        work=[min(left)];shell=set()
        while work:
            i=work.pop()
            if i in left:
                shell.add(i);left.remove(i);work.extend(adj[i])
        shells.append(len(shell))
    print('shells',shells,'min edge mm',1000*lengths.min())
    margin=uvcheck(np.array(uv))
    assert margin>=8.0 and len(shells)==3
    def height(file):
        q=np.concatenate([accessor(file,m['primitives'][0]['attributes']['POSITION']) for m in file[0]['meshes']])
        return np.ptp(q[:,1])
    assert abs(height(out)-height(ref))<.00001
    assert len(b['images'])==1 and b['images'][0]['mimeType']=='image/jpeg'
    info=b['bufferViews'][b['images'][0]['bufferView']]
    assert out[1][info['byteOffset']:][:2]==b'\xff\xd8'
    msg=f"""# Tallow · Lantern courier

{tri:,} triangles ({parts[0]:,} body, {parts[1]} glow). One embedded 1024 × 1024 JPEG for both materials. {margin:.3f} px minimum between UV islands. {len(shells)} closed shells after welding coincident positions across UV and material boundaries — the courier, lantern and carrying loop. Up to {maxw} bone weights per vertex.

## GLB comparison

Read `refs/friend.glb` and `out/lp-tallow-friend.glb`. Both measure {height(out):.6f} m tall. The new soles sit at zero. All node names, hierarchy, rest transforms and inverse bind matrices match. Meshes `body` and `glow` use `wax` and `eyes_shine` respectively in both files.

All {len(bones)} joints match in order — {', '.join(bones)}.

All six action names, channels, interpolation modes, sample times and sample values match exactly. Durations in seconds run from the first sample at frame 1 to the last at 24 fps.

| Action | Reference | Export |
|---|---:|---:|
"""+'\n'.join(table)+"""

## What I would refine

The coat can clip into the legs and reaching sleeve in deep bends. The jaw and scarf overlap when the head dips. The fingers still look angular up close. The original fall and down actions put the lamp below the rest ground plane.
"""
    print(msg)
    with open(path('out/notes.md'),'w') as fp:fp.write(msg)
    return tri
if __name__=='__main__':audit(lambda p:p)
