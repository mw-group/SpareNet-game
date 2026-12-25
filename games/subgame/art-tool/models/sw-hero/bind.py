# Preserve the source skeleton and sampler payloads byte-for-byte and insert cloth tracks in the same local frames.
def readgl(path):
    data=open(path,'rb').read()
    n=struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:20+n]),data[28+n:]
def savegl(path,g,b):
    g['buffers']=[dict(byteLength=len(b))]
    a=json.dumps(g,separators=(',',':')).encode();a+=b' '*(-len(a)%4)
    b+=b'\0'*(-len(b)%4)
    open(path,'wb').write(struct.pack('<4sIII4s',b'glTF',2,28+len(a)+len(b),len(a),b'JSON')+a+struct.pack('<I4s',len(b),b'BIN\0')+b)
def trs(node):
    x,y,z,w=node.get('rotation',(0,0,0,1))
    return np.array(Matrix.LocRotScale(Vector(node.get('translation',(0,0,0))),Quaternion((w,x,y,z)),Vector(node.get('scale',(1,1,1)))))
def qmat(a):
    q=Matrix(a[:3,:3]).to_quaternion()
    return [q.x,q.y,q.z,q.w]
def worldmat(g):
    nodes=g['nodes']; parents={c:i for i,nd in enumerate(nodes) for c in nd.get('children',[])}
    def rec(i):return rec(parents[i])@trs(nodes[i]) if i in parents else trs(nodes[i])
    return [rec(i) for i in range(len(nodes))]
def fetch(g,b,i):
    a=g['accessors'][i];view=g['bufferViews'][a['bufferView']]
    return np.frombuffer(b,{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],offset=view.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*dict(VEC3=3,VEC4=4,VEC2=2,MAT4=16,SCALAR=1)[a['type']]).reshape(a['count'],-1)
g,source=readgl('refs/sw-body.glb')
nodes=g['nodes'];skin=g['skins'][0];ids={nd['name']:i for i,nd in enumerate(nodes)}
oldworld=worldmat(g)
buf=bytearray()
g0={'bufferViews':g.pop('bufferViews'),'accessors':g.pop('accessors')}
g.update(bufferViews=[],accessors=[],meshes=[],materials=[dict(name='Washi',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),doubleSided=True,extensions={'KHR_materials_unlit':{}})],textures=[dict(source=0)],extensionsUsed=['KHR_materials_unlit'])
def chunk(data):
    buf.extend(b'\0'*(-len(buf)%4))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data)))
    buf.extend(data)
    return len(g['bufferViews'])-1
def acc(ar,kind='',mins=False):
    ar=np.asarray(ar)
    tp={np.dtype('<f4'):5126,np.dtype('<u2'):5123,np.dtype('u1'):5121}[ar.dtype]
    spec=dict(bufferView=chunk(ar.tobytes()),componentType=tp,type=kind or 'VEC'+str(ar.shape[-1]),count=len(ar))
    if mins:spec.update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
    g['accessors'].append(spec)
    return len(g['accessors'])-1
g['images']=[dict(bufferView=chunk(open('tmp/washi.jpg','rb').read()),mimeType='image/jpeg',name='Washi')]
g.pop('samplers',None)
arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm;arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
edit=arm.data.edit_bones
for k in allbones:
    bone=edit.new(k)
    if k in bones:
        parent,h,t=bones[k];bone.head=MIR@h;bone.tail=MIR@t;bone.align_roll(Vector(MIR@rest[k][1][:,1]))
    else:
        parent,h,t=cloth[k];bone.head=h;bone.tail=t;bone.roll=0.
    if parent:bone.parent=edit[parent]
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.view_layer.update()
rot4=np.eye(4);rot4[:3,:3]=GL@MIR
ibm=fetch(g0,source,skin['inverseBindMatrices'])
for k,(p,h,t) in cloth.items():
    parent=ids[p];ids[k]=len(nodes)
    world=rot4@np.array(arm.data.bones[k].matrix_local)
    rel=np.linalg.inv(oldworld[parent])@world
    nodes.append(dict(name=k,translation=rel[:3,3].tolist(),rotation=qmat(rel)))
    nodes[parent].setdefault('children',[]).append(ids[k])
    skin['joints'].append(ids[k]);oldworld.append(world)
    ibm=np.vstack([ibm,np.linalg.inv(world).T.ravel()])
