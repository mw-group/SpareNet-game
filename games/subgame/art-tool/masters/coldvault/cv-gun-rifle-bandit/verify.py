"""Standalone QA of the GLB resources on disk, using numpy and Pillow. Add camera to measure the full takes."""
import rig as r, numpy as np,struct,math,sys,collections
def inspect(name):
 j,b=r.glb('out/'+name+'-rifle-bandit.glb')
 assert len(j['images'])==len(j['textures'])==3 and len(j['materials'])==1
 m=j['materials'][0]
 assert m['normalTexture']['index']==1 and m['occlusionTexture']['index']==m['pbrMetallicRoughness']['metallicRoughnessTexture']['index']==2
 assert m['pbrMetallicRoughness']['baseColorTexture']['index']==0 and 'extensions' not in m
 for idx,label in enumerate(['base','normal','orm']):
  assert j['images'][idx]['mimeType']=='image/jpeg'
  v=j['bufferViews'][j['images'][idx]['bufferView']]
  d=b[v['byteOffset']:v['byteOffset']+v['byteLength']]
  assert d==open('tmp/'+label+'.jpg','rb').read()
  import io
  from PIL import Image
  im=Image.open(io.BytesIO(d))
  assert im.size==(4096,4096) and im.quantization[0][:8]==[2,1,1,2,2,4,5,6]
  im.verify()
 old,data=r.glb('out-low/'+name+'-rifle-bandit.glb')
 assert [m['name'] for m in j['meshes']]==[m['name'] for m in old['meshes']]
 assert not any(k in j for k in ['cameras','extensions','extensionsUsed'])
 assert len(j['scenes'])==1
 if name=='w':
  assert 'skins' not in j and len(j['nodes'])==len(j['meshes'])==1
 else:
  assert j['nodes'][:49]==r.j['nodes'][:49]
  assert np.array_equal(r.acc(j,b,j['skins'][0]['inverseBindMatrices']),r.ib.transpose(0,2,1).reshape(49,16))
  assert all(n['name'].startswith('gun-') for n in j['nodes'][49:])
 total=0;nshell=0;xyz=[]
 for m in j['meshes']:
  for p in m['primitives']:
   F=r.acc(j,b,p['indices']).reshape(-1,3)
   a={k:r.acc(j,b,i) for k,i in p['attributes'].items()}
   assert np.isfinite(a['POSITION']).all() and np.allclose(np.linalg.norm(a['TANGENT'][:,:3],axis=1),1)
   assert np.max(abs(np.sum(a['NORMAL']*a['TANGENT'][:,:3],axis=1)))<1.e-5
   assert np.min(abs(a['TANGENT'][:,3]))==1 and 'targets' not in p
   assert set(a)==({'POSITION','NORMAL','TEXCOORD_0','TANGENT'}|({'JOINTS_0','WEIGHTS_0'} if name=='vm' else set()))
   if 'WEIGHTS_0' in a:assert np.allclose(a['WEIGHTS_0'].sum(1),1)
   V=a['POSITION'];xyz.append(V);UV=a['TEXCOORD_0']
   assert UV.min()>0 and UV.max()<1 and np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1)
   sign=np.linalg.det(UV[F][:,1:]-UV[F][:,:1])
   assert (np.sign(sign)[:,None]*a['TANGENT'][F,3]==-1).all(),(name,'tangent convention')
   duv=abs(sign)
   assert np.min(duv)>1.e-12,(m['name'],duv.min())
   verts=V[F]
   area=np.linalg.norm(np.cross(verts[:,1]-verts[:,0],verts[:,2]-verts[:,0]),axis=1)
   assert area.min()>1.e-11,(m['name'],area.min())
   if m['name']=='gun-frame':
    S=r.vec(r.G,np.mean(verts,axis=1))*1000
    near=(S[:,1]>-28)&(S[:,1]<81)&(S[:,2]>86)&(S[:,0]<0)
    density=40.96*np.sqrt(duv[near].sum()/area[near].sum())
    print('visible receiver px/cm',round(float(density),2));assert density>=60
   X,idx=np.unique(V,axis=0,return_inverse=True);tri=idx[F]
   E=collections.Counter((u,v) for t in tri for u,v in zip(t,t[[1,2,0]]))
   assert all(k==1 and E[v,u]==1 for (u,v),k in E.items())
   neighbors=collections.defaultdict(set)
   for u,v in E:neighbors[u].add(v)
   unseen=set(neighbors)
   while unseen:
    todo=[unseen.pop()];nshell+=1
    while todo:
     cur=todo.pop();new=neighbors[cur]&unseen;todo.extend(new);unseen-=new
   assert np.sum(np.linalg.det(X[tri]))>0
   total+=len(F)
 print(name,'triangles',total,'watertight shells',nshell,'extents in mm',np.round(np.ptp(np.concatenate(xyz),axis=0)*1000,3))
 assert total<=(32500 if name=='vm' else 7000) and nshell==16
 oldpos=np.concatenate([r.acc(old,data,p['attributes']['POSITION']) for m in old['meshes'] for p in m['primitives']])
 assert np.max(abs(np.ptp(np.concatenate(xyz),axis=0)/np.ptp(oldpos,axis=0)-1))<.05
 if name=='vm':
  assert j['nodes'][:49]==old['nodes'][:49]
  assert len(j['animations'])==len(old['animations'])==11
  for a,z in zip(j['animations'],old['animations']):
   assert a['name']==z['name'] and a['channels']==z['channels']
   for s,t in zip(a['samplers'],z['samplers']):
    for k in ['input','output']:
     A=r.acc(j,b,s[k]);B=r.acc(old,data,t[k])
     assert np.allclose(A,B,rtol=0,atol=1.e-6), (a['name'],k,np.max(abs(A-B)))
 return j,b
