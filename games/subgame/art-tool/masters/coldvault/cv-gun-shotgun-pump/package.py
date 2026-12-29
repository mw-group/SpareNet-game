# Preserve the game's original node order, rest TRS, inverse binds and JPEG stream.
# Coordinates and split normals come from triangulated Blender meshes.
def bake():
    parents={j:i for i,node in enumerate(a['nodes'][:49]) for j in node.get('children',[])}
    result={}
    for name,n in animations.items():
        samples=np.zeros((n+1,49,7),np.float32)
        for f in range(n+1):
            pose=solve(name,f)[0]
            for i,m in enumerate(pose):
                local=(pose[parents[i]] if i else T).inverted()@m
                r=local.to_quaternion().normalized()
                q=np.array([r.x,r.y,r.z,r.w])
                if f and np.dot(q,samples[f-1,i,3:])<0:q=-q
                samples[f,i,:3]=local.translation
                samples[f,i,3:]=q
        result[name]=samples
    return result
def export(name,objs,clips=None):
    gl={'asset':{'version':'2.0','generator':'Station stores / Blender 5.1'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],
        'buffers':[{}],'bufferViews':[],'accessors':[],
        'meshes':[],'materials':[{'name':'Walnut and blued steel','normalTexture':{'index':1},'occlusionTexture':{'index':2},
        'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':2}}}],
        'textures':[{'source':i} for i in range(3)],'images':[]}
    buf=bytearray()
    def append(key,record):
        i=len(gl[key]);gl[key].append(record);return i
    def view(raw,target=0):
        node={'buffer':0,'byteOffset':len(buf),'byteLength':len(raw)}
        if target:node['target']=target
        buf.extend(raw);buf.extend(bytes((-len(buf))%4))
        return append('bufferViews',node)
    def accessor(z,typ=5126,bounds=False,target=0):
        z=np.ascontiguousarray(z,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[typ]).reshape(len(z),-1)
        assert np.isfinite(z).all()
        node={'bufferView':view(z.tobytes(),target),'componentType':typ,'count':len(z),
            'type':{1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[z.shape[1]]}
        if bounds:node.update(min=z.min(axis=0).tolist(),max=z.max(axis=0).tolist())
        return append('accessors',node)
    for layer in ['field','normal','orm']:
        jpeg=open('tmp/'+layer+'.jpg','rb').read()
        append('images',{'name':layer,'mimeType':'image/jpeg','bufferView':view(jpeg)})
    children=gl['scenes'][0]['nodes']
    if clips:
        gl['nodes']=a['nodes'][:49]
        children.append(0)
        gl['skins']=[dict(a['skins'][0],inverseBindMatrices=accessor(arr(a,d,0)))]
    def primitive(tag,group):
        idx=[];unique={}
        for o in group:
            trans=T.inverted()@((restRound if o.bone==41 else restGun) if clips else B)
            mesh=o.me;mesh.calc_tangents();uv=mesh.uv_layers.active.data
            for k,loop in enumerate(mesh.loops):
                v=trans@mesh.vertices[loop.vertex_index].co
                nor=(trans.to_3x3()@mesh.corner_normals[k].vector).normalized()
                st=uv[k].uv
                tangent=(trans.to_3x3()@loop.tangent).normalized()
                row=(*v,*nor,st.x,1-st.y,*tangent,loop.bitangent_sign)
                idx.append(unique.setdefault(row,len(unique)))
        z=np.array(list(unique))
        assert np.min(np.linalg.norm(z[:,3:6],axis=1))>.99
        attr={'POSITION':accessor(z[:,:3],bounds=True,target=34962),'NORMAL':accessor(z[:,3:6],target=34962),'TEXCOORD_0':accessor(z[:,6:8],target=34962)}
        assert np.min(np.linalg.norm(z[:,8:11],axis=1))>.99
        attr['TANGENT']=accessor(z[:,8:12],target=34962)
        if clips:
            attr.update(JOINTS_0=accessor(np.tile([group[0].bone,0,0,0],(len(z),1)),5121,target=34962),
                        WEIGHTS_0=accessor(np.tile([1,0,0,0],(len(z),1)),target=34962))
        prim={'attributes':attr,'indices':accessor(idx,5123,target=34963),'material':0}
        k=append('meshes',{'name':tag,'primitives':[prim]})
        node={'mesh':k,'name':tag}
        if clips:node['skin']=0
        children.append(append('nodes',node))
    if clips:
        for o in objs:primitive(o.name,[o])
        gl['animations']=[]
        for act,samples in clips.items():
            channels=[];samplers=[]
            clock=accessor(np.arange(len(samples))/30,bounds=True)
            for i in range(49):
                for path,z in [('translation',samples[:,i,:3]),('rotation',samples[:,i,3:])]:
                    channels.append({'target':{'node':i,'path':path},'sampler':len(samplers)})
                    # Recycle the occluded round offscreen on a sample boundary.
                    mode='STEP' if i==41 and act=='reload-shell' else 'LINEAR'
                    samplers.append({'input':clock,'output':accessor(z),'interpolation':mode})
            append('animations',{'name':act,'channels':channels,'samplers':samplers})
    else:primitive(name,objs)
    gl['buffers'][0]['byteLength']=len(buf)
    doc=json.dumps(gl,separators=(',',':'),allow_nan=False).encode()
    doc+=b' '*((-len(doc))%4)
    out=struct.pack('<4sIIII',b'glTF',2,len(doc)+len(buf)+28,len(doc),0x4E4F534A)+doc+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    with open('out/'+name+'.glb','wb') as file:file.write(out)
    print('packed',name,len(out))
def verify():
    p='out/vm-shotgun-pump.glb'
    v,vb=readglb(p);w,wb=readglb('out/w-shotgun-pump.glb')
    for i,layer in enumerate(['field','normal','orm']):
        assert imagebytes(v,vb,i)==imagebytes(w,wb,i)==open('tmp/'+layer+'.jpg','rb').read()
        img=bpy.data.images.load(os.path.abspath('tmp/'+layer+'.jpg'),check_existing=True)
        assert tuple(img.size)==(4096,4096)
    assert v['nodes'][:49]==a['nodes'][:49] and np.array_equal(arr(v,vb,0),arr(a,d,0))
    assert len(w['nodes'])==len(w['meshes'])==1
    assert [x['name'] for x in v['animations']]==list(animations)
    for doc,buf,cap in [(v,vb,27500),(w,wb,7000)]:
        total=0;positions=[]
        for mesh in doc['meshes']:
            pr=mesh['primitives'][0]
            idx=arr(doc,buf,pr['indices']).reshape(-1,3)
            pos=arr(doc,buf,pr['attributes']['POSITION'])
            uv=arr(doc,buf,pr['attributes']['TEXCOORD_0'])
            assert idx.max()<len(pos) and uv.min()>0 and uv.max()<1
            total+=len(idx)
            ab,ac=(pos[idx[:,k]]-pos[idx[:,0]] for k in [1,2])
            areas=np.linalg.norm(np.cross(ab,ac),axis=1)
            if areas.min()<1e-11:print('small area',mesh['name'],areas.min())
            positions.append(pos)
        print('verified',total,'triangles. Bounds',np.ptp(np.vstack(positions),axis=0))
        assert total<=cap
    if os.path.isfile('tmp/base.glb'):
        refdoc,bb=readglb('tmp/base.glb')
        assert [me['name'] for me in v['meshes']]==[me['name'] for me in refdoc['meshes']]
        for act,prev in zip(v['animations'],refdoc['animations']):
            assert act['channels']==prev['channels'] and act['name']==prev['name']
            for samp,old in zip(act['samplers'],prev['samplers']):
                for lk in ('input','output'):
                    assert np.allclose(arr(v,vb,samp[lk]),arr(refdoc,bb,old[lk]),atol=1.e-6)
        print('Checked all animation samples against the original')
    for act,n in animations.items():
        for f in [0,n//2,n]:
            mat=bones(v,vb,act,f)
            goal,model=solve(act,f)
            e=np.max(abs(np.array(mat)-np.array(goal)))
            assert e<1e-5,(act,f,e)
            for j,mesh in enumerate(v['meshes']):
                p=vm[j];pr=mesh['primitives'][0]
                x=arr(v,vb,pr['attributes']['POSITION'])
                joint=int(arr(v,vb,pr['attributes']['JOINTS_0'])[0,0])
                actual=(np.array(mat[joint])@ibm[joint]@np.column_stack([x,np.ones(len(x))]).T)[:3].T
                ix=arr(v,vb,pr['indices']).ravel()
                src=np.array(p.v)[[lp.vertex_index for lp in p.me.loops]]/1000
                goal=(np.array(model[joint])@np.column_stack([src,np.ones(len(src))]).T)[:3].T
                assert np.max(abs(actual[ix]-goal))<.00001
    def same(a1,f1,a2,f2):
        e=np.max(abs(np.array(bones(v,vb,a1,f1))-np.array(bones(v,vb,a2,f2))))
        assert e<.00001,(a1,f1,a2,f2,e)
    for name in ('idle','run','draw','away','fire','aim-in','look','reload-start','reload-end'):
        if name not in ('draw','reload-end'):same('idle',0,name,0)
        if name not in ('away','aim-in','reload-start'):same('idle',0,name,-1)
    for name in ('aim-idle','aim-fire'):
        same('aim-in',-1,name,0);same('aim-in',-1,name,-1)
    same('reload-start',-1,'reload-shell',0);same('reload-shell',0,'reload-shell',-1);same('reload-shell',-1,'reload-end',0)
    print('Verified bind matrices, animation joins and deformed meshes')
def pack():
    export('vm-shotgun-pump',vm,bake());export('w-shotgun-pump',wm);verify()
