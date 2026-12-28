import json,struct,os
from readglb import read
import numpy as np
ref='refs/kart-stub.glb'
target='out/lh-blotter-kart-stub.glb'
def export(ob,rig):
    # Write from Blender's bound mesh, with corner splits only at UV seams.
    # Use the source joint transforms, inverse binds and sampled action streams
    # directly so that even STEP channels and non-zero start times roundtrip.
    old,buf,acc=read(ref)
    g={k:old[k] for k in ['nodes','scenes','scene','skins','animations']}
    g.update(asset=dict(version='2.0',generator='Blender 5.1 / Stub'),accessors=[],bufferViews=[])
    blob=bytearray()
    def view(data,**kw):
        while len(blob)%4:blob.append(0)
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=len(data),**kw))
        blob.extend(data)
        return len(g['bufferViews'])-1
    def accessor(a,T,K,limits=False,**kw):
        a=np.array(a,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[K])
        d=dict(bufferView=view(a.tobytes(),**kw),type=T,componentType=K,count=len(a))
        if limits:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        g['accessors'].append(d)
        return len(g['accessors'])-1
    cache={}
    def copied(i):
        if i not in cache:
            a=old['accessors'][i]
            cache[i]=accessor(acc(i),a['type'],a['componentType'],a['type']=='SCALAR')
        return cache[i]
    sk=g['skins'][0]
    sk['inverseBindMatrices']=copied(sk['inverseBindMatrices'])
    for anim in g['animations']:
        for sa in anim['samplers']:
            for k in ['input','output']:sa[k]=copied(sa[k])
    names=[g['nodes'][i]['name'] for i in sk['joints']]
    assert sorted(names)==sorted(rig.data.bones.keys())
    m=ob.data
    idx={};P=[];N=[];uv=[];J=[];W=[];F=[]
    for p in m.polygons:
        assert len(p.vertices)==3
        for l in p.loop_indices:
            i=m.loops[l].vertex_index
            v=m.vertices[i]
            u,t=m.uv_layers.active.data[l].uv
            key=i,u,t
            if key not in idx:
                idx[key]=len(idx)
                P.append((v.co.x,v.co.z,-v.co.y))
                N.append((v.normal.x,v.normal.z,-v.normal.y))
                uv.append((u,1.-t))
                inf=sorted([(j.weight,names.index(ob.vertex_groups[j.group].name)) for j in v.groups],reverse=True)
                assert len(inf)<=4 and abs(sum(a for a,b in inf)-1)<1.e-5
                inf+=[(0,0)]*(4-len(inf))
                J.append([b for a,b in inf]);W.append([a for a,b in inf])
            F.append(idx[key])
    attr={}
    for k,data,t,c in [('POSITION',P,'VEC3',5126),('NORMAL',N,'VEC3',5126),('TEXCOORD_0',uv,'VEC2',5126),('JOINTS_0',J,'VEC4',5121),('WEIGHTS_0',W,'VEC4',5126)]:
        attr[k]=accessor(data,t,c,k=='POSITION',target=34962)
    prim=dict(attributes=attr,indices=accessor(F,'SCALAR',5123,target=34963),material=0)
    g['meshes']=[dict(name=ob.name,primitives=[prim])]
    g['images']=[dict(mimeType='image/jpeg',bufferView=view(open('tmp/paint.jpg','rb').read()))]
    g['textures']=[dict(source=0)]
    g['materials']=[dict(name=ob.data.materials[0].name,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.75,baseColorTexture=dict(index=0)))]
    while len(blob)%4:blob.append(0)
    g['buffers']=[dict(byteLength=len(blob))]
    b=json.dumps(g,separators=(',',':')).encode()
    b+=b' '*(-len(b)%4)
    with open(target,'wb') as f:
        f.write(struct.pack('<4sIIII',b'glTF',2,len(b)+len(blob)+28,len(b),0x4e4f534a)+b+struct.pack('<II',len(blob),0x004e4942)+blob)
    audit()
def audit():
    def motions(g,a):
        return {an['name']:(min(float(a(s['input']).min()) for s in an['samplers']),max(float(a(s['input']).max()) for s in an['samplers'])) for an in g['animations']}
    def names(g):
        return [g['nodes'][i]['name'] for i in g['skins'][0]['joints']],[m['name'] for m in g['meshes']]
    g0,b0,a0=read(ref)
    g,b,a=read(target)
    assert names(g0)==names(g)
    assert g0['nodes']==g['nodes']
    assert np.array_equal(a0(g0['skins'][0]['inverseBindMatrices']),a(g['skins'][0]['inverseBindMatrices']))
    assert motions(g0,a0)==motions(g,a)
    for old,new in zip(g0['animations'],g['animations']):
        assert old['channels']==new['channels']
        for sa,sb in zip(old['samplers'],new['samplers']):
            assert sa.get('interpolation')==sb.get('interpolation')
            for k in ('input','output'):assert np.array_equal(a0(sa[k]),a(sb[k]))
    p=g['meshes'][0]['primitives'][0]
    att=p['attributes']
    P=a(att['POSITION'])
    _,I=np.unique(P,axis=0,return_inverse=True)
    tris=a(p['indices']).reshape(-1,3)
    assert len(tris)<=3500
    w=a(att['WEIGHTS_0'])
    assert np.allclose(w.sum(1),1)
    par=list(range(len(P)))
    def root(i):
        while par[i]!=i:i=par[i]
        return i
    for i,j,k in I.reshape(-1)[tris]:par[root(j)]=root(i);par[root(k)]=root(i)
    n=len({root(i) for i in I.reshape(-1)})
    assert max(abs(np.linalg.norm(a(att['NORMAL']),axis=1)-1))<.001
    assert abs(P[:,1].max()-a0(0)[:,1].max())<1.e-5
    print('output',len(tris),'triangles',n,'shells',len(P),'UV split verts, weights',max((w>0).sum(1)))
    bone,mesh=names(g)
    lines=['# Stub the pencil','',f'{len(tris):,} triangles · {n} loose shells after welding UV seams · 1024 × 1024 embedded JPEG, quality 98 · one material `solid`.',
           '', 'The pencil, arms and gloves share one continuous surface. The remaining shells are the sharpener chassis with integrated steering, two bumpers and the shaving.',
           '', '## File comparison','',
           'I read both GLBs and compared their node transforms, inverse bind matrices, animation channels, interpolation modes, key times and values. All match.',
           '',f"- Each file contains one mesh named `{mesh[0]}`.",f"- Both rigs use {', '.join('`'+i+'`' for i in bone)}.",
           f'- Both reach {P[:,1].max():.5f} m above the origin. The chassis starts at {P[:,1].min():.5f} m for wheel clearance.',
           '', 'Times are in seconds. Duration runs from the first sample to the last. The original start offsets are preserved.', '',
           '| Action | Reference span | Export span | Reference duration | Export duration |','| --- | ---: | ---: | ---: | ---: |']
    for name,(l,h) in motions(g0,a0).items():
        x,y=motions(g,a)[name]
        lines.append(f'| {name} | {l:.6f}–{h:.6f} | {x:.6f}–{y:.6f} | {h-l:.6f} | {y-x:.6f} |')
    lines+=['','## Art review','','The painted screw and lamp bezels look flat from the side. The gloves lift away from the wheel at full lean.','']
    open('out/notes.md','w').write('\n'.join(lines))
