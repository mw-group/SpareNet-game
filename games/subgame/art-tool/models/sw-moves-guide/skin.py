"""glTF skin in Blender's coordinate frame. Preserve the original bind and resource views."""
import os,sys,json,struct
import numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'refs'))
from rig import *
C=np.array([X,Z,-Y])
def read(path):
    data=open(path,'rb').read()
    n=struct.unpack_from('<I',data,12)[0]
    assert struct.unpack_from('<4sII',data)==(b'glTF',2,len(data))
    return json.loads(data[20:20+n]),bytearray(data[28+n:])
def write(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':'),allow_nan=False).encode()
    s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def matq(q):
    x,y,z,w=np.asarray(q).T
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],
                     [2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],
                     [2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]]).T.swapaxes(-1,-2)
class Skin:
    def __init__(self,path):
        self.g,self.b=read(path)
        g=self.g
        sk=g['skins'][0]
        self.names=[g['nodes'][i]['name'] for i in sk['joints']]
        self.ids=dict(zip(self.names,sk['joints']))
        self.ibm=self.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
        self.bind=np.linalg.inv(self.ibm)
        self.frames={n:C.T@self.bind[i,:3,:3] for i,n in enumerate(self.names)}
        self.tris=[];self.p=[];self.j=[];self.w=[];self.uv=[];self.parts=[]
        for m in g['meshes']:
            for prim in m['primitives']:
                f=self.acc(prim['indices']).reshape(-1,3).astype(int)
                ats=prim['attributes']
                p,uv,j,w=[self.acc(ats[k]) for k in ('POSITION','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]
                mat=g['materials'][prim['material']]
                tex=g['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
                self.tris.append(f+len(self.p))
                self.parts.append((m['name'],tex,self.tris[-1]))
                self.p.extend(p@C*1000)
                self.uv.extend(uv);self.j.extend(j);self.w.extend(w)
        self.f=np.vstack(self.tris);self.p=np.array(self.p)
        self.uv=np.array(self.uv);self.j=np.array(self.j);self.w=np.array(self.w,float)
        self.w/=self.w.sum(1,keepdims=True)
        self.labels=np.array(self.names)[self.j[np.arange(len(self.j)),self.w.argmax(1)]]
        self.hom=np.column_stack([self.p,np.ones(len(self.p))])
        self.clips={a['name']:a for a in g['animations']}
    def view(self,i):
        b=self.g['bufferViews'][i];o=b.get('byteOffset',0)
        return memoryview(self.b)[o:o+b['byteLength']]
    def acc(self,i):
        a=self.g['accessors'][i]
        return np.frombuffer(self.view(a['bufferView']),{5126:'<f',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    def skin(self,pose):
        D=np.array([np.column_stack((pose.d[n][1],pose.delta(n))) for n in self.names])
        return self.deform(D)
    def deform(self,D):
        return np.einsum('ni,nijk,nk->nj',self.w,D[self.j],self.hom)
    def solve(self,name):
        a=self.clips[name]
        vals={}
        for c in a['channels']:
            t=c['target'];s=a['samplers'][c['sampler']]
            vals[self.g['nodes'][t['node']]['name'],t['path']]=self.acc(s['output']).astype(float)
        count=max(map(len,vals.values()))
        mats={};D=[]
        for n in self.names:
            parent=bones[n][0]
            T=np.zeros((count,4,4));T[:,3,3]=1.
            T[:,:3,:3]=matq(vals[n,'rotation'])
            T[:,:3,3]=vals[n,'translation']
            mats[n]=mats[parent]@T if parent else T
            D.append(mats[n]@self.ibm[len(D)])
        D=np.stack(D,axis=1)
        D[:,:,:3,:3]=C.T@D[:,:,:3,:3]@C
        D[:,:,:3,3]=(D[:,:,:3,3]@C)*1000
        return D[:,:,:3]
    def to_pose(self,D):
        p=Pose()
        for n,d in zip(self.names,D):
            R=d[:,:3];p.d[n]=R@bones[n][1]+d[:,3],R
        return p
    def clear(self):
        g=self.g
        count=min(s['input'] for a in g['animations'] for s in a['samplers'])
        limit=g['accessors'][count]['bufferView']
        self.b=self.b[:g['bufferViews'][limit]['byteOffset']]
        g['bufferViews']=g['bufferViews'][:limit]
        g['accessors']=g['accessors'][:count]
        g['animations']=[]
    def append(self,data,idx=None):
        b=self.b;b.extend(b'\0'*(-len(b)%4))
        views=self.g['bufferViews']
        if idx is None:idx=len(views);views.append({})
        views[idx].update(buffer=0,byteOffset=len(b),byteLength=len(data))
        b.extend(data)
        return idx
    def add(self,values,kind):
        values=np.array(values,'<f')
        a=dict(type=kind,componentType=5126,bufferView=self.append(values.tobytes()),count=len(values))
        if kind=='SCALAR':a.update(min=[0],max=[float(values[-1])])
        self.g['accessors'].append(a)
        return len(self.g['accessors'])-1
    def save(self,path):write(self.g,self.b,path)
