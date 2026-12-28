import numpy as np,json,struct
from collections import defaultdict
b=open('refs/room1.glb','rb').read()
l=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+l]);blob=b[28+l:]
def accessor(i):
 a=g['accessors'][i]
 return np.frombuffer(blob,dtype='f' if a['componentType']==5126 else 'H',offset=g['bufferViews'][a['bufferView']]['byteOffset'],count=a['count']*(1 if a['type']=='SCALAR' else 3)).reshape(-1,3)
for j in [0,4]:
 v=accessor(j)[:,[0,2,1]]*[1,-1,1]; v=v.round(5)
 col=accessor(j+2);f=accessor(j+3)
 ix=np.unique(v,axis=0,return_inverse=True)[1].flatten();p=np.arange(ix.max()+1)
 def find(i):
  while p[i]!=i:i=p[i]
  return i
 for a,c,d in ix[f]:
  p[find(c)]=p[find(d)]=find(a)
 groups=defaultdict(list)
 for i in range(len(v)):groups[find(ix[i])].append(i)
 def fmt(a):return ','.join('%g'%x for x in a.round(4))
 print('groups',len(groups))
 def scol(c):return '#'+''.join('%02x'%round(x*255) for x in np.where(c<.00313,c*12.92,c**(1/2.4)*1.055-.055))
 for i,ids in enumerate(groups.values()):
  m=v[ids].min(0);x=v[ids].max(0);c=np.unique(col[ids],axis=0)
  print(i,len(ids),fmt(m),fmt(x),fmt(x-m),len(c),' '.join(map(scol,c[:4])))
