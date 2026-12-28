import numpy as np, json, struct
def read_glb(path):
 b=open(path,'rb').read()
 end=20+struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:end]);data=b[end+8:]
 def attr(i):
  a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]
  dt={5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']]
  size={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16,'VEC2':2}[a['type']]
  return np.frombuffer(data,dtype=dt,offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=size*a['count']).reshape(-1,size)
 return j,attr,data
if __name__=='__main__':
 j,attr,d=read_glb('refs/kart-bolt.glb')
 for m in j['meshes']:
  p=m['primitives'][0]; a=p['attributes']; pos=attr(a['POSITION'])[:,[0,2,1]]*[1,-1,1];col=attr(a['COLOR_0']);bones=attr(a['JOINTS_0']);w=attr(a['WEIGHTS_0'])
  print(m['name'],pos.min(0),pos.max(0),len(pos),len(attr(p['indices']))/3)
  print(len(np.unique(col,axis=0)),np.unique(w,axis=0)[:10])
  sets=list(map(set,[ [i] for i in range(len(pos))]))
  for tri in [np.where((pos==q).all(1))[0] for q in np.unique(pos,axis=0)]+list(attr(p['indices']).reshape(-1,3)):
   ss=set.union(*(sets[t] for t in tri))
   for t in ss:sets[t]=ss
  for ss in sorted(set(map(frozenset,sets)),key=min):
   ix=list(ss);v=pos[ix]; c=col[ix].mean(0);c=c/65535 if c.max()>1 else c
   print(min(ss),len(ss),*(str(np.round(q,3)) for q in [v.min(0),v.max(0)]),np.round(c[:3]**.45*255).astype(int),np.unique(bones[ix,0]))
 for a in j['animations']:
  print(a['name'])
  for c in a['channels']:
   s=a['samplers'][c['sampler']];t=attr(s['input']);x=attr(s['output']);print(c['target'],t.min(),t.max(),x.min(0).round(3),x.max(0).round(3))
