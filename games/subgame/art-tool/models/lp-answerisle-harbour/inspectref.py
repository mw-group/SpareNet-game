import numpy as np, json,struct,glob
def read(path):
 raw=open(path,'rb').read()
 end=20+struct.unpack('<I',raw[12:16])[0]
 j=json.loads(raw[20:end])
 buf=raw[end+8:]
 def a(idx):
  acc=j['accessors'][idx]
  view=j['bufferViews'][acc['bufferView']]
  return np.frombuffer(buf,dtype={5123:'H',5125:'I',5126:'f',5121:'B'}[acc['componentType']],count=acc['count']*{'VEC3':3,'VEC2':2,'SCALAR':1}[acc['type']],offset=acc.get('byteOffset',0)+view.get('byteOffset',0)).reshape(acc['count'],-1)
 return j,a,buf
if __name__=='__main__':
 for path in sorted(glob.glob('refs/*.glb')):
  j,a,_=read(path)
  print(path)
  for m in j['meshes']:
   for p in m['primitives']:
    v=a(p['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
    c=a(p['attributes']['COLOR_0'])
    ind=a(p['indices']).reshape(-1,3)
    print(len(ind),v.min(0),v.max(0))
    islands={}
    for tri in ind:
     keys=[tuple(v[i]) for i in tri]; s=set(tri)
     for k in keys:s.update(islands.get(k,[]))
     for i in s:islands[tuple(v[i])]=s
    uniq={id(s):np.array(list(s)) for s in islands.values()}.values()
    for s in sorted(uniq,key=lambda s:-len(s)):
     if len(s)<4:continue
     col=(np.clip(c[s].max(0)/65535,0,1)**.45*255).astype(int)
     print('%3d'%len(s), ' '.join('%5.2f'%x for x in [*v[s].min(0),*v[s].max(0)]),'#%02x%02x%02x'%tuple(col))
