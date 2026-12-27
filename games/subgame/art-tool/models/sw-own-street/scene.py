"""Shared skinning and glTF reader, in the control rig's right / forward / up coordinates."""
import os,sys,struct,json,io
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.abspath("refs"))
from moves import *
C=np.array([[-1,0,0],[0,0,1],[0,1,0.]])
CLOTH=('cape1','cape2','skirtF','skirtB')
for n,p,y,z,ty,tz in [('cape1','chest',-.13,1.42,-.16,1.05),('cape2','cape1',-.16,1.05,-.18,.62),('skirtF','hips',.11,.98,.13,.55),('skirtB','hips',-.12,.98,-.15,.55)]:
    bone(n,p,v(0,y,z),v(0,ty,tz))
IRON,SCALE='smoothing-iron-heavy','hand-scale-heavy'
DUR={IRON:1.28,SCALE:1.20}
STEP={IRON:(.26,.58,1),SCALE:(.24,.54,.5)}
HIT={IRON:(.56,.68),SCALE:(.52,.62)}
HOLD={IRON:(.30,.42),SCALE:(.34,.44)}
def travel(name,t):
    a,b,d=STEP[name]
    return sat((t-a)/(b-a))*d
def read(path):
    data=open(path,'rb').read()
    m=struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:20+m]),data[28+m:]
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def transform(r,t,s=(1,1,1)):
    a=np.eye(4); a[:3,:3]=orient(r)*s; a[:3,3]=t;return a
class File:
    def arr(self,i):
        a=self.g['accessors'][i];b=self.g['bufferViews'][a['bufferView']]
        return np.frombuffer(self.bin,offset=b.get('byteOffset',0)+a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]).reshape(a['count'],-1).astype(float)
    def __init__(self,path):
        g,self.bin=read(path);self.g=g
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        b=g['bufferViews'][g['images'][0]['bufferView']]
        self.image=self.bin[b.get('byteOffset',0):b.get('byteOffset',0)+b['byteLength']]
        self.clips={}
        if 'skins' in g:
            skin=g['skins'][0]; self.joints=[self.nodes[i]['name'] for i in skin['joints']]
            self.bind=dict(zip(self.joints,self.arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
            self.B={k:C@np.linalg.inv(M)[:3,:3] for k,M in self.bind.items()}
        self.meshes={}
        for m in g['meshes']:
            p=m['primitives'][0];attrs=p['attributes']
            P=self.arr(attrs['POSITION']);U=self.arr(attrs['TEXCOORD_0'])
            F=self.arr(p['indices']).astype(int).reshape(-1,3)
            W=None
            if 'WEIGHTS_0' in attrs:
                P=P@C
                J=self.arr(attrs['JOINTS_0']).astype(int)
                W=np.zeros((len(P),len(self.joints)))
                np.add.at(W,(np.arange(len(P))[:,None],J),self.arr(attrs['WEIGHTS_0']))
            self.meshes[m['name']]=dict(P=P,W=W,U=U,F=F)
        for a in g.get('animations',[]):
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                ts=np.round(self.arr(s['input']).ravel(),7)
                data[self.nodes[dest['node']]['name'],dest['path']]=self.arr(s['output'])
            self.clips[a['name']]=(ts,data)
    def pose(self,n=None,t=0):
        data={}
        if n:
            ts,data=self.clips[n]
            j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
            q=sat((t-ts[j])/(ts[j+1]-ts[j]))
        def get(i,path,default):
            if (i,path) not in data:return self.nodes[self.ids[i]].get(path,default)
            a,b=data[i,path][j:j+2]
            if path=='rotation':
                d=a@b
                if d<0:b=-b;d=-d
                if d<.9995:
                    angle=acos(d)
                    return (a*sin((1-q)*angle)+b*sin(q*angle))/sin(angle)
            return mix(a,b,q)
        f=Frame()
        def walk(i,M):
            node=self.nodes[i];k=node['name']
            T=M@transform(get(k,'rotation',[0,0,0,1]),get(k,'translation',[0,0,0]),node.get('scale',[1]*3))
            if k in self.bind:
                f.d[k]=(C@T[:3,3],C@(T@self.bind[k])[:3,:3]@C)
            for l in node.get('children',[]):walk(l,T)
        walk(self.ids['sw-human'],np.eye(4))
        return f
    def skin(self,f,m='body'):
        a=self.meshes[m];A=f.palette(self.joints)
        T=(a['W']@A.reshape(len(A),12)).reshape(-1,3,4)
        return np.einsum('nij,nj->ni',T[:,:,:3],a['P'])+T[:,:,3]
body=File('refs/sw-body.glb')
source=File('refs/sw-moves-sword.glb')
props={IRON:File("refs/sw-iron.glb"),SCALE:File("refs/sw-scale.glb")}
def grip(f):
    return f.rot('gripR')@body.B['gripR']
def weapon(name,t,f):
    for key,m in props[name].meshes.items():
        if name==SCALE and (key=='swung')!=(.48-1e-7<=t<=.70+1e-7): continue
        yield m['P']@grip(f).T+f.pos('gripR'),m
