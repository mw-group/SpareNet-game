import json,struct,sys,os
sys.path.insert(0,'refs')
from rig import *
C=np.array([[-1,0,0],[0,0,1],[0,1,0]])
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def mat(r,t,s=[1]*3):
    a=np.eye(4); a[:3,:3]=r*s; a[:3,3]=t;return a
class GL:
 def __init__(self,file):
    b=open(file+'.glb','rb').read()
    l=struct.unpack_from('<I',b,12)[0];self.g=g=json.loads(b[20:20+l]); self.buf=b[28+l:]
    self.nodes=g['nodes'];self.ids={n['name']:i for i,n in reversed(list(enumerate(self.nodes)))}
    self.j=g['skins'][0]['joints']
    self.bind=self.arr(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).copy()
    self.img=self.view(g['images'][0]['bufferView'])
    self.an={}
    for a in g.get('animations',[]):
        data={}
        for ch in a['channels']:
            s=a['samplers'][ch['sampler']];dest=ch['target']
            data[dest['node'],dest['path']]=(self.arr(s['input']).ravel(),self.arr(s['output']))
        self.an[a['name']]=data
 def view(self,i):
    a=self.g['bufferViews'][i];q=a.get('byteOffset',0);return self.buf[q:q+a['byteLength']]
 def arr(self,i):
    a=self.g['accessors'][i]
    return np.frombuffer(self.view(a['bufferView']),offset=a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]).reshape(a['count'],-1).astype(float)
 def mesh(self,m):
    p=self.g['meshes'][m]['primitives'][0];attrs=p['attributes']
    xyz=self.arr(attrs['POSITION']);tex=self.arr(attrs['TEXCOORD_0']);faces=self.arr(p['indices']).astype(int).reshape(-1,3)
    W=np.zeros((len(xyz),len(self.j)))
    if 'JOINTS_0' in attrs:
        j=self.arr(attrs['JOINTS_0']).astype(int)
        np.add.at(W,(np.arange(len(xyz))[:,None],j),self.arr(attrs['WEIGHTS_0']))
    return xyz,tex,faces,W
 def local(self,a=None,t=0):
    data=self.an.get(a,{})
    def get(i,path,default):
        if (i,path) not in data:return np.array(self.nodes[i].get(path,default))
        ts,vec=data[i,path];j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
        q=sat((t-ts[j])/(ts[j+1]-ts[j]))
        a,b=vec[j:j+2]
        if path=='rotation':
            d=a@b
            if d<0:b=-b;d=-d
            if d<.9995:
                r=acos(d)
                return (a*sin((1-q)*r)+b*sin(q*r))/sin(r)
        return mix(a,b,q)
    return [mat(orient(get(i,'rotation',[0,0,0,1])),get(i,'translation',[0]*3),get(i,'scale',[1]*3)) for i in range(len(self.nodes))]
 def world(self,a=None,t=0):
    w=self.local(a,t)
    def walk(i):
        for j in self.nodes[i].get('children',[]):
            w[j]=w[i]@w[j];walk(j)
    for i in self.g['scenes'][0]['nodes']:walk(i)
    return np.array(w)
 def skin(self,w,mesh):
    p,uv,tr,W=mesh
    return np.einsum('nij,nj->ni',(W@(w[self.j]@self.bind).reshape(len(self.j),16)).reshape(-1,4,4)[:,:3],np.c_[p,np.ones(len(p))])@C
