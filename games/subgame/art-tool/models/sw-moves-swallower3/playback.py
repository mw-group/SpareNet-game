"""glTF local curves, bind and skinning, with a bridge into the supplied IK rig."""
import os, struct, json
from functools import lru_cache
from math import degrees, atan2, acos
from mathutils import Quaternion, Matrix
from moves import *
from publish import read, write

dest='out/sw-moves-swallower3.glb'
base='refs/sw-swallower.glb'
g0,b0=read(base)
nodes=g0['nodes']
ids={n['name']:i for i,n in enumerate(nodes)}
indices=[ids[n] for n in bones]
js=g0['skins'][0]['joints']
order=[js.index(i) for i in indices]
G=np.array([X,Z,-Y])
def acc(g,b,i):
    a=g['accessors'][i]
    off=g['bufferViews'][a['bufferView']].get('byteOffset',0)+a.get('byteOffset',0)
    n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    return np.frombuffer(b,{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],a['count']*n,off).reshape(-1,n).astype(float)
def source(i):return acc(g0,b0,i)
def imgbytes():
    bv=g0['bufferViews'][g0['images'][0]['bufferView']]
    return bytes(b0[bv['byteOffset']:bv['byteOffset']+bv['byteLength']])
invbind=source(g0['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)[order]
def quat(q):
    x,y,z,w=q
    return Quaternion((w,x,y,z)).normalized()
def mat(q):
    return np.array(quat(q).to_matrix())
def qslerp(a,b,u):
    q=quat(a).slerp(quat(b),float(u))
    return np.array([q.x,q.y,q.z,q.w])
def mix(a,b,u):
    if u<=0:return a
    if u>=1:return b
    return np.array(Matrix(a).to_quaternion().slerp(Matrix(b).to_quaternion(),float(u)).to_matrix())
def proper(a):
    u,_,w=np.linalg.svd(a)
    return u@w
def radslope(R):
    return degrees(atan2(-R[2,1],R[1,1]))*-1
basis={}
defaults={}
for n,(par,*_) in bones.items():
    node=nodes[ids[n]]
    d=defaults[n]={k:np.array(node.get(k,z)) for k,z in [('rotation',[0,0,0,1]),('translation',O),('scale',[1.,1.,1.])]}
    basis[n]=proper((G.T if not par else basis[par])@mat(d['rotation']))
def values(p,original,keys):
    out={}
    for n,path in keys:
        par=bones[n][0]
        if not par:
            out[n,path]=original[n,path]
        elif path=='rotation':
            R=basis[par].T@p.r[par].T@p.r[n]@basis[n]
            q=Matrix(R).to_quaternion()
            val=np.array([q.x,q.y,q.z,q.w])
            if val@original[n,path]<0:val=-val
            out[n,path]=val
        elif path=='translation':
            assert n=='hips'
            out[n,path]=basis[par].T@p.pos[n]
        else:out[n,path]=np.repeat(p.scale[n]/p.scale[par],3)
    return out
def evaluate(d):
    worlds={}
    for n,(par,*_) in bones.items():
        M=np.eye(4)
        M[:3,:3]=mat(d.get((n,'rotation'),defaults[n]['rotation']))*d.get((n,'scale'),defaults[n]['scale'])
        M[:3,3]=d.get((n,'translation'),defaults[n]['translation'])
        worlds[n]=worlds[par]@M if par else M
    return np.array(list(worlds.values()))
def palette(M):
    a=M@invbind
    a[:,:3,:3]=G.T@a[:,:3,:3]@G
    a[:,:3,3]=a[:,:3,3]@G
    return a[:,:3,:]
assert abs(palette(evaluate({}))-np.eye(4)[:3]).max()<2.e-5
class Mesh:
    def __init__(self,obj):
        self.name=obj['name']
        p=obj['primitives'][0];a=p['attributes']
        self.P=source(a['POSITION'])@G
        self.h=np.column_stack([self.P,np.ones(len(self.P))])
        self.F=source(p['indices']).astype(int).reshape(-1,3)
        self.UV=source(a['TEXCOORD_0'])*[1,-1]+[0,1]
        self.W=np.zeros((len(self.P),len(bones)))
        J=source(a['JOINTS_0']).astype(int)
        np.add.at(self.W,(np.arange(len(J))[:,None],np.argsort(order)[J]),source(a['WEIGHTS_0']))
        self.dom=np.array(list(bones))[self.W.argmax(axis=1)]
    def skin(self,m):
        u=(self.W@m.reshape(len(bones),12)).reshape(-1,3,4)
        return np.einsum('vij,vj->vi',u,self.h)
    def group(self,*names):return np.isin(self.dom,names)
heavy,light=map(Mesh,g0['meshes'])
class Clip:
    def __init__(self,file,src):
        g,b=read(file)
        assert g['nodes']==nodes and g['skins']==g0['skins']
        a=next(a for a in g['animations'] if a['name']==src)
        self.name=src if src!='drop' else 'light-drop'
        self.big=self.name=='bellyfall'
        self.m=heavy if self.big else light
        self.span=(27.6,40.5) if self.big else (42,52.5)
        self.peak=31.8 if self.big else 46.2
        self.hit=(40.5,45) if self.big else (52.5,56.4)
        self.step=(2.4,31.5,42) if self.big else (5.,15,43.5)
        self.val={}
        for c in a['channels']:
            t=c['target']
            s=a['samplers'][c['sampler']]
            assert s['interpolation']=='LINEAR'
            ts=acc(g,b,s['input']).ravel()
            if self.val:assert np.array_equal(ts,self.ts)
            self.ts=ts
            self.val[nodes[t['node']]['name'],t['path']]=acc(g,b,s['output'])
        self.frames=np.round(self.ts*30,4)
        self.last=round(self.frames[-1])
    def travel(self,t):
        amt,a,b=self.step
        return amt*sat((t-a)/(b-a))
    def data(self,t):
        i=np.searchsorted(self.frames,t)
        if not i or i==len(self.frames) or abs(t-self.frames[i])<1e-6:
            return {k:a[min(i,len(a)-1)] for k,a in self.val.items()}
        u=(t-self.frames[i-1])/(self.frames[i]-self.frames[i-1])
        return {k:(qslerp if k[1]=='rotation' else lerp)(a[i-1],a[i],u) for k,a in self.val.items()}
    @lru_cache(None)
    def M(self,t):return evaluate(self.data(t))
    def pose(self,t):
        p=Pose()
        M=self.M(t)
        R=G.T@M[:,:3,:3]
        for i,n in enumerate(bones):
            p.pos[n]=M[i,:3,3]@G
            p.r[n]=proper(R[i]@basis[n].T)
            p.scale[n]=np.linalg.norm(R[i,:,0])
        return p
    @lru_cache(300)
    def pts(self,t):return self.m.skin(palette(self.M(t)))
originals=[Clip('refs/sw-moves-swallower.glb','bellyfall'),Clip('refs/sw-moves-swallower2.glb','drop')]
