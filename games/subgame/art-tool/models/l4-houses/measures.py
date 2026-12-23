import numpy as np,json,struct,glob
for f in sorted(glob.glob('refs/*.glb')):
 d=open(f,'rb').read()
 l=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+l])
 def arr(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
  return np.frombuffer(d,{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],offset=28+l+v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*(3 if a['type']=='VEC3' else 1))
 m=g['meshes'][0]['primitives'][0];p=arr(m['attributes']['POSITION']).reshape(-1,3)[:,[0,2,1]]*[1,-1,1]
 _,ii,inv=np.unique(p.round(4),axis=0,return_index=True,return_inverse=True)
 t=inv.flatten()[arr(m['indices'])].reshape(-1,3)
 h=list(range(len(ii)))
 def root(a):
  while h[a]!=a:a=h[a]
  return a
 for a,b,c in t:
  h[root(b)]=root(a);h[root(c)]=root(a)
 k=np.array([root(a) for a in range(len(ii))])
 print(f,len(t))
 for a in sorted(set(k),key=lambda v:-len(p[ii[k==v]])):
  v=p[ii[k==a]];mi=v.min(0);ma=v.max(0)
  print('%3d'%len(v),' '.join('%5.2f'%x for x in (mi+ma)/2),' size',' '.join('%4.2f'%x for x in ma-mi),' z %.3f-%.3f'%(mi[2],ma[2]))
