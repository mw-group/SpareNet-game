"""Read the provided glTF files in rig space. C is the axis conversion from refs/validate.py."""
import sys, os, struct, json, math
sys.path.insert(0,os.path.abspath('refs'))
from rig import *
from moves import ready
C=np.array([[-1.,0,0],[0,0,1],[0,1,0]])
for n,p,a,b in [('cape1','chest',(0,-.13,1.42),(0,-.16,1.05)),('cape2','cape1',(0,-.16,1.05),(0,-.18,.62)),('skirtF','hips',(0,.11,.98),(0,.13,.55)),('skirtB','hips',(0,-.12,.98),(0,-.15,.55))]:
    bone(n,p,v(*a),v(*b))
def read(path):
    b=open(path,'rb').read()
    end=20+struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:end]),b[end+8:]
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def transform(r,t,scale=(1,1,1)):
    a=np.eye(4); a[:3,:3]=orient(r)*scale; a[:3,3]=t;return a
def blendQ(a,b,t):
    d=a@b
    if d<0:b=-b;d=-d
    if d<.9995:
        r=acos(d)
        return (a*sin((1-t)*r)+b*sin(t*r))/sin(r)
    return unit(mix(a,b,t))
class ClipFile:
    def __init__(self,path):
        self.g,self.bin=read(path)
        g=self.g
        self.nodes=g['nodes']; self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        self.joints=g['skins'][0]['joints']
        self.bind=dict(zip(self.joints,self.arr(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
        self.anims={a['name']:a for a in g['animations']}
        self.cache={}
    def arr(self,i):
        a=self.g['accessors'][i];b=self.g['bufferViews'][a['bufferView']]
        n={'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]
        typ=np.dtype({5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4',5122:'<i2'}[a['componentType']])
        arr=np.ndarray((a['count'],n),typ,self.bin,offset=b.get('byteOffset',0)+a.get('byteOffset',0),strides=(b.get('byteStride',typ.itemsize*n),typ.itemsize)).astype(float)
        if a.get('normalized'):arr/=np.iinfo(typ).max
        return arr
    def clip(self,n):
        if n not in self.cache:
            a=self.anims[n]; data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                ts=self.arr(s['input']).ravel()*30
                data[dest['node'],dest['path']]=(ts,self.arr(s['output']))
            self.cache[n]=data
        return self.cache[n]
    def pose(self,n=None,t=0):
        data=self.clip(n) if n else {}
        def get(i,path,default):
            if (i,path) not in data:return self.nodes[i].get(path,default)
            ts,vals=data[i,path]
            j=ts.searchsorted(t)
            if j==len(ts):return vals[-1]
            if j==0:return vals[0]
            q=(t-ts[j-1])/(ts[j]-ts[j-1])
            return (blendQ if path=='rotation' else mix)(vals[j-1],vals[j],q)
        f=Frame()
        def walk(i,M):
            T=M@transform(get(i,'rotation',[0,0,0,1]),get(i,'translation',[0,0,0]),self.nodes[i].get('scale',[1]*3))
            name=self.nodes[i]['name']
            if name in bones:
                A=T@self.bind[i]
                f.d[name]=(C@T[:3,3],C@A[:3,:3]@C)
            for k in self.nodes[i].get('children',[]):walk(k,T)
        walk(self.ids['root'],np.eye(4))
        return f
    def meshes(self):
        result=[]
        for m in self.g['meshes']:
            p=m['primitives'][0];attrs=p['attributes']
            P=self.arr(attrs['POSITION'])@C
            J=self.arr(attrs['JOINTS_0']).astype(int)
            W=self.arr(attrs['WEIGHTS_0'])
            F=self.arr(p['indices']).astype(int).reshape(-1,3)
            U=self.arr(attrs['TEXCOORD_0']);U[:,1]=1-U[:,1]
            nm=[self.nodes[i]['name'] for i in self.joints]
            weights=np.zeros((len(P),len(nm)))
            for k in range(len(nm)):weights[:,k]=(W*(J==k)).sum(1)
            result.append(Surface(m['name'],P,weights,F,U,nm))
        return result
    def texture(self):
        r=self.g['bufferViews'][self.g['images'][0]['bufferView']]
        return self.bin[r['byteOffset']:r['byteOffset']+r['byteLength']]
class Surface:
    def __init__(self,name,P,W,F,U,names):
        self.name,self.P,self.W,self.F,self.U,self.names=name,P,W,F,U,names
        self.labels=np.array(names)[W.argmax(1)]
        self.faces=np.array(names)[W[F].mean(1).argmax(1)]
        self.blocks=[]
        for i,n in enumerate(names):
            use=np.flatnonzero(W[:,i]>0)
            if len(use):
                self.blocks.append((n,use,np.column_stack((P[use]-rest[n][0],np.ones(len(use))))*W[use,i,None]))
    def points(self,f):
        points=np.zeros_like(self.P)
        for n,idx,p in self.blocks: points[idx]+=p@np.column_stack((f.rot(n),f.pos(n))).T
        return points
def angles(R):
    return v(degrees(atan2(R[0,1],R[1,1])),degrees(math.asin(np.clip(-R[2,1],-1,1))),degrees(atan2(-R[2,0],R[2,2])))
base=ClipFile('refs/sw-body.glb')
hero=ClipFile('refs/hero.glb')
body,sword=base.meshes()
weapons=['','great-','axe-','maul-','pole-']
dirs={'jogL':-X,'jogR':X,'jog-back':-Y}
names=[k+d for k in weapons for d in dirs]
output='out/sw-moves-sidejog.glb'
