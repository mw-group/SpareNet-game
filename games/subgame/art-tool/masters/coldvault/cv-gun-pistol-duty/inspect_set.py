"""Independent inspection of the actual exported GLB streams and their predecessors."""
from shared import *
def dimensions(frame):
 off=frame.index(b'\xff\xc0')
 return struct.unpack_from('>HH',frame,off+5)
def positions(doc,get):
 return np.concatenate([get(p['attributes']['POSITION']) for m in doc['meshes'] for p in m['primitives']])
def test():
 maps=None
 for prefix,budget in [('vm',22500),('w',7000)]:
  path=prefix+'-pistol-duty.glb'
  new,r,pic=readgl('out/'+path)
  old,read,_=readgl('out-low/'+path)
  images=[pic(i) for i in range(3)]
  if maps is None:maps=images
  assert images==maps and all(dimensions(q)==(4096,4096) for q in images)
  assert [n['name'] for n in old['nodes']]==[n['name'] for n in new['nodes']]
  p0=positions(old,read)*1.e3;p1=positions(new,r)*1.e3
  print(prefix,'bounds (mm)',p1.min(0).round(4),p1.max(0).round(4),'change (mm)',(np.ptp(p1,axis=0)-np.ptp(p0,axis=0)).round(5))
  assert np.max(abs(np.ptp(p1,axis=0)/np.ptp(p0,axis=0)-1))<.05
  count=0;groups=0
  for mesh in new['meshes']:
   prim=mesh['primitives'][0]
   attributes={k:r(q) for k,q in prim['attributes'].items()}
   f=r(prim['indices']).astype(int).reshape(-1,3)
   count+=len(f)
   pos=attributes['POSITION']
   uv=attributes['TEXCOORD_0'][f]
   norm=attributes['NORMAL'];t=attributes['TANGENT']
   assert 'COLOR_0' not in attributes and 'targets' not in prim
   assert np.all(np.abs((t[:,:3]*norm).sum(axis=1))<1.e-4)
   d,e=np.diff(uv,axis=1).transpose(1,0,2)
   signs=np.sign(d[:,0]*e[:,1]-e[:,0]*d[:,1])
   assert np.all(t[f,3]==-signs[:,None])
   if prefix=='vm':assert np.all(attributes['WEIGHTS_0']==[1,0,0,0])
   # Weld only the splits introduced by shading, tangent and UV discontinuities.
   xyz,vids=np.unique(pos,axis=0,return_inverse=True);ids=vids.reshape(-1)[f]
   edges=np.stack((ids,np.roll(ids,-1,1)),axis=2).reshape(-1,2)
   assert np.all(np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2)
   assert len(np.unique(edges,axis=0))==len(edges)
   labels=np.arange(len(xyz))
   for _ in range(300):
    oldids=labels.copy()
    np.minimum.at(labels,edges[:,0],labels[edges[:,1]])
    labels=labels[labels]
    if np.array_equal(oldids,labels):break
   groups+=len(set(labels))
   for j in set(labels):
    a,b,c=xyz[ids[labels[ids[:,0]]==j]].transpose(1,0,2)
    assert (a*np.cross(b,c)).sum()>0
  print(count,'triangles',groups,'watertight shells')
  assert groups==8 and count<=budget
  if prefix=='vm':
   assert new['nodes'][:49]==old['nodes'][:49]==arms['nodes'][:49]
   assert np.array_equal(read(old['skins'][0]['inverseBindMatrices']),r(new['skins'][0]['inverseBindMatrices']))
   assert len(new['animations'])==len(old['animations'])==11
   for a,b in zip(new['animations'],old['animations']):
    assert a['name']==b['name'] and a['channels']==b['channels']
    err=max(np.max(abs(r(aa[key])-read(bb[key]))) for aa,bb in zip(a['samplers'],b['samplers']) for key in ('input','output'))
    print(a['name'],'maximum key change',err)
    assert err<1.e-6
  else:assert 'skins' not in new and len(new['meshes'])==1 and 'animations' not in new
 print('PASS / GLB streams and original motion')
if __name__=='__main__':test()
