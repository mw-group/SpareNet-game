import numpy as np,sys,os,json,math,struct,io
from PIL import Image, ImageDraw,ImageFont
names=['boiler','press','stove','vat','cabin','shelf','counter']
def load(path):
 b=open(path,'rb').read(); start=20+int.from_bytes(b[12:16],'little'); g=json.loads(b[20:start]); blob=b[start+8:]
 def view(i):
  r=g['bufferViews'][i];pos=r.get('byteOffset',0);return blob[pos:pos+r['byteLength']]
 def acc(i):
  a=g['accessors'][i];return np.frombuffer(view(a['bufferView']),{5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 tex=view(g['images'][0]['bufferView']) if g.get('images') else None
 objs=[]
 for nd in g['nodes']:
  m=g['meshes'][nd['mesh']];p=m['primitives'][0];att=p['attributes']; v=acc(att['POSITION'])[:,[0,2,1]].copy();v[:,1]*=-1
  objs.append((nd['name'],m['name'],g['materials'][p['material']]['name'],v,acc(p['indices']).reshape(-1,3),acc(att.get('COLOR_0',att.get('TEXCOORD_0')))))
 return objs,tex,g
def shells(v,f):
 d={}; par=list(range(len(v)))
 def root(i):
  while par[i]!=i: i=par[i]
  return i
 for i,p in enumerate(v.round(5)):
  a=tuple(p);par[i]=d.setdefault(a,i)
 for i,j,k in f:
  par[root(i)]=root(j);par[root(k)]=root(j)
 group={}
 for i in range(len(v)):group.setdefault(root(i),[]).append(i)
 return list(group.values())
def turn(objs,tex,a,e,w,h,s=None,back=(50,61,75),cull=True):
 ca,sa,ce,se=map(lambda f:f(),(lambda:math.cos(a),lambda:math.sin(a),lambda:math.cos(e),lambda:math.sin(e)))
 R=np.array([[ca,sa,0],[se*sa,-se*ca,-ce],[ce*sa,-ce*ca,se]]).T
 data=np.vstack([o[3] for o in objs])@R;bb=data[:,:2];mid=(bb.min(0)+bb.max(0))/2
 s=s or .9*min([w,h]/np.ptp(bb,axis=0));col=np.zeros((h,w,3),'f')+back;zbuf=np.full((h,w),-100.)
 if tex:tex=np.asarray(Image.open(io.BytesIO(tex))).astype(float)
 for n,m,mat,v,f,uv in objs:
  vt=v@R;vt[:,:2]=(vt[:,:2]-mid)*s+[w*.5,h*.5]
  T=vt[f]; x,y,z=T.transpose(2,1,0)
  det=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
  for i in np.where(det<-.000001 if cull else abs(det)>.000001)[0]:
   xl,yl=np.maximum(0,np.floor(T[i].min(0)[:2]).astype(int));xr,yr=np.minimum([w,h],np.ceil(T[i].max(0)[:2]).astype(int)+1)
   if xl>=xr or yl>=yr:continue
   yy,xx=np.ogrid[yl:yr,xl:xr]; dx=xx-x[0,i];dy=yy-y[0,i]
   u=(dx*(y[2,i]-y[0,i])-dy*(x[2,i]-x[0,i]))/det[i];l=(dy*(x[1,i]-x[0,i])-dx*(y[1,i]-y[0,i]))/det[i];b=1-u-l
   zz=b*z[0,i]+u*z[1,i]+l*z[2,i]; depth=zbuf[yl:yr,xl:xr];mask=(b>=-1e-6)&(u>=-1e-6)&(l>=-1e-6)&(zz>depth)
   if not mask.any():continue
   depth[mask]=zz[mask]; res=np.array([b[mask],u[mask],l[mask]]).T@uv[f[i]]
   if tex is None:rgb=np.where(res<=.0031308,12.92*res,1.055*res**(1/2.4)-.055)*255
   else:
    tx,ty=(res*len(tex)-.5).T;j=tx.astype(int);k=ty.astype(int);rx=(tx-j)[:,None];ry=(ty-k)[:,None]
    rgb=(tex[k,j]*(1-rx)+tex[k,j+1]*rx)*(1-ry)+(tex[k+1,j]*(1-rx)+tex[k+1,j+1]*rx)*ry
   col[yl:yr,xl:xr][mask]=rgb[:,:3]
 return Image.fromarray(col.clip(0,255).astype('uint8'))
if __name__=='__main__':
 base=sys.argv[1]; items=sys.argv[2:] or names; W=345;H=380;sheet=Image.new('RGB',(W*5,len(items)*H))
 for i,item in enumerate(items):
  objs,tex,g=load(base+'/p-'+item+'.glb');print(item)
  for n,m,mat,v,f,uv in objs:
   sh=shells(v,f);print(n,m,mat,len(f),len(sh),v.min(0).round(4),v.max(0).round(4))
   if base=='refs':
    for r in sh[:50]:print(len(r),v[r].min(0).round(3),v[r].max(0).round(3),(uv[r].mean(0)**.45*255).astype(int))
  for j,(a,e) in enumerate([(0,.04),(.65,.38),(1.57,.04),(math.pi,.12),(3.97,.5)]):
   sheet.paste(turn(objs,tex,a,e,W*2,H*2,cull=base!='refs').resize((W,H),Image.Resampling.LANCZOS),(j*W,i*H))
  sheet.save('tmp/'+base+'.png')
