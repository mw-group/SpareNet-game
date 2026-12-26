"""Read the distributed bind and sampled poses in the control rig's space."""
import sys,os,struct,json
sys.path.insert(0,os.path.abspath('refs'))
from rig import *
from math import pi
# glTF -> rig. The +X of the controls is the red side.
C=np.array([[-1.,0,0],[0,0,1],[0,1,0]])
for n,p,a,b in [('cape1','chest',(0,-.13,1.42),(0,-.16,1.05)),('cape2','cape1',(0,-.16,1.05),(0,-.18,.62)),('skirtF','hips',(0,.11,.98),(0,.13,.55)),('skirtB','hips',(0,-.12,.98),(0,-.15,.55))]:
    bone(n,p,v(*a),v(*b))
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def transform(r,t,s=1):
    a=np.eye(4); a[:3,:3]=orient(r)*s; a[:3,3]=t;return a
def direction(f,n):
    return f.rot(n)@rest[n][1][:,0]
def angles(r):
    return v(*map(degrees,[atan2(r[0,1],r[1,1]),np.arcsin(np.clip(-r[2,1],-1,1)),atan2(-r[2,0],r[2,2])]))
def rot(a):
    return yaw(a[0])@pitch(a[1])@lean(a[2])
class Scene:
    def arr(self,i):
        a=self.g['accessors'][i];b=self.g['bufferViews'][a['bufferView']]
        return np.frombuffer(self.bin,offset=b.get('byteOffset',0)+a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]).reshape(a['count'],-1).astype(float)
    def view(self,i):
        a=self.g['bufferViews'][i]; start=a.get('byteOffset',0)
        return self.bin[start:start+a['byteLength']]
    def __init__(self,path):
        raw=open(path,'rb').read()
        l=struct.unpack_from('<I',raw,12)[0]
        self.g=g=json.loads(raw[20:20+l]); self.bin=raw[28+l:]
        self.nodes={n['name']:n for n in g['nodes']}
        self.ids={n['name']:i for i,n in enumerate(g['nodes'])}
        self.image=self.view(g['images'][0]['bufferView'])
        if 'skins' not in g:return
        skin=g['skins'][0];self.joints=[g['nodes'][j]['name'] for j in skin['joints']]
        self.bind=dict(zip(self.joints,self.arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
        self.meshes=[]
        for m in g['meshes']:
            p=m['primitives'][0];attrs=p['attributes']
            P=self.arr(attrs['POSITION'])@C
            J=self.arr(attrs['JOINTS_0']).astype(int)
            W=self.arr(attrs['WEIGHTS_0'])
            weights=np.zeros((len(P),len(bones)))
            for k,n in enumerate(self.joints):
                weights[:,list(bones).index(n)]=(W*(J==k)).sum(1)
            F=self.arr(p['indices']).astype(int).reshape(-1,3)
            U=self.arr(attrs['TEXCOORD_0'])
            self.meshes.append(dict(P=P,W=weights,U=U,F=F))
        self.clips={}
        for a in g['animations']:
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                ts=np.round(self.arr(s['input']).ravel()*30,5)
                data[g['nodes'][dest['node']]['name'],dest['path']]=self.arr(s['output'])
            self.clips[a['name']]=(ts,data)
    def pose(self,n,t):
        ts,data=self.clips[n]
        j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
        q=sat((t-ts[j])/(ts[j+1]-ts[j]))
        def get(i,path,default):
            if (i,path) not in data:return self.nodes[i].get(path,default)
            a,b=data[i,path][j:j+2]
            if q==0: return a
            if q==1: return b
            if path=='rotation':
                d=a@b
                if d<0:b=-b;d=-d
                if d<.9995:
                    ang=acos(d)
                    return (a*sin((1-q)*ang)+b*sin(q*ang))/sin(ang)
            return mix(a,b,q)
        f=Frame()
        worlds={None:np.eye(4)}
        for i,(p,_,_) in bones.items():
            if i not in self.nodes: continue
            T=worlds[i]=worlds[p]@transform(get(i,'rotation',[0,0,0,1]),get(i,'translation',[0,0,0]),self.nodes[i].get('scale',1))
            A=T@self.bind[i]
            f.d[i]=(C@T[:3,3],C@A[:3,:3]@C)
        return f
def points(m,f):
    names=[n for n in bones if n in f.d]
    pal=f.palette(names)
    x=(m['W'][:,:len(names)]@pal.reshape(len(pal),12)).reshape(-1,3,4)
    return np.einsum('ijk,ik->ij',x[:,:,:3],m['P'])+x[:,:,3]
