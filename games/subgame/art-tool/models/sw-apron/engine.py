import os,sys,struct,json
import numpy as np
from math import *
from collections import Counter,defaultdict
from pathlib import Path
G=np.array([[1.,0,0],[0,0,1],[0,-1,0]])
class File:
 def __init__(self,path):
    data=Path(path).read_bytes()
    jlen=struct.unpack_from('<I',data,12)[0]
    self.g=g=json.loads(data[20:20+jlen]);self.bin=memoryview(data)[28+jlen:]
    self.nodes=g['nodes']
    if 'skins' in g:
        self.skin=g['skins'][0]
        self.joints=[self.nodes[i]['name'] for i in self.skin['joints']]
        self.ibm=self.fetch(self.skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
 def block(self,i):
    view=self.g['bufferViews'][i]
    start=view.get('byteOffset',0)
    return self.bin[start:start+view['byteLength']]
 def fetch(self,i):
    a=self.g['accessors'][i]
    d={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
    w=dict(VEC2=2,VEC3=3,VEC4=4,MAT4=16,SCALAR=1)[a['type']]
    return np.frombuffer(self.block(a['bufferView']),d,count=a['count']*w,offset=a.get('byteOffset',0)).reshape(-1,w)
 def mesh(self,i):
    pr=self.g['meshes'][i]['primitives'][0]
    m={k:self.fetch(v) for k,v in pr['attributes'].items()}
    m['f']=self.fetch(pr['indices']).reshape(-1,3).astype(int)
    m['p']=m['POSITION']@G*1000
    m['uv']=m['TEXCOORD_0']*1024
    return m
hero=File('refs/sw-hero.glb')
allbones=hero.joints
home=dict(zip(allbones,np.linalg.inv(hero.ibm)[:,:3,3]@G*1000))
old=[hero.mesh(i) for i in range(4)]
def motions():
 if os.path.exists('tmp/moves.npz'):
    with np.load('tmp/moves.npz') as saved:return saved['names'].tolist(),saved['time'],saved['D']
 hero=File('refs/hero.glb')
 assert hero.joints==allbones and np.allclose(hero.ibm,globals()['hero'].ibm)
 nodes=hero.nodes
 parents={i:p for p,n in enumerate(nodes) for i in n.get('children',[])}
 def R(q):
    x,y,z,w=(q/np.linalg.norm(q,axis=1,keepdims=True)).T
    return np.stack([1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)],axis=1).reshape(-1,3,3)
 def local(n):
    m=np.eye(4);m[:3,3]=n.get('translation',[0,0,0])
    m[:3,:3]=R(np.array([n.get('rotation',[0,0,0,1])]))[0]*n.get('scale',1)
    return m
 rest=np.array([local(n) for n in nodes])
 names=[];Ds=[];times=[]
 for clip in hero.g['animations']:
    duration=max(hero.fetch(s['input'])[-1,0] for s in clip['samplers'])
    ts=np.linspace(0,float(duration),8)
    L=np.tile(rest[:,None,:,:],(1,len(ts),1,1))
    for ch in clip['channels']:
        smp=clip['samplers'][ch['sampler']];tg=ch['target'];mat=L[tg['node']]
        t=hero.fetch(smp['input'])[:,0];v=hero.fetch(smp['output']).astype(float)
        assert smp.get('interpolation','LINEAR')=='LINEAR'
        if tg['path']=='scale':
            mat[:,:3,:3]*=np.stack([np.interp(ts,t,a) for a in v.T],1)[:,None,:]
            continue
        if tg['path']=='translation':mat[:,:3,3]=np.stack([np.interp(ts,t,a) for a in v.T],1)
        else:
            assert tg['path']=='rotation'
            if len(t)==1:mat[:,:3,:3]=R(v)
            else:
                j=np.clip(np.searchsorted(t,ts),1,len(t)-1)
                a,b=v[j-1],v[j]
                d=np.sum(a*b,axis=1);b[d<0]*=-1
                theta=np.arccos(np.clip(abs(d),0,.99999999))[:,None]
                f=np.clip((ts-t[j-1])/(t[j]-t[j-1]),0,1)[:,None]
                mat[:,:3,:3]=R(a*np.sin((1-f)*theta)+b*np.sin(f*theta))
    W={}
    def rec(i):
        if i not in W:W[i]=rec(parents[i])@L[i] if i in parents else L[i]
        return W[i]
    D=np.stack([rec(i) for i in hero.skin['joints']],1)@hero.ibm
    D[:,:,:3,:3]=G.T@D[:,:,:3,:3]@G
    D[:,:,:3,3]=D[:,:,:3,3]@G*1000
    Ds.append(D);times.extend(ts*30);names.extend([clip['name']]*8)
 D=np.concatenate(Ds)
 np.savez('tmp/moves.npz',D=D,time=times,names=names)
 return names,np.array(times),D
def transform(D,p,w):
    a=np.c_[p,np.ones(len(p))]
    return (D[:,:,:3,:].reshape(len(D),len(allbones)*3,4).reshape(len(D),len(allbones),3,4).transpose(0,2,1,3).reshape(-1,len(allbones)*4)@(w[:,:,None]*a[:,None,:]).reshape(len(a),-1).T).reshape(len(D),3,-1).transpose(0,2,1)
def weights(m):
    w=np.zeros((len(m['p']),len(allbones)))
    np.add.at(w,(np.arange(len(w))[:,None],m['JOINTS_0']),m['WEIGHTS_0'])
    return w
def flask(index=2):
    f=File('refs/flask.glb').mesh(index)
    a=radians(176);t=np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
    b=np.linalg.inv(hero.ibm[allbones.index('skirtB')])
    p=(f['POSITION']@t.T+[.125,.0789,.0526])@b[:3,:3].T+b[:3,3]
    return p@G*1000,f['f']
