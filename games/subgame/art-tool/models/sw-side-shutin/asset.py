"""Read packed glTF and evaluate LINEAR interpolation in game space."""
from pathlib import Path
import json,struct,io
import numpy as np
from math import sin,acos
SRC='refs/sw-shutin.glb'
OUT='out/sw-side-shutin.glb'
CLIPS=('walk-left','walk-right','walk')
C=np.array([[1.,0,0],[0,0,1],[0,-1,0]]) # Blender to Y-up
def rotation(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*x*y-2*z*w,2*x*z+2*y*w],[2*x*y+2*z*w,1-2*(x*x+z*z),2*y*z-2*x*w],[2*x*z-2*y*w,2*y*z+2*x*w,1-2*(x*x+y*y)]])
def interp(x,y,t):
    dot=x@y
    if dot<0:dot=-dot;y=-y
    if dot>.999995:return x+(y-x)*t
    a=acos(dot)
    return (x*sin(a*(1-t))+y*sin(a*t))/sin(a)
class Asset:
    def __init__(self,path):
        b=Path(path).read_bytes()
        j=struct.unpack_from('<I',b,12)[0]
        g=self.g=json.loads(b[20:20+j]); self.buf=b[28+j:]
        self.j=g['skins'][0]['joints']
        self.names=[g['nodes'][i]['name'] for i in self.j]
        self.inv=self.access(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.clips={}
        for a in g['animations']:
            channels={}
            for ch in a['channels']:
                prop=ch['target']; samp=a['samplers'][ch['sampler']]
                assert samp['interpolation']=='LINEAR'
                t=self.access(samp['input'])[:,0]*30
                channels[(prop['node'],prop['path'])]=t,self.access(samp['output'])
            self.clips[a['name']]=channels
        self.meshes=[]
        for m in g['meshes']:
            p=m['primitives'][0]; a={n:self.access(i) for n,i in p['attributes'].items()}
            a['tri']=self.access(p['indices']).astype('i').reshape(-1,3)
            a['JOINTS_0']=a['JOINTS_0'].astype('i')
            a['name']=m['name']
            self.meshes.append(a)
        self.rest=self.globals()
    def view(self,id):
        r=self.g['bufferViews'][id];i=r.get('byteOffset',0)
        return self.buf[i:i+r['byteLength']]
    def access(self,id):
        a=self.g['accessors'][id]
        k=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]
        dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        return np.frombuffer(self.view(a['bufferView']),dtype=dtype,offset=a.get('byteOffset',0),count=a['count']*k).reshape(-1,k).astype(float)
    def channels(self,name=None,t=0):
        channels=self.clips.get(name,{})
        values={}
        for (i,key),(times,s) in channels.items():
            hi=max(1,min(times.searchsorted(t),len(times)-1))
            f=np.clip((t-times[hi-1])/(times[hi]-times[hi-1]),0,1)
            x,y=s[hi-1:hi+1]
            values.setdefault(i,{})[key]=interp(x,y,f) if key=='rotation' else x+(y-x)*f
        return values
    def globals(self,name=None,t=0,values=None):
        if values is None:values=self.channels(name,t)
        res={}
        def visit(i,parent):
            node={**self.g['nodes'][i],**values.get(i,{})}
            mat=np.eye(4);mat[:3,:3]=rotation(node.get('rotation',[0,0,0,1]))*node.get('scale',[1]*3)
            mat[:3,3]=node.get('translation',[0]*3)
            res[i]=parent@mat
            for j in node.get('children',[]):visit(j,res[i])
        for i in self.g['scenes'][0]['nodes']:visit(i,np.eye(4))
        return np.stack([res[i] for i in self.j])
    def skin(self,M):
        T=M@self.inv
        ret=[]
        for m in self.meshes:
            mat=np.einsum('ij,ijkl->ikl',m['WEIGHTS_0'],T[m['JOINTS_0']])
            xyz=np.einsum('ijk,ik->ij',mat[:,:3,:3],m['POSITION'])+mat[:,:3,3]
            ret.append(xyz@C)
        return ret
    def sample(self,name,t):
        return self.skin(self.globals(name,t))
