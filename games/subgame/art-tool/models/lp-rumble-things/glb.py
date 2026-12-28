import numpy as np
import json,struct
class GLB:
    def __init__(self,path):
        d=open(path,'rb').read()
        L=struct.unpack_from('<I',d,12)[0]
        self.m=json.loads(d[20:20+L])
        self.b=d[28+L:]
    def view(self,i):
        v=self.m['bufferViews'][i]
        l=v.get('byteOffset',0)
        return self.b[l:l+v['byteLength']]
    def data(self,i):
        a=self.m['accessors'][i]
        return np.frombuffer(self.view(a['bufferView']),offset=a.get('byteOffset',0),count=a['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']],dtype={5126:'f',5123:'H',5121:'B',5125:'I'}[a['componentType']]).reshape(a['count'],-1)
    def meshes(self):
        for n in self.m['nodes']:
            if 'mesh' not in n: continue
            me=self.m['meshes'][n['mesh']]
            for p in me['primitives']:
                yield n,me['name'],self.m['materials'][p['material']]['name'],{k:self.data(i) for k,i in p['attributes'].items()},self.data(p['indices']).reshape(-1,3)

def single_image(path):
    # The exporter emits one texture handle per material even when using the
    # same sampler on the same image. Make that sharing explicit in the JSON.
    f=GLB(path)
    assert len(f.m['images'])==1
    t=f.m['textures'][0]
    assert all(x==t for x in f.m['textures'])
    f.m['textures']=[t]
    for mat in f.m['materials']:
        mat['pbrMetallicRoughness']['baseColorTexture']['index']=0
    raw=json.dumps(f.m,separators=(',',':')).encode()
    raw+=b' '*(-len(raw)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(raw)+len(f.b),len(raw),b'JSON')+raw+struct.pack('<I4s',len(f.b),b'BIN\0')+f.b)
