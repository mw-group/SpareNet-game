"""Write Blender meshes into the original skeleton's coordinate frame.
Preserve original sample times (including the air hold), STEP channels,
bind matrices and node rotations without a quaternion round trip."""
import numpy as np, os, json, struct
from collections import defaultdict,Counter
from pathlib import Path
reference='refs/kart-wata.glb'
target='out/lh-blotter-kart-wata.glb'
def read(filename):
    raw=Path(filename).read_bytes()
    magic,version,total,jslen,tag=struct.unpack_from('<4sIII4s',raw)
    assert magic==b'glTF' and version==2 and len(raw)==total and tag==b'JSON'
    return json.loads(raw[20:20+jslen]),raw[28+jslen:]
def blob(pair,i):
    j,data=pair
    v=j['bufferViews'][i]
    offset=v.get('byteOffset',0)
    return data[offset:offset+v['byteLength']]
def array(pair,i):
    a=pair[0]['accessors'][i]
    buf=blob(pair,a['bufferView'])
    size={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']]
    dtype={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']]
    return np.frombuffer(buf,dtype,count=a['count']*size,offset=a.get('byteOffset',0)).reshape(-1,size)
def export(objects):
    old=read(reference)
    j={k:v for k,v in old[0].items() if k in ['scenes','scene','nodes','skins','animations']}
    j.update(asset={'version':'2.0','generator':'Blender 5.1 / Wata'},accessors=[],bufferViews=[],meshes=[],materials=[],extensionsUsed=['KHR_materials_unlit'])
    data=bytearray()
    def view(buf,**kw):
        v={'buffer':0,'byteOffset':len(data),'byteLength':len(buf),**kw}
        j['bufferViews'].append(v)
        data.extend(buf);data.extend(bytes(-len(data)%4))
        return len(j['bufferViews'])-1
    def acc(x,typeid,component=5126,limits=False,target=34962):
        a=np.array(x,dtype={5126:'<f4',5121:'u1',5123:'<u2'}[component])
        assert np.isfinite(a).all()
        v={'bufferView':view(a.tobytes(),target=target),'componentType':component,'count':len(a),'type':typeid}
        if limits:v.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        j['accessors'].append(v)
        return len(j['accessors'])-1
    refs={}
    def keep(i,times=False):
        if i not in refs:
            a=old[0]['accessors'][i].copy()
            a['bufferView']=view(blob(old,a['bufferView']))
            if times:
                vals=array(old,i)
                a.update(min=vals.min(0).tolist(),max=vals.max(0).tolist())
            refs[i]=len(j['accessors'])
            j['accessors'].append(a)
        return refs[i]
    for skin in j['skins']:skin['inverseBindMatrices']=keep(skin['inverseBindMatrices'])
    for act in j['animations']:
        for s in act['samplers']:
            s['input']=keep(s['input'],True)
            s['output']=keep(s['output'])
    j['images']=[dict(mimeType='image/jpeg',name='Wata',bufferView=view(Path('tmp/wata.jpg').read_bytes()))]
    j['textures']=[{'source':0,'sampler':0}]
    j['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]
    def y_up(q):return (q.x,q.z,-q.y)
    names=[j['nodes'][q]['name'] for q in j['skins'][0]['joints']]
    for i,m in enumerate(old[0]['meshes']):
        o=next(o for o in objects if o.name==m['name'])
        me=o.data
        assert np.allclose(np.array(o.matrix_world),np.eye(4))
        vert={};pos=[];normal=[];tex=[];bones=[];weights=[];idx=[]
        for poly in me.polygons:
            assert len(poly.vertices)==3
            for l in poly.loop_indices:
                k=me.loops[l].vertex_index
                v=me.vertices[k];u,w=me.uv_layers.active.data[l].uv
                key=(k,u,w)
                if key not in vert:
                    vert[key]=len(vert)
                    pos.append(y_up(v.co));normal.append(y_up(v.normal.normalized()))
                    tex.append((u,1-w))
                    groups=sorted([(r.weight,names.index(o.vertex_groups[r.group].name)) for r in v.groups if r.weight>0],reverse=True)
                    assert 0<len(groups)<=4
                    groups.extend([(0.,0)]*(4-len(groups)))
                    bones.append([k for a,k in groups])
                    weights.append([a for a,k in groups])
                idx.append(vert[key])
        primitive={'attributes':{'POSITION':acc(pos,'VEC3',limits=True),'NORMAL':acc(normal,'VEC3'),'TEXCOORD_0':acc(tex,'VEC2'),'JOINTS_0':acc(bones,'VEC4',5121),'WEIGHTS_0':acc(weights,'VEC4')},'indices':acc(idx,'SCALAR',5123,target=34963),'material':i}
        j['meshes'].append({'name':o.name,'primitives':[primitive]})
        j['materials'].append({'name':me.materials[0].name,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.75},'extensions':{'KHR_materials_unlit':{}}})
    j['buffers']=[dict(byteLength=len(data))]
    encoded=json.dumps(j,separators=(',',':')).encode()
    encoded+=b' '*(-len(encoded)%4)
    Path(target).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(encoded),len(encoded),b'JSON')+encoded+struct.pack('<I4s',len(data),b'BIN\0')+data)

