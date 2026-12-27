import struct,json,numpy as np
from pathlib import Path
def read_model(name):
    data=Path('out/sw-'+name+'.glb').read_bytes()
    size=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+size])
    def view(i):
        d=doc['bufferViews'][i]
        t=28+size+d.get('byteOffset',0)
        return data[t:t+d['byteLength']]
    def access(i):
        d=doc['accessors'][i]
        arr=np.frombuffer(view(d['bufferView']),dtype=('<f4' if d['componentType']==5126 else '<u2'))
        return arr.reshape(d['count'],-1)
    g=doc['meshes'][0]['primitives'][0]
    v=access(g['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
    uv=access(g['attributes']['TEXCOORD_0'])
    faces=access(g['indices']).reshape(-1,3).astype(int)
    jpg=view(doc['images'][0]['bufferView'])
    return v,uv,faces,jpg
def rot(a,e):
    a,e=np.radians([a,e])
    c,s=np.cos(a),np.sin(a)
    return np.array([[c,s,0],[-s*np.sin(e),c*np.sin(e),np.cos(e)],[s*np.cos(e),-c*np.cos(e),np.sin(e)]]).T
