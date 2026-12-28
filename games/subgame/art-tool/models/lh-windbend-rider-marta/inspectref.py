import numpy as np,struct,json
b=open('refs/rider-marta.glb','rb').read()
l=struct.unpack_from('<I',b,12)[0]
j=json.loads(b[20:20+l])
def acc(i):
 a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
 return np.frombuffer(b,dtype={5126:'<f4',5121:'u1',5123:'<u2'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']],offset=28+l+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
if __name__=='__main__':
 for a in j['animations']:print(a['name'],[(j['nodes'][c['target']['node']]['name'],c['target']['path'][:1],len(t:=acc(a['samplers'][c['sampler']]['input'])),round(float(t.max()),3)) for c in a['channels']])
 for m in j['meshes']:
  p=m['primitives'][0];print(p)
  x,c,k,w=[acc(p['attributes'][nm]) for nm in ('POSITION','COLOR_0','JOINTS_0','WEIGHTS_0')]
  x=x[:,[0,2,1]]*[1,-1,1]
  t=acc(p['indices']).reshape(-1,3)
  pools={}
  for tri in t:
   keyset={tuple(x[i]) for i in tri}
   inds=set.union(keyset,*[pools.get(q,set()) for q in keyset])
   for i in inds:pools[i]=inds
  for group in sorted({id(v):v for v in pools.values()}.values(),key=lambda g:-max(x[2] for x in g)):
   ids=[i for i,q in enumerate(x) if tuple(q) in group]
   a=np.array(list(group))
   if a[:,0].max()<=0:continue
   print('%10s'%j['nodes'][j['skins'][0]['joints'][k[ids[0],0]]]['name'],len(group),' '.join('%6.3f'%v for v in a.min(0)),'->',' '.join('%6.3f'%v for v in a.max(0)), '#%02x%02x%02x'%tuple(((c[ids].mean(0)/65535)**.4545*255).astype(int)))