def audit():
    before,after=read(reference),read(target)
    a,b=before[0],after[0]
    assert a['nodes']==b['nodes']
    assert a['skins'][0]['joints']==b['skins'][0]['joints']
    assert np.array_equal(*[array(p,p[0]['skins'][0]['inverseBindMatrices']) for p in [before,after]])
    def names(j):
        bones=[j['nodes'][q]['name'] for q in j['skins'][0]['joints']]
        meshes=[m['name'] for m in j['meshes']]
        mats=[j['materials'][m['primitives'][0]['material']]['name'] for m in j['meshes']]
        return bones,meshes,mats
    def timeline(pair,act):
        times=[array(pair,s['input']) for s in act['samplers']]
        lo=min(float(x.min()) for x in times)
        hi=max(float(x.max()) for x in times)
        return lo,hi,hi-lo
    assert names(a)==names(b)
    assert len(a['animations'])==len(b['animations'])
    comp=[]
    for first,last in zip(a['animations'],b['animations']):
        assert first['name']==last['name'] and first['channels']==last['channels']
        assert len(first['samplers'])==len(last['samplers'])
        for x,y in zip(first['samplers'],last['samplers']):
            for field in ('input','output'):
                assert np.array_equal(array(before,x[field]),array(after,y[field]))
            assert x.get('interpolation','LINEAR')==y.get('interpolation','LINEAR')
        comp.append((first['name'],timeline(before,first),timeline(after,last)))
    def bounds(pair):
        y=np.concatenate([array(pair,p['attributes']['POSITION'])[:,1] for m in pair[0]['meshes'] for p in m['primitives']])
        return float(y.min()),float(y.max())
    assert bounds(before)==bounds(after)
    assert len(b['images'])==len(b['textures'])==1 and b['images'][0]['mimeType']=='image/jpeg'
    jpeg=blob(after,b['images'][0]['bufferView'])
    assert jpeg[:2]==b'\xff\xd8'
    start=next(jpeg.index(t) for t in (b'\xff\xc0',b'\xff\xc2') if t in jpeg)
    assert struct.unpack_from('>HH',jpeg,start+5)==(1024,1024)
    G=defaultdict(set)
    edges=Counter()
    counts=[];area=0;maxbones=0;minimum=1.
    charts=[]
    for m in b['meshes']:
        p=m['primitives'][0]
        att={k:array(after,q) for k,q in p['attributes'].items()}
        assert set(att)=={'POSITION','TEXCOORD_0','NORMAL','WEIGHTS_0','JOINTS_0'}
        assert np.allclose(att['WEIGHTS_0'].sum(1),1.)
        assert np.allclose(np.linalg.norm(att['NORMAL'],axis=1),1.,atol=1e-4)
        maxbones=max(maxbones,int((att['WEIGHTS_0']>0).sum(1).max()))
        tri=array(after,p['indices']).reshape(-1,3)
        counts.append(len(tri))
        pts=att['POSITION'][tri]
        uv=att['TEXCOORD_0'][tri]*1024
        charts.extend(uv)
        assert uv.min()>=0 and uv.max()<=1024
        r,s,t=uv.transpose(1,0,2)
        area+=np.abs((s-r)[:,0]*(t-r)[:,1]-(s-r)[:,1]*(t-r)[:,0]).sum()/2
        for f in pts:
            for i in range(3):
                x,y=tuple(f[i]),tuple(f[i-1])
                G[x].add(y);G[y].add(x)
                edges[x,y]+=1
                minimum=min(minimum,float(np.linalg.norm(f[i]-f[i-1])))
    assert all(n==1 and edges[y,x]==1 for (x,y),n in edges.items())
    seen=set();shells=0
    for p in G:
        if p in seen:continue
        shells+=1;stack=[p]
        while stack:
            q=stack.pop()
            if q not in seen:stack.extend(G[q]);seen.add(q)
    gap,ncharts=margin(np.array(charts,dtype=np.float64))
    print('GLB audit',counts,shells,'shells',minimum,'shortest edge',gap,'UV gutter',ncharts,'charts')
    assert minimum>=.008 and sum(counts)<=3500 and gap>=8-.001
    bones,meshes,mats=names(b)
    lines=['# Wata', '',
        f'{sum(counts):,} triangles · {counts[0]:,} on cart and {counts[1]} on cart-light · {maxbones} weights maximum.',
        f'One embedded 1024 × 1024 RGB JPEG. UV coverage is {area/1024**2:.1%} with a minimum gap of {gap:.1f} pixels.',
        f'3 loose shells across the two objects. The driver and kart are on `cart`. The lens is on `cart-light` and meets the bezel edge to edge, giving {shells} continuous surfaces when identical positions are welded.',
        '', '## Comparison of the two GLBs','',
        'The mesh objects are `cart` and `cart-light` in both files. Their assigned materials are `solid` and `lit_shine`, respectively. The source’s unassigned `wax` material was omitted.',
        'Both skeletons have '+', '.join('`'+q+'`' for q in bones)+'. All node transforms, joint order, hierarchy and inverse bind matrices match.',
        f'Both span {bounds(after)[0]:.6f} to {bounds(after)[1]:.6f} m vertically in the rest pose, retaining clearance for external wheels.',
        '', 'All five names, sampler times, values and interpolation modes match exactly. Durations below run from the first sample to the last, in seconds.', '',
        '| Action | First key | Last key | Original duration | Export duration |','|---|---:|---:|---:|---:|']
    for name,(lo,hi,length),(_,_,length2) in comp:
        lines.append(f'| {name} | {lo:.6f} | {hi:.6f} | {length:.6f} | {length2:.6f} |')
    lines+=['','## Art review','','The curls look more angular in close profile than I’d like. At full lean, the hooves drift off the wheel as in the source motion. I kept that reach and timing.','']
    Path('out/notes.md').write_text('\n'.join(lines))
def margin(uv):
    # Connected UV islands, with true segment-to-segment clearance.
    E=defaultdict(list)
    for i,f in enumerate(uv):
        for k in range(3):
            e=tuple(sorted((tuple(f[k]),tuple(f[k-1]))))
            E[e].append(i)
    components=[{i} for i in range(len(uv))]
    for x in E.values():
        if len(x)==2:
            a,b=map(components.__getitem__,x)
            if a is b:continue
            if len(a)<len(b):a,b=b,a
            a.update(b)
            for k in b:components[k]=a
    groups=defaultdict(list)
    for e,x in E.items():
        if len(x)==1:groups[id(components[x[0]])].append(e)
    dist=1024
    for i,a in groups.items():
        for j,b in groups.items():
            if i==j:continue
            u=np.array(a).reshape(-1,1,2)
            x,y=np.array(b).transpose(1,0,2)
            q=y-x
            d=u-x
            t=np.clip((d*q).sum(2)/(q*q).sum(1),0,1)
            
            dist=min(dist,np.linalg.norm(d-q*t[:,:,None],axis=2).min())
    return dist,len(groups)
