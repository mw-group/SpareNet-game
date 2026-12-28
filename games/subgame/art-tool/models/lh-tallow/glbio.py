import struct,json,numpy as np
def readglb(path):
    data=open(path,'rb').read()
    k=20+struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:k]),data[k+8:]
def array(j,bin,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
    n={'VEC3':3,'SCALAR':1,'VEC2':2,'VEC4':4,'MAT4':16}[a['type']]
    return np.frombuffer(bin,{5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']],a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
