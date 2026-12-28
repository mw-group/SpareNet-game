import numpy as np,struct,json
from pathlib import Path
def load(path):
 d=Path(path).read_bytes()
 n=struct.unpack_from('<I',d,12)[0]
 g=json.loads(d[20:20+n])
 def acc(i):
  a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']];c=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']]
  return np.ndarray((a['count'],c),dtype={5121:'u1',5123:'u2',5125:'u4',5126:'f4'}[a['componentType']],buffer=d,offset=28+n+v.get('byteOffset',0)+a.get('byteOffset',0))
 return g,acc,d[28+n:]
def shell(P,F):
 lookup={}
 for indexes in F:
  r=set.union(*[lookup.get(i,{i}) for i in indexes])
  for i in r:lookup[i]=r
 return sorted([np.array(list(r)) for i,r in lookup.items() if i==min(r)],key=lambda r:P[r,2].mean())
if __name__=='__main__':
 for f in ['hut','isle','lighthouse','tide']:
  g,acc,d=load('refs/'+f+'.glb')
  for o in g['nodes']:
   p=g['meshes'][o['mesh']]['primitives'][0]
   a=p['attributes']
   P=acc(a['POSITION'])[:,[0,2,1]]*[1,-1,1]
   C=acc(a['COLOR_0'])
   _,I,J=np.unique(P.round(5),axis=0,return_index=True,return_inverse=True)
   F=J.ravel()[acc(p['indices']).reshape(-1,3)]
   print(f,o['name'],'xyz blender')
   for r in shell(P[I],F):
    q=P[I][r]
    color=(np.clip(C[I][r].mean(0),0,1)**(1/2.2)*255).astype(int)
    print(len(r),'%02x%02x%02x'%tuple(color[:3]),' '.join('%5.2f:%5.2f'%(u,v) for u,v in zip(q.min(0),q.max(0))))
