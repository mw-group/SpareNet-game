import json, struct, numpy as np, math, os, sys
from math import sin,cos,pi,sqrt,radians
def readgl(file):
 b=open(file,'rb').read()
 n=struct.unpack_from('<I',b,12)[0]
 d=json.loads(b[20:20+n]); data=b[28+n:]
 def read(i):
  a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]
  m={'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']]
  return np.frombuffer(data,{5126:'<f',5123:'<H',5121:'B',5125:'<I'}[a['componentType']],a['count']*m,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,m).astype(float)
 def image(i):
  v=d['bufferViews'][d['images'][i]['bufferView']];o=v.get('byteOffset',0)
  return data[o:o+v['byteLength']]
 return d,read,image
def mat(q):
 x,y,z,w=q
 return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
def tf(v=(0,0,0),r=np.eye(3)):
 a=np.eye(4);a[:3,:3]=r;a[:3,3]=v;return a
def unit(v):
 return v/max(np.linalg.norm(v),1e-9)
def pos(t):
 return t[:3,3]
def rot(t):
 return t[:3,:3]
def point(t,v):
 return rot(t)@v+pos(t)
def pts(t,a):
 return a@rot(t).T+pos(t)
def inv(t):
 return tf(-rot(t).T@pos(t),rot(t).T)
def rx(d):
 c,s=cos(radians(d)),sin(radians(d));return np.array([[1.,0,0],[0,c,-s],[0,s,c]])
def ry(d):
 c,s=cos(radians(d)),sin(radians(d));return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(d):
 c,s=cos(radians(d)),sin(radians(d));return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
root=np.array([[-1.,0,0],[0,0,1],[0,1,0]])
arms,readarms,armtex=readgl('refs/arms-police.glb')
names=[n['name'] for n in arms['nodes'][:49]]
parents={names[i]:n['name'] for n in arms['nodes'][:49] for i in n.get('children',[])}
local={n['name']:tf(np.array(n['translation'])*1000,mat(n['rotation'])) for n in arms['nodes'][:49]}
rest={'view':np.eye(4)}
for k in names[1:]:rest[k]=rest[parents[k]]@local[k]
if __name__=='__main__':
 for k in names[:38]:
  b=rest[k];print(k, np.round(pos(b),1),np.round(rot(b)[:,1],2), 'in hand',np.round(pos(inv(rest['hand.'+k[-1]])@b),1) if k[-1] in 'LR' else '')
 print(arms['meshes'][0]['primitives'],arms['skins'][0])
