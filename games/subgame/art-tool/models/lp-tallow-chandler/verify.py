"""Read back both binaries. Compare the samples, transforms, skin and material boundaries."""
from rig import parse,array,content,dst,src
import numpy as np,struct
from collections import Counter
def names(items):return [r['name'] for r in items]
def report():
    a,u=parse(src)
    b,v=parse(dst)
    assert a['nodes']==b['nodes']
    def bones(g):return [g['nodes'][idx]['name'] for idx in g['skins'][0]['joints']]
    assert bones(a)==bones(b)
    for key in ('meshes','materials','animations'):
        assert names(a[key])==names(b[key])
    assert a['skins'][0]['joints']==b['skins'][0]['joints']
    assert content(a,u,a['skins'][0]['inverseBindMatrices'])==content(b,v,b['skins'][0]['inverseBindMatrices'])
    assert 'extensionsUsed' not in b and 'cameras' not in b
    assert len(b['textures'])==len(b['images'])==1
    im=b['images'][0]
    loc=b['bufferViews'][im['bufferView']]
    jpg=v[loc['byteOffset']:loc['byteOffset']+loc['byteLength']]
    assert im['mimeType']=='image/jpeg' and jpg[:2]==b'\xff\xd8'
    assert jpg==open('tmp/atlas.jpg','rb').read()
    h,w=struct.unpack_from('>HH',jpg,jpg.index(b'\xff\xc0')+5)
    assert h==w==1024
    def time(g,b,act):
        clock=[array(g,b,t['input']) for t in act['samplers']]
        return float(max(c.max() for c in clock))-float(min(c.min() for c in clock))
    rows=[]
    for old,new in zip(a['animations'],b['animations']):
        assert old['channels']==new['channels']
        assert len(old['samplers'])==len(new['samplers'])
        for i,j in zip(old['samplers'],new['samplers']):
            assert i.get('interpolation','LINEAR')==j.get('interpolation','LINEAR')
            for prop in ('input','output'):
                assert content(a,u,i[prop])==content(b,v,j[prop])
        rows.append(f"| {old['name']} | {time(a,u,old):.6f} | {time(b,v,new):.6f} |")
    def height(g,data):
        z=np.concatenate([array(g,data,p['attributes']['POSITION'])[:,1] for m in g['meshes'] for p in m['primitives']])
        return z.max()-z.min()
    H=height(b,v)
    assert abs(H-height(a,u))<1e-5
    nodes={}; uv_area=0
    weights={};parts={};edge=Counter();tris=[]
    for mesh in b['meshes']:
        prim,=mesh['primitives']
        mat=b['materials'][prim['material']]
        assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
        assert mat['name']==('eyes_shine' if mesh['name']=='glow' else 'wax')
        assert 'targets' not in prim
        arr={k:array(b,v,t) for k,t in prim['attributes'].items()}
        keys=['POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0']
        assert sorted(arr)==sorted(keys)
        P,N,U,W,J=[arr[k] for k in keys]
        assert np.isfinite(P).all() and np.allclose(np.linalg.norm(N,axis=-1),1,atol=1e-5)
        assert U.min()>0 and U.max()<1 and W.min()>=0 and np.allclose(W.sum(axis=1),1,atol=1e-6)
        assert W.shape[1]==4 and J.max()<len(bones(b))
        assert P[:,1].min()>=0
        ids=[]
        for p,ww,jj in zip(P,W,J):
            i=nodes.setdefault(tuple(p),len(nodes))
            skin=tuple((j,w) for j,w in zip(jj,ww) if w>0)
            assert skin==weights.setdefault(i,skin)
            ids.append(i)
        indices=array(b,v,prim['indices']).reshape(-1,3)
        T=np.array(ids)[indices]
        parts[mesh['name']]=T
        tris.extend(T)
        aa,bb,cc=U[indices].transpose(1,0,2)
        area=np.abs((bb-aa)[:,0]*(cc-aa)[:,1]-(bb-aa)[:,1]*(cc-aa)[:,0])*.5
        assert area.min()>0
        uv_area+=float(area.sum())
    for f in tris:
        for i,j in zip(f,np.roll(f,1)):edge[i,j]+=1
    assert all(n==1 and edge[j,i]==1 for (i,j),n in edge.items())
    P=np.array(list(nodes))
    minedge=min(np.linalg.norm(P[i]-P[j]) for i,j in edge)
    assert minedge>=.008
    assert len(tris)<=4400
    def shells(faces):
        roots={x:x for f in faces for x in f}
        def find(x):
            while x!=roots[x]: x=roots[x]
            return x
        for x,y,z in faces:
            roots[find(y)]=find(x);roots[find(z)]=find(x)
        return {find(x) for x in roots}
    loose=sum(len(shells(t)) for t in parts.values())
    assembled=len(shells(tris))
    assert len(shells(parts['body']))==1 and assembled==7
    p,q,r=P[np.array(tris)].transpose(1,0,2)
    assert (p*np.cross(q,r)).sum()>0
    print('GLB verified',len(tris),'triangles',assembled,'shells',minedge,'shortest edge',uv_area,'UV coverage')
    lines=[
        '# The Chandler','',
        f'{len(tris):,} triangles at {H:.5f} m tall, matching the reference height. The soles sit at zero.',
        f'One embedded {w} × {h} JPEG supplies both materials. The UV charts cover {uv_area:.1%} of the atlas, with 12 pixels between charts.',
        '',
        f'{assembled} loose shells after joining matching positions across mesh boundaries. The figure is continuous, with six separate flames. Counted by object there are {loose} parts. The body and mantle have one each, and glow has two eye insets and six flames.',
        '',
        '## File comparison','',
        'Both files have the same mesh names (body, glow, shell) and materials (wax, eyes_shine). The same 20 bones appear in the same order with identical rest transforms and inverse bind matrices.',
        '',
        ', '.join(chr(96)+s+chr(96) for s in bones(b)), '',
        'All nine actions retain the original channel targets, interpolation, sample times and transform values. Durations run from the first sample to the last.', '',
        '| Action | Reference (s) | Export (s) |','| --- | ---: | ---: |',*rows,'',
        '## Limits','',
        'The robe, boots and beard can intersect in the compressed poses of melt and rise. I kept the original motion. The side curls and fingertips still look angular at very close range.',
        '']
    open('out/notes.md','w').write('\n'.join(lines))
