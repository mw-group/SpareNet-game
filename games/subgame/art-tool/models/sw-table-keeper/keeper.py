"""Keeper's original armature and skin, in the R / forward / up frame of refs/motion.py."""
import json,struct,os,math,ast
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
import numpy as np
from math import sin,cos,radians,degrees
from collections import Counter
from copy import deepcopy

def glb(path):
    b=open(path,'rb').read()
    l=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+l]),b[28+l:]
def data(src,i):
    g,raw=src
    acc=g['accessors'][i]
    view=g['bufferViews'][acc['bufferView']]
    return np.frombuffer(raw[view['byteOffset']:view['byteOffset']+view['byteLength']],{5126:'<f4',5123:'<u2',5121:'u1'}[acc['componentType']]).reshape(acc['count'],-1)
def channels(src):
    g=src[0];anim=g['animations'][0]
    return {(g['nodes'][ch['target']['node']]['name'],ch['target']['path']):data(src,anim['samplers'][ch['sampler']]['output']) for ch in anim['channels']}
def v(*a):return np.array(a,dtype=float)
I=np.eye(3);X,Y,Z=I;O=np.zeros(3)
C=np.array([-X,Z,Y])
S=1.72/1.8
sides={'R':1,'L':-1}
source=glb('refs/sw-keeper.glb')
g,raw=source
joints=g['skins'][0]['joints']
nodes=g['nodes']
names=[nodes[i]['name'] for i in joints]
parent={nodes[j]['name']:n['name'] for n in nodes for j in n.get('children',[])}
ibm=data(source,0).astype(float).reshape(-1,4,4).transpose(0,2,1)
bind=np.linalg.inv(ibm)
def quatmat(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],
      [2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],
      [2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
def fk(tracks={},t=0):
    d={}
    for n,i in zip(names,joints):
        def read(path,default):
            if (n,path) in tracks:return tracks[n,path][t].astype(float)
            return np.array(nodes[i].get(path,default))
        a=np.eye(4)
        a[:3,:3]=quatmat(read('rotation',[0,0,0,1]))*read('scale',[1,1,1])
        a[:3,3]=read('translation',O)
        d[n]=a if n=='root' else d[parent[n]]@a
    return np.array(list(d.values()))
def toframe(m):
    return {n:(C@a[:3,3],C@a[:3,:3]@b[:3,:3].T@C.T) for n,a,b in zip(names,m,bind)}
rest={n:C@a[:3,3] for n,a in zip(names,bind)}
ref={n:C@a[:3,:3] for n,a in zip(names,bind)}
stand=toframe(fk(channels(source)))
def palette(m):
    a=m@ibm
    return np.concatenate((C@a[:,:3,:3]@C,C@a[:,:3,3:]),axis=2)
# Read just the UV chart dictionary, for collision reports.
boxes=next(n for n in ast.parse(open('refs/ink.py').read()).body if isinstance(n,ast.Assign) and n.targets[0].id=='boxes')
charts={a.arg:ast.literal_eval(a.value) for a in boxes.value.keywords}
class Mesh:
    def __init__(self,k):
        p=g['meshes'][k]['primitives'][0]
        att=lambda n:data(source,p['attributes'][n])
        self.P=att('POSITION')@C
        self.uv=att('TEXCOORD_0').astype(float)
        self.F=data(source,p['indices']).reshape(-1,3).astype(int)
        self.W=np.zeros((len(self.P),len(names)))
        np.add.at(self.W,(np.arange(len(self.P))[:,None],att('JOINTS_0')),att('WEIGHTS_0'))
        self.unique,self.merge=np.unique(self.P,axis=0,return_index=True,return_inverse=True)[1:]
        self.fm=self.merge.ravel()[self.F]
        self.tags=np.full(len(self.P),'?',dtype=object)
        for tag,(x,y,w,h) in charts.items():
            self.tags[((self.uv*1024>=[x-.01,y-.01])&(self.uv*1024<=[x+w+.01,y+h+.01])).all(1)]=tag
        self.labels=self.tags[self.F[:,0]]
        self.ph=np.c_[self.P,np.ones(len(self.P))]
        self.faces=self.F.tolist()
    def deform(self,pal):
        d=(self.W@pal.reshape(len(names),12)).reshape(-1,3,4)
        return np.einsum('ijk,ik->ij',d,self.ph)
body,box=Mesh(0),Mesh(1)
def mm(p):return np.round(p*1000,2)
def norm(a):return np.linalg.norm(a)
def unit(a):return a/norm(a)
def rot(axis,angle):
    a,b,c=unit(axis)
    m=np.array([[0,-c,b],[c,0,-a],[-b,a,0]])
    q=radians(angle)
    return I+sin(q)*m+(1-cos(q))*(m@m)
def tilt(d):return rot(X,d)
def turn(d):return rot(-Z,d)
def bank(d):return rot(Y,d)
def angle(a,b):return degrees(np.arccos(np.clip(unit(a)@unit(b),-1,1)))
def along(a,b):
    c=np.cross(a,b)
    return rot(c,angle(a,b)) if norm(c)>1e-10 else I
def ik(start,end,pole,l1,l2):
    d=norm(end-start)
    assert abs(l1-l2)<d<l1+l2,(d,l1,l2)
    x=(l1*l1-l2*l2+d*d)/(2*d)
    u=unit(end-start)
    return start+u*x+unit(pole-u*(u@pole))*math.sqrt(l1*l1-x*x)
def palette_ctrl(d):
    return np.array([np.column_stack([d[n][1],d[n][0]-d[n][1]@rest[n]]) for n in names])
def geom(d):
    pal=palette_ctrl(d)
    return body.deform(pal),box.deform(pal)
def tree(P,m=body):return BVHTree.FromPolygons(P.tolist(),m.faces,all_triangles=True)
def collisions(t,b):
    bad=Counter()
    for i,j in t.overlap(t):
        if i>=j or set(body.fm[i])&set(body.fm[j]):continue
        key=tuple(sorted((body.labels[i],body.labels[j])))
        bad[key]+=1
    for i,j in t.overlap(b):
        key=(body.labels[i],'parcel')
        bad[key]+=1
    return bad
body.tags[body.tags=='?']='visage'
body.labels=body.tags[body.F[:,0]]
def lapgap(A,B,parcel):
    b=BVHTree.FromPolygons(A.tolist(),body.F[body.labels=='breast'].tolist(),all_triangles=True)
    d={}
    for label in ('gloveL','gloveR'):
        ps=A[body.tags==label]
        d[label]=min(b.find_nearest(p)[3] for p in ps)*1000
    d['boxgap']=1000*min([b.find_nearest(p)[3] for p in B]+[parcel.find_nearest(p)[3] for p in A[body.tags=='breast']])
    return d
