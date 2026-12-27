import sys,os,struct,json
sys.path.insert(0,os.path.abspath("refs"))
from rig import *
from moves import torso
for n,p,a,b in [
 ('cape1','chest',(0,-.13,1.42),(0,-.16,1.05)),
 ('cape2','cape1',(0,-.16,1.05),(0,-.18,.62)),
 ('skirtF','hips',(0,.11,.98),(0,.13,.55)),
 ('skirtB','hips',(0,-.12,.98),(0,-.15,.55))]:
    bone(n,p,v(*a),v(*b))
def read(path):
    with open(path,'rb') as f:
        size=struct.unpack('<5I',f.read(20))[3]
        g=json.loads(f.read(size)); f.read(8)
        return g,f.read()
# Reader, skin and bend conventions from refs/validate.py
C=np.array([[-1,0,0],[0,0,1],[0,1,0]])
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
        g,self.bin=read(path);self.g=g
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        v=g['bufferViews'][g['images'][0]['bufferView']]
        self.jpg=self.bin[v['byteOffset']:v['byteOffset']+v['byteLength']]
        self.meshes=[]
        if 'skins' in g:
            skin=g['skins'][0];self.joints=skin['joints']
            self.bind=dict(zip(self.joints,self.arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
        for m in g['meshes']:
            p=m['primitives'][0];attrs=p['attributes']
            P=self.arr(attrs['POSITION'])
            U=self.arr(attrs['TEXCOORD_0'])
            F=self.arr(p['indices']).astype(int).reshape(-1,3)
            W=None
            if 'skins' in g:
                P=P@C
                J=self.arr(attrs['JOINTS_0']).astype(int)
                weights=self.arr(attrs['WEIGHTS_0'])
                W=np.zeros((len(P),len(bones)))
                for k,j in enumerate(self.joints):
                    n=self.nodes[j]['name']
                    W[:,list(bones).index(n)]=(weights*(J==k)).sum(1)
            self.meshes.append(dict(P=P,W=W,U=U,F=F))
        self.clips={}
        for a in g.get('animations',[]):
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                ts=np.round(self.arr(s['input']).ravel()*30,5)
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
                    angle=acos(d)
                    return (a*sin((1-q)*angle)+b*sin(q*angle))/sin(angle)
            return mix(a,b,q)
        f=Frame()
        def walk(i,M):
            T=M@transform(get(i,'rotation',[0,0,0,1]),get(i,'translation',[0,0,0]))
            name=self.nodes[i]['name']
            if name in bones:
                A=T@self.bind[i]
                f.d[name]=(C@T[:3,3],C@A[:3,:3]@C)
            for k in self.nodes[i].get('children',[]):walk(k,T)
        walk(self.ids['sw-human'],np.eye(4))
        return f
def bend(f,joint,distal):
    a=f.rot(joint)@rest[joint][1]
    b=f.rot(distal)@rest[distal][1][:,0]
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))
def maxturn(f,g):
    return max((angle((f.rot(p).T@f.rot(n)).T@g.rot(p).T@g.rot(n)),n) for n,(p,*_) in bones.items() if p)
def positionerr(f,g):
    return max(norm(g.pos(k)-f.pos(k)) for k in bones)
body=File('refs/sw-moves-walk.glb')
guard=body.pose('guard',0)
slab=File('refs/sw-slab.glb')
man,sword=body.meshes
stone=slab.meshes[0]
def points(m,f):
    if m is stone:return m['P']@socket(f).T+f.pos('gripL')
    if 'homo' not in m:m['homo']=np.c_[m['P'],np.ones(len(m['P']))]
    M=m['W']@f.palette(bones).reshape(len(bones),12)
    return np.einsum('ijk,ik->ij',M.reshape(-1,3,4),m['homo'])
def socket(f,n='gripL'):
    return f.rot(n)@C@body.bind[body.ids[n]][:3,:3].T
