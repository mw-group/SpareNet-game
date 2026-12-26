from pathlib import Path
import json, struct, numpy as np

def read(path):
    buf=Path(path).read_bytes()
    l=struct.unpack_from('<I',buf,12)[0]
    d=json.loads(buf[20:20+l])
    b=20+l+8
    def view(i):
        v=d['bufferViews'][i]
        off=b+v.get('byteOffset',0)
        return buf[off:off+v['byteLength']]
    def arr(i):
        a=d['accessors'][i]
        return np.frombuffer(view(a['bufferView']),dtype={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]).reshape((a['count'],-1))
    prim=d['meshes'][0]['primitives'][0]
    p,n,t=[arr(prim['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0')]
    f=arr(prim['indices']).reshape((-1,3))
    return p[:,[0,2,1]]*[1,-1,1],n[:,[0,2,1]]*[1,-1,1],t*1024,f,view(d['images'][0]['bufferView']),d
if __name__=='__main__':
    import sys
    for filename in sys.argv[1:]:
        p,n,t,f,*_=read(filename)
        print(filename)
        for i,a in enumerate(f):
            print('%2d'%i,' '.join(','.join('%g'%x for x in np.round(v,3)) for v in p[a]),'/', ' '.join(','.join('%d'%round(x) for x in v) for v in t[a]))
