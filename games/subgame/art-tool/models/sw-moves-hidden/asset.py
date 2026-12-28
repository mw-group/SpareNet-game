"""Read the actual animation sampler curves, including off-frame hits (refs/validate.py convention)."""
import os,sys,json,struct
sys.path.insert(0,os.path.abspath("refs"))
from rig import *
C=np.array([[-1,0,0],[0,0,1],[0,1,0]])
for n,p,a,b in [('cape1','chest',(0,-.13,1.42),(0,-.16,1.05)),('cape2','cape1',(0,-.16,1.05),(0,-.18,.62)),('skirtF','hips',(0,.11,.98),(0,.13,.55)),('skirtB','hips',(0,-.12,.98),(0,-.15,.55))]:
    bone(n,p,v(*a),v(*b))
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def transform(r,t):
    a=np.eye(4); a[:3,:3]=orient(r); a[:3,3]=t;return a
def read(path):
    s=open(path,'rb').read()
    e=20+struct.unpack_from('<I',s,12)[0]
    return json.loads(s[20:e]),s[e+8:]
def basis(f,k='R'):
    return f.rot('grip'+k)@rest['grip'+k][1]
def tip(f):return f.pos('gripR')+1.54*basis(f)[:,0]
def az(d):return degrees(atan2(d[0],d[1]))
def el(d):return degrees(atan2(d[2],norm(d[:2])))
def rel(f,n):
    p=bones[n][0]
    return f.rot(p).T@f.rot(n) if p else f.rot(n)
def bend(f,joint,distal):
    a=f.rot(joint)@rest[joint][1]
    b=f.rot(distal)@rest[distal][1][:,0]
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))
class File:
    def arr(self,i):
        a=self.g['accessors'][i];b=self.g['bufferViews'][a['bufferView']]
        return np.frombuffer(self.bin,offset=b.get('byteOffset',0)+a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]).reshape(a['count'],-1).astype(float)
    def __init__(self,path='refs/sw-moves-great.glb'):
        self.g,self.bin=read(path)
        g=self.g; skin=g['skins'][0];self.joints=skin['joints']
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        self.bind=dict(zip(self.joints,self.arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
        self.names=[self.nodes[i]['name'] for i in self.joints]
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
            self.meshes.append(dict(P=P,W=weights,U=U,F=F))
        im=g['bufferViews'][g['images'][0]['bufferView']]
        self.tex=self.bin[im['byteOffset']:im['byteOffset']+im['byteLength']]
        self.clips={}
        for a in g['animations']:
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                ts=self.arr(s['input']).ravel()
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
                    theta=acos(d)
                    return (a*sin((1-q)*theta)+b*sin(q*theta))/sin(theta)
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
    def skin(self,f,i=0):
        m=self.meshes[i]
        mat=(m['W']@f.palette(self.names).reshape(-1,12)).reshape(-1,3,4)
        return np.einsum('ijk,ik->ij',mat[:,:,:3],m['P'])+mat[:,:,3]
if __name__=='__main__':
    gl=File()
    np.set_printoptions(suppress=True,precision=4)
    f=gl.pose('great-ready',0)
    for n in bones:
        print(n,f.pos(n), 'yaw/pitch %.2f %.2f'% (az(f.rot(n)@Y),-el(f.rot(n)@Y)), 'turn %.2f'%angle(rel(f,n)), 'dir', f.rot(n)@rest[n][1][:,0])
    print(basis(f),basis(f,'L'),tip(f))
    for a in ['great-light1','great-light2','great-light3','great-heavy','great-run-hit']:
        print(a)
        for t in np.arange(0,gl.clips[a][0][-1],.1):
            f=gl.pose(a,t)
            print('%.2f'%t,*[round(az(f.rot(n)@Y)) for n in ['hips','chest','head']],f.pos('gripR').round(2),int(az(basis(f)[:,0])),int(el(basis(f)[:,0])),tip(f).round(2), round(norm(f.pos('gripR')-f.pos('gripL')),3))
