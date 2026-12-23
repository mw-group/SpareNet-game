import numpy as np, json, struct, glob,sys
def read(fn):
 b=open(fn,'rb').read()
 k=struct.unpack_from('<I',b,12)[0]
 j=json.loads(b[20:20+k])
 def get(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
  t={5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']]
  return np.frombuffer(b,t,count=a['count']*{'SCALAR':1,'VEC3':3,'VEC2':2}[a['type']],offset=k+28+v.get('byteOffset',0)+a.get('byteOffset',0))
 for m in j['meshes']:
  for p in m['primitives']:
   v=get(p['attributes']['POSITION']).reshape(-1,3)[:,[0,2,1]]*[1,-1,1]
   f=get(p['indices']).reshape(-1,3)
   a,ids=np.unique(v.round(5),axis=0,return_inverse=True);f=ids.flatten()[f]
   groups=[]
   for tri in f:
    s=set(tri)
    for q in groups[:]:
     if s&q: s.update(q);groups.remove(q)
    groups.append(s)
   yield m['name'],a,f,groups
if __name__=='__main__':
 for fn in sorted(glob.glob('refs/*.glb')):
  print(fn)
  for name,v,f,groups in read(fn):
   print(name,len(f),'tris',len(v),'verts')
   for i,g in enumerate(groups):
    a=v[list(g)]
    def fmt(x):return ' '.join('%6.3f'%r for r in x)
    print('%2d %3d'%(i,len(g)),fmt(a.min(0)),' | ',fmt(a.max(0)))
    if fn.split('/')[1][:-4] in sys.argv[1:]:
     print(' '.join(','.join('%g'%r for r in x) for x in a.round(3)))
