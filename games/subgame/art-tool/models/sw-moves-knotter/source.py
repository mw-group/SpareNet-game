from pathlib import Path
import sys,os,json,struct
import numpy as np
import rig
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'refs'))
sys.modules['refs.rig']=rig
from motion import *
from rig import curve
def readfile(path):
    blob=Path(path).read_bytes()
    magic,version,l,size=struct.unpack_from('<4sIII',blob)
    assert magic==b'glTF' and version==2 and l==len(blob)
    return json.loads(blob[20:20+size]),blob[28+size:]
src,buf=readfile(root/'refs/sw-knotter.glb')
def read(i,g=src,b=buf):
    a=g['accessors'][i];o=g['bufferViews'][a['bufferView']].get('byteOffset',0)+a.get('byteOffset',0)
    n=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]
    return np.frombuffer(b,dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*n,offset=o).reshape(-1,n)
ns=src['nodes']
ids={n['name']:i for i,n in enumerate(ns)}
Jids=src['skins'][0]['joints']
names=[ns[i]['name'] for i in Jids]
ibm=read(6).reshape(-1,4,4).transpose(0,2,1).astype(float)
def mat(q):
    x,y,z,w=unit(q).T
    return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],
               [2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],
               [2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]]).transpose(2,0,1)
q0=np.array([ns[i].get('rotation',[0,0,0,1]) for i in Jids],float)
sc=np.array([ns[i].get('scale',[1,1,1]) for i in Jids],float)
x0=np.array([ns[i].get('translation',[0,0,0]) for i in Jids],float)
parents={i:j for j,n in enumerate(ns) for i in n.get('children',[])}
par=[(i,Jids.index(parents[j])) for i,j in enumerate(Jids) if parents[j] in Jids]
def world(q,x):
    a=np.zeros((len(Jids),4,4))
    a[:,:3,:3]=mat(q)*sc[:,None,:]
    a[:,:3,3]=x;a[:,3,3]=1
    for i,j in par:a[i]=a[j]@a[i]
    return a
bind=world(q0,x0)
M=np.array([[1,0,0],[0,0,-1],[0,1,0.]])
Rb={n:M@a[:3,:3] for n,a in zip(names,bind)}
def first():
    ac=src['animations'][0]
    Q=q0.copy();T=x0.copy()
    for ch in ac['channels']:
        i=Jids.index(ch['target']['node']);p=ch['target']['path']
        (Q if p=='rotation' else T)[i]=read(ac['samplers'][ch['sampler']]['output'])[0]
    a=world(Q,T)
    b=a@ibm
    P=Pose()
    for n,r,f in zip(names,a,b):
        P.d[n]=(M@r[:3,3],M@f[:3,:3]@M.T)
    P.d['root']=(v(0,0,0),I)
    return P,Q,T
# Use the original section labels for contact diagnosis, the accepted GLB for skin and shading.
m=make()
lookup={tuple(a):i for i,a in enumerate(read(0)@M.T)}
ix=np.array([lookup[tuple(a)] for a in m.p.astype('f')])
m.p=(read(0)@M.T)[ix]
start,Qstart,Tstart=first()
if __name__=='__main__':
    for n in names:
        R=start.r(n);a=atan2(-R[0,1],R[1,1]);b=np.arcsin(R[2,1]);c=atan2(-R[2,0],R[2,2])
        print(n,'pos',np.round(start.pos(n)*1000,2),'euler',np.round(np.degrees([a,b,c]),3))
    for k in sides:
        for n in ['leg','arm']:
            print(k,n,'pole',unit(start.pos(('fore' if n=='arm' else 'shin')+k)-start.pos(n+k)))
    print('ranges',deformed(m,start).min(0),deformed(m,start).max(0))
