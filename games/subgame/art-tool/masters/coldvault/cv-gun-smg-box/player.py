from rig import *
from render import *
import bpy
frames=[('idle',32),('run',9),('fire',2),('aim-idle',22),('reload',22),('reload',47),('reload-empty',68),('look',24)]
def load(f):
 j,get=read(f)
 buf=open(f,'rb').read();data=struct.unpack_from('<I',buf,12)[0]+28
 imgs=[]
 for i,img in enumerate(j['images']):
  v=j['bufferViews'][img['bufferView']]
  start=data+v.get('byteOffset',0)
  fn='tmp/'+os.path.basename(f)[:4]+str(i)+('.jpg' if img['mimeType']=='image/jpeg' else '.png')
  open(fn,'wb').write(buf[start:start+v['byteLength']]);imgs.append(fn)
 matl,sw=material(imgs)
 obj=[]
 for mesh in j['meshes']:
  g=mesh['primitives'][0]
  att={k:get(v) for k,v in g['attributes'].items()}
  tri=get(g['indices']).reshape(-1,3).astype(int)
  obj.append((mesh['name'],tri,att,matl))
 return obj,j,get
def skinpose(j,get,name,k):
 a=next(a for a in j['animations'] if a['name']==name)
 world=np.tile(np.eye(4),(49,1,1))
 for c in a['channels']:
  n=c['target']['node'];v=get(a['samplers'][c['sampler']]['output'])[k]
  if c['target']['path']=='translation':world[n,:3,3]=v
  else:world[n,:3,:3]=mat(v)
 for i in range(1,49):world[i]=world[parent[i]]@world[i]
 skin=T(r=C)@world@bind.reshape((-1,4,4)).transpose(0,2,1)
 return skin
def deform(meshes,skin):
 objs=[]
 for name,tri,attr,matl in meshes:
  p=attr['POSITION'];n=attr['NORMAL'];j=attr['JOINTS_0'];w=attr['WEIGHTS_0']
  if w.dtype.kind!='f':w=w/w.sum(1)[:,None]
  b=np.einsum('vi,vijk->vjk',w,skin[j])
  p2=np.einsum('vij,vj->vi',b[:,:3,:3],p)+b[:,:3,3]
  n2=np.einsum('vij,vj->vi',b[:,:3,:3],n)
  n2/=np.maximum(np.linalg.norm(n2,axis=1),1e-7)[:,None]
  objs.append(model(dict(name=name,tri=tri,pos=p2*1000,norm=n2[tri],uv=attr['TEXCOORD_0'][tri]),matl))
 return objs
def game(full):
 sc=studio(not full)
 sc.view_settings.exposure=-.46
 gun,j,get=load('out/vm-smg-box.glb');sleeves,_,_=load('refs/arms-police.glb')
 for obj in bpy.data.objects:
  if obj.type=='LIGHT':obj.location.y+=.3;obj.location.z-=.13
 for i,(a,f) in enumerate(frames):
  objects=deform(gun+sleeves,skinpose(j,get,a,f))
  shoot(sc,('play' if full else 'try')+str(i),None,size=(1440,810) if full else (864,486))
  if not full and i in (0,5):
   shoot(sc,'grab'+str(i),(.94,.38,.12),target=(.09,.34,-.17),scale=.496,size=(942,723))
  for obj in objects:
   mesh=obj.data;bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(mesh)
