"""Verify the files from disk, independently of Blender's scene state."""
from gl import *
from collections import defaultdict
def names(g):
    joints=g['skins'][0]['joints']
    return ([g['nodes'][k]['name'] for k in joints],[m['name'] for m in g['meshes']],
        [g['materials'][p['material']]['name'] for m in g['meshes'] for p in m['primitives']])
def clips(g,b):
    r={}
    for a in g['animations']:
        ts=[];channels=[]
        for c in a['channels']:
            s=a['samplers'][c['sampler']]
            t=accessor(g,b,s['input']);ts.extend(t.ravel())
            channels.append((c['target'],s.get('interpolation','LINEAR'),t.tobytes(),accessor(g,b,s['output']).tobytes()))
        r[a['name']]=(float(min(ts)),float(max(ts)),channels)
    return r
def stats(g,b):
    p=g['meshes'][0]['primitives'][0]
    a={k:accessor(g,b,v) for k,v in p['attributes'].items()}
    assert set(a)=={'POSITION','TEXCOORD_0','NORMAL','JOINTS_0','WEIGHTS_0'}
    pos=a['POSITION'];uv=a['TEXCOORD_0']
    assert np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1)
    assert np.allclose(a['WEIGHTS_0'].sum(1),1)
    assert uv.min()>=0 and uv.max()<=1
    f=accessor(g,b,p['indices']).ravel().reshape(-1,3)
    unique,inv=np.unique(pos,axis=0,return_inverse=True)
    def pieces(x,closed):
        edges=defaultdict(list)
        qids=np.unique(x,axis=0,return_inverse=True)[1][f]
        for j,(i,k,l) in enumerate(qids):
            for m,n in [(i,k),(k,l),(l,i)]:edges[min(m,n),max(m,n)].append((j,m<n))
        near=defaultdict(list)
        for key,v in edges.items():
            if closed:
                assert len(v)==2 and v[0][1]!=v[1][1]
            if len(v)==2:
                i,j=v[0][0],v[1][0]
                near[i].append(j);near[j].append(i)
        seen=set();islands=[]
        for i in range(len(f)):
            if i in seen:continue
            queue=[i];seen.add(i)
            for j in queue:
                for k in near[j]:
                    if k in seen:continue
                    queue.append(k);seen.add(k)
            islands.append(queue)
        return islands
    shells=pieces(pos,True)
    islands=pieces(uv,False)
    lo=[];hi=[]
    for ids in islands:
        points=uv[f[ids].ravel()]*1024
        lo.append(points.min(0));hi.append(points.max(0))
    gaps=np.array(lo)[:,None]-np.array(hi)[None]
    margins=np.maximum(gaps,gaps.transpose(1,0,2)).max(2)
    margin=margins[np.triu_indices(len(lo),1)].min()
    triangles=uv[f]
    ar=triangles[:,1:]-triangles[:,:1]
    area=abs(ar[:,0,0]*ar[:,1,1]-ar[:,0,1]*ar[:,1,0]).sum()*.5
    assert margin>=8 and len(f)<=3500 and len(shells)==2
    return len(f),len(shells),margin,area,(a['WEIGHTS_0']>0).sum(1).max()
def bounds(g,b):
    x=accessor(g,b,g['meshes'][0]['primitives'][0]['attributes']['POSITION'])[:,1]
    return x.min(),x.max()
def report():
    r,rb=read(ref)
    g,b=read(target)
    j,m,materials=names(g)
    assert (j,m,materials)==names(r)
    a=clips(r,rb); d=clips(g,b)
    assert a==d and g['nodes']==r['nodes']
    assert (accessor(r,rb,r['skins'][0]['inverseBindMatrices']).tobytes()==
            accessor(g,b,g['skins'][0]['inverseBindMatrices']).tobytes())
    assert bounds(g,b)==bounds(r,rb)
    lo,hi=bounds(g,b)
    assert len(g['images'])==len(g['textures'])==1
    image=g['images'][0];assert image['mimeType']=='image/jpeg'
    view=g['bufferViews'][image['bufferView']]
    i=view['byteOffset']
    raw=b[i:i+view['byteLength']]
    assert raw[:2]==bytes([255,216])
    jpos=next(raw.index(bytes([255,code])) for code in [192,193,194] if bytes([255,code]) in raw)
    h,w=struct.unpack('>HH',raw[jpos+5:jpos+9])
    assert (h,w)==(1024,1024)
    n,shells,gap,area,nw=stats(g,b)
    rows=[]
    for name,(start,end,ch) in a.items():
        start2,end2,_=d[name]
        rows.append(f'| {name} | {start:.6f} | {end-start:.6f} | {end2-start2:.6f} | {end:.6f} |')
    table='\n'.join(rows)
    with open('out/notes.md','w') as f:
        f.write(f"""# Orizu

{n:,} triangles · {shells} closed shells (driver and kart) · one {w} × {h} RGB JPEG in Base Color. UVs use {area:.1%} of the atlas with at least {gap:.0f} pixels between islands. Up to {nw} bone weights per vertex.

## GLB comparison

Read `refs/kart-orizu.glb` and `out/lh-blotter-kart-orizu.glb` after export. Both use mesh `{m[0]}` and material `{materials[0]}`. The source also lists an unused `wax` material. Bone names match in order ({', '.join(j)}). Hierarchy, rest transforms, inverse bind matrices and all animation channels, times, values and interpolation match exactly.

Both span {lo:.6f} to {hi:.6f} m vertically in the rest pose, for a total height of {hi-lo:.6f} m. The origin leaves clearance for the separate wheels.

Times are in seconds. Span runs from first to last key. End is the clip length measured from zero in both files.

| Motion in both | First key | Source span | Export span | End |
| --- | ---: | ---: | ---: | ---: |
{table}

## Remaining issue

The gloves cross the steering wheel during `lean` and briefly in `hit`. I kept the source shoulder motion and fixed steering position. The fingers rely on painted separations at close range.
""")
    print('Report verified',n,shells,gap,area,nw)
if __name__=='__main__':report()
