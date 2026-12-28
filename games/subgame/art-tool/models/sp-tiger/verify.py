from motion import *
from PIL import Image,ImageDraw
from collections import defaultdict,Counter
import io
def verify():
 motion='out/sp-tiger.glb'
 check(motion)
 d,b=read(motion)
 assert len(d['images'])==len(d['textures'])==1
 im=d['images'][0]
 vw=d['bufferViews'][im['bufferView']]
 img=Image.open(io.BytesIO(b[vw['byteOffset']:][:vw['byteLength']]))
 print(img.size,img.format)
 e=Counter();weights={};pts=[]
 sheet=Image.open('out/sheet.png')
 assert sheet.size==(1600,1550)
 mask=np.zeros((1024,1024),np.uint8)
 keys=[d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
 usage=Counter()
 for k,mesh in enumerate(d['meshes']):
  pr=mesh['primitives'][0];am=pr['attributes']
  p=acc(d,b,am['POSITION']);w=acc(d,b,am['WEIGHTS_0']);j=acc(d,b,am['JOINTS_0'])
  uv=acc(d,b,am['TEXCOORD_0'])
  assert np.isfinite(p).all() and np.isfinite(uv).all() and np.isfinite(w).all()
  assert (w>=0).all() and (w<=1).all() and (j<len(keys)).all()
  for x,t,l in zip(p,w,j):
   x=tuple(x)
   a={keys[a]:v for a,v in zip(l,t) if v>1e-6}
   assert x not in weights or weights[x]==a
   weights[x]=a
   usage.update(a)
  f=acc(d,b,pr['indices']).reshape(-1,3)
  pts.extend(p)
  for q in f:
   vs=list(map(tuple,p[q]))
   for a,c in zip(vs,vs[1:]+vs[:1]):e[(a,c)]+=1
   a,c,t=uv[q]*1024-.5
   x,y=np.ceil(np.minimum(np.minimum(a,c),t)).astype(int)
   X,Y=np.floor(np.maximum(np.maximum(a,c),t)).astype(int)+1
   if X<=x or Y<=y:continue
   yy,xx=np.mgrid[y:Y,x:X];r,s=c-a,t-a
   det=r[0]*s[1]-r[1]*s[0]
   h=((xx-a[0])*s[1]-(yy-a[1])*s[0])/det
   m=((yy-a[1])*r[0]-(xx-a[0])*r[1])/det
   valid=(h>1e-5)&(m>1e-5)&(m+h<1-1e-5)
   assert (mask[y:Y,x:X][valid]==0).all()
   mask[y:Y,x:X][valid]=k+1
  print(mesh['name'],len(f),d['materials'][pr['material']]['name'])
 print('team pixel mean/std',np.asarray(img)[mask==2].mean(0),np.asarray(img)[mask==2].std(0))
 print('weighted bones',len(usage),'unused',set(keys)-set(usage))
 assert all(count==1 and e[(c,a)]==1 for (a,c),count in e.items())
 print('edges',len(e)//2,'used UV pixels',int((mask>0).sum()),'vertices',len(weights))
 print('surface genus',(2-len(weights)+len(e)//2-len(e)//3)//2)
 print('bounds',np.min(pts,axis=0),np.max(pts,axis=0))
verify()
