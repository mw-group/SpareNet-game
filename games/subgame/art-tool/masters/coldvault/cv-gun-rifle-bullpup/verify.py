import numpy as np, json, os, io
from rig import *
from PIL import Image,ImageDraw
from collections import Counter
def verify():
 maps=[]
 for prefix in ['vm','w']:
  m,buf=read('out/'+prefix+'-rifle-bullpup.glb')
  imgs=[]
  for im in m['images']:
   v=m['bufferViews'][im['bufferView']];i=v['byteOffset'];x=buf[i:i+v['byteLength']]
   assert Image.open(io.BytesIO(x)).size==(4096,4096)
   imgs.append(x)
  maps.append(imgs)
  if prefix=='vm':
   assert m['nodes'][:49]==ag['nodes'][:49]
   assert np.array_equal(get(m,buf,m['skins'][0]['inverseBindMatrices']),get(ag,ab,ag['skins'][0]['inverseBindMatrices']))
   assert all(n['name'].startswith('gun-') for n in m['nodes'][49:])
   vm,vb=m,buf
  else:assert 'skins' not in m and len(m['nodes'])==1
  vlist=[];tri=0;components=0;bad=0
  for j,d in enumerate(m['meshes']):
   part=mesh(m,buf,j);p=part['POSITION'];f=part['tri'];t=part['TEXCOORD_0'][f]
   assert not any(np.isnan(a).any() for a in part.values())
   assert np.max(abs(np.linalg.norm(part['NORMAL'],axis=1)-1))<1.e-4
   assert t.min()>=0 and t.max()<=1
   delta=np.diff(t.astype(float),axis=1);bad+=np.sum(np.linalg.det(delta)>=0)
   if prefix=='vm':
    assert (part['WEIGHTS_0'].sum(1)==1).all()
    p=trans(inv(bind),p)
   else:p=trans(A,p)
   vlist.append(p);tri+=len(f)
   p,index=np.unique(p,axis=0,return_inverse=True)
   edges=Counter();adj=[set() for i in p]
   for a0,a1,a2 in index[f]:
    for u,w in ((a0,a1),(a1,a2),(a2,a0)):edges[u,w]+=1;adj[u].add(w)
   assert all(c==1 and edges[w,u]==1 for (u,w),c in edges.items())
   seen=set()
   for start in range(len(p)):
    if start not in seen:
     nodes=[start];seen.add(start);components+=1
     for node in nodes:
      for x in adj[node]:
       if x not in seen:seen.add(x);nodes.append(x)
  print(prefix,'closed shells',components,'tris',tri,'extents (mm)',np.round(np.ptp(np.concatenate(vlist),axis=0)*1000,2),'folds',bad)
  assert tri<=(32500 if prefix=='vm' else 7000)
 assert maps[0]==maps[1]
 print('All three embedded JPEGs match')
 # Load the tracks back from the binary, test every frame through the arm skin.
 arms=[]
 for i in range(2):
  ar=mesh(ag,ab,i)
  p=trans(A,ar['POSITION'])
  # proxy for sleeve termination, within 35 mm of each upper arm start plane
  rel=trans(inv(R[2+18*i]),ar['POSITION'])
  ids=np.nonzero(rel[:,1]<rel[:,1].min()+.035)[0]
  arms.append({k:x[ids] for k,x in ar.items() if k!='tri'})
  print('proximal sleeve sample',len(ids),rel[ids,1].min(),rel[ids,1].max())
 frames={}
 for act in vm['animations']:
  channels={}
  for c in act['channels']:
   t=c['target'];s=act['samplers'][c['sampler']];channels[t['node'],t['path']]=get(vm,vb,s['output']).astype(float)
  times=get(vm,vb,s['input']).ravel()
  assert np.max(np.abs(times-np.arange(len(times))/30))<1.e-5
  action=act['name'];frames[action]=[]
  worst=0;min_clearance=99;wposes=[]
  for j,time in enumerate(times):
   H=np.stack([mat(channels[i,'translation'][j],channels[i,'rotation'][j]) for i in range(49)])
   frames[action].append(H);W=fk(H);wposes.append(W)
   for arm in arms:
    xyz=trans(A,skin(arm,W));x,y,z=xyz.T
    margin=np.maximum.reduce([abs(x)-y*1.13257,abs(z)-y*.63707,.005-y])
    min_clearance=min(margin.min(),min_clearance)
    worst=max(worst,np.sum(margin<0))
  wp=np.array(wposes)
  angles=np.arccos(np.clip(((wp[1:,:,:3,:3]*wp[:-1,:,:3,:3]).sum((2,3))-1)/2,-1,1))*180/np.pi
  print(action,len(times),'sleeve end vertices visible',worst,'min clearance (mm)',round(min_clearance*1000,2),'peak angle',round(angles.max(),1),np.unravel_index(angles.argmax(),angles.shape))
  if action in ['draw','away']:
   W=wp[0 if action=='draw' else -1];vertices=[]
   for i,ref in enumerate([ag,vm]):
    for j in range(len(ref['meshes'])):vertices.append(trans(A,skin(mesh(ref,ab if i==0 else vb,j),W)))
   x,y,z=np.concatenate(vertices).T
   visible=(abs(x)<y*1.13257)&(abs(z)<y*.63707)&(y>.005)
   print('Offscreen test visible vertices',visible.sum())
  if action in ['fire','aim-fire']:
   coords=(inv(wp[:,38])@wp[:,39])[:,:3,3];print('bolt stroke',np.round(np.linalg.norm(coords-coords[0],axis=1)*1000))
  if action=='aim-idle':
   print('aim muzzle',np.round((A@wp[0,47])[:3,3],5))
 for name,v in frames.items():
  aim=frames['aim-idle'][0];idle=frames['idle'][0]
  if name!='draw':assert np.array_equal(v[0],aim if name in ('aim-idle','aim-fire') else idle)
  if name!='away':assert np.array_equal(v[-1],aim if name.startswith('aim') else idle)
 print('All start, end and loop poses matched')
if __name__=='__main__':verify()
