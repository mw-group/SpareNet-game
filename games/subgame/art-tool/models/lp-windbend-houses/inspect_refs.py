import json,struct,glob,numpy as np
def glb(path):
 b=open(path,'rb').read()
 n=struct.unpack_from('<I',b,12)[0]
 j=json.loads(b[20:20+n])
 def a(i):
  t=j['accessors'][i]; v=j['bufferViews'][t['bufferView']]
  return np.frombuffer(b,dtype={5126:'f',5123:'H',5121:'B',5125:'I'}[t['componentType']],offset=n+28+v.get('byteOffset',0)+t.get('byteOffset',0),count=t['count']*dict(VEC3=3,VEC4=4,VEC2=2,SCALAR=1)[t['type']]).reshape(t['count'],-1)
 return j,a
if __name__=='__main__':
 for f in sorted(glob.glob('refs/*.glb')):
  j,a=glb(f)
  print(f)
  for m in j['meshes']:
   p=m['primitives'][0]
   print(m['name'],p)
   v=a(p['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
   print(v.min(0).round(4),v.max(0).round(4))
   c=a(p['attributes']['COLOR_0'])
   grp=[{i} for i in range(len(v))]
   d={}
   for i,pt in enumerate(v):
    grp[i]=d.setdefault(tuple(pt),set());grp[i].add(i)
   for t in a(p['indices']).reshape(-1,3):
    g=set().union(*(grp[i] for i in t))
    for i in g:grp[i]=g
   for l in dict.fromkeys(tuple(sorted(g)) for g in grp):
    vv=v[list(l)]
    print('%3d'%len(l),tuple(int(x) for x in 255*(c[list(l)].max(0)[:3]/65535)**.454),vv.min(0).round(3),vv.max(0).round(3))
