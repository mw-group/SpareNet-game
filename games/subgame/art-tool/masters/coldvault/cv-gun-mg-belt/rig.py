import json, struct, numpy as np, math
def readglb(fn):
 b=open(fn,'rb').read()
 n=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+n]),b[28+n:]
def access(g,b,i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 dt={5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']]
 return np.frombuffer(b,dtype=dt,count=a['count']*{'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16,'SCALAR':1}[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
def trans(t=(0,0,0),q=(0,0,0,1)):
 x,y,z,w=map(float,q)
 return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),t[0]],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),t[1]],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y),t[2]],[0,0,0,1.]])
g,b=readglb('refs/vm-rifle-carbine.glb')
names=[n['name'] for n in g['nodes'][:49]]
parents={i:j for j,n in enumerate(g['nodes']) for i in n.get('children',[])}
def worlds(m):
 r=[]
 for i,t in enumerate(m):r.append(t if i==0 else r[parents[i]]@t)
 return np.array(r)
def ref(a=None,f=0):
 ns=[dict(n) for n in g['nodes'][:49]]
 if a:
  an=next(x for x in g['animations'] if x['name']==a)
  for ch in an['channels']:
   k=ch['target'];ar=access(g,b,an['samplers'][ch['sampler']]['output'])
   ns[k['node']][k['path']]=ar[min(len(ar)-1,f)]
 return worlds([trans(n['translation'],n['rotation']) for n in ns])
rest=ref()
if __name__=='__main__':
 np.set_printoptions(precision=4,suppress=True)
 for a in [None,'idle','aim-idle','run','look']:
  r=ref(a,30 if a=='look' else 0)
  print(a,r[0],r[38])
  print([(names[i],(r[i,:3,3]*1000).round(1).tolist()) for i in [2,3,4,5,8,17,20,21,22,23,24,25,26,35,38,39,45,47]])
 print('ibm',access(g,b,0)[38].reshape(4,4).T)
