from meshwork import *
from mathutils import Matrix
import copy
def write_glb(ms):
    # Preserve the exact skin order, inverse bind matrices and local node transforms.
    nodes=copy.deepcopy(hnode)
    indices={a['name']:i for i,a in enumerate(nodes) if a['name'] in names}
    use={old:i for i,old in enumerate(skin['joints'])}
    bones=[]
    for i in skin['joints']:
        n=nodes[i]
        if 'children' in n:n['children']=[use[j] for j in n['children']]
        bones.append(n)
    g=dict(asset=dict(version='2.0',generator='Blender 5.1 / Letter writer'),nodes=bones,scene=0,scenes=[dict(nodes=[len(names)])],skins=[dict(name='sw-human',inverseBindMatrices=0,joints=list(range(len(names))))],meshes=[],animations=[],buffers=[],bufferViews=[],accessors=[],extensionsUsed=['KHR_materials_unlit'])
    bones.append(dict(name='sw-human',children=[0]+[len(names)+1+i for i in range(len(ms))]))
    binary=bytearray()
    def stream(buf):
        binary.extend(bytes(-len(binary)%4))
        k=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=len(buf)));binary.extend(buf)
        return k
    def accessor(data,kind,ty=5126,ext=False):
        k=len(g['accessors'])
        data=np.ascontiguousarray(data,dtype={5126:'<f4',5121:'u1',5123:'<u2'}[ty])
        a=dict(bufferView=stream(data.tobytes()),count=len(data),type=kind,componentType=ty)
        if ext:a.update(min=data.min(0).tolist(),max=data.max(0).tolist())
        g['accessors'].append(a);return k
    accessor(IBM,'MAT4')
    g['images']=[dict(name='Graphite',mimeType='image/jpeg',bufferView=stream(open('tmp/atlas.jpg','rb').read()))]
    g['textures']=[dict(source=0)]
    g['materials']=[dict(name='Ink on mulberry',extensions={'KHR_materials_unlit':{}},doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))]
    for i,m in enumerate(ms):
        # share vertices across all edges except atlas cuts
        uv=m.UV.copy()/1024
        d,idx=np.unique(np.c_[m.T.flatten(),uv.reshape(-1,2).round(7)],return_inverse=True,axis=0)
        j=d[:,0].astype(int)
        A=conv[:3,:3]
        v=m.bind[:,:3]
        n=normals(m,v)
        n[np.linalg.norm(n,axis=1)<.5]=Z
        W=m.weights[j]
        influences=np.argsort(-W)[:,:4]
        weights=np.take_along_axis(W,influences,axis=1)
        influences[weights==0]=0
        attr=dict(POSITION=accessor(v[j]@A.T*.001,'VEC3',ext=True),NORMAL=accessor(n[j]@A.T,'VEC3'),TEXCOORD_0=accessor(d[:,1:],'VEC2'),JOINTS_0=accessor(influences,'VEC4',5121),WEIGHTS_0=accessor(weights,'VEC4'))
        g['meshes'].append(dict(name=m.name,primitives=[dict(attributes=attr,indices=accessor(idx.reshape(-1,1),'SCALAR',5123),material=0)]))
        bones.append(dict(mesh=i,skin=0,name=m.name))
    for name,length in dur.items():
        # Adaptive subframe targets during contact. Keep quiet intervals sparse.
        keys=[0]
        for t in range(1,length):
            moving=name=='flinch' or (name=='read' and 2<=t<=74) or (name=='talk' and 33<t<91) or (name=='stay' and 44<t<131)
            if moving or t in [1,length-1] or t%7 in [0,3,5]:keys.append(t)
        keys.append(length)
        keys=np.array(keys)
        frames=[pose(name,t) for t in keys]
        samp=[];chan=[];g['animations'].append(dict(name=name,samplers=samp,channels=chan))
        source=accessor(keys[:,None]/30,'SCALAR',ext=True)
        def add(path,values):
            chan.append(dict(sampler=len(samp),target=dict(node=ind,path=path)))
            samp.append(dict(input=source,output=accessor(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        worlds={n:np.array([f[n]@rest[n] for f in frames]) for n in names}
        for ind,n in enumerate(names):
            local=worlds[n] if n=='root' else np.linalg.inv(worlds[parent[n]])@worlds[n]
            local=conv@local@conv.T
            loc=local[:,:3,3]*.001
            Q=[]
            for r in local[:,:3,:3]:
                w,x,y,z=Matrix(r).normalized().to_quaternion()
                q=vec(x,y,z,w)
                if Q and np.dot(Q[-1],q)<0:q=-q
                Q.append(q)
            add('rotation',Q)
            add("translation",loc)
            if n=='hips':add('scale',np.full((len(keys),3),scale))
        print(name,len(samp),'channels',len(keys),'keys',max(max(f['Rerr'],f['Lerr']) for f in frames),'reach error')
    binary.extend(bytes(-len(binary)%4))
    g['buffers']=[dict(byteLength=len(binary))]
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4)
    with open('out/sw-scribe.glb','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(binary),len(s),b'JSON')+s+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
def decode():
    g,b=readfile('out/sw-scribe.glb')
    data=lambda k:extract(g,b,k)
    assert np.array_equal(data(0),IBM)
    from mathutils import Quaternion
    def trs(d):
        x,y,z,w=d.get('rotation',[0,0,0,1])
        return tf(np.array(d.get('translation',O))*1000,np.array(Quaternion((w,x,y,z)).to_matrix())@np.diag(d.get('scale',[1,1,1])))
    class Piece:
        def __init__(self,m):
            a=m['primitives'][0];self.T=data(a['indices']).reshape(-1,3)
            f={k:data(v) for k,v in a['attributes'].items()}
            self.V=np.c_[f['POSITION']*1000,np.ones(len(f['POSITION']))]@conv
            self.UV=f['TEXCOORD_0'][self.T]*1024
            self.W=f['WEIGHTS_0']
            self.J=f['JOINTS_0']
            assert np.max(abs(np.linalg.norm(f['NORMAL'],axis=1)-1))<1e-4
        def posed(self,frame):
            return np.einsum('vij,vj->vi',np.einsum('vbij,vb->vij',frame[self.J],self.W),self.V)[:,:3]
    def palette(name,t):
        clip=next(c for c in g['animations'] if c['name']==name)
        nodes=[n.copy() for n in g['nodes']]
        for ch in clip['channels']:
            tgt=ch['target'];s=clip['samplers'][ch['sampler']]
            times=data(s['input']).ravel()*30
            j=np.searchsorted(times,t)
            j=max(1,min(len(times)-1,j))
            f=(t-times[j-1])/(times[j]-times[j-1])
            a,v=data(s['output'])[j-1:j+1]
            value=a*(1-f)+v*f
            if tgt['path']=='rotation':value=unit(value)
            nodes[tgt['node']][tgt['path']]=value
        worlds={};pal=[]
        for i,n in enumerate(names):
            mat=conv.T@trs(nodes[i])@conv
            if n!='root':mat=worlds[parent[n]]@mat
            worlds[n]=mat
            pal.append(mat@np.linalg.inv(rest[n]))
        return np.array(pal)
    return [Piece(m) for m in g['meshes']],palette
