from motion import *
from collections import Counter
def verify(g):
 tot=0;bounds=[]
 for ob in g.j['meshes']:
  p=ob['primitives'][0];ind=g.arr(p['indices']).reshape(-1,3);tot+=len(ind);at=p['attributes']
  v=g.arr(at['POSITION'])*1000;n=g.arr(at['NORMAL']);uv=g.arr(at['TEXCOORD_0'])*4096
  if 'WEIGHTS_0' in at:
   assert np.all(g.arr(at['WEIGHTS_0']).sum(1)==1)
  assert np.isfinite(v).all() and np.isfinite(uv).all()
  bounds.append(v)
  r=v[ind];u=uv[ind];a=r[:,1]-r[:,0];b=r[:,2]-r[:,0]
  ar=np.linalg.norm(np.cross(a,b),axis=1);px=abs(np.linalg.det(u[:,1:]-u[:,:1]))
  lengths=np.linalg.norm(r-np.roll(r,1,1),axis=2)
  verts,ix=np.unique(v,axis=0,return_inverse=True)
  edges=ix[ind];edges=Counter(tuple(sorted(z)) for z in zip(edges.ravel(),np.roll(edges,1,axis=1).ravel()))
  print(ob['name'],len(ind),'area',round(ar.min(),3),'uv0',(px<.0001).sum(),'short',np.round(lengths.min(),2),'norm',np.round(np.linalg.norm(n,axis=1).min(),3),'px/cm',round(10*np.sqrt(px.sum()/ar.sum()),1),'open',sum(1 for i in edges.values() if i==1),'nm',sum(1 for i in edges.values() if i>2))
 print('TOTAL',tot, 'bounds',np.concatenate(bounds).min(0),np.concatenate(bounds).max(0))
 i=g.j['bufferViews'][g.j['images'][0]['bufferView']];start=i.get('byteOffset',0);return g.b[start:start+i['byteLength']]
if __name__=='__main__':
 vm=GL('out/vm-sniper-bolt.glb');w=GL('out/w-sniper-bolt.glb')
 assert verify(vm)==verify(w)==Path('tmp/oxide.jpg').read_bytes()
 assert vm.ns[:49]==arms.ns[:49] and (vm.arr(vm.j['skins'][0]['inverseBindMatrices'])==arms.arr(0)).all()
 for n,f in frames.items():
  m=np.array([mats(vm,n,i) for i in range(f+1)])
  assert np.max(abs(m-np.array([pose(n,i) for i in range(f+1)])))<.005
  for t in [0,f]:
   if (n=='draw' and t==0) or (n=='away' and t==f):continue
   base='aim-idle' if n in ['aim-fire','aim-idle'] or (n=='aim-in' and t==f) else 'idle'
   assert abs(m[t]-mats(vm,base,0)).max()<.002,n
  print(n,f,'ok')
