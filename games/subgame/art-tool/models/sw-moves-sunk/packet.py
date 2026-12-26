from score import *
import struct,json
from types import SimpleNamespace
here=Path(__file__).resolve().parent
out=here/'out';tmp=here/'tmp'
out.mkdir(exist_ok=True);tmp.mkdir(exist_ok=True)
def parse(p):
    b=p.read_bytes()
    assert struct.unpack_from('<4sII',b)==(b'glTF',2,len(b))
    n=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+n]),b[28+n:]
def view(g,b,i):
    q=g['bufferViews'][i];start=q.get('byteOffset',0)
    return b[start:start+q['byteLength']]
def access(g,b,i):
    a=g['accessors'][i]
    arr=np.frombuffer(view(g,b,a['bufferView']),{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],offset=a.get('byteOffset',0))
    return arr.reshape(a['count'],-1)
def unpack(g,b):
    sk=g['skins'][0];names=[g['nodes'][j]['name'] for j in sk['joints']]
    models={}
    for ob in g['meshes']:
        p,=ob['primitives'];att={n:access(g,b,j) for n,j in p['attributes'].items()}
        P=att['POSITION'];xyz=P[:,[0,2,1]]*v(1,-1,1)
        faces=access(g,b,p['indices']).reshape(-1,3)
        W=np.zeros((len(xyz),len(names)))
        for j in range(4):W[np.arange(len(xyz)),att['JOINTS_0'][:,j]]+=att['WEIGHTS_0'][:,j]
        models[ob['name']]=SimpleNamespace(xyz=xyz,orig=P,f=faces,W=W,uv=att['TEXCOORD_0'][faces]*512,names=names)
    return models
def channels(g,b,name):
    anim=next(q for q in g['animations'] if q['name']==name)
    for ch in anim['channels']:
        smp=anim['samplers'][ch['sampler']]
        assert smp['interpolation']=='LINEAR'
        target=ch['target']
        yield target['node'],target['path'],access(g,b,smp['input']).ravel(),access(g,b,smp['output'])
def save(g,b):
    g['buffers'][0]['byteLength']=len(b)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4);b+=b'\0'*(-len(b)%4)
    (out/'sw-moves-sunk.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(b),len(s),b'JSON')+s+struct.pack('<I4s',len(b),b'BIN\0')+b)
def weight(m,T):
    matrices=(m.W@T.reshape(-1,12)).reshape(-1,3,4)
    return matrices[:,:,3]+np.einsum('ijk,ik->ij',matrices[:,:,:3],m.xyz)
def skin(f,models):
    pal=f.palette()
    return {n:weight(m,np.stack([pal[k] for k in m.names])) for n,m in models.items()}
def regions(m):
    # Face classification independent of UV splits.
    q=np.array(m.names)[np.argmax(m.W[m.f].sum(1),axis=1)]
    return np.array([('palm'+n[-1] if n.startswith(('hand','fingers','thumb')) else 'head' if n in ('head','neck') else 'body' if n in ('hips','spine','chest') else n) for n in q])
