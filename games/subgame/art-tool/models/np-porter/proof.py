# Read the binary as a game would. Evaluate skinning from the serialized
# channels, and build the presentation meshes from those transformed positions.
binary=(base/'out/np-porter.glb').read_bytes()
ng=struct.unpack_from('<I',binary,12)[0]
g=json.loads(binary[20:20+ng])
def view(key):
    d=g['bufferViews'][key]
    offset=ng+28+d.get('byteOffset',0)
    return binary[offset:offset+d['byteLength']]
def read(key):
    d=g['accessors'][key]
    size=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[d['type']]
    raw=view(d['bufferView'])
    stride=g['bufferViews'][d['bufferView']].get('byteStride')
    dtype=np.dtype({5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[d['componentType']])
    return np.ndarray((d['count'],size),dtype=dtype,buffer=raw,offset=d.get('byteOffset',0),
        strides=(stride,dtype.itemsize) if stride else None).copy()
assert len(g['meshes'])==1 and g['meshes'][0]['name']=='body'
pr,=g['meshes'][0]['primitives']
A={k:read(idx) for k,idx in pr['attributes'].items()}
assert set(A)=={'NORMAL','POSITION','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
assert 'targets' not in pr and not g.get('cameras')
assert 'KHR_draco_mesh_compression' not in g.get('extensionsUsed',[])
assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
jpeg=view(g['images'][0]['bufferView'])
assert jpeg==Path(texpath).read_bytes() and tuple(tex.size)==(1024,1024)
joints=A['JOINTS_0'];weights=A['WEIGHTS_0'];P=A['POSITION']
assert np.allclose(weights.sum(1),1) and np.max(np.count_nonzero(weights,axis=1))<=4
ids=read(pr['indices']).reshape((-1,3)).astype(int)
assert len(ids)==len(F)<=3500
assert abs(P[:,1].max()-1.74)<1e-6 and abs(P[:,1].min())<1e-6
# Rejoin the UV splits for topology checks.
unique,inverse=np.unique(P,axis=0,return_inverse=True)
inverse=inverse.reshape(-1)
ff=inverse[ids].tolist()
assert len(unique)==len(V)
links=[set() for p in unique]
for a,b,c in ff:
    links[a].update([b,c]);links[b].update([a,c]);links[c].update([a,b])
seen=set();stack=[0]
while stack:
    vtx=stack.pop()
    if vtx in seen:continue
    seen.add(vtx);stack.extend(links[vtx]-seen)
assert len(seen)==len(unique)
assert len(unique)-sum(map(len,links))//2+len(ff)==2
print('GLB connected, welded points',len(seen),'triangles',len(ids),'image bytes',len(jpeg))
skin,=g['skins'];bones=skin['joints']
bind=read(skin['inverseBindMatrices']).reshape((-1,4,4)).transpose(0,2,1)
assert len(bones)==19
homog=np.column_stack([P,np.ones(len(P))])
def blender_space(p):return p[:,[0,2,1]]*[1,-1,1]
def preview(p):
    m=bpy.data.meshes.new('Proof')
    m.from_pydata(blender_space(p).tolist(),[],ids.tolist())
    m.update()
    m.materials.append(mat)
    uv=m.uv_layers.new(name='Paint')
    coords=A['TEXCOORD_0'][ids.ravel()].copy()
    coords[:,1]=1-coords[:,1]
    uv.data.foreach_set('uv',coords.ravel())
    return m
proofs={'rest':preview(P)}
def calculate(channels,frame):
    mats=[None]*len(g['nodes'])
    def recurse(j,parent):
        d=dict(g['nodes'][j])
        for k,v in channels.get(j,{}).items():
            i=int(frame)
            if i==frame:d[k]=v[i]
            elif k=='rotation':
                qa=Quaternion(np.roll(v[i],1));qb=Quaternion(np.roll(v[i+1],1))
                d[k]=np.roll(qa.slerp(qb,frame-i),-1)
            else:d[k]=v[i]+(v[i+1]-v[i])*(frame-i)
        q=Quaternion(np.roll(d.get('rotation',[0,0,0,1]),1))
        m=np.eye(4)
        m[:3,:3]=np.array(q.normalized().to_matrix())*d.get('scale',[1,1,1])
        m[:3,3]=d.get('translation',[0,0,0])
        mats[j]=parent@m
        for ch in d.get('children',[]):recurse(ch,mats[j])
    for j in g['scenes'][0]['nodes']:recurse(j,np.eye(4))
    deforms=np.array([mats[j] for j in bones])@bind
    p=np.einsum('nij,nj->ni',np.einsum('nk,nkij->nij',weights,deforms[joints]),homog)[:,:3]
    return p,deforms
for clip in g['animations']:
    name=clip['name']
    count=lengths[name]
    channels={}
    for chan in clip['channels']:
        sampler=clip['samplers'][chan['sampler']]
        times=read(sampler['input'])[:,0]
        assert np.allclose(times,np.arange(count+1)/30)
        channels.setdefault(chan['target']['node'],{})[chan['target']['path']]=read(sampler['output'])
    print(name,'seconds',round(times[-1],5),'samples',len(times))
    proofs[name]=preview(calculate(channels,count*.5)[0])
    first,_=calculate(channels,0)
    last,transforms=calculate(channels,count)
    if name=='turn':
        headname=[i for i,j in enumerate(bones) if g['nodes'][j]['name']=='head'][0]
        fwd=transforms[headname][:3,2]
        angle=math.degrees(atan2(fwd[0],fwd[2]))
        print('final yaw',angle)
        assert abs(angle+70)<.001
        proofs['finish']=preview(last)
    else:
        err=np.linalg.norm(first-last,axis=1).max()
        assert err<1e-5
        print('closure, mm',err*1000)
    if name=='walk':
        steps=np.array([calculate(channels,i)[0] for i in range(count+1)])
        assert np.max(np.abs(steps[:,:,1].min(axis=1)))<1e-5
        for s,off in [(1,0),(-1,20)]:
            shoe=(P[:,0]*s>0)&(P[:,1]<.018)
            planted=steps[off:off+21,shoe,:].copy()
            planted[:,:,2]+=np.arange(21)[:,None]*.8/30
            delta=np.linalg.norm(np.diff(planted[:17],axis=0),axis=2).max()
            pos=planted[17:].argmin(axis=1)[:,1]
            drift=max(np.linalg.norm((planted[i+17,p]-planted[i+16,p])[[0,2]]) for i,p in enumerate(pos))
            print('walking foot',s,'max drift in mm/frame flat',delta*1e3,'rolling',drift*1e3)
            assert delta<1e-5 and drift<.001
assert set(lengths).issubset(proofs)
# Chart rectangles are disjoint even after a four pixel expansion each way.
min_gap=1024
for i,(k,(x,y,w,h)) in enumerate(rect.items()):
    for q,(a,b,c,d) in list(rect.items())[i+1:]:
        min_gap=min(min_gap,math.hypot(max(0,a-x-w,x-a-c),max(0,b-y-h,y-b-d)))
print('chart padding, px',min_gap)
assert min_gap>=8
uvread=A['TEXCOORD_0'][ids]*1024
for tri,(k,uv) in zip(uvread,charts):
    left,top,width,height=rect[k]
    assert np.min(tri-[left,top])>=-.002 and np.max(tri-[left+width,top+height])<=.002
assert np.allclose(np.linalg.norm(A['NORMAL'],axis=1),1,atol=.001)
