from pathlib import Path
import numpy as np,collections,struct
from exchange import src,dst,read,fetch,rig,clipinfo
def connected(tri):
    graph=collections.defaultdict(set)
    for a,b,c in tri:
        graph[a].update([b,c]);graph[b].update([a,c]);graph[c].update([a,b])
    label=np.full(len(graph),-1,int);k=0
    for v in graph:
        if label[v]>=0:continue
        q={v}
        while q:
            i=q.pop()
            label[i]=k
            q.update(j for j in graph[i] if label[j]<0)
        k+=1
    return label,k
def borders(uv,tri):
    label,count=connected(tri)
    edgecount=collections.Counter(tuple(sorted((a,b))) for face in tri for a,b in zip(face,face[[1,2,0]]))
    edges=np.array([e for e,n in edgecount.items() if n==1])
    ids=label[edges[:,0]]
    a=uv[edges[:,0]];b=uv[edges[:,1]]
    delta=b-a
    length=np.sum(delta**2,1)
    # The closest pair for disjoint polygons includes at least one endpoint.
    dst=1.
    for k in range(count):
        points=uv[np.unique(edges[ids==k])]
        other=ids!=k
        r=points[:,None,:]-a[other]
        v=delta[other]
        factor=np.clip(np.sum(r*v,2)/length[other],0,1)
        dist=np.linalg.norm(r-factor[:,:,None]*v,axis=2)
        dst=min(dst,dist.min())
    return count,dst*1024
def verify(notes=True):
    g,d=read(dst);o,b=read(src)
    assert g['nodes']==o['nodes'] and len(g['skins'])==1 and len(g['meshes'])==1
    names,bm=rig(g,d);oldnames,obm=rig(o,b)
    assert names==oldnames and (bm==obm).all()
    meshes=[m['name'] for m in g['meshes']]
    mats=[m['name'] for m in g['materials']]
    assert meshes==[m['name'] for m in o['meshes']]
    assert mats==[m['name'] for m in o['materials']]
    info=clipinfo(g,d);prev=clipinfo(o,b)
    assert info==prev
    for clip,orig in zip(g['animations'],o['animations']):
        assert orig['name']==clip['name'] and orig['channels']==clip['channels']
        assert len(orig['samplers'])==len(clip['samplers'])
        for ch,och in zip(clip['samplers'],orig['samplers']):
            assert ch.get('interpolation')==och.get('interpolation')
            for key in ('input','output'):assert np.array_equal(fetch(g,d,ch[key]),fetch(o,b,och[key]))
    part=g['meshes'][0]['primitives'][0]
    att={k:fetch(g,d,v) for k,v in part['attributes'].items()}
    assert set(att)==set(('POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'))
    assert np.allclose(np.linalg.norm(att['NORMAL'],axis=1),1,atol=1e-6)
    assert np.allclose(att['WEIGHTS_0'].sum(1),1,atol=1e-6)
    assert att['JOINTS_0'].max()<len(names)
    w=(att['WEIGHTS_0']>0).sum(1).max()
    tri=fetch(g,d,part['indices']).reshape(-1,3)
    assert len(tri)<=5000
    vert=att['POSITION']
    old=fetch(o,b,o['meshes'][0]['primitives'][0]['attributes']['POSITION'])
    height=np.ptp(vert[:,1])
    assert abs(np.ptp(old[:,1])-height)<.00001 and abs(vert[:,1].min())<1e-6
    vertices,weld=np.unique(vert,axis=0,return_inverse=True)
    ix=weld.reshape(-1)[tri]
    _,shells=connected(ix)
    edges=collections.Counter(tuple(sorted([a,b])) for face in ix for a,b in zip(face,face[[1,2,0]]))
    assert set(edges.values())=={2} and shells==1
    lines=vertices[np.array(list(edges))]
    short=np.linalg.norm(lines[:,1]-lines[:,0],axis=1).min()
    uv=att['TEXCOORD_0'].astype(float)
    assert uv.min()>=0 and uv.max()<=1
    islands,pad=borders(uv,tri)
    a,b1,c=uv[tri].transpose(1,0,2)
    u,v=b1-a,c-a
    det=u[:,1]*v[:,0]-u[:,0]*v[:,1]
    coverage=det.sum()*.5
    print('Height',height,'Min edge',short,'max weights',w,'shells',shells,'islands',islands,'coverage',coverage,'gap',pad,'flipped',sum(det<=0))
    print('Clips',info,'Joints',names)
    assert det.min()>0 and pad>=8 and short>.008
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    img=g['bufferViews'][g['images'][0]['bufferView']]
    jpg=d[img['byteOffset']:img['byteOffset']+img['byteLength']]
    assert jpg==Path('tmp/atlas.jpg').read_bytes()
    start=jpg.find(b'\xff\xc0')
    assert start>=0 and struct.unpack_from('>HH',jpg,start+5)==(1024,1024)
    if not notes:return
    rows='\n'.join(f'| {key} | {prev[key][1]-prev[key][0]:.6f} | {end-start:.6f} | {start:.6f} – {end:.6f} |' for key,(start,end) in info.items())
    Path("out/notes.md").write_text(f"""# Spotted seal · galley cook

{len(tri):,} triangles, {shells} closed shell after welding UV splits, {height:.6f} m tall in rest pose. Maximum of {w} weights per corner.

One embedded 1024 × 1024 JPEG at quality 98 supplies base colour. The {islands} UV islands cover {coverage:.1%} of the atlas with a minimum gap of {pad:.2f} pixels. The light, fur, embroidery and contact shadows are baked into the colour.

## File comparison

Read back `refs/cook2.glb` and `out/lh-supper-cook2.glb`. The mesh `{meshes[0]}`, material `{mats[0]}`, ten joint names, hierarchy, rest transforms and inverse bind matrices match.

Both skins use {', '.join('`'+name+'`' for name in names)}.

All seven animation names, target channels, interpolation modes, sample times and transform values match exactly. Durations below are the last key time minus the first, in seconds.

| Motion | Reference | Export | Key range in both files |
| --- | ---: | ---: | ---: |
{rows}

## Remaining compromises

The smile reads best from the front. The tongue looks thin in strict profile. The baked shoulder spots stretch slightly when the cook raises both arms.
""")
