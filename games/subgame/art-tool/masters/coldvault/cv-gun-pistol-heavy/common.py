import os,json,struct,numpy as np,math
from math import pi,sin,cos,radians
def glb(file):
 b=open(file,'rb').read()
 size=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+size]),b[28+size:]
def read(g,b,i):
 ac=g['accessors'][i];vw=g['bufferViews'][ac['bufferView']]
 dtype={5121:'u1',5123:'u2',5125:'u4',5126:'f'}[ac['componentType']]
 return np.frombuffer(b,dtype,ac['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[ac['type']],vw.get('byteOffset',0)+ac.get('byteOffset',0)).reshape(ac['count'],-1)
def mat(q):
 x,y,z,w=q
 return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def T(x=0,y=0,z=0,r=None):
 m=np.eye(4);m[:3,3]=[x,y,z]
 if r is not None:m[:3,:3]=r
 return m
def rot(a,b=0,c=0):
 x,y,z=np.deg2rad([a,b,c])
 def R(a):return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1.]])
 return R(z)@np.roll(R(y),(-1,-1),(0,1))@np.roll(R(x),(1,1),(0,1))
def local(g):return [T(*n.get('translation',[0]*3),r=mat(n.get('rotation',[0,0,0,1]))) for n in g['nodes'][:49]]
def hierarchy(g):return {i:p for p,n in enumerate(g['nodes']) for i in n.get('children',[])}
def world(g,l):
 p=hierarchy(g);a=[]
 for i,t in enumerate(l):a.append(a[p[i]]@t if i in p else t)
 return np.array(a)
