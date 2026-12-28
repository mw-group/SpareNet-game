"""Access tightly packed scalar, vector and matrix data in the two Rui GLBs."""
import numpy as np, json,struct
def read(path):
 b=open(path,'rb').read()
 n=struct.unpack_from('<I',b,12)[0]
 j=json.loads(b[20:20+n]);bin=b[28+n:]
 def ac(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
    fmt={5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']]
    size={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']]
    return np.frombuffer(bin,fmt,count=a['count']*size,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,size)
 return j,ac,bin
