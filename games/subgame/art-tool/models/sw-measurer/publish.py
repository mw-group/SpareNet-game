"""Binary glTF publishing. The canonical markers and inverse binds are preserved byte for byte."""
import json,struct,copy
from mathutils import Quaternion,Matrix
from gesture import *
def read(path):
    data=open(path,'rb').read()
    size=struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:20+size]),data[size+28:]
def data(g,b,k):
    acc=g['accessors'][k]
    view=g['bufferViews'][acc['bufferView']]
    return np.frombuffer(b,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[acc['componentType']],count=acc['count']*{'MAT4':16,'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1}[acc['type']],offset=view.get('byteOffset',0)+acc.get('byteOffset',0)).reshape(acc['count'],-1)
G,B=read('refs/sw-hero.glb')
skin=G['skins'][0]
ib=data(G,B,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype('d')
ids={G['nodes'][i]['name']:j for j,i in enumerate(skin['joints'])}
assert set(ids)==set(names)
names[:]=list(ids)
ref=np.linalg.inv(ib)
parents=[next((j for j,k in enumerate(skin['joints']) if i in G['nodes'][k].get('children',[])),None) for i in skin['joints']]
per=np.eye(3)[[0,2,1]]
def palette(f):
    t=np.zeros((len(names),4,4))
    t[:,3,3]=1
    for i,n in enumerate(names):
        p,r=f[n]
        t[i,:3,:3]=per@r@per*scale
        t[i,:3,3]=per@p*.001-t[i,:3,:3]@ref[i,:3,3]
    t[0]=np.eye(4)
    return t
def skinmesh(m,pose):
    return (m.weight@pose.reshape(32,16)).reshape(-1,4,4)
def bind(allm):
    for m in allm:
        # Invert the actual blended matrix once per sculpt vertex.
        mat=skinmesh(m,palette(initial))
        goal=np.column_stack((m.P@per*.001,np.ones(len(m.P))))
        m.rest=np.einsum('ijk,ik->ij',np.linalg.inv(mat),goal)
        m.rest[:,3]=1
        if m.name=='body':
            # Pad the inner thigh and recover the patella volume lost in linear blending.
            for i,w in enumerate(m.W):
                if 'legL' in w or 'legR' in w:
                    s=1 if 'legL' in w else -1
                    m.rest[i,0]=s*max(.008,m.rest[i,0]*s)
                if 'shinR' in w and 'legR' in w:
                    m.rest[i,2]=np.clip(m.rest[i,2],-.064,.098)
            
            m.rest[[m.idmap[k] for k in range(770,773)],1]=.503
            m.rest[m.idmap[771],2]=.105
            m.P=deform(m,initial)
        print(m.name,'bind bounds',m.rest.min(0).round(3),m.rest.max(0).round(3))
def deform(m,f):
    mat=skinmesh(m,palette(f))
    return np.einsum('ijk,ik->ij',mat,m.rest)[:,:3]@per*1000
def quat(M):
    q=Matrix(M.tolist()).to_quaternion()
    return np.array([q.x,q.y,q.z,q.w])
def put(path,models,skinned=True):
    g=dict(asset=dict(version='2.0',generator='Blender 5.1 | Surveyor'),scene=0,
        scenes=[dict(nodes=[0])],nodes=[],buffers=[{}],bufferViews=[],accessors=[],meshes=[],
        images=[dict(mimeType='image/jpeg',name='Paper',bufferView=0)],textures=[dict(source=0)],
        materials=[dict(name='Oiled cloth',doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),extensions={'KHR_materials_unlit':{}})],
        extensionsUsed=['KHR_materials_unlit'])
    buf=bytearray()
    def view(b):
        buf.extend(bytes(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b)))
        buf.extend(b)
        return len(g['bufferViews'])-1
    def acc(a,kind,typ=5126,bounds=False):
        a=np.asarray(a,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[typ])
        assert np.isfinite(a).all()
        spec=dict(bufferView=view(a.tobytes()),componentType=typ,count=len(a),type=kind)
        if bounds:
            spec.update(min=a.reshape(len(a),-1).min(0).tolist(),max=a.reshape(len(a),-1).max(0).tolist())
        g['accessors'].append(spec);return len(g['accessors'])-1
    view(open('tmp/paper.jpg' if skinned else 'tmp/rope.jpg','rb').read())
    if skinned:
        g['nodes'].append(dict(name='sw-human',children=[1]))
        for k in skin['joints']:
            node=copy.deepcopy(G['nodes'][k])
            if 'children' in node:node['children']=[skin['joints'].index(i)+1 for i in node['children']]
            g['nodes'].append(node)
        g['skins']=[dict(name='sw-human',joints=list(range(1,33)),inverseBindMatrices=acc(ib.transpose(0,2,1),'MAT4'))]
    for idx,m in enumerate(models):
        n=dict(mesh=idx,name=m.name)
        if skinned:
            n.update(skin=0)
            g['nodes'][0]['children'].append(len(g['nodes']))
        g['nodes'].append(n)
        p=m.rest[:,:3]
        f=m.faces
        fn=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
        vn=np.zeros_like(p)
        for j in range(3):np.add.at(vn,f[:,j],fn)
        vn/=np.maximum(np.linalg.norm(vn,axis=1)[:,None],1e-12)
        vals,order=np.unique(np.column_stack((f.ravel(),m.uv.reshape(-1,2))),axis=0,return_inverse=True)
        vi=vals[:,0].astype(int)
        attrs=dict(POSITION=acc(p[vi],'VEC3',bounds=True),NORMAL=acc(vn[vi],'VEC3'),TEXCOORD_0=acc(vals[:,1:],'VEC2'))
        if skinned:
            weights=m.weight[vi]
            ids=np.argsort(-weights,axis=1)[:,:4]
            ww=np.take_along_axis(weights,ids,axis=1)
            ids[ww<1e-9]=0
            assert np.max(abs(ww.sum(1)-1))<1.e-6
            attrs.update(JOINTS_0=acc(ids,'VEC4',5121),WEIGHTS_0=acc(ww,'VEC4'))
        g['meshes'].append(dict(name=m.name,primitives=[dict(attributes=attrs,indices=acc(order.ravel(),'SCALAR',5123),material=0)]))
    if skinned:
        g['animations']=[]
        for name,d in lengths.items():
            ts=np.arange(d+1,dtype=float)
            frames=[anim(name,t) for t in ts]
            assert all(np.allclose(a,b) for a,b in zip(palette(frames[0]),palette(frames[-1])))
            assert np.allclose(palette(frames[0]),palette(initial))
            mats=np.stack([palette(f)@ref for f in frames])
            action=dict(name=name,samplers=[],channels=[])
            source=acc(ts/30,'SCALAR',bounds=True)
            def channel(j,path,a):
                action['channels'].append(dict(sampler=len(action['samplers']),target=dict(node=j+1,path=path)))
                action['samplers'].append(dict(input=source,output=acc(a,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
            for j,n in enumerate(names):
                local=mats[:,j]
                if j:local=np.linalg.inv(mats[:,parents[j]])@local
                q=np.array([quat(r[:3,:3]) for r in local])
                for t in range(1,len(q)):
                    if q[t-1]@q[t]<0:q[t]*=-1
                channel(j,'rotation',q)
                channel(j,'translation',local[:,:3,3])
                if n=='hips':channel(j,'scale',np.full((len(ts),3),scale))
            g['animations'].append(action)
    buf.extend(bytes(-len(buf)%4));g['buffers'][0]['byteLength']=len(buf)
    doc=json.dumps(g,separators=(',',':')).encode()
    doc+=b' '*(-len(doc)%4)
    with open(path,'wb') as out:
        out.write(struct.pack('<4sIII4s',b'glTF',2,len(buf)+len(doc)+28,len(doc),b'JSON')+doc+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    print('published',path)
