"""Use the accepted GLB as the skin and bind-space authority. No mesh export."""
import json, struct
import numpy as np
from rig import *

SOURCE='refs/sw-leadback.glb'
OUTPUT='out/sw-side-leadback.glb'
TO_GL=v(1,1,-1)[:,None]*np.eye(3)[[0,2,1]]
def gl_rotation(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
        [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
        [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])

class SkinFile:
    def __init__(self,path=SOURCE):
        raw=open(path,'rb').read()
        size=struct.unpack_from('<I',raw,12)[0]
        g=self.g=json.loads(raw[20:20+size])
        self.bin=bytearray(raw[28+size:])
        self.nodes=g['nodes']
        js=self.joints=g['skins'][0]['joints']
        self.id={self.nodes[j]['name']:j for j in js}
        self.names=[self.nodes[i]['name'] for i in js]
        self.index={n:i for i,n in enumerate(self.names)}
        assert set(self.id)==set(bones)
        ibm=self.arr(g['skins'][0]['inverseBindMatrices']).astype(float).reshape(-1,4,4).transpose(0,2,1)
        self.inverse=ibm
        self.basis=TO_GL.T@np.linalg.inv(ibm)[:,:3,:3]
        self.geom=[]
        for mesh in g['meshes']:
            p=mesh['primitives'][0]
            V,N,uv,j,w=[self.arr(p['attributes'][n]) for n in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]
            tris=self.arr(p['indices']).reshape(-1,3).astype(int)
            W=np.zeros((len(V),len(bones)))
            for a,b in zip(j.T,w.T): W[np.arange(len(V)),a]+=b
            self.geom.append((mesh['name'],V@TO_GL,tris,uv,W))
        self.order=[list(bones).index(n) for n in self.names]
        self.P=np.vstack([m[1] for m in self.geom])
        self.W=np.vstack([m[4] for m in self.geom])
        self.F=np.vstack([m[2]+sum(len(a[1]) for a in self.geom[:i]) for i,m in enumerate(self.geom)])
        # Merge identical UV splits for checking only.
        _,original,ind=np.unique(self.P,axis=0,return_index=True,return_inverse=True)
        self.orig=original
        self.Fw=ind.ravel()[self.F]
        self.groups=np.array(self.names)[self.W[self.F].mean(1).argmax(1)]
        self.bind=np.column_stack((self.P,np.ones(len(self.P))))
        b=g['bufferViews'][g['images'][0]['bufferView']]
        k=b['byteOffset']
        self.jpg=bytes(self.bin[k:k+b['byteLength']])
    def arr(self,k):
        a=self.g['accessors'][k];b=self.g['bufferViews'][a['bufferView']]
        dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        return np.frombuffer(self.bin,dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],
           offset=b.get('byteOffset',0)+a.get('byteOffset',0),count=dim*a['count']).reshape(-1,dim)
    def deform(self,pal):
        mats=(self.W@pal.reshape(-1,12)).reshape(-1,3,4)
        return np.einsum('ijk,ik->ij',mats,self.bind)
    def solve(self,f):
        return self.deform(f.palette()[self.order])

def clip_start(g):
    first=min(s[k] for a in g['animations'] for s in a['samplers'] for k in ('input','output'))
    view=g['accessors'][first]['bufferView']
    return first,view,g['bufferViews'][view]['byteOffset']

