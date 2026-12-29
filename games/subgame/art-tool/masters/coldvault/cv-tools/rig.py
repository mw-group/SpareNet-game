import struct,json,math,os
import numpy as np

def glb(file):
 b=open(file+'.glb','rb').read()
 n=struct.unpack_from('<I',b,12)[0]
 g=json.loads(b[20:20+n])
 b=b[28+n:]
 def read(i):
  a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]
  return np.frombuffer(b,dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]).reshape(a['count'],-1)
 return g,read,b
def mat(p,q):
 x,y,z,w=map(float,q)
 return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),p[0]],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),p[1]],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y),p[2]],[0,0,0,1.]])
g,acc,data=glb('refs/vm-rifle-carbine')
nodes=g['nodes'][:49]; names=[n['name'] for n in nodes]
par={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
def globalsOf(l):
 m=[]
 for i,(t,q) in enumerate(l):
  a=mat(t,q);m.append(m[par[i]]@a if i else a)
 return np.array(m)
rest=globalsOf([(n['translation'],n['rotation']) for n in nodes])
def anim(a,k,reader=acc):
 loc=[[n['translation'],n['rotation']] for n in nodes]
 for c in a['channels']:
  t=c['target'];loc[t['node']][int(t['path']=='rotation')]=reader(a['samplers'][c['sampler']]['output'])[k]
 return globalsOf(loc)
conv=np.array([[-1.,0,0,0],[0,0,1.,0],[0,1.,0,0],[0,0,0,1]])
if __name__=='__main__':
 for m in [rest,anim(g['animations'][0],0)]:
  for i in range(49):
   print(names[i],np.round((conv@m[i])[:3,3]*1000).astype(int),np.round((conv@m[i])[:3,1]*100).astype(int))
 print(g['accessors'][0],np.max(abs(rest@acc(0).reshape(-1,4,4).transpose(0,2,1)-np.eye(4))))
