import json,struct,glob,numpy as np,sys
def read(path):
 b=open(path,'rb').read(); t=20+struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:t]);buf=b[t+8:]
 def acc(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];return np.frombuffer(buf,{5121:'u1',5123:'u2',5125:'u4',5126:'f'}[a['componentType']],offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]).reshape(a['count'],-1)
 p=g['meshes'][0]['primitives'][0]; at=p['attributes']; x=acc(at['POSITION'])[:,[0,2,1]]*[1,-1,1];return g,buf,x,acc(p['indices']).reshape(-1,3),acc(at.get('COLOR_0',at.get('TEXCOORD_0')))
def report(path):
 g,b,x,tri,col=read(path)
 if 'seamark' in path:
  print(x[:10])
 groups={}
 for i,p in enumerate(x):groups.setdefault(tuple(col[i].round(3)),[]).append(i)
 print(path,len(groups),len(tri))
 for key,ids in groups.items():
  a=x[ids]
  f=lambda x:','.join('%g'%v for v in x.round(3))
  print(f(np.array(key)),len(a),f(a.min(0)),f(a.max(0)))
if __name__=='__main__':
 for path in sys.argv[1:]:report(path)
def pieces(path,lean=0):
 g,b,x,tri,col=read(path)
 if lean:
  c,s=np.cos(lean),np.sin(lean)
  x[:,[0,2]]=x[:,[0,2]]@np.array([[c,s],[-s,c]])
 parent={}
 def root(p):
  if p not in parent:parent[p]=p
  if p!=parent[p]:parent[p]=root(parent[p])
  return parent[p]
 pts=list(map(tuple,x.round(4)))
 for a,b,c in tri:
  for j in (b,c):parent[root(pts[j])]=root(pts[a])
 groups={}
 for i,p in enumerate(pts):groups.setdefault(root(p),[]).append(i)
 print(path,len(groups))
 for ids in groups.values():
  a=x[ids]
  f=lambda x:','.join('%g'%v for v in x.round(3))
  print(min(ids),len(ids),f(a.min(0)),f(a.max(0)),'#'+''.join('%02x'%i for i in np.round(255*col[ids].mean(0)[:3]**.45).astype(int)))
