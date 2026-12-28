import numpy as np, math, struct,json,os,io
from PIL import Image, ImageDraw, ImageFont
names=['altar','bell','pew','tomb','stone','candle','candles','great']
limits=dict(zip(names,[1750,2970,850,1950,1000,850,860,1060]))
def read(f):
 b=open(f,'rb').read()
 n=struct.unpack_from('<I',b,12)[0]
 j=json.loads(b[20:20+n])
 def view(i):
  r=j['bufferViews'][i]
  return b[28+n+r.get('byteOffset',0):][:r['byteLength']]
 def get(i):
  a=j['accessors'][i]
  return np.frombuffer(view(a['bufferView']),dtype={5126:'<f',5123:'<H',5125:'<I'}[a['componentType']],offset=a.get('byteOffset',0)).reshape((a['count'],-1))
 img=view(j['images'][0]['bufferView']) if 'images' in j else None
 data={}
 for node in j['nodes']:
  m=j['meshes'][node['mesh']]
  p=m['primitives'][0]
  a={k:get(i) for k,i in p['attributes'].items()}
  data[node['name']]=(m['name'],j['materials'][p['material']]['name'],a,get(p['indices']).reshape(-1,3))
 return j,img,data
def raster(f,az,el,w,h,ss=2,scale=None,cull=False):
 j,img,data=read(f)
 tex=np.array(Image.open(io.BytesIO(img)).convert('RGB'),np.float32) if img else None
 a,e=np.deg2rad([az,el])
 s,c=np.sin(a),np.cos(a)
 mat=np.array([[c,0,-s],[s*np.sin(e),-np.cos(e),c*np.sin(e)],[s*np.cos(e),np.sin(e),c*np.cos(e)]]).T
 xyz=np.vstack([p[2]['POSITION'] for p in data.values()])@mat
 center=(xyz.max(0)+xyz.min(0))/2
 w*=ss;h*=ss
 k=ss*scale if scale else min(w/np.ptp(xyz[:,0]),h/np.ptp(xyz[:,1]))*.92
 z=np.full((h,w),-np.inf)
 out=np.zeros((h,w,4),np.uint8)
 for name,(_,m,a,t) in data.items():
  pts=(a['POSITION']@mat-center)*k+[w/2,h/2,0]
  col=a['TEXCOORD_0']*tex.shape[0]-.5 if img else np.clip(255*np.power(np.maximum(a['COLOR_0'][:,:3],0),1/2.2),0,255)
  for i,j,l in t:
   p,q,r=pts[i],pts[j],pts[l]
   x0=max(0,math.ceil(min(p[0],q[0],r[0])));x1=min(w,1+int(max(p[0],q[0],r[0])))
   y0=max(0,math.ceil(min(p[1],q[1],r[1])));y1=min(h,1+int(max(p[1],q[1],r[1])))
   if x0>=x1 or y0>=y1: continue
   u=q-p;v=r-p
   den=u[0]*v[1]-v[0]*u[1]
   if abs(den)<1e-8 or (cull and den>0): continue
   x=np.arange(x0,x1)[None,:]-p[0];y=np.arange(y0,y1)[:,None]-p[1]
   b=(x*v[1]-y*v[0])/den;d=(y*u[0]-x*u[1])/den
   dep=p[2]+u[2]*b+v[2]*d
   zz=z[y0:y1,x0:x1]
   mask=(b>=-1e-6)&(d>=-1e-6)&(b+d<=1.000001)&(dep>zz)
   if not mask.any(): continue
   zz[mask]=dep[mask]
   co=col[i]+b[mask,None]*(col[j]-col[i])+d[mask,None]*(col[l]-col[i])
   if img:
    I=co.astype(int)
    dx,dy=(co-I).T[:, :,None];X,Y=I.T
    co=(1-dy)*((1-dx)*tex[Y,X]+dx*tex[Y,X+1])+dy*((1-dx)*tex[Y+1,X]+dx*tex[Y+1,X+1])
   part=out[y0:y1,x0:x1]
   part[mask,:3]=co
   part[mask,3]=255
 return Image.fromarray(out).resize((w//ss,h//ss),Image.Resampling.LANCZOS)
def inspect(folder,dest,views=[(0,4),(39,21),(180,12),(-90,5)],items=names,w=350,h=260,ss=2,cull=False):
 im=Image.new('RGB',(len(views)*w,len(items)*h),'#374356')
 for i,name in enumerate(items):
  for j,(a,e) in enumerate(views):
   p=raster(folder+'/p-'+name+'.glb',a,e,w,h,ss,cull=cull)
   im.paste(p,(j*w,i*h),p)
 im.save(dest)
if __name__=='__main__': inspect('refs','tmp/refs.png')
def distance_sheet():
 im=Image.new('RGB',(1344,1424),'#313C52')
 for i,n in enumerate(names):
  u=672*(i%2);v=356*(i//2)
  a=Image.open('tmp/check-%s-0.png'%n);b=Image.open('tmp/check-%s-1.png'%n)
  b=b.crop(b.getbbox())
  im.paste(a,(u,v),a);im.paste(b,(u+577-b.width//2,v+172-b.height//2),b)
 im.save('tmp/distances.png')
