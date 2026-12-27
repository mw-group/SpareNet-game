"""Keep all non-animation JSON and binary slices. Bake controller outputs in the original local bases."""
from rig import *
from mathutils import Matrix
import copy

path='out/sw-table-measurer.glb'
def quat(r):
    q=Matrix(r.tolist()).to_quaternion()
    return v(q.x,q.y,q.z,q.w)
def put(keys):
    g=copy.deepcopy(G)
    a=dict(name='table',channels=[],samplers=[])
    g['animations']=[a]
    end=min(s['input'] for anim in G['animations'] for s in anim['samplers'])
    g['accessors']=g['accessors'][:end]
    g['bufferViews']=g['bufferViews'][:G['accessors'][end]['bufferView']]
    buf=bytearray(B[:G['bufferViews'][len(g['bufferViews'])]['byteOffset']])
    def acc(vals,kind):
        arr=np.array(vals,dtype='<f4')
        assert np.isfinite(arr).all()
        assert len(buf)%4==0
        spec=dict(bufferView=len(g['bufferViews']),componentType=5126,count=len(arr),type=kind)
        if kind=='SCALAR':spec.update(min=[0.],max=[6.])
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=arr.nbytes))
        g['accessors'].append(spec)
        buf.extend(arr.tobytes())
        return len(g['accessors'])-1
    ts=acc(np.arange(181)/30,'SCALAR')
    for j,k in enumerate(joints):
        def puttrack(name,vals):
            a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=k,path=name)))
            a['samplers'].append(dict(input=ts,output=acc(vals,'VEC4' if name=='rotation' else 'VEC3'),interpolation='LINEAR'))
        m=keys[:,j]
        if j:m=np.linalg.inv(keys[:,par[j]])@m
        else:m=np.broadcast_to(start[0],m.shape)
        s=norm(m[:,:3,:3],axis=1)
        assert abs(s[:,0:1]-s).max()<2e-6
        q=np.stack([quat(r) for r in m[:,:3,:3]/s[:,None]])
        for t in range(1,len(q)):
            if q[t]@q[t-1]<0:q[t]*=-1
        puttrack('rotation',q)
        puttrack('translation',m[:,:3,3])
        if np.max(abs(s-1))>1e-6:puttrack('scale',np.repeat(s.mean(1)[:,None],3,axis=1))
    g['buffers'][0]['byteLength']=len(buf)
    doc=json.dumps(g,separators=(',',':')).encode()
    doc+=b' '*(-len(doc)%4)
    with open(path,'wb') as file:
        file.write(struct.pack('<4sIII4s',b'glTF',2,len(buf)+len(doc)+28,len(doc),b'JSON')+doc+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    return read(path)
