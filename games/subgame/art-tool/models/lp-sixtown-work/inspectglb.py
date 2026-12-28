import numpy as np,glob,struct,json
def read(path):
 b=open(path,'rb').read();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);buf=b[n+28:]
 def data(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];return np.frombuffer(buf, {5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']],count=a['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
 return g,data,buf
def islands(p,f):
 sets={tuple(x):{tuple(x)} for x in p}
 for face in f:
  a,b,c=[sets[tuple(p[i])] for i in face]
  if a is b and b is c:continue
  s=a|b|c
  for v in s:sets[v]=s
 return [np.array(s) for s in {id(q):list(q) for q in sets.values()}.values()]
if __name__=='__main__':
 for fn in sorted(glob.glob('refs/*.glb')):
  g,d,buf=read(fn)
  for m in g['meshes']:
   print(fn,m['name'])
   t=m['primitives'][0];p=d(t['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1];f=d(t['indices']).reshape(-1,3)
   col=(np.clip(d(t['attributes']['COLOR_0']),0,1)**(1/2.2)*255).astype(int)
   for q in islands(p,f):
    print(len(q),q.min(0).round(3),q.max(0).round(3),'#%02x%02x%02x'%tuple(col[next(i for i,v in enumerate(p) if np.all(v==q[0]))][:3]))
