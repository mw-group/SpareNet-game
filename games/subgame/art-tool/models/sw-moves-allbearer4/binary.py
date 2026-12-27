"""Read and play the shipping GLB in Blender coordinates. No importer conversions."""
import os,sys,struct,json
import numpy as np
sys.path.insert(0,os.path.abspath('refs'))
from motion import Pose,bones,rx,rz
from types import SimpleNamespace
source='refs/sw-allbearer.glb'
older='refs/allbearer.glb'
dest='out/sw-moves-allbearer4.glb'
conversion=np.eye(4)
conversion[:3,:3]=rx(90)
def rotation(q):
    x,y,z,w=np.moveaxis(q/np.linalg.norm(q,axis=-1,keepdims=True),-1,0)
    return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],axis=-1).reshape(*q.shape[:-1],3,3)
class GLB:
    def __init__(self,path):
        raw=open(path,'rb').read()
        n=struct.unpack_from('<I',raw,12)[0]
        self.g=g=json.loads(raw[20:20+n])
        self.buf=raw[28+n:]
        self.nodes=g['nodes']
        self.ids=g['skins'][0]['joints']
        self.names=[self.nodes[i]['name'] for i in self.ids]
        self.bind=self.acc(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
        self.anim={a['name']:a for a in g['animations']}
    def view(self,i):
        d=self.g['bufferViews'][i];j=d.get('byteOffset',0)
        return self.buf[j:j+d['byteLength']]
    def acc(self,i):
        a=self.g['accessors'][i];n=a['count']
        size={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        return np.frombuffer(self.view(a['bufferView']),{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=n*size,offset=a.get('byteOffset',0)).reshape(n,size)
    def mesh(self,k):
        data=self.g['meshes'][k];d=data['primitives'][0];attr=d['attributes']
        p,uv,j,w=[self.acc(attr[key]) for key in ('POSITION','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]
        f=self.acc(d['indices']).reshape(-1,3).astype(int)
        m=SimpleNamespace(name=data['name'],V=p@rx(90).T,F=f,UV=uv[f].astype(float)*1024,skinids=j.astype(int),weights=w.astype(float))
        m.skinids=np.array([list(bones).index(n) for n in self.names])[j]
        m.W=np.zeros((len(p),len(self.names)))
        for i in range(4):np.add.at(m.W,(np.arange(len(p)),j[:,i]),w[:,i])
        return m
    def tracks(self,name):
        a=self.anim[name]
        for ch in a['channels']:
            t=ch['target'];s=a['samplers'][ch['sampler']]
            assert s.get('interpolation','LINEAR')=='LINEAR'
            yield t['node'],t['path'],self.acc(s['input']).ravel().astype(float)*30,self.acc(s['output']).astype(float)
    def poses(self,name,frames):
        t=np.array(frames)
        def init(k,default):return np.tile(np.array([n.get(k,default) for n in self.nodes],float),(len(t),1,1))
        rot=init('rotation',[0,0,0,1]);tr=init('translation',[0,0,0]);scale=init('scale',[1,1,1])
        for i,key,times,values in self.tracks(name):
            b=np.clip(np.searchsorted(times,t),1,len(times)-1);a=b-1
            k=np.clip((t-times[a])/(times[b]-times[a]),0,1)[:,None]
            l,r=values[a],values[b]
            if key=='rotation':
                dot=np.sum(l*r,axis=1,keepdims=True)
                angle=np.arccos(np.clip(abs(dot),0,1-1e-14))
                rot[:,i]=(l*np.sin((1-k)*angle)+np.where(dot<0,-r,r)*np.sin(k*angle))/np.sin(angle)
            else:(tr if key=='translation' else scale)[:,i]=l*(1-k)+r*k
        m=np.tile(np.eye(4),(len(t),len(self.nodes),1,1));m[:,:,:3,:3]=rotation(rot)*scale[:,:,None,:];m[:,:,:3,3]=tr
        def visit(i):
            for j in self.nodes[i].get('children',[]):m[:,j]=m[:,i]@m[:,j];visit(j)
        for i in self.g['scenes'][0]['nodes']:visit(i)
        a=conversion@m[:,self.ids]@self.bind@conversion.T
        pts=np.stack([b[1] for b in [bones[n] for n in self.names]])
        h=np.einsum('tnij,nj->tni',a[:,:,:3,:3],pts)+a[:,:,:3,3]
        res=[]
        for H,M in zip(h,a):
            p=Pose();p.d={n:(x,R[:3,:3]) for n,x,R in zip(self.names,H,M)}
            res.append(p)
        return res
