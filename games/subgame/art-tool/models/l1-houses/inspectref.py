import json,struct,numpy as np,sys
def read(path):
 f=open(path,'rb');f.seek(12);n=struct.unpack('<I',f.read(4))[0];f.read(4); doc=json.loads(f.read(n));f.read(8);data=f.read()
 def acc(j):
  d=doc['accessors'][j];v=doc['bufferViews'][d['bufferView']];n={'VEC2':2,'VEC3':3,'SCALAR':1}[d['type']]
  return np.frombuffer(data,{5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[d['componentType']],d['count']*n,v.get('byteOffset',0)+d.get('byteOffset',0)).reshape(-1,n)
 return doc,acc,data
if __name__=='__main__':
 for name in sys.argv[1:]:
  d,a,data=read('refs/'+name+'.glb')
  print(name,d['nodes'])
  for mesh in d['meshes']:
   print(mesh.get('name'))
   for p in mesh['primitives']:
    v=a(p['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
    i=a(p['indices']).reshape(-1,3) if 'indices'in p else np.arange(len(v)).reshape(-1,3)
    groups={}
    for t in i:
     keys=[tuple(x.round(4)) for x in v[t]]
     s=set(keys)
     for k in keys:s.update(groups.get(k,[]))
     for k in s:groups[k]=s
    print(d['materials'][p.get('material',0)].get('name'),len(i),v.min(0).round(3),v.max(0).round(3))
    for s in {id(s):s for s in groups.values()}.values():
     q=np.array(list(s))
     print(len(s), *(str(x.round(3).tolist()) for x in [q.mean(0),q.min(0),q.max(0)]))