def camera():
 from PIL import Image,ImageDraw
 A,B=r.glb("refs/arms-police.glb")
 from rig import j,b,frames,ib,acc

 pieces=[]
 for J,Bin,isarm in [(j,b,False),(A,B,True)]:
  for group in J['meshes']:
   p=group['primitives'][0]
   a={k:acc(J,Bin,i) for k,i in p['attributes'].items()}
   F=acc(J,Bin,p['indices']).reshape(-1,3).astype(int)
   V=np.column_stack([a['POSITION'],np.ones(len(a['POSITION']))])
   pieces.append((isarm,F,V,a['JOINTS_0'],a['WEIGHTS_0']))
 for n,M in frames.items():
  areas=[];center=[];arms=[];caps=[]
  for f,pose in enumerate(M):
   im=Image.new('L',(320,180));draw=ImageDraw.Draw(im);D=pose@ib;hit=False
   for arm,face,P,J,W in pieces:
    V=np.einsum('ijkl,il,ij->ik',D[J],P,W)[:,:3] if arm else (P@D[J[0,0]].T)[:,:3]
    pt=V[:,:2]*np.array([-1.,-1.])*90/math.tan(math.radians(32.5))/np.maximum(.002,V[:,2:3])+[160,90]
    if arm and np.any((P[:,2]<.005)&(V[:,2]>.002)&(pt[:,0]>0)&(pt[:,0]<320)&(pt[:,1]>0)&(pt[:,1]<180)):caps.append(f)
    t=pt[face]
    ok=(t[:,:,0].min(1)<320)&(t[:,:,1].min(1)<180)&(t[:,:,0].max(1)>=0)&(t[:,:,1].max(1)>=0)&(V[face,2].max(1)>.002)
    t=t[ok]
    if not len(t): continue
    s=t-[160,90];edge=np.roll(s,-1,axis=1);q=s[:,:,0]*edge[:,:,1]-s[:,:,1]*edge[:,:,0]
    if (q.min(1)>0).any() or (q.max(1)<0).any():hit=True
    for a in t.reshape(-1,6).astype(int).tolist():draw.polygon(a,fill=1)
   areas.append(np.asarray(im).mean())
   if hit:center.append(f)
  assert max(areas)<=1/3 and not caps and not center,(n,max(areas),caps,center)
  if n=='draw':assert areas[0]==0
  if n=='away':assert areas[-1]==0
  print(n,'peak %.1f%%'%(100*max(areas)),np.argmax(areas),'first/last %.2f %.2f'%(areas[0],areas[-1]),'cross center',center,'shoulder risk',caps,flush=True)
if __name__=='__main__':
 inspect('w');j,b=inspect('vm')
 r.loadrig('out/vm-rifle-bandit.glb')
 assert set(r.frames)==set('idle draw away fire run aim-in aim-idle aim-fire reload reload-empty look'.split())
 for a in j['animations']:
  t=r.acc(j,b,a['samplers'][0]['input'])[:,0]
  assert np.allclose(t,np.arange(len(t))/30)
  name=a['name'];p=r.frames[name]
  if name!='draw':assert np.allclose(p[0],r.frames['aim-idle' if name in ('aim-idle','aim-fire') else 'idle'][0],atol=1e-6)
  if name!='away':assert np.allclose(p[-1],r.frames['aim-idle' if name.startswith('aim-') else 'idle'][0],atol=1e-6)
 print('verified rest, keys, endpoints, loop seams and JPEG payload')
 import model
 model.build(False);layout=model.layout.copy();model.build(True);assert model.layout==layout
 for name,(x,y,w,h) in layout.items():
  for other,(i,j,a,b) in layout.items():
   if name!=other:assert max(i-x-w,x-i-a,j-y-h,y-j-b)>=20
 if 'camera' in sys.argv:camera()
