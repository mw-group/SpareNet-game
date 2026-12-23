import os,sys,numpy as np, json, struct, math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from atlas import paint,tile
if __name__=='__main__' and sys.argv[1:] and sys.argv[1]=='base':
 Image.fromarray(paint()).save('tmp/paint.png')
 sys.exit(0)
from pathlib import Path
import io
def load(name):
 raw=Path('out/m4-'+name+'.glb').read_bytes()
 sz=struct.unpack_from('<I',raw,12)[0]
 d=json.loads(raw[20:20+sz]);off=28+sz
 def view(i):
  b=d['bufferViews'][i];x=off+b['byteOffset'];return raw[x:x+b['byteLength']]
 def arr(i):
  a=d['accessors'][i];return np.frombuffer(view(a['bufferView']),np.uint16 if a['componentType']==5123 else np.float32).reshape(a['count'],-1)
 points=[];textures=[]
 for obj in d['meshes']:
  p=obj['primitives'][0];ids=arr(p['indices']).reshape(-1,3);at=p['attributes']
  points.extend(arr(at['POSITION'])[ids][:,:,[0,2,1]]*[1,-1,1])
  textures.extend(arr(at['TEXCOORD_0'])[ids])
 return np.array(points),np.array(textures),view(d['images'][0]['bufferView']),d
def axes(yaw,el):
 a,b=np.radians([yaw,el]);c=np.cos;s=np.sin
 return np.array([[c(a),s(a),0],[s(a)*s(b),-c(a)*s(b),-c(b)],[s(a)*c(b),-c(a)*c(b),s(b)]])
def draw(P,T,tex,w,h,yaw=0,el=0,floor=-1e3,factor=.95,box=None,zoom=None,transparent=False):
 q=P@axes(yaw,el).T
 if box is None:
  cl=P.copy();cl[:,:,2]=np.maximum(cl[:,:,2],floor)
  span=cl@axes(yaw,el).T
  mn,mx=span[:,:,:2].min((0,1)),span[:,:,:2].max((0,1))
  scale=np.min([w,h]/(mx-mn))*factor if zoom is None else zoom
  q[:,:,:2]=(q[:,:,:2]-(mx+mn)*.5)*scale+[w/2,h/2]
 else:
  l,t,r,b=box;q[:,:,:2]=(q[:,:,:2]-[l,t])*[w/(r-l),h/(b-t)]
 out=np.zeros((h,w,4),np.uint8)
 depth=np.full((h,w),-np.inf)
 a,b,c=q.transpose((1,0,2));e=b-a;f=c-a
 area=e[:,0]*f[:,1]-e[:,1]*f[:,0]
 x0,y0=np.maximum(0,np.floor(q[:,:,:2].min(1)).astype(int)).T
 x1,y1=np.minimum([w,h],np.ceil(q[:,:,:2].max(1)).astype(int)).T
 for i in np.where((area<-.0000001)&(x0<x1)&(y0<y1)&(P[:,:,2].max(1)>=floor))[0]:
  j,k=slice(y0[i],y1[i]),slice(x0[i],x1[i])
  x=np.arange(x0[i],x1[i])+.5-a[i,0];y=np.arange(y0[i],y1[i])[:,None]+.5-a[i,1]
  u=(x*f[i,1]-y*f[i,0])/area[i];v=(e[i,0]*y-e[i,1]*x)/area[i];t=1-u-v
  z=a[i,2]+u*e[i,2]+v*f[i,2]
  valid=(t>=-1e-6)&(u>=-1e-6)&(v>=-1e-6)&(z>depth[j,k])
  if np.min(P[i,:,2])<floor:valid&=(t*P[i,0,2]+u*P[i,1,2]+v*P[i,2,2]>=floor)
  if not np.any(valid):continue
  depth[j,k][valid]=z[valid]
  pos=np.array([t[valid],u[valid],v[valid]]).T@T[i]*tex.shape[0]-.5
  ix,iy=pos.astype(int).T;dx,dy=(pos-pos.astype(int)).T[:,:,None]
  x=tex[iy,ix]*(1-dx)+tex[iy,ix+1]*dx
  y=tex[iy+1,ix]*(1-dx)+tex[iy+1,ix+1]*dx
  out[j,k,:3][valid]=np.clip(x*(1-dy)+y*dy+.5,0,255)
  out[j,k,3][valid]=255
 return Image.fromarray(out)
def gettex(data,size=512):
 return np.array(Image.open(io.BytesIO(data)).resize((size,size),Image.Resampling.LANCZOS))
def preview(keys,angles,w=450,h=420,far=False,label='turn',allz=False):
 out=Image.new('RGB',(w*len(angles),h*len(keys)),(228,228,227))
 for j,key in enumerate(keys):
  P,T,jpg,d=load(key);tex=gettex(jpg)
  for i,(yaw,el) in enumerate(angles):
   im=draw(P,T,tex,w*2,h*2,yaw,el,-1e3 if allz or key in ('icicles','peaks') else 0,zoom=34 if far else None).resize((w,h),Image.Resampling.LANCZOS)
   out.paste(im,(w*i,h*j),im)
 out.save('tmp/'+label+'.png')
if __name__=='__main__' and sys.argv[1]=='test':
 preview(sys.argv[2:],[(0,4),(32,16),(207,10)],510,419)
if __name__=='__main__' and sys.argv[1]=='save':
 Image.open('tmp/paint.png').save('tmp/atlas.jpg',quality=96,subsampling=0)
def bake():
 from atlas import transfers
 base=np.array(Image.open('tmp/paint.png'))
 def pad(src,tag):
  x,y,w,h=tile[tag]
  base[y-6:y+h+6,x-6:x+w+6]=np.pad(src,((6,6),(6,6),(0,0)),mode='edge')
 for tag,(k,yaw,bounds) in transfers.items():
  P,T,_,_=load(k);x,y,w,h=tile[tag]
  src=draw(P,T,base,w*4,h*4,yaw,box=bounds).resize((w,h),Image.Resampling.LANCZOS)
  im=np.array(src).astype(float)
  valid=im[:,:,3]>121
  # Flood the silhouette to keep filtered outside edges in the local material.
  rgb=im[:,:,:3]
  for _ in range(50):
   if valid.all():break
   total=np.zeros_like(rgb);cnt=np.zeros((h,w))
   for d in (1,-1):
    for axis in (0,1):
     v=np.roll(valid,d,axis)
     if axis:v[:,0 if d>0 else -1]=False
     else:v[0 if d>0 else -1]=False
     total+=np.roll(rgb,d,axis)*v[:,:,None];cnt+=v
   g=(cnt>0)&~valid
   rgb[g]=total[g]/cnt[g,None];valid|=g
  # A mild pre-emphasis compensates for the additional half-size resampling.
  small=Image.fromarray(np.uint8(np.clip(rgb,0,255)))
  strength=98 if tag in ('Lgate','Lwall','Lend','La','Lb') else 65
  sm=small.filter(ImageFilter.GaussianBlur(1.38))
  rgb=np.clip(rgb+(rgb-np.array(sm))*strength*.01,0,255)
  pad(rgb,tag)
 pad(np.array(Image.fromarray(base[709:858,453:749]).resize(tile['Lsnow'][2:])), 'Lsnow')
 Image.fromarray(base).save('tmp/atlas.jpg',quality=96,subsampling=0)
if __name__=='__main__' and sys.argv[1]=='bake':bake()
