import sys,os,json,struct
sys.path.insert(0,'refs')
from rig import *
C=np.array([[-1,0,0],[0,0,1],[0,1,0]])
flip=np.diag([-1.,-1.,1.])
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def transform(r,t):
    a=np.eye(4); a[:3,:3]=orient(r); a[:3,3]=t;return a
def read(path):
    b=open(path,'rb').read()
    l=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+l]),b[28+l:]
class Asset:
    def __init__(self,path):
        self.g,self.buf=read(path)
        self.nodes=self.g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        self.geo=[]
        for m in self.g['meshes']:
            pr=m['primitives'][0];data={n:self.arr(i) for n,i in pr['attributes'].items()}
            data['F']=self.arr(pr['indices']).astype('i').reshape(-1,3)
            self.geo.append(data)
        self.clips={}
        for anim in self.g.get('animations',[]):
            data={}
            for ch in anim['channels']:
                s=anim['samplers'][ch['sampler']];dest=ch['target']
                ts=self.arr(s['input']).ravel()
                data[dest['node'],dest['path']]=self.arr(s['output'])
            self.clips[anim['name']]=(ts,data)
        if 'skins' in self.g:
            sk=self.g['skins'][0];self.joints=sk['joints']
            self.inv=self.arr(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
            self.names=[self.nodes[i]['name'] for i in self.joints]
            for m in self.geo:
                m['W']=np.zeros((len(m['POSITION']),len(self.joints)))
                np.add.at(m['W'],(np.arange(len(m['W']))[:,None],m['JOINTS_0'].astype(int)),m['WEIGHTS_0'])
                m['P']=m['POSITION']@C
    def raw(self,i):
        b=self.g['bufferViews'][i];off=b.get('byteOffset',0)
        return self.buf[off:off+b['byteLength']]
    def arr(self,i):
        a=self.g['accessors'][i]
        return np.frombuffer(self.raw(a['bufferView']),offset=a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]).reshape(a['count'],-1).astype(float)
    def jpg(self,k=0):
        return self.raw(self.g['images'][k]['bufferView'])
    def pose(self,n,t):
        ts,data=self.clips[n];j=np.clip(ts.searchsorted(t)-1,0,len(ts)-2)
        q=sat((t-ts[j])/(ts[j+1]-ts[j]))
        def get(i,path,default):
            if (i,path) not in data:return self.nodes[i].get(path,default)
            a,b=data[i,path][j:j+2]
            if path=='rotation':
                d=a@b
                if d<0:b=-b;d=-d
                if d<.9995:
                    theta=acos(d)
                    return (a*sin((1-q)*theta)+b*sin(q*theta))/sin(theta)
            return mix(a,b,q)
        f=Frame();mat={}
        def walk(i,M):
            T=M@transform(get(i,'rotation',[0,0,0,1]),get(i,'translation',[0,0,0]))
            T[:3,:3]*=self.nodes[i].get('scale',[1,1,1])
            mat[i]=T
            for k in self.nodes[i].get('children',[]):walk(k,T)
        walk(self.ids['sw-human'],np.eye(4))
        for name,i,bind in zip(self.names,self.joints,self.inv):
            M=mat[i]
            f.d[name]=(C@M[:3,3],C@(M@bind)[:3,:3]@C)
        return f
def skin(m,names,f):
    p=f.palette(names)
    a=(m['W']@p.reshape(len(names),12)).reshape(-1,3,4)
    return np.einsum('ijk,ik->ij',a[:,:,:3],m['P'])+a[:,:,3]
def clothbones():
    bone('cape1','chest',v(0,-.13,1.42),v(0,-.16,1.05))
    bone('cape2','cape1',v(0,-.16,1.05),v(0,-.18,.62))
    bone('skirtF','hips',v(0,.11,.98),v(0,.13,.55))
    bone('skirtB','hips',v(0,-.12,.98),v(0,-.15,.55))
clothbones()
body=Asset('refs/sw-body.glb')
weapon=Asset('refs/sw-maul.glb')
# gripR bind in the source glTF, including Blender's bone roll
gripbase=np.linalg.inv(body.inv[body.names.index('gripR')])
maul_local=weapon.geo[0]['POSITION']@gripbase[:3,:3].T@C
def mallet(f):return f.pos('gripR')+maul_local@f.rot('gripR').T
def direction(f):return f.rot('gripR')@rest['gripR'][1][:,0]
def mass(f):return f.pos('gripR')+1.245*direction(f)
