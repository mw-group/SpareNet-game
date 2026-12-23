import numpy as np,struct,json,sys
def read(p):
 b=open(p,'rb').read(); end=20+struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:end]);data=b[end+8:]
 def get(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[a['type']]; t=np.dtype({5126:'f',5125:'I',5123:'H',5121:'B'}[a['componentType']]);return np.ndarray((a['count'],n),t,buffer=data,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',n*t.itemsize),t.itemsize))
 a=j['meshes'][0]['primitives'][0];q={k:get(v) for k,v in a['attributes'].items()};x,y,z=q['POSITION'].T; v=np.stack([x,-z,y],1);f=get(a['indices']).reshape(-1,3);return v,f,q,j,data
def shells(v,f):
 parent={}
 def find(x):
  r=parent.setdefault(x,x)
  if r!=x:parent[x]=r=find(r)
  return r
 ids=[tuple(a) for a in v.round(4)]
 for a,b,c in f:
  for i in [b,c]:parent[find(ids[i])]=find(ids[a])
 gr={}
 for i,k in enumerate(ids):gr.setdefault(find(k),[]).append(i)
 return list(gr.values())
if __name__=='__main__':
 for nm in sys.argv[1:]:
  v,f,q,j,d=read('refs/m2-'+nm+'.glb')
  print(nm,len(f),q.keys())
  for i,g in enumerate(shells(v,f)):
   a=v[g]; print(i,len(g), ' '.join('%.2f..%.2f'%(l,r) for l,r in zip(a.min(0),a.max(0))), *(np.round(q[t][g[0]],2) for t in q if 'COLOR' in t))