skin['inverseBindMatrices']=acc(ibm.astype('<f4'),'MAT4')
for m in models.values():
    m.obj.parent=arm;m.obj.modifiers.new('sw-human','ARMATURE').object=arm
    key=m.name
    if key in ('body','sword'):node=nodes[ids[key]]
    else:
        node=dict(name=key,skin=0);nodes[ids['sw-human']]['children'].append(len(nodes));nodes.append(node)
    node['name']=m.label
    node['mesh']=len(g['meshes'])
    data=np.column_stack([m.F.ravel(),m.uv.reshape(-1,2)])
    uniq,ind=np.unique(data,axis=0,return_inverse=True)
    vi=uniq[:,0].astype(int)
    points=(np.array(m.p)[vi]@GL.T*.001).astype('<f4')
    uv=(uniq[:,1:]/1024).astype('<f4');uv[:,1]=1-uv[:,1]
    normals=(m.N[vi]@GL.T).astype('<f4')
    weights=np.zeros((len(vi),4),'<f4');joints=np.zeros((len(vi),4),'u1')
    for i,j in enumerate(vi):
        for col,(b,r) in enumerate(m.w[j].items()):
            weights[i,col]=r;joints[i,col]=skin['joints'].index(ids[b])
    attributes=dict(POSITION=acc(points,mins=True),NORMAL=acc(normals),TEXCOORD_0=acc(uv),JOINTS_0=acc(joints),WEIGHTS_0=acc(weights))
    g['meshes'].append(dict(name=m.label,primitives=[dict(attributes=attributes,indices=acc(ind.ravel().astype('<u2'),'SCALAR'),material=0)]))
parents={c:i for i,nd in enumerate(nodes) for c in nd.get('children',[])}
def kin(clip,full=False):
    samps=clip['samplers'];times=fetch(g,buf,samps[0]['input'])[:,0]*30
    local=[np.repeat(trs(n)[None,:,:],len(times),axis=0) for n in nodes]
    for ch in clip['channels']:
        samp=samps[ch['sampler']];target=ch['target'];i=target['node'];p=target['path']
        ar=fetch(g,buf,samp['output'])
        if p=='translation':local[i][:,:3,3]=ar
        else:local[i][:,:3,:3]=[np.array(Quaternion((w,x,y,z)).to_matrix()) for x,y,z,w in ar]
    def rec(i):return rec(parents[i])@local[i] if i in parents else local[i]
    return times,{b:rec(ids[b]) for b in allbones}
