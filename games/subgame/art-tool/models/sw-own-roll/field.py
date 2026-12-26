"""GLB streams and FK in the coordinates of the original control rig."""
import sys,os,json,struct,io
sys.path.insert(0,os.path.abspath('refs'))
from rig import *
import moves
C=np.array([[-1,0,0],[0,0,1],[0,1,0]])
cloth=['cape1','cape2','skirtF','skirtB']
for n,par,a,b in zip(cloth,['chest','cape1','hips','hips'],[(-.13,1.42),(-.16,1.05),(.11,.98),(-.12,.98)],[(-.16,1.05),(-.18,.62),(.13,.55),(-.15,.55)]):
    bone(n,par,v(0,*a),v(0,*b))
def read(path):
    d=open(path,'rb').read()
    n=struct.unpack_from('<I',d,12)[0]
    return json.loads(d[20:20+n]),d[28+n:]
def rot(q):
    x,y,z,w=unit(q)
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def quat(a):
    # branch on the best conditioned component
    w=1+np.trace(a)
    k=np.argmax([*(2+2*np.diag(a)-w),w])
    r=a-a.T
    xyz=np.array([r[2,1],r[0,2],r[1,0]])
    if k==3:return unit(np.r_[xyz,w])
    t=(a+a.T)[k];t[k]+=2-w
    return unit(np.r_[t,xyz[k]])
def sl(a,b,t):
    c=a@b
    if c<0:b=-b;c=-c
    if c>.9995:return unit(mix(a,b,t))
    an=acos(c)
    return (sin((1-t)*an)*a+sin(t*an)*b)/sin(an)
def slerp(a,b,t):
    return rot(sl(quat(a),quat(b),t))
def local(f,n):
    p=bones[n][0]
    return f.rot(p).T@f.rot(n) if p else f.rot(n)
def deform(f,P,W):
    M=f.palette(list(bones)[:W.shape[1]])
    return np.einsum('nab,nb->na',(W@M.reshape(len(M),12)).reshape(-1,3,4),np.column_stack((P,np.ones(len(P)))))
class File:
    def __init__(self,path):
        self.g,self.buf=read(path)
        self.nodes=self.g['nodes']
        self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        self.clips={}
        self.base={}
        for a in self.g.get('animations',[]):
            data={}
            for ch in a['channels']:
                sm=a['samplers'][ch['sampler']]
                tar=ch['target']
                ts=self.arr(sm['input']).ravel()*30
                data[self.nodes[tar['node']]['name'],tar['path']]=self.arr(sm['output'])
            self.clips[a['name']]=(ts,data)
        if 'skins' in self.g:
            sk=self.g['skins'][0]
            self.joints=[self.nodes[i]['name'] for i in sk['joints']]
            self.inv=self.arr(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
            self.base={n:C@m[:3,:3].T for n,m in zip(self.joints,self.inv)}
        self.meshes=[]
        for mesh in self.g['meshes']:
            prim=mesh['primitives'][0]; atr=prim['attributes']
            P=self.arr(atr['POSITION']);F=self.arr(prim['indices']).astype(np.int32).reshape(-1,3)
            U=self.arr(atr['TEXCOORD_0'])
            W=None
            if 'JOINTS_0' in atr:
                P=P@C
                J=self.arr(atr['JOINTS_0']);weights=self.arr(atr['WEIGHTS_0'])
                W=np.zeros((len(P),len(self.joints)))
                for j,n in enumerate(self.joints):
                    if n in bones:W[:,list(bones).index(n)]=(weights*(J==j)).sum(1)
            self.meshes.append((P,W,F,U))
    def view(self,i):
        b=self.g['bufferViews'][i];o=b.get('byteOffset',0)
        return self.buf[o:o+b['byteLength']]
    def arr(self,i):
        a=self.g['accessors'][i]
        return np.frombuffer(self.view(a['bufferView']),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],offset=a.get('byteOffset',0),count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]).reshape(a['count'],-1).astype(float)
    def sample(self,name,t):
        ts,data=self.clips[name]
        j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
        w=sat((t-ts[j])/(ts[j+1]-ts[j]))
        return {k:(sl if k[1]=='rotation' else mix)(*d[j:j+2],w) for k,d in data.items()}
    def pose(self,name,t):
        f=Frame()
        data=self.sample(name,t)
        f.globalR={}
        for n,(par,*_) in bones.items():
            if n not in self.base:continue
            node=self.nodes[self.ids[n]]
            R=f.globalR[par] if par else C
            q=rot(data.get((n,'rotation'),node.get('rotation',[0,0,0,1])))
            x=data.get((n,'translation'),node.get('translation',[0,0,0]))
            f.globalR[n]=R@q
            f.d[n]=((f.pos(par) if par else O)+R@x,f.globalR[n]@self.base[n].T)
        return f
    def points(self,f,i=0):
        return deform(f,*self.meshes[i][:2])
    def image(self):
        from PIL import Image
        return np.array(Image.open(io.BytesIO(self.view(self.g['images'][0]['bufferView']))).convert('RGB'))
names=['great','maul','pole']
def refset():
    return File('refs/sw-moves-act.glb'),{n:File('refs/sw-moves-'+n+('' if n=='great' else 'walk')+'.glb') for n in names},{n:File('refs/sw-'+('greatrule' if n=='great' else n)+'.glb') for n in names}
