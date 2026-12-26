"""Read the supplied skin and sample it in the rig's x-right, y-forward coordinates."""
import os,sys,json,struct
sys.path.insert(0,os.path.abspath('refs'))
from moves import *
C=np.array([[-1,0,0],[0,0,1],[0,1,0]])
cloth=[
('cape1','chest',(0,-.13,1.42),(0,-.16,1.05)),
('cape2','cape1',(0,-.16,1.05),(0,-.18,.62)),
('skirtF','hips',(0,.11,.98),(0,.13,.55)),
('skirtB','hips',(0,-.12,.98),(0,-.15,.55))]
for n,par,a,b in cloth:bone(n,par,v(*a),v(*b))
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def direction(f,k='R'):
    return f.rot('grip'+k)@rest['grip'+k][1][:,0]
def hand(f,k='R'):return f.rot('hand'+k)@rest['hand'+k][1][:,0]
def read(path):
    b=open(path,'rb').read();n=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+n]),b[28+n:]
class Asset:
    def arr(self,i):
        a=self.g['accessors'][i];b=self.g['bufferViews'][a['bufferView']]
        return np.frombuffer(self.bin,offset=b.get('byteOffset',0)+a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]).reshape(a['count'],-1).astype(float)
    def __init__(self,path):
        g,self.bin=read(path);self.g=g
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        self.meshes=[]
        for m in g['meshes']:
            p=m['primitives'][0];attrs=p['attributes']
            P=self.arr(attrs['POSITION'])
            F=self.arr(p['indices']).astype(int).reshape(-1,3)
            U=self.arr(attrs['TEXCOORD_0'])
            mesh=dict(P=P,U=U,F=F)
            if 'JOINTS_0' in attrs:
                J=self.arr(attrs['JOINTS_0']).astype(int); W=self.arr(attrs['WEIGHTS_0'])
                sk=g['skins'][0];self.joints=sk['joints']
                self.bind=dict(zip(self.joints,self.arr(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
                weights=np.zeros((len(P),len(bones)))
                for k,j in enumerate(self.joints):
                    n=self.nodes[j]['name']
                    weights[:,list(bones).index(n)]=(W*(J==k)).sum(1)
                mesh.update(W=weights,P=P@C)
            self.meshes.append(mesh)
        b=g['bufferViews'][g['images'][0]['bufferView']]
        self.jpg=self.bin[b['byteOffset']:b['byteOffset']+b['byteLength']]
        self.clips={}
        for a in g.get('animations',[]):
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                ts=np.round(self.arr(s['input']).ravel(),7)
                data[dest['node'],dest['path']]=self.arr(s['output'])
            self.clips[a['name']]=(ts,data)
    def pose(self,n,t):
        ts,data=self.clips[n]
        j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
        q=sat((t-ts[j])/(ts[j+1]-ts[j]))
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
            T=np.eye(4);T[:3,:3]=orient(get(i,'rotation',[0,0,0,1]));T[:3,3]=get(i,'translation',[0,0,0])
            T=M@T
            name=self.nodes[i]['name']
            if name in bones:
                A=T@self.bind[i]
                f.d[name]=(C@T[:3,3],C@A[:3,:3]@C)
            for k in self.nodes[i].get('children',[]):walk(k,T)
        walk(self.ids['sw-human'],np.eye(4))
        for n,*_ in cloth:
            if n not in f.d:f.attached(n)
        return f
def skin(mesh,f):
    A=(mesh['W']@f.palette(bones).reshape(len(bones),12)).reshape(-1,3,4)
    return np.einsum('ijk,ik->ij',A[:,:,:3],mesh['P'])+A[:,:,3]
def mount(mesh,f):
    d=direction(f);up=f.rot('gripR')@rest['gripR'][1][:,1]
    # The grip roll supplies the GLB +Z axis
    return mesh['P']@np.array([np.cross(d,up),d,up])+f.pos('gripR')
if __name__=='__main__':
    np.set_printoptions(precision=4,suppress=True)
    for src,n in [('body','ready'),('moves-great','great-ready')]:
        a=Asset('refs/sw-'+src+'.glb');f=a.pose(n,0)
        print(src,len(a.jpg),[k for k in a.clips])
        for k in bones:
            p,R=f.d[k];print(k,p,'forward',R@Y,'up',R@Z)
        print('grips',direction(f),direction(f,'L'),hand(f),hand(f,'L'),f.pos('gripL')-f.pos('gripR')+.24*direction(f))
        if src=='body':
            b=ready(0)
            print([(k,round(norm(f.pos(k)-b.pos(k)),5),round(angle(f.rot(k).T@b.rot(k)),3)) for k in b.d])
