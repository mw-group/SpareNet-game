"""Bake analytic IK in the exact node bases from the game's rig."""
from acting import *
import struct,json
from mathutils import Matrix
def readglb(path):
    src=open(path,'rb').read()
    n=struct.unpack_from('<I',src,12)[0]
    return json.loads(src[20:20+n]),src[28+n:]
def pack(g,data,path):
    g['buffers']=[dict(byteLength=len(data))]
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    data+=b'\0'*(-len(data)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data)
def bake(parts,names):
    g,src=readglb('refs/sw-hero.glb')
    data=bytearray()
    skin=g['skins'][0]
    inds=skin['joints']; nodes=g['nodes']
    assert set(names)==set(nodes[j]['name'] for j in inds)
    old=g['accessors'][skin['inverseBindMatrices']]
    offset=g['bufferViews'][old['bufferView']].get('byteOffset',0)+old.get('byteOffset',0)
    ibm=np.frombuffer(src,'<f4',len(inds)*16,offset).reshape(-1,4,4)
    bind=np.linalg.inv(ibm.transpose((0,2,1)).astype(float))
    g.update(asset=dict(generator='Claimer / Blender 5.1',version='2.0'),accessors=[],bufferViews=[],meshes=[],animations=[],images=[],textures=[{'source':0}],materials=[dict(name='Carbon',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),doubleSided=True,extensions={'KHR_materials_unlit':{}})])
    def view(binary,target=None):
        data.extend(b'\0'*(-len(data)%4))
        spec=dict(buffer=0,byteOffset=len(data),byteLength=len(binary))
        data.extend(binary)
        if target:spec['target']=target
        g['bufferViews'].append(spec)
        return len(g['bufferViews'])-1
    def acc(a,kind,dt=5126,bounds=False,target=None):
        a=np.asarray(a,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[dt])
        spec=dict(componentType=dt,type=kind,count=len(a),bufferView=view(a.tobytes(),target))
        if bounds:
            spec.update(min=np.atleast_1d(a.min(0)).tolist(),max=np.atleast_1d(a.max(0)).tolist())
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    skin['inverseBindMatrices']=acc(ibm,'MAT4')
    g['images'].append(dict(mimeType='image/jpeg',bufferView=view(open('tmp/ink.jpg','rb').read())))
    # Internal rig coordinates are right, forward and up.
    M=np.array([[-1.,0,0],[0,0,1],[0,1,0]])
    slots=[i for i,n in enumerate(nodes) if 'mesh' in n]
    joints=[nodes[i]['name'] for i in inds]
    for no,m in enumerate(parts):
        nodes[slots[no]]=dict(name=m.name,skin=0,mesh=no)
        keys={};vi=[];uv=[];ix=[]
        for tri,ut in zip(m.F,m.U):
            for vertex,p in zip(tri,ut):
                key=(vertex,*p)
                if key not in keys:
                    keys[key]=len(keys);vi.append(vertex);uv.append(p)
                ix.append(keys[key])
        W=m.Wmat[vi,:][:,[names.index(n) for n in joints]]
        J=np.argsort(-W,axis=1)[:,:4]
        W=np.take_along_axis(W,J,axis=1)
        J[W==0]=0
        assert np.allclose(W.sum(1),1)
        attrs=dict(POSITION=acc(m.P[vi]@M,'VEC3',bounds=True,target=34962),
                NORMAL=acc(m.N[vi]@M,'VEC3',target=34962),
                TEXCOORD_0=acc(np.array(uv)*[1,-1]+[0,1],'VEC2',target=34962),
                JOINTS_0=acc(J,'VEC4',5121,target=34962),
                WEIGHTS_0=acc(W,'VEC4',target=34962))
        g['meshes'].append(dict(name=m.name,primitives=[dict(attributes=attrs,material=0,indices=acc(ix,'SCALAR',5123,target=34963))]))
    assert slots[-1]==len(nodes)-1
    nodes[30]["children"].remove(slots[-1])
    nodes.pop()
    parent={inds.index(k):i for i,j in enumerate(inds) for k in nodes[j].get('children',())}
    def globalpose(frame):
        P=np.repeat(np.eye(4)[None,:,:],len(joints),axis=0)
        mat=palette(frame)
        for i,n in enumerate(joints):
            P[i,:3,:3]=M@mat[n][:,:3]@M.T
            P[i,:3,3]=M@mat[n][:,3]
        return P@bind
    for label,length in lengths.items():
        frames=np.arange(length+1)
        posed=np.stack([globalpose(pose(label,t)) for t in frames])
        action=dict(name=label,samplers=[],channels=[])
        g['animations'].append(action)
        time=acc(frames/30,'SCALAR',bounds=True)
        def stream(i,typ,d):
            action['channels'].append(dict(target=dict(node=inds[i],path=typ),sampler=len(action['samplers'])))
            action['samplers'].append(dict(input=time,output=acc(d,'VEC4' if typ=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for i,j in enumerate(inds):
            local=np.linalg.inv(posed[:,parent[i]])@posed[:,i] if i in parent else posed[:,i]
            q=np.array([list(Matrix(a[:3,:3]).to_quaternion()) for a in local])[:,[1,2,3,0]]
            for t in range(1,len(q)):
                if q[t]@q[t-1]<0:q[t]*=-1
            if joints[i]=='root':q[:]=nodes[j]['rotation']
            stream(i,'rotation',q)
            # Keep sub-millimetre numerical variation out of stationary links
            loc=local[:,:3,3]
            if abs(loc-nodes[j].get('translation',[0,0,0])).max()>.00001:
                stream(i,'translation',loc)
        print(label,len(frames),len(action['channels']))
    pack(g,data,'out/sw-claimer.glb')
