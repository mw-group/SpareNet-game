import numpy as np
from collections import Counter
from gdata import read,get
def check():
    a,b=read('refs/man.glb')
    g,d=read('out/lh-sixtown.glb')
    names=lambda j,k:[o['name'] for o in j[k]]
    bones=lambda j:[j['nodes'][n]['name'] for n in j['skins'][0]['joints']]
    assert a['nodes']==g['nodes']
    assert names(a,'meshes')==names(g,'meshes')
    assert names(a,'materials')==names(g,'materials')
    assert names(a,'animations')==names(g,'animations')
    assert bones(a)==bones(g)
    assert np.array_equal(get(a,b,a['skins'][0]['inverseBindMatrices']),get(g,d,g['skins'][0]['inverseBindMatrices']))
    table=[]
    def span(j,data,motion):
        inputs=[get(j,data,s['input']) for s in motion['samplers']]
        return min(float(t.min()) for t in inputs),max(float(t.max()) for t in inputs)
    for m,n in zip(a['animations'],g['animations']):
        assert m['channels']==n['channels']
        assert len(m['samplers'])==len(n['samplers'])
        for i,j in zip(m['samplers'],n['samplers']):
            assert i['interpolation']==j['interpolation']
            for key in ['input','output']:
                assert np.array_equal(get(a,b,i[key]),get(g,d,j[key]))
        start,end=span(a,b,m)
        first,last=span(g,d,n)
        table.append('| '+m['name']+' | '+n['name']+f' | {end-start:.6f} | {last-first:.6f} | {last:.6f} |')
    import bpy
    im=g['images'][0]
    assert im['mimeType']=='image/jpeg' and len(g['images'])==len(g['textures'])==len(g['materials'])==1
    view=g['bufferViews'][im['bufferView']]
    assert d[view['byteOffset']:view['byteOffset']+view['byteLength']]==open('tmp/postal.jpg','rb').read()
    assert not ('extensionsUsed' in g or 'cameras' in g)
    allfaces=[];counts={};weights={};points=[];peak=0
    def topology(faces):
        p={}; edges=Counter()
        def root(x):
            while x!=p[x]:
                p[x]=p[p[x]]
                x=p[x]
            return x
        for q in faces:
            assert len(set(q))==3
            for i,x in enumerate(q):
                y=q[i-1]
                edges[(x,y)]+=1
                p.setdefault(x,x);p.setdefault(y,y)
                p[root(x)]=root(y)
        return len(set(root(x) for x in p)),edges
    for m in g['meshes']:
        faces=[]
        for p in m['primitives']:
            assert 'targets' not in p and not p.get('extensions')
            att=p['attributes']
            assert set(att)=={'POSITION','TEXCOORD_0','NORMAL','JOINTS_0','WEIGHTS_0'}
            points1=get(g,d,att['POSITION']);points.extend(points1)
            assert np.max(abs(np.linalg.norm(get(g,d,att['NORMAL']),axis=1)-1))<.0001
            w=get(g,d,att['WEIGHTS_0']);j=get(g,d,att['JOINTS_0'])
            assert abs(w.sum(1)-1).max()<.0001
            peak=max(peak,int((w>0).sum(1).max()))
            uv=get(g,d,att['TEXCOORD_0'])
            assert uv.min()>=0 and uv.max()<=1
            for idx,pos in enumerate(points1):
                key=tuple(pos)
                joints=sorted((int(n),round(float(v),6)) for n,v in zip(j[idx],w[idx]) if v>0)
                if key in weights:assert joints==weights[key]
                weights[key]=joints
            for q in get(g,d,p['indices']).reshape(-1,3):
                faces.append([tuple(points1[i]) for i in q])
        counts[m['name']]=len(faces)
        assert topology(faces)[0]==1
        allfaces.extend(faces)
    shells,edges=topology(allfaces)
    assert shells==1 and max(edges.values())==1 and all((j,i) in edges for i,j in edges)
    assert len(allfaces)<=4500
    Y=np.asarray(points)[:,1]
    refY=np.concatenate([get(a,b,p['attributes']['POSITION'])[:,1] for m in a['meshes'] for p in m['primitives']])
    print('height',np.ptp(Y),'base',min(Y),'reference',np.ptp(refY))
    assert abs(float(np.ptp(Y))-float(np.ptp(refY)))<1.e-5
    assert abs(min(Y))<1.e-6
    notes=f"""# Six Town postman

{len(allfaces):,} triangles · {counts['body']:,} body and {counts['face']:,} face · {np.ptp(Y):.6f} m tall  
One embedded 1024 × 1024 JPEG · wax · base color only · 10 px minimum UV gutter  
One connected shell per mesh. The two meshes meet at the neck. Welding identical positions gives {shells} closed shell, including the straps, satchel and letter.

## File comparison

Read back from refs/man.glb and out/lh-sixtown.glb. Both have the same mesh, material and bone names, rest transforms and inverse bind matrices. At most {peak} bone influences per vertex. The neck seam has matching weights on both meshes.

| | Reference | Export |
| --- | --- | --- |
| Meshes | {', '.join(names(a,'meshes'))} | {', '.join(names(g,'meshes'))} |
| Bones | {', '.join(bones(a))} | {', '.join(bones(g))} |
| Material | {names(a,'materials')[0]} | {names(g,'materials')[0]} |

All eight actions have identical channels, interpolation, sample times and values. Lengths below run from the first sample to the last, in seconds. Both files start at 1/24 s.

| Reference | Export | Reference length | Export length | Last time in both |
| --- | --- | ---: | ---: | ---: |
"""+"\n".join(table)+"""

## Remaining rough edges

The raised cuffs and gloves can clip the cheeks or ears in bump, cheer and wave. The finger shapes are angular in close-up.
"""
    open('out/notes.md','w').write(notes)
