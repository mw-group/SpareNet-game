import struct,json,numpy as np
def readglb(fn):
 data=open(fn,'rb').read()
 n=struct.unpack_from('<I',data,12)[0]
 d=json.loads(data[20:20+n]);b=data[28+n:]
 def acc(i):
  a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]
  s={'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']]
  return np.frombuffer(b,dtype={5126:'f',5123:'H',5121:'B',5125:'I'}[a['componentType']],count=a['count']*s,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,s)
 return d,acc,b
if __name__=='__main__':
 d,acc,b=readglb('refs/crust.glb')
 for m in d['meshes']:
  p=m['primitives'][0];a=p['attributes']
  v=acc(a['POSITION']); f=acc(p['indices']).reshape(-1,3)
  vs=[{i} for i in range(len(v))]
  for tri in f:
   g=set.union(*[vs[i] for i in tri])
   for j in g:vs[j]=g
  print(m['name'])
  for s in sorted(set(tuple(g) for g in vs),key=len,reverse=True):
   vv=v[list(s)]
   print(len(s),np.round(vv.min(0),3),np.round(vv.max(0),3))
 for ani in d['animations']:
  print(ani['name'])
  for c in ani['channels']:
   j=c['target']['node']; s=ani['samplers'][c['sampler']];v=acc(s['output'])
   if np.max(np.ptp(v,0))>.01 and c['target']['path']!='translation':
    print(d['nodes'][j]['name'],c['target']['path'][0], np.round(np.min(v,0),2),np.round(np.max(v,0),2),len(v))
