"""GLB playback and skinning in the coordinates of the supplied Blender rig."""
import os, sys, json, struct
import numpy as np
sys.path.insert(0,os.path.abspath('refs'))
from motion import *
clips={'press':75,'spare':126,'low-press':75,'low-spare':126,'quake':117}
dest='out/sw-moves-allbearer3.glb'
def anchor(name):return 'stoops' if name in ('press','spare') else 'crawls'
def impact(name):return 36 if name=='quake' else 33
def held(name):return (18.6,31.2) if name=='quake' else (14.4,28.2)
def norm(x):return np.linalg.norm(x,axis=-1)
def quat(q):
    x,y,z,w=np.moveaxis(q,-1,0)
    return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],axis=-1).reshape(*q.shape[:-1],3,3)
def mq(M):
    # largest component method, xyzw
    i=np.argmax([M[0,0],M[1,1],M[2,2],M.trace()])
    if i==3:q=v(M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1],1+M.trace())
    else:
        j=(i+1)%3;k=(i+2)%3
        q=np.zeros(4);q[i]=1+2*M[i,i]-M.trace();q[j]=M[i,j]+M[j,i];q[k]=M[i,k]+M[k,i];q[3]=M[k,j]-M[j,k]
    return unit(q)
def qslerp(l,r,f):
    dot=(l*r).sum(-1,keepdims=True);r=np.where(dot<0,-r,r)
    omega=np.arccos(np.clip(abs(dot),0,1-1e-13))
    q=(np.sin((1-f)*omega)*l+np.sin(f*omega)*r)/np.sin(omega)
    return q/norm(q)[...,None]
def rotmix(A,B,u):return quat(qslerp(mq(A),mq(B),u))
C=rx(90)
class Asset:
    def __init__(self,path):
        raw=open(path,'rb').read();l=struct.unpack_from('<I',raw,12)[0]
        g=self.g=json.loads(raw[20:20+l]);self.buf=raw[28+l:]
        self.nodes=g['nodes'];sk=g['skins'][0];self.ids=sk['joints']
        self.names=[self.nodes[i]['name'] for i in self.ids]
        self.idx={n:i for i,n in enumerate(self.names)}
        self.rest=self.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
        self.loc=np.array([n.get('translation',[0]*3) for n in self.nodes],float)
        self.rot=np.array([n.get('rotation',[0,0,0,1]) for n in self.nodes],float)
        self.m={}
        for obj in g['meshes']:
            m=obj['primitives'][0];d=m['attributes'];P=self.acc(d['POSITION']);J=self.acc(d['JOINTS_0']);W=self.acc(d['WEIGHTS_0'])
            w=np.zeros((len(P),len(self.ids)))
            for k in range(4):np.add.at(w,(np.arange(len(P)),J[:,k]),W[:,k])
            self.m[obj['name']]=(P@C.T,w,self.acc(m['indices']).reshape(-1,3).astype(int),self.acc(d['TEXCOORD_0']))
        self.anim={}
        for a in g['animations']:
            ch={}
            for track in a['channels']:
                s=a['samplers'][track['sampler']];assert s['interpolation']=='LINEAR'
                key=(track['target']['node'],track['target']['path'])
                ch[key]=(self.acc(s['input']).ravel().astype(float)*30,self.acc(s['output']).astype(float))
            self.anim[a['name']]=ch
    def view(self,i):
        a=self.g['bufferViews'][i];start=a.get('byteOffset',0);return self.buf[start:start+a['byteLength']]
    def acc(self,i):
        a=self.g['accessors'][i];bv=self.g['bufferViews'][a['bufferView']]
        dim={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4,'MAT4':16}[a['type']]
        return np.frombuffer(self.buf,{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)+bv.get('byteOffset',0),count=a['count']*dim).reshape(-1,dim)
    def sample(self,name,t):
        t=np.atleast_1d(t)
        rot=np.tile(self.rot,(len(t),1,1));loc=np.tile(self.loc,(len(t),1,1))
        for (j,path),(times,q) in self.anim[name].items():
            a=np.clip(np.searchsorted(times,t)-1,0,len(times)-2);b=a+1
            f=np.clip(((t-times[a])/(times[b]-times[a]))[:,None],0,1)
            if path=='translation':loc[:,j]=blend(q[a],q[b],f)
            else:rot[:,j]=qslerp(q[a],q[b],f)
        return loc,rot
    def solve(self,loc,rot):
        world=np.tile(np.eye(4),(len(loc),len(self.nodes),1,1))
        world[:,:,:3,:3]=quat(rot);world[:,:,:3,3]=loc
        def go(i):
            for j in self.nodes[i].get('children',[]):
                world[:,j]=world[:,i]@world[:,j];go(j)
        for j in self.g['scenes'][0]['nodes']:go(j)
        world=world[:,self.ids];mats=world@self.rest
        return world[:,:,:3,3]@C.T,C@mats[:,:,:3,:3]@C.T
    def poses(self,name,t):
        pos,R=self.solve(*self.sample(name,t));P=[]
        for loc,rot in zip(pos,R):
            p=Pose();p.d={n:(a,b) for n,a,b in zip(self.names,loc,rot)};P.append(p)
        return P
    def skin(self,m,pos,R):
        V,W,*_=self.m[m]
        offsets=pos-(R@np.array([bones[n][1] for n in self.names])[...,None])[...,0]
        out=np.zeros((len(pos),len(V),3))
        for j in range(len(self.ids)):
            mask=np.flatnonzero(W[:,j])
            if len(mask):
                out[:,mask]+=(V[mask]@R[:,j].transpose(0,2,1)+offsets[:,j,None])*W[mask,j,None]
        return out
    def group(self,*names,m='body'):
        return np.isin(np.argmax(self.m[m][1],1),[self.idx[k] for k in names])
base=Asset('refs/sw-allbearer.glb')
src=Asset('refs/allbearer.glb')
def degrees(R):
    return np.round([math.degrees(math.atan2(R[1,0],R[0,0])),math.degrees(math.asin(np.clip(-R[2,0],-1,1))),math.degrees(math.atan2(R[2,1],R[2,2]))]).astype(int)
if __name__=='__main__':
    for name in clips:
        tt=[0,6,14,21,24,28.2,30,31,32,33,36,45,50,56,59,60,67,75,100,117,126]
        tt=[f for f in tt if f<=clips[name] and ('spare' not in name or 30<=f<=33)]
        ps=src.poses(name,tt)
        print(name,'missing',[src.nodes[j]['name'] for j in src.ids if (j,'rotation') not in src.anim[name]])
        for t,p in zip(tt,ps):
            def pt(n):return ','.join(f'{x:.2f}' for x in p.at(n))
            print(t,*[pt(n) for n in ['hips','armR','foreR','handR','handL','hill']],*degrees(p.R('chest')),'ankle',*[pt('foot'+k) for k in sides])
