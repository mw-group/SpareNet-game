import glob,struct,json,numpy as np
def parse(f):
 a=open(f,'rb').read()
 size=struct.unpack_from('<I',a,12)[0]
 g=json.loads(a[20:20+size])
 def read(i):
  ac=g['accessors'][i]; bv=g['bufferViews'][ac['bufferView']]
  return np.frombuffer(a,dtype={5126:'f',5123:'H',5125:'I',5121:'B'}[ac['componentType']],count=ac['count']*{'VEC3':3,'SCALAR':1,'VEC2':2,'VEC4':4}[ac['type']],offset=28+size+bv.get('byteOffset',0)+ac.get('byteOffset',0)).reshape(ac['count'],-1)
 return g,read
def shells(v,ix):
 _,ids=np.unique(v.round(5),return_inverse=True,axis=0)
 c=ids.flatten()
 while True:
  n=c.copy()
  for p in ix: c[p]=c[p].min()
  np.minimum.at(n,ids.flatten(),c)
  n=n[ids.flatten()]
  if np.array_equal(n,c):break
  c=n
 return [np.where(c==i)[0] for i in np.unique(c)]
if __name__=='__main__':
 for f in sorted(glob.glob('refs/*.glb')):
  g,read=parse(f)
  for m in g['meshes']:
   for p in m['primitives']:
    print(f,m['name'])
    v=read(p['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
    co=read(p['attributes']['COLOR_0'])[:,:3]
    if co.dtype!=np.float32:co=co/np.iinfo(co.dtype).max
    for s in shells(v,read(p['indices']).reshape(-1,3)):
     print(len(s),*[(np.round(x,3)).tolist() for x in [v[s].min(0),v[s].max(0)]],'%02x%02x%02x'%tuple((np.mean(co[s],axis=0)**(1/2.2)*255).astype(int)))
