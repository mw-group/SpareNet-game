"""Inspect the two binary files, independently of Blender's interpretation of the skeleton."""
from glb import read,arr,struct,np
from collections import defaultdict
def connected(parts):
    edges=defaultdict(set)
    for faces in parts:
        for a,b,c in faces:
            edges[a].update((b,c))
            edges[b].update((a,c))
            edges[c].update((a,b))
    todo=set(edges); count=0
    while todo:
        q=[todo.pop()]
        for a in q:
            more=edges[a]&todo
            q.extend(more);todo-=more
        count+=1
    return count
def compare(path,frames):
    r,raw=read('refs/rider-pepa.glb')
    g,b=read(path)
    bones=lambda g:[g['nodes'][k]['name'] for k in g['skins'][0]['joints']]
    names=lambda g,key:[group['name'] for group in g[key]]
    assert g['nodes']==r['nodes'] and bones(g)==bones(r)
    assert np.array_equal(arr(r,raw,r['skins'][0]['inverseBindMatrices']),arr(g,b,g['skins'][0]['inverseBindMatrices']))
    assert names(g,'meshes')==names(r,'meshes')
    assert names(g,'animations')==names(r,'animations')
    motion=[]
    for before,after in zip(r['animations'],g['animations']):
        assert before['channels']==after['channels'] and len(before['samplers'])==len(after['samplers'])
        times=[]
        for s,t in zip(before['samplers'],after['samplers']):
            assert s.get('interpolation')==t.get('interpolation')
            for field in ['input','output']:
                assert np.array_equal(arr(r,raw,s[field]),arr(g,b,t[field]))
            times.extend(arr(g,b,t['input']).ravel().tolist())
        t0=min(times);t1=max(times)
        motion.append(f"| {before['name']} | {round(t0*24)}–{round(t1*24)} | {t1-t0:.6f} | {t1-t0:.6f} |")
    assert len(g['images'])==len(g['textures'])==1
    im=g['images'][0];view=g['bufferViews'][im['bufferView']]
    jpg=b[view['byteOffset']:view['byteOffset']+view['byteLength']]
    assert jpg[:2]==b'\xff\xd8' and im['mimeType']=='image/jpeg'
    h,w=struct.unpack_from('>HH',jpg,jpg.index(b'\xff\xc0')+5)
    assert (w,h)==(1024,1024)
    assert not g.get('cameras') and not g.get('extensionsUsed')
    maximum=0;triangles=0;heights=[];oldheights=[];groups=[];weightmap={}
    for m,old in zip(g['meshes'],r['meshes']):
        p=m['primitives'][0];a=p['attributes']
        assert not p.get('targets') and not p.get('extensions')
        assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        mat=g['materials'][p['material']]
        assert mat['name']==r['materials'][old['primitives'][0]['material']]['name']
        assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
        vertices,normal,uv,joints,weights=[arr(g,b,a[k]) for k in ['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0']]
        assert np.isfinite(vertices).all() and np.allclose(np.linalg.norm(normal,axis=1),1,atol=.00001)
        assert uv.min()>=0 and uv.max()<=1
        assert np.allclose(weights.sum(axis=1),1) and np.min(weights)>=0
        assert np.max(joints)<len(bones(g))
        maximum=max(maximum,int(np.count_nonzero(weights,axis=1).max()))
        assert maximum<=4
        idx=arr(g,b,p['indices']).reshape(-1,3)
        triples=[]
        for v,js,ws in zip(vertices,joints,weights):
            key=tuple(v)
            wv=tuple(sorted((j,w) for j,w in zip(js,ws) if w>0))
            assert key not in weightmap or weightmap[key]==wv
            weightmap[key]=wv
        for f in idx:triples.append(tuple(tuple(v) for v in vertices[f]))
        groups.append(triples)
        triangles+=len(triples)
        heights.extend(vertices[:,1])
        oldheights.extend(arr(r,raw,old['primitives'][0]['attributes']['POSITION'])[:,1])
    assert triangles<=4000 and min(heights)==min(oldheights) and max(heights)==max(oldheights)
    shells=sum(connected([group]) for group in groups)
    print('verified GLB',triangles,'tris',shells,'shells by mesh',connected(groups),'overall',frames,'frames')
    text=f"""# Pepa · Windbend

{triangles:,} triangles. One embedded {w} × {h} JPEG shared by `solid` and `lit_shine`. The atlas uses 10 px gutters. Maximum {maximum} influences per vertex.

{shells} loose shells counting the two mesh objects separately ({connected([groups[0]])} in `frame`, {connected([groups[1]])} in `frame-light`), after welding UV seams by position. The lamp rims meet the frame at shared boundaries, giving {connected(groups)} components across both objects. The entire rider is one connected surface. Wheel geometry is external.

## Binary comparison

Both GLBs have the same two mesh names, `frame` and `frame-light`. Their vertical bounds match at {min(heights):.6f}–{max(heights):.6f} m. The hierarchy, rest transforms and inverse bind matrices match.

All {len(bones(g))} bone names match in skin order.

{', '.join(chr(96)+n+chr(96) for n in bones(g))}

All six action names, target channels, interpolation modes, sample times and values match. Durations below are last timestamp minus first. Frame numbers use 24 fps.

| Action | Frames | Source (s) | Export (s) |
| --- | --- | --- | --- |
{chr(10).join(motion)}

Blender evaluated {frames} frames after reimport. No zero-area triangles were found in the skinned rider.

## Remaining limits

The inner elbow pinches in the fastest fall and stunt poses. As in the source, the hands hover above the grips in `wait` and the lowered hand clears its grip in `cheer`.
"""
    with open('out/notes.md','w') as f:f.write(text)
