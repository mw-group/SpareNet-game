import json,struct,numpy as np
for name in ('arc','coach','pistol'):
 d=open('refs/hold-'+name+'.glb','rb').read()
 size=struct.unpack_from('<I',d,12)[0]
 j=json.loads(d[20:20+size])
 def read(a):
  a=j['accessors'][a];v=j['bufferViews'][a['bufferView']]
  w={'VEC3':3,'SCALAR':1,'VEC4':4}[a['type']]
  return np.frombuffer(d,{5126:'f',5121:'B',5123:'H',5125:'I'}[a['componentType']],a['count']*w,28+size+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,w)
 for m in j['meshes']:
  p=m['primitives'][0]
  V=read(p['attributes']['POSITION'])[:,[0,2,1]]*1000
  C=read(p['attributes']['COLOR_0'])
  parent=list(range(len(V)))
  def link(a):
   if a!=parent[a]:parent[a]=link(parent[a])
   return parent[a]
  seen={}
  for i,v in enumerate(V):
   s=tuple(v.round(2))
   if s in seen:parent[i]=seen[s]
   seen[s]=i
  for a,b,c in read(p['indices']).reshape(-1,3):
   for v in (b,c):parent[link(v)]=link(a)
  print(name,m['name'],V.shape,C.shape)
  for h in sorted(set(map(link,range(len(V))))):
   ids=[i for i in range(len(V)) if link(i)==h]
   s=V[ids];print('  %4d'%len(ids),np.round(s.min(0)).astype(int),np.round(s.max(0)).astype(int),np.round(C[ids,:3].mean(0),3))
