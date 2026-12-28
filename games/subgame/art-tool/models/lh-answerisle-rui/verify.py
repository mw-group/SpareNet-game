"""Read both GLBs back from disk. Check the rig, sampled channels, image and welded surface."""
from readref import read
import numpy as np
import struct
from collections import Counter,defaultdict
def groups(faces):
    graph=defaultdict(set)
    for a,b,c in faces:
        graph[a].update((b,c));graph[b].add(a);graph[c].add(a)
    pending=set(graph)
    while pending:
        seed=pending.pop()
        patch=[seed]
        for v in patch:
            nb=graph[v]&pending
            patch.extend(nb)
            pending.difference_update(nb)
        yield patch
def dimensions(jpg):
    assert jpg[:2]==b'\xff\xd8'
    i=2
    while i<len(jpg):
        marker=jpg[i+1]
        if marker in (192,193,194):
            return struct.unpack_from('>HH',jpg,i+5)
        i+=2+struct.unpack_from('>H',jpg,i+2)[0]
    raise ValueError('Missing SOF')
def check(source,dest,results=None):
    old,a,_=read(source)
    new,b,data=read(dest)
    def names(g,kind):return [o['name'] for o in g[kind]]
    for kind in ('animations','meshes','materials'):
        assert names(old,kind)==names(new,kind)
    def bones(g):
        return [g['nodes'][n]['name'] for n in g['skins'][0]['joints']]
    assert bones(old)==bones(new)
    assert old['nodes']==new['nodes'] and old['skins']==new['skins']
    assert np.array_equal(a(old['skins'][0]['inverseBindMatrices']),b(new['skins'][0]['inverseBindMatrices']))
    def lengths(an,readac):
        ts=[readac(sm['input']) for sm in an['samplers']]
        return min(float(t.min()) for t in ts),max(float(t.max()) for t in ts)
    rows=[]
    for x,y in zip(old['animations'],new['animations']):
        assert x==y
        for sm in x['samplers']:
            for channel in ('input','output'):
                assert a(sm[channel]).tobytes()==b(sm[channel]).tobytes()
        start,stop=lengths(x,a);begin,end=lengths(y,b)
        assert (start,stop)==(begin,end)
        rows.append(f"| {x['name']} | {stop-start:.6f} | {end-begin:.6f} | {start:.6f} – {stop:.6f} |")
    assert len(new['images'])==1 and len(new['textures'])==1 and len(new['materials'])==1
    im=new['images'][0]
    assert im['mimeType']=='image/jpeg'
    view=new['bufferViews'][im['bufferView']]
    offset=view['byteOffset']
    jpg=data[offset:offset+view['byteLength']]
    hh,ww=dimensions(jpg)
    assert ww==hh==1024
    assert not new.get('extensionsUsed') and not new.get('cameras')
    prim=new['meshes'][0]['primitives'][0]
    assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    p,n,uv,w,j=[b(prim['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0')]
    faces=b(prim['indices']).reshape(-1,3)
    assert len(faces)<=5500 and not prim.get('targets')
    assert (w>=0).all() and (j<len(bones(new))).all() and np.allclose(w.sum(axis=1),1)
    assert np.allclose(np.linalg.norm(n,axis=1),1,atol=.00001)
    refp=a(old['meshes'][0]['primitives'][0]['attributes']['POSITION'])
    height=np.ptp(p[:,1])
    assert abs(float(height-np.ptp(refp[:,1])))<1e-6 and p[:,1].min()==0.
    unique,idx=np.unique(p,axis=0,return_inverse=True)
    welded=idx[faces]
    edges=Counter((i,j) for f in welded for i,j in zip(f,f[[1,2,0]]))
    assert all(edges[i,j]==edges[j,i]==1 for i,j in edges)
    shells=len(list(groups(welded)))
    assert shells==1
    # Vertices split at UV edges must be indistinguishable in motion.
    memo={}
    for k,wt,jo in zip(idx,w,j):
        pair=wt.tobytes()+jo.tobytes()
        assert memo.setdefault(k,pair)==pair
    shortest=min(np.linalg.norm(unique[i]-unique[j]) for i,j in edges)
    assert shortest>=.008
    boxes=[]
    assert np.all((uv>=0)&(uv<=1))
    for patch in groups(faces):
        corners=uv[patch]*1024
        boxes.append((corners.min(axis=0),corners.max(axis=0)))
    gutter=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for i,(a,b) in enumerate(boxes) for c,d in boxes[:i])
    assert gutter>=8
    A,B,C=(uv[faces]*1024).transpose(1,0,2)
    U,V=B-A,C-A
    areas=abs(U[:,0]*V[:,1]-U[:,1]*V[:,0])*.5
    assert areas.min()>0
    usage=100*areas.sum()/1024**2
    print('Verified surface, height, UVs and weights.',len(faces),shells,height,gutter,usage,'max weights',np.count_nonzero(w,axis=1).max())
    print('Verified bone transforms, inverse binds, samples and names',bones(new),names(new,'animations'))
    if results is None:return
    samples=sum(n for n,_,_ in results.values())
    assert all(not count for _,_,count in results.values())
    note=f"""# Rui · Island cook

{len(faces):,} triangles, {len(unique):,} welded vertices, {shells} closed shell and no loose pieces. Height matches the source at {height:.6f} m with both soles at zero. The shortest edge measures {shortest*1000:.2f} mm.

One embedded {ww} × {hh} JPEG supplies all colour and light. The {len(boxes)} UV charts cover {usage:.1f}% of the atlas with {gutter:.0f} px minimum separation. The skin uses up to {np.count_nonzero(w,axis=1).max()} weights per vertex.

## File comparison

Read `refs/rui.glb` and `out/lh-answerisle-rui.glb` after export. Both have the mesh and object `body`, material `wax` and armature `person`. All seven bone names match in order ({', '.join(bones(new))}). The node hierarchy, rest transforms and inverse bind matrices match exactly.

All ten action names, channel targets, sample times and sampled values match. Length is the last key time minus the first. The original start offsets are preserved.

| Action | Reference length (s) | Export length (s) | Key range in both (s) |
| --- | ---: | ---: | ---: |
{chr(10).join(rows)}

No intersections between non-adjacent triangles were found in the rest pose or at {samples} tested animation times, including every key and the midpoints between keys. No disjoint, same-facing triangles were found within 4 mm at rest.

## Art review

The apron pocket compresses at the deepest bend in `pick`. The fingertips still look a little angular in close-up. The wheat embroidery and brass buttons are new details.

Rebuild with `node blender.mjs make.py`. The turnaround and pose renders use Blender Workbench in flat texture mode after reimporting the GLB.
"""
    open('out/notes.md','w').write(note)
if __name__=='__main__':check('refs/rui.glb','out/lh-answerisle-rui.glb')