def bake(src):
    """Bind-space quaternion channels. Keep the constant root at its original
    orientation (its glTF quaternion represents the Blender bone axes)."""
    from sidestep import T, CLIPS, FPS, pose
    from mathutils import Matrix
    from copy import deepcopy
    from publish import pack
    g=deepcopy(src.g)
    first,view,size=clip_start(g)
    g['animations']=[]
    del g['accessors'][first:],g['bufferViews'][view:]
    binary=src.bin[:size]
    def accessor(values,kind):
        data=np.asarray(values,dtype='<f4')
        idx=len(g['accessors'])
        meta=dict(bufferView=len(g['bufferViews']),type=kind,count=len(values),componentType=5126)
        if kind=='SCALAR':meta.update(min=[float(data.min())],max=[float(data.max())])
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=data.nbytes))
        binary.extend(data.tobytes())
        g['accessors'].append(meta)
        return idx
    for name,d in CLIPS.items():
        frames=np.arange(0,T+.125,.25)
        samples=[pose(d,t) for t in frames]
        assert max(max(p.error.values()) for p in samples)<.000001
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        time=accessor(frames/FPS,'SCALAR')
        def channel(n,path,values):
            dest=accessor(values,'VEC4' if path=='rotation' else 'VEC3')
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=src.id[n],path=path)))
            anim['samplers'].append(dict(input=time,output=dest,interpolation='LINEAR'))
        for n,(parent,head,_) in bones.items():
            j=src.id[n]
            node=src.nodes[j]
            basis=src.basis[src.index[n]]
            bind=gl_rotation(node['rotation'])
            if parent:
                rotations=[]
                for p in samples:
                    local=bind@basis.T@p.rot(parent).T@p.rot(n)@basis
                    w,x,y,z=Matrix(local).to_quaternion()
                    r=v(x,y,z,w)
                    if rotations and r@rotations[-1]<0:r=-r
                    rotations.append(unit(r))
                # On the circular time line the wrap is the midpoint of
                # one slerp. One common tangent, even after the linear bake.
                rotations[0]=rotations[-1]=unit(rotations[-2]+rotations[1])
            else:rotations=[node['rotation']]*len(samples)
            channel(n,'rotation',rotations)
            if n=='hips':
                loc=[node['translation']+bind@basis.T@(p.pos(n)-head) for p in samples]
                loc[0]=loc[-1]=(loc[1]+loc[-2])*.5
                channel(n,'translation',loc)
        print('Baked',name,len(frames),'samples')
    pack(g,binary,OUTPUT)

def interpolate(q,r,a):
    """Shortest path slerp of local rotations in glTF x,y,z,w order."""
    dot=(q*r).sum(-1,keepdims=True)
    arc=np.arccos(np.clip(abs(dot),0,1))
    denom=np.sinc(arc/pi)
    k=(1-a)*np.sinc((1-a)*arc/pi)/denom
    l=a*np.sinc(a*arc/pi)/denom
    return q*k+np.where(dot<0,-r,r)*l

class Player:
    """Read an animation directly from the GLB, independent of the controls."""
    def __init__(self,asset,name):
        self.a=asset
        anim=next(x for x in asset.g['animations'] if x['name']==name)
        self.tt=asset.arr(anim['samplers'][0]['input']).astype(float).ravel()
        nodes=[asset.nodes[j] for j in asset.joints]
        self.rot=np.tile([n.get('rotation',[0,0,0,1]) for n in nodes],(len(self.tt),1,1)).astype(float)
        self.pos=np.tile([n.get('translation',[0,0,0]) for n in nodes],(len(self.tt),1,1)).astype(float)
        self.scale=np.array([n.get('scale',[1.,1.,1.]) for n in nodes])
        parents={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
        self.parents=[parents.get(j) for j in asset.joints]
        self.channels=set()
        for c in anim['channels']:
            s=anim['samplers'][c['sampler']]
            assert s['interpolation']=='LINEAR'
            assert np.all(asset.arr(s['input']).ravel()==self.tt)
            t=c['target']
            n=asset.nodes[t['node']]['name']
            self.channels.add((n,t['path']))
            dest={'rotation':self.rot,'translation':self.pos}[t['path']]
            dest[:,asset.index[n]]=asset.arr(s['output'])
        assert np.allclose(np.linalg.norm(self.rot,axis=2),1,atol=1.e-6)
        self.rot/=np.linalg.norm(self.rot,axis=2,keepdims=True)
    def locals(self,frame):
        time=frame/30.
        i=int(np.clip(np.searchsorted(self.tt,time)-1,0,len(self.tt)-2))
        w=np.clip((time-self.tt[i])/(self.tt[i+1]-self.tt[i]),0,1)
        return interpolate(self.rot[i],self.rot[i+1],w),mix(self.pos[i],self.pos[i+1],w)
    def eval(self,frame,blend=None):
        q,tr=self.locals(frame)
        if blend is not None:
            (q0,t0),w=blend
            q,tr=interpolate(q0,q,w),mix(t0,tr,w)
        world=np.tile(np.eye(4),(len(q),1,1))
        world[:,:3,:3]=np.array([gl_rotation(r) for r in q])*self.scale[:,None,:]
        world[:,:3,3]=tr
        for i,par in enumerate(self.parents):
            if par is not None:
                assert par<i
                world[i]=world[par]@world[i]
        skin=world@self.a.inverse
        pal=TO_GL.T@skin[:,:3,:]
        pal[:,:,:3]=pal[:,:,:3]@TO_GL
        return self.a.deform(pal),world[:,:3,3]@TO_GL,pal
