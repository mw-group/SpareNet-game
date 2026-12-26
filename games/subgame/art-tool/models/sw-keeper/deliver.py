"""Write indexed Blender triangles and baked FK keys on the supplied bind matrices."""
from test import *
from mathutils import Matrix,Quaternion
from copy import deepcopy
path='out/sw-keeper.glb'
def encode(obs,anims):
    # Keep the original joint indices, names, TRS and inverse binds byte for byte.
    nd=deepcopy(hero['nodes'][:35])
    nd[30]['children']=[28,29,27]
    for j,key in enumerate(('body','parcel')):
        nd[28+j]=dict(mesh=j,skin=0,name=key)
    ids={n['name']:i for i,n in enumerate(nd)}
    g=dict(asset=dict(version='2.0',generator='Blender / Keeper'),scene=0,scenes=[dict(nodes=[30])],
        nodes=nd,skins=[deepcopy(sk)],accessors=[],bufferViews=[],meshes=[],animations=[],
        extensionsUsed=['KHR_materials_unlit'],
        materials=[dict(name='Ledger',doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),extensions={'KHR_materials_unlit':{}})],
        textures=[dict(source=0)])
    data=bytearray()
    def view(b,target=0):
        data.extend(b'\0'*(-len(data)%4))
        v=dict(buffer=0,byteOffset=len(data),byteLength=len(b))
        if target:v['target']=target
        g['bufferViews'].append(v);data.extend(b)
        return len(g['bufferViews'])-1
    def accessor(a,kind,fmt=5126,target=0,bounds=False):
        a=np.asarray(a,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[fmt])
        acc=dict(bufferView=view(a.tobytes(),target),componentType=fmt,count=len(a),type=kind)
        if bounds:acc.update(min=np.atleast_1d(a.min(0)).tolist(),max=np.atleast_1d(a.max(0)).tolist())
        g['accessors'].append(acc)
        return len(g['accessors'])-1
    assert accessor(np.frombuffer(inverse,'<f4').reshape(-1,16),'MAT4')==0
    g['images']=[dict(bufferView=view(open('tmp/ledger.jpg','rb').read()),mimeType='image/jpeg',name='Ledger')]
    for ob in obs:
        P,W,F,UV=geometry(ob)
        N=np.array([v.normal[:] for v in ob.data.vertices])*[-1,-1,1]
        split,ix=np.unique(np.c_[F.flatten(),UV.reshape(-1,2)],axis=0,return_inverse=True)
        verts=split[:,0].astype(int)
        J=(-W[verts]).argsort(axis=1)[:,:4]
        Wi=np.take_along_axis(W[verts],J,axis=1)
        assert np.allclose(Wi.sum(1),1)
        attr=dict(POSITION=accessor(P[verts]@conv.T,'VEC3',target=34962,bounds=True),
            NORMAL=accessor(N[verts]@conv.T,'VEC3',target=34962),
            TEXCOORD_0=accessor(split[:,1:]*[1,-1]+[0,1],'VEC2',target=34962),
            JOINTS_0=accessor(J*(Wi>0),'VEC4',5121,34962),
            WEIGHTS_0=accessor(Wi,'VEC4',target=34962))
        part=dict(attributes=attr,indices=accessor(ix.ravel(),'SCALAR',5123,34963),material=0,mode=4)
        g['meshes'].append(dict(name=ob.name,primitives=[part]))
    for clip,frames in anims.items():
        anim=dict(name=clip,channels=[],samplers=[])
        g['animations'].append(anim)
        clock=accessor(np.arange(len(frames))/30,'SCALAR',bounds=True)
        def track(n,which,a):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=which)))
            anim['samplers'].append(dict(input=clock,output=accessor(a,'VEC4' if which=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n in names:
            parent=bones[n][0];qs=[];loc=[]
            for f in frames:
                if n=='root':
                    x,y,z,w=nd[ids[n]]['rotation']
                    q=Quaternion((w,x,y,z))
                else:
                    A=refs[parent].T@f.rot(parent).T
                    B=A@f.rot(n)@refs[n]
                    q=Matrix(B).to_quaternion().normalized()
                    if n=='hips':loc.append(A@(scale*f.pos(n)))
                    if n=='cape2':loc.append(A@(f.pos(n)-f.pos(parent)))
                if qs and qs[-1].dot(q)<0:q.negate()
                qs.append(q)
            track(n,'rotation',[[q.x,q.y,q.z,q.w] for q in qs])
            if loc:track(n,'translation',loc)
            if n in ('hips','handL','handR'):
                track(n,'scale',[(scale if n=='hips' else 1/scale,)*3]*len(frames))
    g['buffers']=[dict(byteLength=len(data))]
    data.extend(b'\0'*(-len(data)%4))
    info=json.dumps(g,separators=(',',':')).encode()
    info+=b' '*(-len(info)%4)
    open(path,'wb').write(struct.pack('<4sIII4s',b'glTF',2,28+len(info)+len(data),len(info),b'JSON')+info+struct.pack('<I4s',len(data),b'BIN\0')+data)
    print('GLB bytes',os.stat(path).st_size)
def verify(obs,anims):
    g,b=glb(path)
    def read(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
        return np.frombuffer(b[v['byteOffset']:v['byteOffset']+v['byteLength']],{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]).reshape(a['count'],-1)
    assert read(0).tobytes()==inverse
    assert all(g['nodes'][i]==hero['nodes'][i] for i in sk['joints'])
    bodies=[]
    for ob,me in zip(obs,g['meshes']):
        att=me['primitives'][0]['attributes']
        p=read(att['POSITION'])@conv
        joints=read(att['JOINTS_0']);weights=read(att['WEIGHTS_0'])
        assert np.allclose(weights.sum(1),1)
        assert np.allclose(np.linalg.norm(read(att['NORMAL']),axis=1),1,atol=.0001)
        P,W,F,UV=geometry(ob)
        corners=read(me['primitives'][0]['indices']).ravel()
        assert np.allclose(P[F.ravel()],p[corners])
        bodies.append((P,W,F))
    ref=np.linalg.inv(bind)
    ids={n['name']:i for i,n in enumerate(g['nodes'])}
    initial=None
    for a in g['animations']:
        name=a['name'];M={}
        tracks={}
        for c in a['channels']:
            s=a['samplers'][c['sampler']];track=read(s['output'])
            n=g['nodes'][c['target']['node']]['name']
            tracks[n,c['target']['path']]=track
            assert np.allclose(track[0],track[-1],atol=.00001)
            if name in ('stay','talk'):assert np.allclose(track[1]-track[0],track[-1]-track[-2],atol=.00001)
        def frame(t):
            i=int(t);u=t-i
            def val(n,key):
                if (n,key) not in tracks:return np.array(g['nodes'][ids[n]].get(key,[1]*3 if key=='scale' else [0]*3))
                q=tracks[n,key]
                if not u:return q[i]
                if key=='rotation':
                    f=lambda j:Quaternion(np.roll(q[j],1))
                    return np.roll(f(i).slerp(f(i+1),u),-1)
                return mix(q[i],q[i+1],u)
            for n in names:
                p=bones[n][0]
                mat=np.eye(4)
                mat[:3,:3]=np.array(Quaternion(np.roll(val(n,'rotation'),1)).to_matrix())*val(n,'scale')
                mat[:3,3]=val(n,'translation')
                M[n]=mat if not p else M[p]@mat
            return np.array([M[n] for n in names])
        def skin(A):
            pal=A@ref
            H=np.concatenate([(conv@pal[:,:3,:3]@conv),conv@pal[:,:3,3:4]],axis=2)
            return H
        P,W,F=bodies[0];attr=obs[0]['labels'].split()
        maxerr=0;lock=0;inter=[];cross=Counter();height=0
        keys=anims[name]
        for sample in range(4*(len(keys)-1)+1):
            t=sample/4
            A=frame(t)
            if sample==0:
                if initial is None:initial=A
                assert np.allclose(A,initial,atol=1.e-5)
            pal=skin(A)
            for k in sides:
                if name=='flinch' and k=='R' and (2<t<8 or 16<t<22):continue
                when=8 if name=='flinch' and k=='R' and 8<=t<=16 else 0
                lock=max(lock,norm(conv@M['foot'+k][:3,3]-keys[when].pos('foot'+k)*scale))
            if t.is_integer():
                target=keys[int(t)].palette(names)*scale
                maxerr=max(maxerr,np.max(abs(pal[1:]-target[1:])))
            def points(geo):
                P,W,F=geo
                mat=W@pal.reshape(len(names),12)
                return np.einsum("ijk,ik->ij",mat.reshape(-1,3,4),np.c_[P,np.ones(len(P))])
            pos=points(bodies[0]);box=points(bodies[1])
            if not sample:
                height=pos[:,2].max()
                print('extent',pos[:,2].min(),height,'box',np.ptp(box,axis=0))
            ta=BVHTree.FromPolygons(pos.tolist(),F.tolist(),all_triangles=True)
            tb=BVHTree.FromPolygons(box.tolist(),bodies[1][2].tolist(),all_triangles=True)
            for i,j in ta.overlap(ta):
                if i<j and not set(F[i])&set(F[j]):cross[(t,attr[i],attr[j])]+=1
            for i,j in ta.overlap(tb):inter.append((t,attr[i]))
        print(name,'matrix delta',maxerr,'plant drift mm',lock*1000,'inter',set(inter),'self',len(cross),list(cross)[:10])
def readback():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=bpy.data.objects['sw-human']
    print('Readback',len(arm.pose.bones),[o.name for o in bpy.data.objects])
    print('Clips',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    print('Tracks',[(a.name,a.mute) for a in arm.animation_data.nla_tracks])
    print('Material',[(n.name,n.type) for n in bpy.data.materials['Ledger'].node_tree.nodes])