def clothmotion(clip):
    times,M=kin(clip);name=clip['name']
    wrap=name in ('ready','run')
    def delayed(x,lag):
        q=(times-lag)%times[-1] if wrap else np.maximum(0,times-lag)
        return np.interp(q,times,x)
    deform={k:M[k]@np.linalg.inv(oldworld[ids[k]]) for k in M}
    R={k:GL.T@deform[k][:,:3,:3]@GL for k in M}
    def rel(b,a):return np.swapaxes(R[a],1,2)@R[b]
    def tilt(k):
        r=rel(k,'hips')
        return np.degrees(np.arctan2(r[:,1,2],r[:,2,2]))
    bend=tilt('chest')
    twist=rel('chest','hips');yaw=np.degrees(np.arctan2(twist[:,0,1],twist[:,1,1]))
    speed=times*2*pi/times[-1]
    end=1 if wrap else np.minimum(sat(times/3),sat((times[-1]-times)/4))
    L=-tilt('legL');Rr=-tilt('legR')
    f=np.clip(np.maximum(L,Rr),0,134);back=np.clip(-np.minimum(L,Rr),0,104)
    lag=delayed(yaw,2.6)-yaw
    pend=(bend-delayed(bend,2.8))*end
    wind=4*np.sin(speed*2-1.2) if name=='run' else 1.65*np.sin(speed*2-.3)
    run=1 if name=='run' else 0
    for b,(parent,h,t) in cloth.items():
        if b=='cape1':
            pitch=4+run*16+np.clip(pend*.24,-4,19)+wind*end
            side=.18*lag*end;turn=.36*lag*end
        elif b=='cape2':
            pitch=4+run*9+(bend-delayed(bend,3.8))*.17*end+delayed(wind,1.7)*end
            side=.13*delayed(lag,1)*end;turn=.18*delayed(lag,1)*end
        else:
            a=f if b=='skirtF' else back
            pitch=(a*.79+(.24*delayed(a,2.6)-.11*a)*end+4+wind*end*.66)*(-1 if b=='skirtF' else 1)
            if b=='skirtB':pitch+=run*11
            side=-.09*lag*end;turn=.12*lag*end
        # local basis adjustment about pivot
        from rig import pitch as rx,lean as ry,yaw as rz
        K=oldworld[ids[b]][:3,:3]
        basis=trs(nodes[ids[b]])[:3,:3]
        qs=[]
        for a,c,d in zip(pitch,side,turn):
            Q=basis@K.T@GL@(rz(d)@ry(c)@rx(a))@GL.T@K
            q=np.array(qmat(Q))
            if qs and q@qs[-1]<0:q*=-1
            qs.append(q)
        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=ids[b],path='rotation')))
        clip['samplers'].append(dict(input=clip['samplers'][0]['input'],output=acc(np.array(qs,'<f4')),interpolation='LINEAR'))
        if b=='skirtF':
            # As the thigh passes horizontal the cloth rides up over the knee.
            lift=sm(48,107,f)
            L0=np.array(nodes[ids[b]]['translation'])
            P=np.linalg.inv(oldworld[ids['hips']][:3,:3])@GL
            extra=sm(95,129,f)
            locations=[L0+P@v(.0,.016*e-.036*e2,.087*e+.038*e2) for e,e2 in zip(lift,extra)]
            clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=ids[b],path='translation')))
            clip['samplers'].append(dict(input=clip['samplers'][0]['input'],output=acc(np.array(locations,'<f4')),interpolation='LINEAR'))
clips={}
for clip in g['animations']:
    remap={}
    for smp in clip['samplers']:
        for field in ('input','output'):
            i=smp[field]
            if i not in remap:
                spec=g0['accessors'][i]
                remap[i]=acc(fetch(g0,source,i),spec['type'],spec['type']=='SCALAR')
            smp[field]=remap[i]
    clothmotion(clip)
    if clip['name'] not in ('ready','run'):
        # Meet the idle pose exactly at the authored return keys
        for ps,ns in zip(g['animations'][0]['samplers'][-5:],clip['samplers'][-5:]):
            tt=fetch(g,buf,ns['input'])[:,0]*30
            values=fetch(g,buf,ns['output'])
            base=fetch(g,buf,ps['output'])[0]
            a=sm(0,2,np.minimum(tt,tt[-1]-tt))[:,None]
            if values.shape[1]==4:
                src=np.where((values@base)[:,None]<0,-base,base)
                values[:]=mix(src,values,a)
                values[:]/=np.linalg.norm(values,axis=1)[:,None]
            else:values[:]=mix(base,values,a)
        del tt,values,base,src
    clips[clip['name']]=kin(clip)
savegl('out/sw-hero.glb',g,buf)
def coords(name,t):
    times,mats=clips[name];j=np.argmin(abs(times-t))
    return {k:mats[k][j]@np.linalg.inv(oldworld[ids[k]]) for k in allbones}
def pose(name,t=0):
    if name=='rest':arm.data.pose_position='REST'
    else:
        arm.data.pose_position='POSE'
        deforms=coords(name,t)
        for k in allbones:
            arm.pose.bones[k].matrix=Matrix(rot4.T@deforms[k]@rot4)@arm.data.bones[k].matrix_local
            bpy.context.view_layer.update()
    bpy.context.view_layer.update()
