"""Bind, sample, and skin the accepted binary in Blender coordinates."""
import os,sys,json,struct
sys.path.append(os.path.abspath('refs'))
from control import *
def load(file):
    b=open(file,'rb').read()
    j=int.from_bytes(b[12:16],'little')
    return json.loads(b[20:20+j]),b[28+j:]
ref,data=load('refs/sw-shutin.glb')
def access(i,g=ref,b=data):
    a=g['accessors'][i];h=g['bufferViews'][a['bufferView']]
    n=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]
    return np.frombuffer(b,dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],count=n*a['count'],offset=h.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
C=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
ids={ref['nodes'][j]['name']:j for j in ref['skins'][0]['joints']}
names=list(ids)
inv=access(6).reshape(-1,4,4).transpose(0,2,1).astype(float)
bind=np.linalg.inv(inv)
def rot(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*x*y-2*z*w,2*x*z+2*y*w],[2*x*y+2*z*w,1-2*(x*x+z*z),2*y*z-2*x*w],[2*x*z-2*y*w,2*y*z+2*x*w,1-2*(x*x+y*y)]])
def channels(clip,t,g=ref,b=data):
    props={}
    for ch in clip['channels']:
        tag=ch['target'];k=tag['path']
        sa=clip['samplers'][ch['sampler']]
        ts=access(sa['input'],g,b)[:,0]
        i=min(len(ts)-1,max(1,ts.searchsorted(t/30)))
        u=max(0,min(1,(t/30.-float(ts[i-1]))/(float(ts[i])-float(ts[i-1]))))
        l,r=access(sa['output'],g,b)[i-1:i+1].astype(float)
        if k=='rotation':
            if l@r<0:r=-r
            if l@r<.9995:
                theta=np.arccos(l@r)
                value=(sin(theta*(1-u))*l+sin(theta*u)*r)/sin(theta)
            else:value=mix(l,r,u)
        else:value=mix(l,r,u)
        props.setdefault(tag['node'],{})[k]=value
    return props
def decode(props):
    G={None:np.eye(4)}
    f=Pose()
    for j,n in enumerate(names):
        node=ids[n]
        c={**ref['nodes'][node],**props.get(node,{})}
        M=np.eye(4)
        M[:3,:3]=rot(np.array(c.get('rotation',(0,0,0,1))))@np.diag(c.get('scale',(1,1,1)))
        M[:3,3]=c.get('translation',O)
        G[n]=G[bones[n][0]]@M
        T=G[n]@inv[j]
        A=C@T[:3,:3]@C.T
        f.d[n]=A@rest[n][0]+C@T[:3,3],A
    return f
def original(n):
    return channels(next(a for a in ref['animations'] if a['name']==n),0)
class Mesh:
    def __init__(self,mesh):
        self.name=mesh['name']
        prim=mesh['primitives'][0]
        a={k:access(i) for k,i in prim['attributes'].items()}
        self.V=a['POSITION']@C.T
        self.uv=a['TEXCOORD_0']
        self.F=access(prim['indices']).reshape(-1,3).astype(int)
        self.J=a['JOINTS_0']
        self.W=a['WEIGHTS_0']
        self.main=self.J[np.arange(len(self.V)),self.W.argmax(1)]
        self.batches=[]
        for j,n in enumerate(names):
            i,k=np.nonzero((self.J==j)&(self.W>0))
            if len(i):
                self.batches.append((n,i,self.W[i,k,None],self.V[i]-rest[n][0]))
    def skin(self,f):
        q=np.zeros_like(self.V)
        for n,idx,w,x in self.batches:
            a,M=f.d[n]
            q[idx]+=w*(x@M.T+a)
        return q
meshes=[Mesh(m) for m in ref['meshes']]
if __name__=='__main__':
    for n in ['idle','wait']:
        f=decode(original(n));a=motion(n,0)
        print(n,f.d['case'],a.d['case'])
        for k in names:
            p,r=f.d[k];q,s=a.d[k]
            print(k,np.round(p,5),np.round(np.max(abs(p-q)),6),np.round(np.max(abs(r-s)),7))
    for k in S:print(armrest(k))
