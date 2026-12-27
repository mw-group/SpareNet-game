"""Read skinning and animation directly from either the accepted or baked GLB."""
from rigmath import *
from pathlib import Path
import json,struct
from types import SimpleNamespace
REF='refs/sw-striker.glb'
DEST='out/sw-side-striker.glb'
def rotations(q):
    x,y,z,w=(q/np.linalg.norm(q,axis=-1,keepdims=True)).T
    return np.stack([1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y,2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x,2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y],axis=-1).reshape(-1,3,3)
def local(tr,q):
    M=np.zeros((len(tr),4,4));M[:,3,3]=1
    M[:,:3,3]=tr;M[:,:3,:3]=rotations(q)
    return M
def decompose(M):
    return {n:(G.T@m[:3,3],G.T@m[:3,:3]@G) for n,m in zip(names,M)}
class GLB:
    def __init__(self,path=REF):
        data=Path(path).read_bytes()
        end=struct.unpack_from('<I',data,12)[0]+20
        g=self.g=json.loads(data[20:end]);self.buf=data[end+8:]
        self.ids={n['name']:i for i,n in enumerate(g['nodes'])}
        self.joints=[self.ids[n] for n in names]
        self.parents=[names.index(bones[n][0]) if i else -1 for i,n in enumerate(names)]
        for i,parent in enumerate(self.parents[1:],1): assert self.joints[i] in g['nodes'][self.joints[parent]]['children']
        self.nodes=nodes=[g['nodes'][j] for j in self.joints]
        self.restT=np.array([n.get('translation',[0]*3) for n in nodes])
        self.restQ=np.array([n.get('rotation',[0,0,0,1]) for n in nodes])
        self.scale=np.array([n.get('scale',[1]*3) for n in nodes])
        self.rest=self.world(self.restT,self.restQ,False)
        skin=g['skins'][0]
        order=[self.joints.index(j) for j in skin['joints']]
        self.bind=self.access(skin['inverseBindMatrices']).astype(float).reshape(-1,4,4).transpose(0,2,1)[np.argsort(order)]
        self.meshes=[]
        for mesh in g['meshes']:
            pr=mesh['primitives'][0];at={k:self.access(j) for k,j in pr['attributes'].items()}
            P=at['POSITION'].astype(float);F=self.access(pr['indices']).reshape(-1,3).astype(int)
            W=np.zeros((len(P),len(names)))
            np.add.at(W,(np.arange(len(P))[:,None],np.array(order)[at['JOINTS_0']]),at['WEIGHTS_0'])
            U,i,inv=np.unique(P,axis=0,return_index=True,return_inverse=True)
            wn=W[i]
            assert np.max(abs(W-wn[inv.ravel()]))<1.e-6
            self.meshes.append(SimpleNamespace(name=mesh['name'],P=U,F=inv.ravel()[F],W=wn,UV=at['TEXCOORD_0'][F]))
        self.tracks={}
        for anim in g['animations']:
            D={}
            for c in anim['channels']:
                sm=anim['samplers'][c['sampler']];target=c['target']
                assert sm['interpolation']=='LINEAR'
                ts=self.access(sm['input'])[:,0].astype(float)*30
                D[g['nodes'][target['node']]['name'],target['path']]=self.access(sm['output']).astype(float)
            assert len(D)==len(names)*2
            self.tracks[anim['name']]=(ts,*[np.stack([D[n,key] for n in names],axis=1) for key in ('translation','rotation')])
    def chunk(self,i):
        r=self.g['bufferViews'][i];pos=r.get('byteOffset',0)
        return self.buf[pos:pos+r['byteLength']]
    def access(self,i):
        a=self.g['accessors'][i];return np.frombuffer(self.chunk(a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]).reshape(a['count'],-1)
    def world(self,tr,q,scale=True):
        M=local(tr,q)
        if scale:M[:,:3,:3]*=self.scale[:,None,:]
        for i,j in enumerate(self.parents[1:],1):M[i]=M[j]@M[i]
        return M
    def channels(self,name,t):
        ts,trs,qs=self.tracks[name];i=min(len(ts)-2,max(0,np.searchsorted(ts,t)-1))
        u=np.clip((t-ts[i])/(ts[i+1]-ts[i]),0,1)
        a,b=qs[i:i+2];c=np.arccos(np.clip((a*b).sum(1,keepdims=True),-.999999999999,.999999999999))
        q=(a*np.sin(c*(1-u))+b*np.sin(c*u))/np.sin(c)
        return mix(trs[i],trs[i+1],u),q
    def sample(self,name,t):return self.world(*self.channels(name,t))
    def points(self,M):
        pal=(M@self.bind)[:,:3].reshape(-1,12)
        return [np.einsum('ijk,ik->ij',(m.W@pal).reshape(-1,3,4),np.c_[m.P,np.ones(len(m.P))]) for m in self.meshes]
