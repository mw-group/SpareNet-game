"""GLB writer. Retain the joint transforms, hierarchy and inverse binds as supplied,
including sub-micrometre import rounding. Bake our world controllers to local TRS."""
from motion import *
def glb(skins,D,bindings):
    buf=bytearray()
    newNodes=[]
    for name,node in nodes.items():
        item=node.copy()
        if 'children' in item:item['children']=[indices.index(x) for x in item['children']]
        newNodes.append(item)
    n=len(joint)
    arm='sw-human'
    newNodes+=[dict(name=arm,children=[0,n+1,n+2]),dict(name='body',mesh=0,skin=0),dict(name='table',mesh=1,skin=0)]
    g=dict(asset=dict(version='2.0',generator='Blender 5.1 / First Lamp'),scene=0,scenes=[dict(nodes=[n])],
           nodes=newNodes,bufferViews=[],accessors=[],animations=[],meshes=[],
           images=[],textures=[dict(source=0)],extensionsUsed=['KHR_materials_unlit'],
           materials=[dict(name='Ink',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0),
                           extensions={'KHR_materials_unlit':{}})])
    def view(data):
        buf.extend(bytes(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data)))
        buf.extend(data)
        return len(g['bufferViews'])-1
    def acc(a,kind,dt='<f4',bounds=False):
        a=np.asarray(a,dtype=dt)
        b=dict(bufferView=view(a.tobytes()),count=len(a),type=kind,componentType={'<f4':5126,'<u2':5123,'u1':5121}[dt])
        if bounds:
            b.update(min=a.reshape(len(a),-1).min(0).tolist(),max=a.reshape(len(a),-1).max(0).tolist())
        g['accessors'].append(b)
        return len(g['accessors'])-1
    g['skins']=[dict(name=arm,joints=list(range(n)),skeleton=0,inverseBindMatrices=acc(ib.transpose(0,2,1),'MAT4'))]
    g['images'].append(dict(mimeType='image/jpeg',bufferView=view(open('tmp/ink.jpg','rb').read())))
    for skinname,(P,W) in zip(['body','table'],bindings):
        F,tag,st,uv,N=D[skinname]
        p=(P[:,:3]@conv.T)*.001
        fn=np.cross(p[F[:,1]]-p[F[:,0]],p[F[:,2]]-p[F[:,0]])
        normal=np.zeros_like(p)
        for col in F.T:np.add.at(normal,col,fn)
        normal/=np.maximum(1e-13,np.linalg.norm(normal,axis=1,keepdims=True))
        # split at the UV seams alone
        keys,ind=np.unique(np.c_[F.ravel(),uv.reshape(-1,2)],axis=0,return_inverse=True)
        ids=keys[:,0].astype(int)
        j=np.argsort(-W[ids],axis=1)[:,:4]
        w=np.take_along_axis(W[ids],j,axis=1)
        assert np.max(abs(w.sum(1)-1))<.00001
        assert np.min(np.linalg.norm(normal[ids],axis=1))>.99
        attrs=dict(POSITION=acc(p[ids],'VEC3',bounds=True),NORMAL=acc(normal[ids],'VEC3'),
                   TEXCOORD_0=acc(np.c_[keys[:,1],1-keys[:,2]],'VEC2'),
                   JOINTS_0=acc(j,'VEC4','u1'),WEIGHTS_0=acc(w,'VEC4'))
        g['meshes'].append(dict(name=skinname,primitives=[dict(indices=acc(ind.ravel(),'SCALAR','<u2'),attributes=attrs,material=0)]))
    C=transform(O,conv*.001)
    Cinv=np.linalg.inv(C)
    for action,total in LENGTHS.items():
        anim=dict(name=action,channels=[],samplers=[])
        ts=np.arange(total+1)
        time=acc(ts/30.,'SCALAR',bounds=True)
        world=C@np.stack([matrices(frame(action,t)) for t in ts])@Cinv@base
        for index,name in enumerate(joint):
            p=parents[name]
            local=world[:,index] if p is None else np.linalg.inv(world[:,joint.index(p)])@world[:,index]
            track={'translation':[],'rotation':[],'scale':[]}
            for mat in local:
                a,q,s=Matrix(mat).decompose()
                q.normalize()
                r=np.array([q.x,q.y,q.z,q.w])
                if track['rotation'] and track['rotation'][-1]@r<0:r*=-1
                track['translation'].append(list(a));track['rotation'].append(r);track['scale'].append(list(s))
            if name=='root':
                for path,default in [('translation',[0,0,0]),('scale',[1,1,1]),('rotation',[0,0,0,1])]:
                    track[path]=[nodes[name].get(path,default)]*len(ts)
            for path,values in track.items():
                anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=index,path=path)))
                anim['samplers'].append(dict(input=time,output=acc(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        g['animations'].append(anim)
    g['buffers']=[dict(byteLength=len(buf))]
    j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    buf.extend(bytes(-len(buf)%4))
    path=os.path.abspath('out/sw-bowls.glb')
    with open(path,'wb') as file:
        file.write(struct.pack('<4sIII4s',b'glTF',2,len(j)+len(buf)+28,len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    print('wrote',path,len(buf))
    return path

