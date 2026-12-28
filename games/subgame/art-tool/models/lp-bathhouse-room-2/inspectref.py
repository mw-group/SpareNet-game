import numpy as np,struct,json,collections
f=open('refs/room2.glb','rb').read()
size=struct.unpack_from('<I',f,12)[0]
g=json.loads(f[20:20+size])
def acc(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 return np.frombuffer(f,np.float32 if a['componentType']==5126 else np.uint16,count=a['count']*(3 if a['type']=='VEC3' else 1),offset=28+size+v['byteOffset']).reshape(-1,3)
def xyz(pts):
 return pts[:,[0,2,1]]*[1,-1,1]
P=xyz(acc(0));N=xyz(acc(1));C=acc(2);F=acc(3)
col=np.rint(np.clip((1.055*np.maximum(C,0)**(1/2.4)-.055)*255,0,255)).astype(int)
def hexcol(c):return '%02x%02x%02x'%tuple(c)
def components(pts,faces):
 p=np.unique(pts.round(5),axis=0,return_inverse=True)[1].flatten()
 f=p[faces]
 a=np.arange(p.max()+1)
 while True:
  b=a.copy()
  vals=b[f].min(axis=1)
  for i in range(3):np.minimum.at(a,f[:,i],vals)
  a=a[a]
  if (a==b).all():break
 ids=a[f[:,0]]
 return sorted([faces[ids==i] for i in set(ids)],key=lambda f: -np.linalg.norm(np.ptp(pts[f.flatten()],axis=0)))
parts=components(P,F)
def st(p):
 return ' '.join('%6.3f'%v for v in p)
if __name__=='__main__':
 print(len(parts))
 for i,faces in enumerate(parts):
  v=faces.flatten()
  print('%4d %5d'%(i,len(faces)),st(P[v].min(0)),st(P[v].max(0)),hexcol(col[v].mean(0).astype(int)))
 print('lights')
 for faces in components(xyz(acc(4)),acc(7)):
  p=xyz(acc(4))[faces.flatten()]
  print(st(p.min(0)),st(p.max(0)))
