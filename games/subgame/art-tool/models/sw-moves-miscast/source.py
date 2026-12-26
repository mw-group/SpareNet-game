"""Read the immutable source. glTF container I/O, no conversion of the artwork."""
import numpy as np
from pathlib import Path
import json,struct
from motion import bind,rx
def read(path):
    b=Path(path).read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+n]),bytearray(b[28+n:])
def pack(g,b,path):
    g['buffers'][0]['byteLength']=len(b)
    h=json.dumps(g,separators=(',',':')).encode()
    h+=b' '*(-len(h)%4);b+=b'\0'*(-len(b)%4)
    Path(path).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(h)+len(b)+28,len(h),b'JSON')+h+struct.pack('<I4s',len(b),b'BIN\0')+b)
def get(g,buf,i):
    a=g['accessors'][i];d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    dtype={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']]
    view=g['bufferViews'][a['bufferView']]
    return np.frombuffer(buf,dtype,a['count']*d,offset=view['byteOffset']+a.get('byteOffset',0)).reshape(-1,d)
def raw():
    g,buf=read(Path(__file__).resolve().parent/'refs/sw-miscast.glb')
    names=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    pts=[];weights=[]
    for me in g['meshes']:
        a={n:get(g,buf,i) for n,i in me['primitives'][0]['attributes'].items()}
        x=a['POSITION'].astype(float)@rx(-90);pts.append(np.c_[x,np.ones(len(x))])
        w=np.zeros((len(x),len(names)))
        for j in range(4):
            w[np.arange(len(w)),a['JOINTS_0'][:,j]]+=a['WEIGHTS_0'][:,j]
        weights.append(w[:,[names.index(n) for n in bind]])
    return np.vstack(pts),np.vstack(weights),None,None
