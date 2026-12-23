import numpy as np,struct,json,glob,sys
def read(f):
 b=open(f,'rb').read()
 n=struct.unpack_from('<I',b,12)[0]
 j=json.loads(b[20:20+n])
 def a(i):
  e=j['accessors'][i];v=j['bufferViews'][e['bufferView']]
  return np.frombuffer(b, {5126:'f',5123:'H',5125:'I',5121:'B'}[e['componentType']],count=e['count']*dict(SCALAR=1,VEC3=3,VEC2=2)[e['type']],offset=28+n+v.get('byteOffset',0)+e.get('byteOffset',0)).reshape(e['count'],-1)
 p=j['meshes'][0]['primitives'][0]
 return a(p['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1],a(p['indices']).reshape(-1,3)
if __name__=='__main__':
 for f in sorted(glob.glob('refs/*glb')):
  vs,t=read(f); print(f,len(vs),len(t))
  def fmt(v):return ' '.join('%5.2f'%x for x in v)
  for i in range(0,len(vs),24):
   w=vs[i:i+24]; print('%3d'%i,fmt(w.min(0)),' to ',fmt(w.max(0)),'   ',fmt(w.mean(0)))
