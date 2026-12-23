from inspect_mesh import *
from collections import Counter
from layout import boxes
from PIL import Image
import hashlib,io
def details(f):
 d=open(f,'rb').read(); k=struct.unpack_from('<I',d,12)[0]; j=json.loads(d[20:20+k]); b=d[k+28:]
 assert j['nodes']==[{'name':'hard','mesh':0}] and len(j['meshes'])==1 and j['meshes'][0]['name']=='hard'
 assert len(j['materials'])==1 and j['materials'][0]['name']=='set'
 assert len(j['images'])==len(j['textures'])==1 and j['images'][0]['mimeType']=='image/jpeg'
 v=j['bufferViews'][j['images'][0]['bufferView']]; jpg=b[v['byteOffset']:v['byteOffset']+v['byteLength']]
 assert Image.open(io.BytesIO(jpg)).size==(1024,1024)
 assert set(j['meshes'][0]['primitives'][0]['attributes'])=={'NORMAL','POSITION','TEXCOORD_0'}
 access=j['accessors'][j['meshes'][0]['primitives'][0]['attributes']['NORMAL']]
 view=j['bufferViews'][access['bufferView']]
 norms=np.frombuffer(b,'<f',count=access['count']*3,offset=view['byteOffset']).reshape(-1,3)
 assert np.allclose(np.linalg.norm(norms,axis=1),1,atol=1e-5)
 return hashlib.sha256(jpg).hexdigest()
def verify(f):
 p,ix,uv=readfile(f); ref,_,_=readfile(f.replace('out/','refs/'));r=np.ptp(p,axis=0)/np.ptp(ref,axis=0)
 a=p[ix];b=uv[ix]*1024
 areas=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)
 u=np.array([b[:,1]-b[:,0],b[:,2]-b[:,0]]).transpose((1,0,2))
 t=np.abs(np.linalg.det(u))
 geom=np.array([a[:,1]-a[:,0],a[:,2]-a[:,0]]).transpose((1,0,2))
 density=np.linalg.svd(np.linalg.pinv(geom)@u,compute_uv=False)[:,1]
 assert np.isfinite(density).all()
 keys=np.array(['']*len(ix),dtype='U18')
 for name,(x,y,w,h) in boxes.items():
  keys[((b.min(1)>=[x+5.9,y+5.9])&(b.max(1)<=[x+w-5.9,y+h-5.9])).all(1)]=name
 assert '' not in keys
 pts,inv=np.unique(p.round(5),return_inverse=True,axis=0);faces=inv.flatten()[ix]
 es=Counter(tuple(i) for i in np.vstack([faces[:,[j,(j+1)%3]] for j in range(3)]))
 wrong=sum(1 for i,n in es.items() if n>1)
 openedge=sum(1 for e in es if e[::-1] not in es)
 print(f,len(ix),'extents',r.round(3),'density',np.round(density.min(),2),'bad',wrong,'open',openedge, 'shells',len(list(shells(p,ix))))
 if min(density)<70:
  for k in set(keys[density<70]):
   d=density[(keys==k)&(density<70)]
   print(k,len(d),np.round(d.min(),1),np.round(a[(keys==k)&(density<70)][0],2).tolist())
 if min(density)<70 or not np.all(abs(r-1)<.05) or wrong:return False
 return True
if __name__=='__main__':
 files=sorted(glob.glob('out/*.glb'))
 assert len(files)==9 and len(set(details(f) for f in files))==1
 print('All nine models contain the same 1024 x 1024 JPEG.')
 if not all([verify(f) for f in files]):sys.exit(1)
