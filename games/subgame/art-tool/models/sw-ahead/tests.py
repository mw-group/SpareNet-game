"""Integrity tests on what will actually load in the engine."""
from common import *
from mathutils.bvhtree import BVHTree
def validate():
 g,b=unglb('out/sw-ahead.glb')
 assert [m['name'] for m in g['meshes']]==['body','sword']
 assert g['skins']==hero['skins']
 assert np.array_equal(acc(g,b,0),acc(hero,hbin,0))
 assert all(g['nodes'][i]==hero['nodes'][i] for i in joints)
 assert len(g['images'])==len(g['materials'])==len(g['textures'])==1
 assert g['images'][0]['mimeType']=='image/jpeg'
 assert 'KHR_materials_unlit' in g['materials'][0]['extensions']
 assert all(s['interpolation']=='LINEAR' for clip in g['animations'] for s in clip['samplers'])
 count=0
 uvs=[];tris=[]
 for m in g['meshes']:
  p=m['primitives'][0]
  F=acc(g,b,p['indices']).reshape(-1,3)
  count+=len(F)
  a={k:acc(g,b,i) for k,i in p['attributes'].items()}
  assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
  assert all(np.isfinite(x).all() for x in a.values())
  assert np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1,atol=1e-5)
  assert np.allclose(a['WEIGHTS_0'].sum(1),1)
  if m['name']=='sword':
   assert len(F)<=150
   assert (a['WEIGHTS_0'][:,0]==1).all() and (a['JOINTS_0'][:,0]==names.index('gripR')).all()
  U=a['TEXCOORD_0']
  assert U.min()>=0 and U.max()<=1
  assert (np.abs(np.linalg.det(U[F[:,1:]]-U[F[:,:1]]))>1e-10).all()
  tris.extend((F.astype(int)+len(uvs)).tolist())
  uvs.extend([(float(u),float(v),0.) for u,v in U])
 assert 3300<=count<=3500
 tree=BVHTree.FromPolygons(uvs,tris,all_triangles=True)
 bad=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(tris[i])&set(tris[j])]
 print('UV crossings',len(bad))
 assert not bad
 clips=motionfile(g,b)
 assert {n:round(t*30) for n,(t,c) in clips.items()}==dict(stay=180,talk=120,stand=60,flinch=36)
 for n,(t,C) in clips.items():
  assert set(c[0] for c in C)==set(names)
  for k,path,ts,vs in C:
   assert np.allclose(ts,np.arange(len(ts))/30)
   if k=='root':assert np.array_equal(vs,np.broadcast_to(vs[0],vs.shape))
   if n in ['stay','talk']:
    assert np.allclose(vs[0],vs[-1],atol=1e-6)
    assert np.allclose(vs[1]-vs[0],vs[-1]-vs[-2],atol=1e-6)
  if n!='stand':
   tracks=np.array([[v0@conv for k,(v0,M) in world(sample(clips,n,i/30)).items() if k in ('hips','toeL','toeR','footR','footL')] for i in range(round(t*30)+1)])
   print(n,'foot and seat excursion in mm', 1000*np.max(np.linalg.norm(tracks-tracks[0],axis=2)))
   assert np.linalg.norm(tracks-tracks[0],axis=2).max()<.005
 talk=palette(sample(clips,'talk',0))
 for n,t in [('flinch',0),('flinch',1.2),('stand',0)]:
  assert np.max(abs(palette(sample(clips,n,t))-talk))<1e-5
 err=np.max(abs(palette(sample(clips,'stand',2))-palette(sample(moves,'ready',0))))
 print('ready transform deviation',err)
 assert err<1e-5
 print('verified',count,'triangles',len(names),'joints',len(clips),'motions')
