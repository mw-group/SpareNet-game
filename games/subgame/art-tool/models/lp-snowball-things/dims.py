import json,struct,numpy as np
def load(path):
    b=open(path,'rb').read();size=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+size]);buf=b[28+size:]
    def acc(i):
        a=g['accessors'][i];s=g['bufferViews'][a['bufferView']]
        return np.frombuffer(buf,{5126:'<f',5125:'<I',5123:'<H',5121:'B'}[a['componentType']],a['count']*{'VEC3':3,'VEC2':2,'SCALAR':1,'VEC4':4}[a['type']],s.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
    return g,acc,buf
def bounds(path):
    g,a,b=load(path)
    ps=np.vstack([a(p['attributes']['POSITION']) for m in g['meshes'] for p in m['primitives']])
    return np.array([ps.min(0),ps.max(0)])
