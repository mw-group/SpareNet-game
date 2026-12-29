import json,struct,numpy as np
def load(path):
 f=open(path,'rb')
 f.seek(12); l,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(l))
 f.read(8);blob=f.read()
 def data(id):
  a=j['accessors'][id];b=j['bufferViews'][a['bufferView']];shape=(a['count'],dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']])
  t=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']])
  return np.ndarray(shape,dtype=t,buffer=blob,offset=b.get('byteOffset',0)+a.get('byteOffset',0),strides=(b.get('byteStride',shape[1]*t.itemsize),t.itemsize))
 return j,data
if __name__=='__main__':
 import collections
 j,data=load('refs/cv-grey.glb')
 for n in j['nodes']:
  if n['name'] not in ['room-turbine','room-tunnel','room-canal','room-dock','room-yard','room-sluice']:continue
  m=j['meshes'][n['mesh']]['primitives'][0]
  v=data(m['attributes']['POSITION']);f=v[data(m['indices']).reshape(-1,3)]
  print(n['name'],v.min(0),v.max(0))
  nor=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])
  for ax in [1,0,2]:
   c=collections.Counter()
   for a,b in zip(f,nor):
    if np.ptp(a[:,ax])<.0001:c[round(float(a[0,ax]),3),int(np.sign(b[ax]))]+=float(abs(b[ax])/2)
   print(ax,sorted((x*sx if False else x,sx,round(ar,2)) for (x,sx),ar in c.items() if ar>2))
