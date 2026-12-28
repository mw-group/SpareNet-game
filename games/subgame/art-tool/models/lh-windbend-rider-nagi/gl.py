import struct,json,numpy as np
def read(path):
 b=open(path,'rb').read()
 l=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+l]),b[28+l:]
def acc(g,i):
 j,d=g
 a=j['accessors'][i]
 v=j['bufferViews'][a['bufferView']]
 return np.frombuffer(d,{5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']],a['count']*{'VEC3':3,'VEC4':4,'SCALAR':1,'VEC2':2,'MAT4':16}[a['type']],v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
