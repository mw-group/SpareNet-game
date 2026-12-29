# Audit the binary files, including the actual transformations of the supplied gloves.
from rig import *
from collections import Counter
def getclips(pair):
 for ac in pair[0]['animations']:
  data={}
  for ch in ac['channels']:
   tar=ch['target'];sm=ac['samplers'][ch['sampler']]
   data[tar['node'],tar['path']]=acc(pair,sm['output'])
   t=acc(pair,sm['input'])[:,0]
   assert np.allclose(t,np.arange(len(t))/30)
  yield ac['name'],np.array([[mat(t,qm(q)) for t,q in zip(data[i,'translation'],data[i,'rotation'])] for i in range(49)]).transpose(1,0,2,3)
def readmodels():
 models=[readglb('out/'+name+'-smg-police.glb') for name in ['vm','w']]
 jpg=None
 for first,pair in enumerate(models):
  g,b=pair
  if not first:
   assert g['nodes'][:49]==nodes and np.array_equal(acc(pair,0),acc(arms,0))
   assert all(n['name'].startswith('gun-') for n in g['nodes'][49:])
  else:assert len(g['nodes'])==len(g['meshes'])==1 and not g.get('skins')
  assert len(g['images'])==len(g['textures'])==3 and len(g['materials'])==1
  im=[b[v['byteOffset']:v['byteOffset']+v['byteLength']] for v in [g['bufferViews'][i['bufferView']] for i in g['images']]]
  if jpg is not None:assert jpg==im
  jpg=im
  total=0; shell=0;seen=[]
  for m in g['meshes']:
   p=m['primitives'][0];a=p['attributes']
   pos=vec(basis,acc(pair,a['POSITION']));nor=acc(pair,a['NORMAL'])
   assert np.allclose(np.linalg.norm(nor,axis=1),1)
   tan=acc(pair,a['TANGENT'])
   assert np.allclose(np.linalg.norm(tan[:,:3],axis=1),1) and np.all(np.abs(tan[:,3])==1)
   uv=acc(pair,a['TEXCOORD_0'])
   assert uv.min()>=0 and uv.max()<=1
   if not first:assert np.allclose(acc(pair,a['WEIGHTS_0'])[:,0],1)
   tr=acc(pair,p['indices']).astype(int).reshape(-1,3)
   total+=len(tr)
   # Connectivity after welding seams
   unique,ids=np.unique(pos,axis=0,return_inverse=True)
   ids=ids.reshape(-1)
   f=ids[tr]
   parents=list(range(len(unique)))
   def root(i):
    while parents[i]!=i:i=parents[i]
    return i
   edges=Counter((a,b) for tri in f for a,b in zip(tri,[tri[1],tri[2],tri[0]]))
   for (a,b),v in edges.items():
    assert v==edges[b,a]==1
    parents[root(a)]=root(b)
   shell+=len({root(i) for i in parents})
   seen.extend(vec(inv(gunbind),pos) if not first else pos)
  print(g['meshes'][0]['name'],total,shell,'bounds',np.min(seen,0),np.max(seen,0))
  assert total<=(7000 if first else 29000)
 return models
def animation(pair):
 g,b=pair
 clips=dict(getclips(pair))
 old=readglb('out-low/vm-smg-police.glb')
 assert [m['name'] for m in g['meshes']]==[m['name'] for m in old[0]['meshes']]
 for k,a in getclips(old):
  assert np.allclose(clips[k],a,atol=1e-7),k
 geometry=[]
 for m in g['meshes']:
  p=m['primitives'][0];a=p['attributes']
  pos=vec(basis,acc(pair,a['POSITION']));bone=int(acc(pair,a['JOINTS_0'])[0,0])
  tri=acc(pair,p['indices']).astype(int).reshape(-1,3)
  geometry.append((vec(inv(bind[bone]),pos),bone,tri))
 hands=list(posed_arms())
 cut=[]
 for k,(pose,tr,_) in enumerate(hands):
  v=pose(bind)
  bone=2+18*k
  arm=vec(inv(bind[bone]),v*.001)
  cut.append(arm[:,1]<np.min(arm[:,1])+.035)
 def project(pos):
  return pos[:,[0,2]]/np.maximum(.002,pos[:,1:2])/np.array([[math.tan(math.radians(32.5))*16/9,math.tan(math.radians(32.5))]])
 idle=clips['idle'][0];aim=clips['aim-idle'][0]
 for k,clip in clips.items():
  if k!='draw':assert np.allclose(clip[0],aim if k in ('aim-idle','aim-fire') else idle)
  if k!='away':assert np.allclose(clip[-1],aim if k.startswith('aim-') else idle)
  center=[];occ=[];cut_hits=[];gone=[];reached=[]
  for j,ls in enumerate(clip):
   m=world(ls)
   coverage=np.zeros((90,160),bool)
   for l in range(len(geometry)+2):
    if l<len(geometry):
     pos,b,tri=geometry[l];x=vec(m[b],pos)
    else:
     n=l-len(geometry)
     pose,tri,uv=hands[n]
     x=pose(m)*.001
    v=project(x)
    flags=(abs(v)<=1).all(1)&(x[:,1]>0)
    if l>=len(geometry) and np.any(flags&cut[n]):cut_hits.append(j)
    if not flags.any():continue
    # Filling projected triangles at low resolution gives the union of arms and gun
    xy=(v[tri]+1)*[80,45]
    low=np.maximum(np.floor(xy.min(1)).astype(int),0)
    high=np.minimum(np.ceil(xy.max(1)).astype(int),[160,90])
    wh=high-low
    area=np.prod(np.maximum(0,wh),1)
    ii=np.repeat(np.arange(len(area)),area)
    ib=np.arange(len(ii))-np.repeat(area.cumsum()-area,area)
    gx=ib%wh[ii,0]+low[ii,0];gy=ib//wh[ii,0]+low[ii,1]
    u=xy[ii]
    d=np.roll(u,-1,1)-u
    inside=(gx[:,None]+.5-u[:,:,0])*d[:,:,1]-(gy[:,None]+.5-u[:,:,1])*d[:,:,0]
    ok=(inside>=0).all(1)|(inside<=0).all(1)
    coverage[gy[ok],gx[ok]]=1
   occ.append(np.mean(coverage))
   if not coverage.any():gone.append(j)
   if coverage[44:46,79:81].any():center.append(j)
   muzzle=vec(m[38]@inv(align),[0,.359,.082])
   assert np.linalg.norm(xyz(m[47])-muzzle)<1.e-5
  assert not cut_hits and not center and max(occ)<1/3
  if k=='draw':assert 0 in gone
  if k=='away':assert len(clip)-1 in gone
  print(k,len(clip),'center',center,'occupancy',np.round(max(occ),3),'peak',np.argmax(occ),'offscreen',gone,'cut',cut_hits,flush=True)
if __name__=='__main__':
 animation(readmodels()[0])
