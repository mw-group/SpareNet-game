from playback import *
from PIL import Image
import io,hashlib
def images(filename):
 d,a=read(filename);s=[]
 with open(filename,'rb') as f:
  f.seek(12);offset=28+struct.unpack('I',f.read(4))[0]
  for im in d['images']:
   v=d['bufferViews'][im['bufferView']]
   f.seek(offset+v['byteOffset']);b=f.read(v['byteLength']);s.append(hashlib.sha256(b).hexdigest())
   jpg=Image.open(io.BytesIO(b));assert jpg.size==(4096,4096)
   assert jpg.quantization[0][:4]==[2,1,1,2]
  assert len(s)==3
 print(filename,len(d['meshes']),sum(len(i)//3 for a,i in arrays(d,a)))
 return s
def check():
 assert images('out/vm-shotgun-auto.glb')==images('out/w-shotgun-auto.glb')
 assert nodes==view['nodes'][:49] and np.array_equal(V(view['skins'][0]['inverseBindMatrices']),C(0))
 assert 'skins' not in worldasset and len(worldasset['nodes'])==1
 for d,g in [(view,V),(worldasset,W)]:
  for a,ix in arrays(d,g):
   assert np.isfinite(a['NORMAL']).all()
   assert np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1,atol=.0001)
   assert np.allclose(np.linalg.norm(a['TANGENT'][:,:3],axis=1),1,atol=.0002)
   assert np.all((a['TEXCOORD_0']>=0)&(a['TEXCOORD_0']<=1))
   if 'JOINTS_0' in a:assert np.allclose(a['WEIGHTS_0'].sum(1),1)
   assert len(a['POSITION'])>max(ix)
   idx=np.unique(a['POSITION'],axis=0,return_inverse=True)[1].ravel()[ix].reshape(-1,3)
   e=np.stack((idx,np.roll(idx,1,1)),2).reshape(-1,2)
   assert np.unique(np.sort(e,axis=1),axis=0,return_counts=True)[1].min()==2
 print('structure, images and weights OK')
 for k in clips:
  if k!='away':assert np.allclose(skeleton(k,-1),skeleton('aim-idle' if k.startswith('aim') else 'idle',0))
  if k!='draw':assert np.allclose(skeleton(k,0),skeleton('aim-idle' if k in ['aim-idle','aim-fire'] else 'idle',0))
def sweep():
 # Project all skinned vertices. Visible upper sleeve ends are checked separately.
 arms=list(arrays(B,C));gun=list(arrays(view,V))
 at=[]
 t=np.tan(np.radians(32.5));sc=np.array([1/(t*16/9),1/t])
 for k in clips:
  count=len(clips[k][0,'translation'])
  r=[];cut=0
  for f in range(count):
   b=skeleton(k,f)
   v=[pose(a,b)[0] for a,i in gun+arms]
   for j in [0,1]:
    p=v[-2+j]
    st=arms[j][0];x=st['POSITION'][:,2];ends=p[x<min(x)+.02]
    cut+=int(np.any((abs(ends[:,0])<ends[:,1]*t*16/9)&(abs(ends[:,2])<ends[:,1]*t)))
   p=np.vstack(v);p=p[p[:,1]>1];p=p[:,[0,2]]*sc/p[:,1:2];p=p[(abs(p)<1).all(axis=1)]
   r.append((p[:,1].max() if len(p) else -1,np.linalg.norm(p,axis=1).min() if len(p) else 2,len(p)))
   at.append(b)
  print(k,count-1,'highest point, closest center',round(max(r)[0],3),round(min(v[1] for v in r),3),'sleeve ends',cut,'in frame endpoints',r[0][2],r[-1][2],flush=True)
if __name__=='__main__':check();sweep()
