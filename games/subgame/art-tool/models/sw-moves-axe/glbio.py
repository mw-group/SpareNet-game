import sys,json,struct,os,io
sys.path.insert(0,'refs')
from rig import *
C=np.array([[-1.,0,0],[0,0,1],[0,1,0]])
def clothbones():
    for n,p,start,end in [
        ('cape1','chest',(0,-.13,1.42),(0,-.16,1.05)),
        ('cape2','cape1',(0,-.16,1.05),(0,-.18,.62)),
        ('skirtF','hips',(0,.11,.98),(0,.13,.55)),
        ('skirtB','hips',(0,-.12,.98),(0,-.15,.55))]:
        bone(n,p,v(*start),v(*end),-Y)
clothbones()
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def quat(r):
    i=np.argmax([*np.diag(r),np.trace(r)])
    d=np.array([r[2,1]-r[1,2],r[0,2]-r[2,0],r[1,0]-r[0,1]])
    if i==3:return unit(np.r_[d,1+np.trace(r)])
    q=np.r_[r[i]+r[:,i],d[i]];q[i]+=1-np.trace(r)
    return unit(q)
def slerp(a,b,u):
    d=a@b
    if d<0:b=-b;d=-d
    if d>.9995:return unit(mix(a,b,u))
    ang=acos(d)
    return (a*sin((1-u)*ang)+b*sin(u*ang))/sin(ang)
class Glb:
    def __init__(self,path):
        if '/' not in path:path='refs/sw-'+path+'.glb'
        with open(path,'rb') as f:
            f.seek(12);size=struct.unpack('<I4x',f.read(8))[0]
            g=self.g=json.loads(f.read(size));f.read(8);self.buf=f.read()
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        sk=g['skins'][0];self.joints=sk['joints']
        self.bind={self.nodes[j]['name']:m for j,m in zip(self.joints,self.arr(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1))}
        self.R={n:C@m[:3,:3].T for n,m in self.bind.items()}
        # Accumulate the unscaled rest bases. The inverse binds are float32
        # and can include small scale terms, especially on the free cape joints.
        for k,(parent,*_) in bones.items():
            if k in self.R:
                self.R[k]=(self.R[parent] if parent else C)@orient(self.nodes[self.ids[k]].get('rotation',(0,0,0,1)))
        self.clips={}
        for an in g['animations']:
            data={}
            for ch in an['channels']:
                s=an['samplers'][ch['sampler']];dest=ch['target']
                data[self.nodes[dest['node']]['name'],dest['path']]=self.arr(s['output'])
            ts=np.round(self.arr(s['input']).ravel(),6)
            self.clips[an['name']]=(ts,data)
        self.meshes=[]
        for m in g['meshes']:
            p=m['primitives'][0];attrs=p['attributes']
            M=self.arr(attrs['POSITION'])@C
            J=self.arr(attrs['JOINTS_0']).astype(int)
            W=self.arr(attrs['WEIGHTS_0'])
            weights=np.zeros((len(M),len(bones)))
            for k,j in enumerate(self.joints):
                n=self.nodes[j]['name']
                weights[:,list(bones).index(n)]=(W*(J==k)).sum(1)
            F=self.arr(p['indices']).astype('i').reshape(-1,3)
            U=self.arr(attrs['TEXCOORD_0'])
            self.meshes.append((M,weights,F,U))
        self.tex=self.view(g['images'][0]['bufferView'])
    def view(self,i):
        b=self.g['bufferViews'][i];a=b.get('byteOffset',0)
        return self.buf[a:a+b['byteLength']]
    def arr(self,i):
        a=self.g['accessors'][i]
        return np.frombuffer(self.view(a['bufferView']),offset=a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]).reshape(a['count'],-1).astype(float)
    def pose(self,n,t):
        ts,data=self.clips[n];j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
        u=sat((t-ts[j])/(ts[j+1]-ts[j]))
        f=Frame()
        for b,(par,h,_) in bones.items():
            if b not in self.bind:continue
            node=self.nodes[self.ids[b]]
            def get(path,default):
                if (b,path) not in data:return node.get(path,default)
                a,c=data[b,path][j:j+2]
                return slerp(a,c,u) if path=='rotation' else mix(a,c,u)
            B=f.rot(par)@self.R[par] if par else C
            pos=(f.pos(par) if par else O)+B@get('translation',O)
            f.d[b]=(pos,B@orient(get('rotation',(0,0,0,1)))@self.R[b].T)
        return f
def points(mesh,f):
    M,W,F,U=mesh
    pal=np.array([np.column_stack((f.rot(n),f.pos(n)-f.rot(n)@rest[n][0])) if n in f.d else np.zeros((3,4)) for n in bones])
    T=(W@pal.reshape(len(pal),12)).reshape(-1,3,4)
    return (T[:,:,:3]@M[:,:,None])[:,:,0]+T[:,:,3]
