"""The controls operate in the reference scripts' millimetre space, Y forward."""
import numpy as np, struct, json
from math import sin,cos,pi,radians
from types import SimpleNamespace
def read(path):
    b=open(path,'rb').read()
    size=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+size]),b[size+28:]
G,B=read('refs/sw-measurer.glb')
def data(k,g=G,b=B):
    a=g['accessors'][k]; w=g['bufferViews'][a['bufferView']]
    return np.frombuffer(b,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']],count=a['count']*{'MAT4':16,'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1}[a['type']],offset=w.get('byteOffset',0)).reshape(a['count'],-1)
def v(*x):return np.array(x,float)
O=v(0,0,0)
I=np.eye(3)
X,Y,Z=I
per=I[[0,2,1]]
norm=np.linalg.norm
def unit(p):return p/norm(p)
def rot(axis,d):
    x,y,z=unit(axis)
    k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+sin(radians(d))*k+(1-cos(radians(d)))*(k@k)
def pitch(d):return rot(X,-d)
def yaw(d):return rot(Z,-d)
def lean(d):return rot(Y,d)
def frame(d,h):
    a=unit(d); c=unit(np.cross(a,h)); return np.stack([a,np.cross(c,a),c],axis=1)
def mats(q):
    x,y,z,w=(q/norm(q,axis=1)[:,None]).T
    return np.stack([1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w,2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w,2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y],axis=1).reshape(-1,3,3)
joints=G['skins'][0]['joints']
names=[G['nodes'][j]['name'] for j in joints]
par=[next((j for j,i in enumerate(joints) if k in G['nodes'][i].get('children',[])),None) for k in joints]
ib=data(0).reshape(-1,4,4).transpose(0,2,1).astype(float)
ref=np.linalg.inv(ib)
def tracks(g,b,clip=0):
    a=g['animations'][clip];out={}
    for ch in a['channels']:
        ts=ch['target']
        s=a['samplers'][ch['sampler']]
        assert s['interpolation']=='LINEAR'
        keys=data(s['input'],g,b).flatten()
        assert np.array_equal((np.arange(len(keys))/30).astype('f'),keys)
        out[(ts['node'],ts['path'])]=data(s['output'],g,b).astype(float)
    return out
def world(keys):
    n=len(next(iter(keys.values())))
    m=np.tile(np.eye(4),(n,len(names),1,1))
    for j,k in enumerate(joints):
        m[:,j,:3,:3]=mats(keys[k,'rotation'])*np.array(keys.get((k,'scale'),[1,1,1])).reshape(-1,1,3)
        m[:,j,:3,3]=keys[k,'translation']
        if j:m[:,j]=m[:,par[j]]@m[:,j]
    return m
start=world(tracks(G,B))[0]
P={n:per@a[:3,3]*1000 for n,a in zip(names,start)}
R={n:per@(a[:3,:3]@bm[:3,:3])@per/(.912 if j else 1) for j,(n,a,bm) in enumerate(zip(names,start,ib))}
def deform(m,t):
    a=(m.w@t[:,:].reshape(len(names),16)).reshape(-1,4,4)
    return np.einsum('nij,nj->ni',a,m.rest)[:,:3]@per*1000
def mesh(m):
    p=m['primitives'][0]; a={n:data(i) for n,i in p['attributes'].items()}
    xyz=a['POSITION'];f=data(p['indices']).reshape(-1,3)
    _,ix,order=np.unique(xyz,axis=0,return_index=True,return_inverse=True)
    vi=np.sort(ix)
    ids=np.argsort(np.argsort(ix))[order.ravel()]
    w=np.zeros((len(vi),len(names)))
    np.add.at(w,(np.arange(len(vi))[:,None],a['JOINTS_0'][vi]),a['WEIGHTS_0'][vi])
    s=SimpleNamespace(name=m['name'],w=w,rest=np.column_stack((xyz[vi],np.ones(len(vi)))),f=ids[f],uv=a['TEXCOORD_0'][f])
    s.p=deform(s,start@ib);s.tag=np.array(names)[w.argmax(1)]
    s.tri=np.array(names)[w[s.f].mean(1).argmax(1)]
    return s
models=[mesh(m) for m in G['meshes']]
body,coil,line=models
def pos(n):return P[n]
def pas(p,r=I,u=O):return r,p-r@u
def fix(n,r=I,p=None):return pas(P[n] if p is None else p,r,P[n])
def at(a,p):return a[0]@p+a[1]
def base(f):
    q=start.copy()
    for j,n in enumerate(names):
        r,t=f.get(n,(I,O))
        q[j,:3,:3]=per@r@per@start[j,:3,:3]
        q[j,:3,3]=per@at((r,t),P[n])/1000
    return q
if __name__=='__main__':
    for n in names:print(n,P[n].round(2),np.round(R[n],2).ravel())
    for m in models:
        print(m.name,len(m.p),len(m.f))
        for n in set(m.tag):
            p=m.p[m.tag==n];ii=np.where(m.tag==n)[0]
            print(n,len(p),ii.min(),ii.max(),p.min(0).round(),p.max(0).round())
