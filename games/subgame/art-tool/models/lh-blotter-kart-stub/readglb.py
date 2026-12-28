import numpy as np,struct,json
def read(path):
    b=open(path,'rb').read()
    n=struct.unpack_from('<I',b,12)[0]
    g=json.loads(b[20:20+n])
    data=b[28+n:]
    def acc(i):
        a=g['accessors'][i]
        v=g['bufferViews'][a['bufferView']]
        d=np.frombuffer(data,dtype={5121:'u1',5123:'u2',5125:'u4',5126:'f4'}[a['componentType']],offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*dict(VEC2=2,VEC3=3,VEC4=4,SCALAR=1,MAT4=16)[a['type']]).reshape(a['count'],-1)
        return d/np.iinfo(d.dtype).max if a.get('normalized') else d
    return g,data,acc
