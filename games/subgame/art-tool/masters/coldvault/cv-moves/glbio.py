import numpy as np,json,struct
from pathlib import Path
def read(path):
    b=Path(path).read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+n]),bytearray(b[28+n:])
def write(path,j,b):
    b+=b'\x00'*(-len(b)%4)
    j['buffers'][0]['byteLength']=len(b)
    js=json.dumps(j,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    Path(path).write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(js)+len(b),len(js),0x4e4f534a)+js+struct.pack('<I4s',len(b),b'BIN\x00')+b)
def view(j,b,k):
    v=j['bufferViews'][k]
    start=v.get('byteOffset',0)
    return b[start:start+v['byteLength']]
def acc(j,b,k):
    a=j['accessors'][k]
    return np.frombuffer(view(j,b,a['bufferView']),{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
