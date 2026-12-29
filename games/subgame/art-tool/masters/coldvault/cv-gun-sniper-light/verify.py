import numpy as np,inspectref as r
from PIL import Image
from io import BytesIO
def read(name):
 r.g,r.data=r.read(name);return r.g
ref=read('refs/arms-police.glb')
bones=ref['nodes'][:49];ib=r.arr(0).copy()
maps=None
def extract():
 for node in r.g['nodes']:
  if 'mesh' not in node:continue
  p=r.g['meshes'][node['mesh']]['primitives'][0]
  attr={k:r.arr(x) for k,x in p['attributes'].items()}
  yield node['name'],attr,r.arr(p['indices']).reshape(-1,3)
arms=list(extract())
for mode in ['w','vm']:
 g=read('out/'+mode+'-sniper-light.glb')
 images=[]
 for im in g['images']:
  v=g['bufferViews'][im['bufferView']];start=v.get('byteOffset',0)
  b=r.data[start:start+v['byteLength']];jpg=Image.open(BytesIO(b));assert jpg.size==(4096,4096) and jpg.format=='JPEG'
  images.append(b)
 if maps:assert maps==images
 else:maps=images
 if mode=='vm':
  assert g['nodes'][:49]==bones and np.allclose(ib,r.arr(0),atol=1e-7)
  assert len(g['animations'])==12 and len(g['skins'])==1
 else:assert 'skins' not in g and len(g['meshes'])==1
 meshes=list(extract());tris=0;nshell=0
 for name,a,faces in meshes:
  assert 'COLOR_0' not in a
  uv=a['TEXCOORD_0'];assert uv.min()>=0 and uv.max()<=1 and np.isfinite(uv).all()
  n=a['NORMAL'];assert np.max(abs(np.linalg.norm(n,axis=1)-1))<.0001
  if mode=='vm':assert np.allclose(a['WEIGHTS_0'].sum(1),1)
  tris+=len(faces)
  p,index=np.unique(a['POSITION'],axis=0,return_inverse=True)
  f=index.ravel()[faces]
  edge=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
  E,count=np.unique(np.sort(edge,axis=1),axis=0,return_counts=True)
  if not np.all(count==2):print(name,'nonmanifold edges',np.sum(count!=2))
  parent=list(range(len(p)))
  def find(i):
   while i!=parent[i]:parent[i]=parent[parent[i]];i=parent[i]
   return i
  for i,j in E:parent[find(i)]=find(j)
  shells=len(set(find(i) for i in range(len(p))))
  nshell+=shells
  A,B,C=p[f].transpose(1,0,2)
  bad=np.linalg.norm(np.cross(B-A,C-A),axis=1)<1e-12
  if np.any(bad):print(name,'degenerate',bad.sum())
  d=uv[faces];e=d[:,1]-d[:,0];h=d[:,2]-d[:,0];det=e[:,0]*h[:,1]-e[:,1]*h[:,0]
  if np.any(abs(det)<1e-12):print(name,'degenerate UV',np.sum(abs(det)<1e-12))
  if mode=='w':print('extents',p.min(0),p.max(0))
 print(mode,tris,nshell)
 assert tris<=(30000 if mode=='vm' else 7000)
# CPU project the actual two skins throughout the clips
def rot(q):
 x,y,z,w=q.T
 return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(y*y+x*x)],1).reshape(-1,3,3)
frames={}
for anim in g['animations']:
 inputs=r.arr(anim['samplers'][0]['input'])[:,0]
 assert np.allclose(inputs,np.arange(len(inputs))/30,atol=1e-6)
 M=np.tile(np.eye(4,dtype='f'),(len(inputs),49,1,1))
 for c in anim['channels']:
  v=r.arr(anim['samplers'][c['sampler']]['output'])
  i=c['target']['node']
  if v.shape[1]==3:M[:,i,:3,3]=v
  else:M[:,i,:3,:3]=rot(v)
 for i,n in enumerate(bones):
  for j in n.get('children',[]):M[:,j]=np.einsum('tab,tbc->tac',M[:,i],M[:,j])
 frames[anim['name']]=M
for key,k in frames.items():
 home=frames['aim-idle' if key.startswith('aim-') else 'idle'][0]
 if key!='away':assert np.allclose(home,k[-1],atol=1e-5)
 if key!='draw':assert np.allclose(frames['idle'][0] if key=='aim-in' else home,k[0],atol=1e-5)
print('All endpoints match.',sum(map(len,frames.values())),'samples')
import ctypes as ct,subprocess,os
subprocess.run(['clang','-O3','-shared','coverage.c','-o','tmp/coverage.dylib'],env=dict(os.environ,TMPDIR=os.path.abspath('tmp')),check=True)
fill=ct.CDLL(os.path.abspath('tmp/coverage.dylib')).fill
fill.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p]
geo=[]
bind=ib.reshape(49,4,4).transpose(0,2,1)
for name,a,f in meshes+arms:
 p=a['POSITION'];idx=a['JOINTS_0'];w=a['WEIGHTS_0']
 limits=np.zeros(len(p),bool)
 if name.startswith('sleeve'):
  bone=2 if name.endswith('L') else 20
  limits=(p@bind[bone,1,:3]+bind[bone,1,3])<.015
 geo.append((p,idx,w,np.int32(f),limits))
for name,m in frames.items():
 totals=[];gun=[];shoulder=0
 for M in np.einsum('tjab,jbc->tjac',m,bind):
  buf=np.zeros((144,256),'u1');cnt=0
  for j,(p,idx,w,f,limit) in enumerate(geo):
   if j<len(meshes):
    R=M[idx[0,0],:3];a=np.einsum('ij,kj->ik',p,R[:,:3])+R[:,3]
   else:
    R=np.einsum('nkij,nk->nij',M[idx,:3],w)
    a=np.einsum('nij,nj->ni',R[:,:,:3],p)+R[:,:,3]
   a[:,:2]=[127.5,71.5]-a[:,:2]*np.float32(72/np.tan(np.deg2rad(32.5)))/np.maximum(a[:,2:3],.003)
   v=a[limit];shoulder+=np.sum((v[:,0]>=0)&(v[:,0]<=256)&(v[:,1]>=0)&(v[:,1]<=144)&(v[:,2]>.005))
   a=np.ascontiguousarray(a,'f')
   cnt+=fill(a.ctypes.data,f.ctypes.data,len(f),buf.ctypes.data)
   if j==len(meshes)-1:gun.append(cnt/(256*144))
  totals.append(cnt/(256*144))
 print(name,len(m)-1,'max% gun + arms',round(max(gun)*100,1),round(max(totals)*100,1),'peak frame',np.argmax(totals),'shoulder hits',shoulder,'min%',round(min(totals)*100,2))
 assert np.isfinite(m).all()
