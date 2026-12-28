import json,struct,numpy as np
from pathlib import Path
def path_a(i):
    return Path('refs/lh-ebbcourt'+(f'-man{i}a' if i else '')+'.glb')
def path_b(i):
    return Path(f'refs/man{i}b.glb')
class Glb:
    def __init__(self,p):
        f=Path(p).read_bytes()
        end=20+struct.unpack_from('<I',f,12)[0]
        self.g=json.loads(f[20:end])
        self.b=f[end+8:end+8+self.g['buffers'][0]['byteLength']]
        self.mesh=self.g['meshes'][0]['primitives'][0]
    def arr(self,k):
        if isinstance(k,str):
            k=self.mesh['indices'] if k=='idx' else self.mesh['attributes'][k]
        d=self.g['accessors'][k];v=self.g['bufferViews'][d['bufferView']]
        t={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[d['componentType']]
        n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[d['type']]
        x=np.ndarray((d['count'],n),t,self.b,v.get('byteOffset',0)+d.get('byteOffset',0),strides=(v.get('byteStride',n*np.dtype(t).itemsize),np.dtype(t).itemsize))
        return x/np.iinfo(t).max if d.get('normalized') else x
    def image(self):
        v=self.g['bufferViews'][self.g['images'][0]['bufferView']]
        return self.b[v['byteOffset']:v['byteOffset']+v['byteLength']]
def srgb(x):
    return np.where(x<.0031308,x*12.92,x**(1/2.4)*1.055-.055)

def shells(a,method='index'):
    ids=np.arange(len(a.arr('POSITION')))
    if method!='index':
        key=a.arr('POSITION')
        if method=='uv': key=np.hstack([key,a.arr('TEXCOORD_0').round(6)])
        ids=np.unique(key,axis=0,return_inverse=True)[1].ravel()
    parent=list(range(len(ids)))
    def find(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for i,j,k in ids[a.arr('idx').reshape(-1,3)].tolist():
        parent[find(j)]=parent[find(k)]=find(i)
    res={}
    for i,j in enumerate(ids.tolist()):
        res.setdefault(find(j),[]).append(i)
    return sorted([np.array(v) for v in res.values()],key=lambda v:-len(v))

def align(n):
    return (n+3)//4*4

def replace(a,texture,path,uv=None):
    import copy
    g=copy.deepcopy(a.g)
    data=bytearray(a.b)
    if uv is not None:
        acc=g['accessors'][a.mesh['attributes']['TEXCOORD_0']]
        start=g['bufferViews'][acc['bufferView']]['byteOffset']+acc.get('byteOffset',0)
        data[start:start+len(uv)*8]=np.asarray(uv,dtype='<f4').tobytes()
    img=g['bufferViews'][g['images'][0]['bufferView']]
    start=img['byteOffset']
    old=align(img['byteLength'])
    data[start:start+old]=texture.ljust(align(len(texture)),b'\x00')
    img['byteLength']=len(texture)
    for view in g['bufferViews']:
        if view.get('byteOffset',0)>start:
            view['byteOffset']+=align(len(texture))-old
    g['buffers'][0]['byteLength']=len(data)
    js=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode()
    js=js.ljust(align(len(js)),b' ')
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(data),len(js),0x4e4f534a)+js+struct.pack('<II',len(data),0x004e4942)+data)
