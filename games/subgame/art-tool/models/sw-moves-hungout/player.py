"""Independent sampler and skin evaluator for the exported binary. All world coordinates here are in Blender metres."""
import json,struct,os,sys
import numpy as np
sys.path.insert(0,os.path.abspath('refs'))
import rig
from rig import bones, I
C=np.array([[1.,0,0],[0,0,1],[0,-1,0]])
source='refs/sw-hungout.glb'
output='out/sw-moves-hungout.glb'
def mat(q):
    x,y,z,w=np.moveaxis(q/np.linalg.norm(q,axis=-1,keepdims=True),-1,0)
    return np.moveaxis(np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
          [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
          [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]),[0,1],[-2,-1])
class File:
    def __init__(self,path=source):
        b=open(path,'rb').read()
        magic,v,l,n=struct.unpack_from('<4sIII',b)
        assert (magic,v,l)==(b'glTF',2,len(b))
        g=self.g=json.loads(b[20:20+n])
        self.data=b[28+n:]
        self.ids={n['name']:i for i,n in enumerate(g['nodes'])}
        self.nodes={n['name']:n for n in g['nodes']}
        self.actions={a['name']:a for a in g['animations']}
        self.bind={}
        for name,(p,*_) in bones.items():
            self.bind[name]= (self.bind[p] if p else C.T)@mat(np.array(self.nodes[name].get('rotation',[0.,0,0,1])))
        pr=g['meshes'][0]['primitives'][0]
        A={k:self.read(i) for k,i in pr['attributes'].items()}
        self.P=A['POSITION']@C
        self.F=self.read(pr['indices']).reshape(-1,3).astype(int)
        self.uv=A['TEXCOORD_0'][self.F]*512
        skin=g['skins'][0]
        self.joints=[g['nodes'][i]['name'] for i in skin['joints']]
        self.W=np.zeros((len(self.P),len(self.joints)))
        np.add.at(self.W,(np.arange(len(self.P))[:,None],A['JOINTS_0']),A['WEIGHTS_0'])
        self.inv=self.read(skin['inverseBindMatrices']).astype(float).reshape(-1,4,4).transpose(0,2,1)
        self.jpg=self.view(g['images'][0]['bufferView'])
        _,self.weld,self.index=np.unique(self.P,axis=0,return_index=True,return_inverse=True)
        self.faces=self.index[self.F]
    def view(self,i):
        v=self.g['bufferViews'][i];k=v.get('byteOffset',0)
        return self.data[k:k+v['byteLength']]
    def read(self,i):
        a=self.g['accessors'][i]
        n={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4,'MAT4':16}[a['type']]
        tp={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        return np.frombuffer(self.view(a['bufferView']),tp,offset=a.get('byteOffset',0)).reshape(-1,n)
    def channels(self,name):
        a=self.actions[name];ch={}
        times=None
        for c in a['channels']:
            s=a['samplers'][c['sampler']]
            assert s['interpolation']=='LINEAR'
            tm=self.read(s['input']).ravel().astype(float)
            if times is None:times=tm
            else:assert np.array_equal(times,tm)
            q=self.read(s['output']).astype(float)
            n=self.g['nodes'][c['target']['node']]['name']
            k=c['target']['path']
            if k=='rotation':
                assert abs(np.linalg.norm(q,axis=1)-1).max()<1e-5 and ((q[1:]*q[:-1]).sum(1)>0).all()
            ch[n,k]=q
        assert len(ch)==3*len(bones)
        return times,ch
    def sample(self,name,at=None):
        ts,ch=self.channels(name)
        if at is not None:
            t=np.interp(at,ts,np.arange(len(ts)))
            i=np.minimum(t.astype(int),len(ts)-2)
            for (n,k),v in ch.items():
                a,b=v[i],v[i+1];u=(t-i)[:,None]
                if k=='rotation':
                    th=np.arccos(np.minimum(1-1e-12,(a*b).sum(-1,keepdims=True)))
                    ch[n,k]=(np.sin((1-u)*th)*a+np.sin(u*th)*b)/np.sin(th)
                else:ch[n,k]=a+(b-a)*u
            ts=at
        G={}
        for n,(p,*_) in bones.items():
            M=np.tile(np.eye(4),(len(ts),1,1))
            M[:,:3,3]=ch[n,'translation']
            M[:,:3,:3]=mat(ch[n,'rotation'])*ch[n,'scale'][:,None]
            G[n]=G[p]@M if p else M
        pal=np.stack([G[n] for n in self.joints],1)@self.inv
        V=self.skin(pal[:,:,:3],self.P@C.T)@C
        return V,{n:m[:,:3,3]@C for n,m in G.items()},pal
    def skin(self,pal,P):
        v=np.zeros((len(pal),len(P),3))
        for j,w in enumerate(self.W.T):
            ii=np.where(w>0)[0]
            if len(ii):
                a=pal[:,j]
                v[:,ii]+=((a[:,:,:3]@P[ii].T).transpose(0,2,1)+a[:,None,:,3])*w[None,ii,None]
        return v
    def solved(self,poses):
        pal=[]
        for p in poses:
            g=[]
            for n in self.joints:
                r=p.R[n]@p.S[n]
                g.append(np.column_stack((r,p.P[n]-r@bones[n][1])))
            pal.append(g)
        return self.skin(np.array(pal),self.P)
