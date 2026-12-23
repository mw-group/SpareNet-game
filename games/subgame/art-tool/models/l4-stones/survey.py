import numpy as np, struct, json, glob, sys
def read(path):
 b=open(path,'rb').read()
 sz=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+sz])
 def a(i):
  v=j['accessors'][i]; q=j['bufferViews'][v['bufferView']]; d={5126:'f',5125:'I',5123:'H',5121:'B'}[v['componentType']];s={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[v['type']]
  return np.ndarray((v['count'],s),dtype=d,buffer=b, offset=28+sz+v.get('byteOffset',0)+q.get('byteOffset',0),strides=(q.get('byteStride',s*np.dtype(d).itemsize),np.dtype(d).itemsize))
 for m in j['meshes']:
  for p in m['primitives']:
   x=a(p['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1];f=a(p['indices']).reshape(-1,3)
   yield x,f
def parts(x,f):
 pts,ii=np.unique(x.round(4),axis=0,return_inverse=True);f=ii.reshape(-1)[f];l=np.arange(len(pts))
 for _ in range(50):
  b=l.copy();np.minimum.at(l,f,l[f].min(axis=1)[:,None]);l=l[l]
  if np.array_equal(b,l):break
 return [pts[l==i] for i in np.unique(l)]
def fmt(p):return ' '.join('%5.2f'%r for r in p)
if __name__=='__main__':
 for name in sorted(glob.glob('refs/*.glb')):
  if sys.argv[1:] and not any(s in name for s in sys.argv[1:]):continue
  print(name)
  for x,f in read(name):
   pp=parts(x,f);print(len(pp))
   for p in sorted(pp,key=lambda p:-np.prod(p.ptp(0) if hasattr(p,'ptp') else np.ptp(p,0)))[:35]: print('%3s'%len(p),fmt(p.min(0)),' / ',fmt(p.max(0)))
