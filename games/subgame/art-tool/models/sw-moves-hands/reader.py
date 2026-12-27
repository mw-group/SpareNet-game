"""Flat glTF data and playback, adapted from refs/validate.py."""
import sys,os,struct,json
sys.path.insert(0,os.path.abspath('refs'))
from rig import *
C=np.array([[-1,0,0],[0,0,1],[0,1,0]])
def cloth_bones():
    bone('cape1','chest',v(0,-.13,1.42),v(0,-.16,1.05))
    bone('cape2','cape1',v(0,-.16,1.05),v(0,-.18,.62))
    bone('skirtF','hips',v(0,.11,.98),v(0,.13,.55))
    bone('skirtB','hips',v(0,-.12,.98),v(0,-.15,.55))
cloth_bones()
def read(path):
    with open(path,'rb') as fp:
        fp.seek(12)
        size,tag=struct.unpack('<I4s',fp.read(8))
        g=json.loads(fp.read(size));fp.read(8)
        return g,fp.read()
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def transform(r,t):
    a=np.eye(4); a[:3,:3]=orient(r); a[:3,3]=t;return a
class File:
    def arr(self,i):
        a=self.g['accessors'][i];b=self.g['bufferViews'][a['bufferView']]
        return np.frombuffer(self.bin,offset=b.get('byteOffset',0)+a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]).reshape(a['count'],-1).astype(float)
    def __init__(self,path):
        self.g,self.bin=read(path)
        g=self.g;self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        self.bind={}
        if 'skins' in g:
            skin=g['skins'][0];self.joints=skin['joints']
            self.bind=dict(zip(self.joints,self.arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
        self.meshes=[]
        for m in g['meshes']:
            p=m['primitives'][0];attrs=p['attributes']
            P=self.arr(attrs['POSITION'])
            weights=np.zeros((len(P),len(bones)))
            if self.bind:
                P=P@C
                J=self.arr(attrs['JOINTS_0']).astype(int)
                W=self.arr(attrs['WEIGHTS_0'])
                assert np.allclose(W.sum(1),1,atol=2e-6)
                for k,j in enumerate(self.joints):
                    n=self.nodes[j]['name']
                    weights[:,list(bones).index(n)]=(W*(J==k)).sum(1)
            F=self.arr(p['indices']).astype(int).reshape(-1,3)
            U=self.arr(attrs['TEXCOORD_0'])[F]
            self.meshes.append(dict(P=P,W=weights,U=U,F=F,skin=(weights[:,:,None]*np.c_[P,np.ones(len(P))][:,None,:]).reshape(len(P),-1)))
        vi=g['bufferViews'][g['images'][0]['bufferView']]
        self.image=self.bin[vi['byteOffset']:vi['byteOffset']+vi['byteLength']]
        self.clips={}
        for a in g.get('animations',[]):
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                ts=np.round(self.arr(s['input']).ravel()*30,4)
                data[dest['node'],dest['path']]=self.arr(s['output'])
            self.clips[a['name']]=(ts,data)
    def pose(self,n,t):
        ts,data=self.clips[n]
        j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
        q=(t-ts[j])/(ts[j+1]-ts[j])
        def get(i,path,default):
            if (i,path) not in data:return self.nodes[i].get(path,default)
            a,b=data[i,path][j:j+2]
            if path=='rotation':
                d=a@b
                if d<0:b=-b;d=-d
                if d<.9995:
                    r=acos(d)
                    return (a*sin((1-q)*r)+b*sin(q*r))/sin(r)
            return mix(a,b,q)
        f=Frame()
        f.world={}
        def walk(i,M):
            B=transform(get(i,'rotation',[0,0,0,1]),get(i,'translation',[0,0,0]))
            B[:3,:3]*=self.nodes[i].get('scale',[1,1,1])
            T=M@B
            name=self.nodes[i]['name']
            if name in bones:
                A=T@self.bind[i]
                f.d[name]=(C@T[:3,3],C@A[:3,:3]@C)
                f.world[name]=C@T[:3,:3]
            for k in self.nodes[i].get('children',[]):walk(k,T)
        walk(self.ids['sw-human'],np.eye(4))
        for k in bones:
            if k not in f.d:f.attached(k)
        return f
def points(obj,f):
    return obj['skin']@f.palette(bones).transpose(0,2,1).reshape(-1,3)
def end(f,n):
    return f.pos(n)+f.rot(n)@(bones[n][2]-bones[n][1])
def bend(f,joint,distal):
    a=f.rot(joint)@rest[joint][1]
    b=f.rot(distal)@rest[distal][1][:,0]
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))
def maxturn(f,g):
    return max((angle((f.rot(p).T@f.rot(n)).T@g.rot(p).T@g.rot(n)),n) for n,(p,*_) in bones.items() if p)
def positionerr(f,g):
    return max(norm(g.pos(k)-f.pos(k)) for k in bones)
