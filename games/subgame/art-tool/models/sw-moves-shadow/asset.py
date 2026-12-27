"""Use the reference rig and the pose reader from the original publishing pipeline."""
import os, sys, types, struct, json
sys.path.insert(0,os.path.join(os.getcwd(),'refs'))
import moves
from rig import *
def read(path):
    data=open(path,'rb').read()
    size=struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:20+size]),data[28+size:]
# The sample/metrics packages used by the reference tools were not distributed.
sys.modules['metrics']=sys.modules['sample']=moves
sys.modules['inspectglb']=sys.modules['refs.inspectglb']=sys.modules[__name__]
import validate as check
C=check.C
def view(g,data,i):
    b=g['bufferViews'][i]; off=b.get('byteOffset',0)
    return data[off:off+b['byteLength']]
class Model(check.File):
    def __init__(self,path='refs/sw-body.glb'):
        g,self.bin=read(path); self.g=g
        self.nodes=g['nodes']; self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        s=g['skins'][0]; self.joints=s['joints']
        self.bind=dict(zip(self.joints,self.arr(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
        self.names=[self.nodes[j]['name'] for j in self.joints]
        self.jpeg=view(g,self.bin,g['images'][0]['bufferView'])
        self.meshes=[]
        for m in g['meshes']:
            p=m['primitives'][0]; a=p['attributes']
            P=np.einsum('ij,jk->ik',self.arr(a['POSITION']),C)
            J=self.arr(a['JOINTS_0']).astype(int)
            W=self.arr(a['WEIGHTS_0'])
            F=self.arr(p['indices']).astype(int).reshape(-1,3)
            U=self.arr(a['TEXCOORD_0'])
            self.meshes.append((P,J,W,F,U))
        self.clips={}
        for a in g['animations']:
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']]; dest=ch['target']
                ts=np.round(self.arr(s['input']).ravel()*30,4)
                data[dest['node'],dest['path']]=self.arr(s['output'])
            self.clips[a['name']]=(ts,data)
    def pose(self,n,t):
        f=super().pose(n,t)
        ts,data=self.clips[n]
        j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
        f.stretch={}
        for k in sides:
            name='fingers'+k;node=self.ids[name]
            if (node,'scale') in data:
                s=mix(*data[node,'scale'][j:j+2],(t-ts[j])/(ts[j+1]-ts[j]))
                b=C@self.bind[node][:3,:3].T
                f.stretch[self.joints.index(node)]=b@np.diag(s)@b.T
        return f
    def deform(self,f,i=0):
        P,J,W,F,U=self.meshes[i]
        M=f.palette(self.names)
        for j,S in getattr(f,'stretch',{}).items():
            n=self.names[j]
            A=f.rot(n)@S
            M[j]=np.column_stack((A,f.pos(n)-A@rest[n][0]))
        D=np.einsum('ij,ijkl->ikl',W,M[J])
        return np.einsum('ijk,ik->ij',D[:,:,:3],P)+D[:,:,3]
src=Model()
out='out/sw-moves-shadow.glb'
def clothbones():
    for n,p,h,t in [('cape1','chest',(0,-.13,1.42),(0,-.16,1.05)),('cape2','cape1',(0,-.16,1.05),(0,-.18,.62)),('skirtF','hips',(0,.11,.98),(0,.13,.55)),('skirtB','hips',(0,-.12,.98),(0,-.15,.55))]:
        bone(n,p,v(*h),v(*t),Y)

def dotdeg(a,b):
    return degrees(acos(np.clip(unit(a)@unit(b),-1,1)))
