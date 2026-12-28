import numpy as np,struct,json
from pathlib import Path
def read(path):
 b=Path(path).read_bytes()
 l=struct.unpack('<I',b[12:16])[0]
 j=json.loads(b[20:20+l])
 data=b[28+l:]
 def view(i):
  v=j['bufferViews'][i]; o=v.get('byteOffset',0)
  return data[o:o+v['byteLength']]
 def att(i):
  a=j['accessors'][i]
  t={5126:'f4',5125:'u4',5123:'u2',5121:'u1'}[a['componentType']]
  ar=np.frombuffer(view(a['bufferView']),dtype=t,offset=a.get('byteOffset',0),count=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]).reshape(a['count'],-1)
  return ar
 items=[]
 for node in j['nodes']:
  mesh=j['meshes'][node['mesh']]
  for p in mesh['primitives']:
   a={k:att(v) for k,v in p['attributes'].items()}
   a['v']=a['POSITION'][:,[0,2,1]].astype(float)*[1,-1,1]
   a['f']=att(p['indices']).reshape(-1,3)
   a['info']=(node['name'],mesh['name'],j['materials'][p['material']]['name'])
   items.append(a)
 return j,items,view
def parts(v,f):
 _,ix=np.unique(v,axis=0,return_inverse=True)
 ix=ix.ravel()
 pr=list(range(len(v)))
 def root(x):
  while pr[x]!=x:x=pr[x]
  return x
 for a,b,c in ix[f]:
  pr[root(a)]=root(b)
  pr[root(c)]=root(b)
 rr=np.array([root(x) for x in ix])
 return [np.where(rr==k)[0] for k in np.unique(rr)]
if __name__=='__main__':
 import glob
 for p in sorted(glob.glob('refs/*.glb')):
  j,items,_=read(p)
  for a in items:
   print(p,a['info'])
   v,f=a['v'],a['f']
   for idx in parts(v,f):
    s=v[idx]
    lo,hi=s.min(0),s.max(0)
    print(len(s),'center',np.round((lo+hi)/2,2),'ext',np.round(hi-lo,2))
