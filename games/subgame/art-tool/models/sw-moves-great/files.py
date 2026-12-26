import sys,os,struct,json
sys.path.insert(0,os.path.abspath('refs'))
from rig import *
C=np.array([[-1,0,0],[0,0,1],[0,1,0]])
def orient(q):
    x,y,z,w=unit(q)
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def transform(r,t):
    a=np.eye(4);a[:3,:3]=orient(r);a[:3,3]=t;return a
def arrtype(a):
    return {5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
def read(path):
    data=open(path,'rb').read()
    l=struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:20+l]),data[l+28:]
class File:
    def arr(self,i):
        a=self.g['accessors'][i];b=self.g['bufferViews'][a['bufferView']]
        return np.frombuffer(self.bin,offset=b.get('byteOffset',0)+a.get('byteOffset',0),dtype=arrtype(a),count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]).reshape(a['count'],-1).astype(float)
    def __init__(self,path):
        self.g,self.bin=read(path)
        g=self.g
        skin=g['skins'][0];self.joints=skin['joints']
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        self.names=[self.nodes[i]['name'] for i in self.joints]
        self.bind=dict(zip(self.joints,self.arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
        self.base={n:C@self.bind[i][:3,:3].T for i,n in zip(self.joints,self.names)}
        self.meshes=[]
        for m in g['meshes']:
            p=m['primitives'][0];attrs=p['attributes']
            P=self.arr(attrs['POSITION'])@C
            J=self.arr(attrs['JOINTS_0']).astype(int)
            W=self.arr(attrs['WEIGHTS_0'])
            weights=np.zeros((len(P),len(self.joints)))
            for k,j in enumerate(self.joints):
                weights[:,k]=(W*(J==k)).sum(1)
            F=self.arr(p['indices']).astype(int).reshape(-1,3)
            U=self.arr(attrs['TEXCOORD_0'])
            self.meshes.append(dict(P=P,W=weights,U=U,F=F,names=self.names))
        view=g['bufferViews'][g['images'][0]['bufferView']]
        self.im=self.bin[view['byteOffset']:view['byteOffset']+view['byteLength']]
        self.clips={}
        for a in g['animations']:
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                ts=self.arr(s['input']).ravel()
                data[dest['node'],dest['path']]=self.arr(s['output'])
            self.clips[a['name']]=(ts,data)
        self.order=[]
        def walk(i,p):
            n=self.nodes[i];self.order.append((i,p,n['name'],np.array(n.get('rotation',[0.,0.,0.,1.])),np.array(n.get('translation',[0.,0.,0.]))))
            for j in n.get('children',[]):walk(j,i)
        walk(self.ids['root'],None)
    def pose(self,n,t):
        ts,data=self.clips[n]
        j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
        q=sat((t-ts[j])/(ts[j+1]-ts[j]))
        def get(i,path,default):
            if (i,path) not in data:return default
            a,b=data[i,path][j:j+2]
            if path=='rotation':
                d=a@b
                if d<0:b=-b;d=-d
                if d<.9995:
                    ang=acos(d)
                    return (a*sin((1-q)*ang)+b*sin(q*ang))/sin(ang)
            return mix(a,b,q)
        f=Frame();mats={None:np.eye(4)}
        for i,p,name,r,b in self.order:
            T=mats[i]=mats[p]@transform(get(i,'rotation',r),get(i,'translation',b))
            A=T@self.bind[i]
            f.d[name]=(C@T[:3,3],C@A[:3,:3]@C)
        return f
def skin(m,f):
    pal=f.palette(m['names'])
    a=(m['W']@pal.reshape(len(pal),12)).reshape(-1,3,4)
    return np.einsum('ijk,ik->ij',a[:,:,:3],m['P'])+a[:,:,3]
for n,p,a,b in [('cape1','chest',(0,-.13,1.42),(0,-.16,1.05)),('cape2','cape1',(0,-.16,1.05),(0,-.18,.62)),('skirtF','hips',(0,.11,.98),(0,.13,.55)),('skirtB','hips',(0,-.12,.98),(0,-.15,.55))]:
    bone(n,p,v(*a),v(*b))
