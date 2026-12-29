"""Surface shader and high-to-low atlas baker. Run with python3 after the Blender high pass."""
import numpy as np
from PIL import Image
import time,sys
from relief import norm,diff,dots
from meshwork import design,assemble,colors
sin,cos,pi=np.sin,np.cos,np.pi
rng=np.random.default_rng(231)
def load(path):return np.array(Image.open('art/'+path+'.png').convert('RGB'),np.float32)
def crops(name):
 im=load(name);h,w=im.shape[:2];a=h//2;b=w//2
 return [im[i*a+6:(i+1)*a-6,j*b+6:(j+1)*b-6] for i in range(2) for j in range(2)]
pant,canvas,knit,hide=crops('weaves')
scarf,olive,skin,cap=crops('details');face=load('face')
noise=rng.standard_normal((503,509),dtype=np.float32)
def fill(t):return np.asarray(t)[...,None]
def clamp(x):return np.clip(x,0.,1.)
def g(x):return np.exp(-x*x)
def wrap(t):return t-np.floor(t+.5)
def sample(src,x,y,mirror=False):
 h,w=src.shape[:2]
 if mirror:
  x=np.abs((x+w-1)%(w*2-2)-w+1)
  y=np.abs((y+h-1)%(h*2-2)-h+1)
 ix=np.floor(x).astype(np.int32);iy=np.floor(y).astype(np.int32)
 a=(x-ix).astype(np.float32);b=(y-iy).astype(np.float32)
 if src.ndim==3:a=fill(a);b=fill(b)
 return (src[iy%h,ix%w]*(1-a)+src[iy%h,(ix+1)%w]*a)*(1-b)+(src[(iy+1)%h,ix%w]*(1-a)+src[(iy+1)%h,(ix+1)%w]*a)*b
def rand(x,y):return sample(noise,x,y)
def pos(x,y,arr):
 h,w=arr.shape[:2];i=np.minimum(x.astype(np.int32),w-2);j=np.minimum(y.astype(np.int32),h-2)
 a=fill((x-i).astype(np.float32));b=fill((y-j).astype(np.float32))
 return (arr[j,i]*(1-a)+arr[j,i+1]*a)*(1-b)+(arr[j+1,i]*(1-a)+arr[j+1,i+1]*a)*b
def stripe(d,r):return g(d/r)
def saturate(c):return np.clip(c+.5,0,255).astype(np.uint8)
def eyeSkin(X,Y,Z,U,V,tone):
 # Front projection, blend out to the clipped beard and hair at the temples and under the chin.
 x=X*7.64+632;y=(1650-Z)*7.67+416
 xc=np.clip(x,110,1143);yc=np.clip(y,0,1252)
 raw=sample(face,xc,yc)
 lin=raw.mean(axis=-1)
 front=clamp((-Y-35)/28)*clamp((70-np.abs(X))/10)*clamp((Z-1537)/10)
 front*=clamp((1250-y)/85)
 beard=clamp((1583-Z+.34*np.abs(X)+tone*3)/24)*clamp((Z-1534)/8)
 whisker=rand(U*1.7,V*.65+U*.2)*17+rand(U*3,V*1.2)*13
 plain=np.array([160,108,80],np.float32)+fill(tone*8+whisker*.15)
 plain=plain*(1-fill(beard*.67))+fill((74+whisker)*beard*.67)
 hairline=1594-15*clamp(Y/50)+49*g((Y+35)/20)
 hair=clamp((Y+54+4*sin(Z*.1)+tone*1.8)/10)*clamp((Z-hairline+3*tone)/14)
 hairs=(rand(U*1.4+V*.38,V*.23)*9+rand(U*3+V*.8,V*.57)*7+rand(U*.23,V*.13)*6)
 plain=plain*(1-fill(hair))+(np.array([44,34,30],np.float32)+fill(hairs))*fill(hair)
 rgb=raw*fill(front)+plain*fill(1-front)
 rgb*=fill((.95-.12*clamp((Z-1673)/17))*(1-.12*clamp((1556-Z)/18)))
 pupil=g((np.abs(X)-32)/15)*g((Z-1650)/5)*front
 return rgb,lin*.00064*front+tone*.009,.63-.235*pupil+.06*beard
def shader(c,A,U,V,du,dv,seed):
 name=c.name;mat=c.mat;x,y,z,nx,ny,nz,K,AO=np.moveaxis(A,-1,0)
 W=c.u[-1];H=c.v[-1];u=U/W;v=V/H
 a=U+seed*17;b=V+seed*43
 grain=rng.standard_normal(x.shape,dtype=np.float32)
 mid=rand(a*.27,b*.27);big=rand(a*.035,b*.035)
 mottled=mid*.5+big*.73+rand(a*.09,b*.09)*.58
 rough=np.full(x.shape,.79,np.float32);metal=np.zeros_like(rough)
 hue=np.asarray(colors[mat],np.float32)
 fade=0.;dirt=0.;wear=0.;thread=0.;dent=0.;black=0.;extra=0.;cavity=0.
 def sewn(d,q,scale=1):
  nonlocal thread,dent,black
  st=g((d-2.7*scale)/(scale*.54))*(.5+.5*np.tanh((cos(q*1.84/scale)+.49)*5))
  thread=thread+st;dent=dent+scale*(.38*st+.63*g((d-2*scale)/(2*scale))-.85*g(d/(1.06*scale)))
  black=black+g(d/(.95*scale))*.55
 if mat=='face':
  rgb,height,rough=eyeSkin(x,y,z,U,V,mottled)
  height=height+grain*.012
 elif mat in ['skin','finger']:
  skinPx=sample(skin,a*2,b*2,True)
  rgb=hue+fill((skinPx.mean(axis=2)-skin.mean())*.77+grain*3+mottled*5)
  height=grain*.021+mid*.018
  if name=='neck':
   rgb*=.52
   height*=.55
  rough*=.71
  if name in ['finger','thumb']:
   joint=g((v-.46)/.021)+g((v-.73)/.017)
   rgb*=fill(1-.11*joint+.06*sin(u*2*pi))
   nail=clamp((nx*np.sign(x)-.46)*3)*clamp((v-.78)*26)*clamp((.969-v)*38)
   rgb+=fill(nail)*np.array([23,22,20],np.float32)
   height+=.31*nail-.21*joint;rough-=.17*nail
  if name=='forearm':
   h=g((np.sin(12*u*pi+v*4+big*.28))/.14)
   height+=.54*h;rgb+=fill(h)*np.array([-4,1,0],np.float32)
 elif mat=='scarf':
  raw=sample(scarf,U*5.5,(1-v)*603,True)
  rgb=raw*.64+np.array([9,12,16],np.float32)+fill(grain*7+mottled*4)
  height=(raw.mean(-1)-98)*.0016+grain*.046+mid*.025
  rough*=1.08
 else:
  metallic=mat in ['steel','brass']
  leather=mat in ['boot','hide','lid','pad','belt','lace']
  if mat in ['pant','cargo','flap']:src=pant
  elif mat in ['knit','cuff']:src=knit
  elif mat in ['cap','visor']:src=cap
  elif leather:src=hide
  elif mat=='olive' or metallic:src=olive
  else:src=canvas
  rate={'knit':3.4,'cuff':3.5,'cap':5.9,'visor':6.1,'olive':5.7,'pad':5.4}.get(mat,2.62 if c.group=='body' else 5.55)
  raw=sample(src,a*rate,b*rate,True)
  l=raw.mean(axis=2)-np.float32(src.mean());weave=sin(a*5.7+b*.66)*cos(b*5.2-a*.48)
  contrast=.91
  if mat=='stripe':contrast=1.6
  if mat=='olive':contrast=1.07
  if mat=='cuff':contrast=1.18
  if mat=='pad':contrast=.43
  rgb=hue+fill(l*contrast+weave*4.3+grain*3.4+4.3*mottled)
  height=l*.004+grain*.022+weave*.027+mid*.019
  if metallic or mat in ['olive','dial']:
   height*=.38;rough*=.57
   if metallic:metal+=.85;rgb+=fill(15*big)
   if mat=='olive':
    exposed=clamp((l-21)*.06+K*3);metal+=exposed*.78
    rgb+=fill(exposed*53)
    black+=.36*g((v-.19)/.016)
   if mat=='dial':
    X=y+49;Y=z-984;r=np.hypot(X,Y)
    tick=g(wrap(np.arctan2(Y,X)*12/(2*pi))*15)*clamp((r-11)*2)*clamp((16-r)*2)
    rgb=np.array([22,27,29],np.float32)+fill(184*clamp(tick+g((Y-X*.45)/.83)*clamp((X+2)/3)+g((Y+X*1.8)/.84)*clamp((Y+2)/3)))
    rough=rough*.48
   if name=='slot':
    slit=g((z-1626+(abs(x)-104)*.27)/1.05)
    black+=.75*slit;dent-=1.8*slit
  if leather:rough*=.75
  if mat in ['pant','knit']:
   # finer oblique cloth buckling, especially knee and elbow
   t=u*2*pi
   for scale,phase in [(63,0),(42,1)]:
    h=wrap((z+28*sin(t*2+z*.014+phase)+16*sin(t+.028*z+seed)+2*big)/scale)*scale
    mask=(.27+.42*g((z-555)/107)+.64*g((z-325)/100)+.46*g((z-1200)/71))*(.55+.43*sin(t*2+.04*z+phase))
    dent+=mask*(1.8*g((h-6)/6)-1.85*g(h/3.8))
    black+=mask*.52*g(h/4.4);wear+=mask*13*g((h-6)/6)
  if name=='trouser':
   sewn((u-.378)*W,V,1.3);sewn((.368-u)*W,V,1.2)
   sewn((u-.879)*W,V,1.)
   sewn(z-592-4*sin(x*.057),U,1.15)
   sewn(z-252-6*cos(t*2),U)
   dirt+=clamp(.43+big*.32+mid*.17)*(g((z-567)/71)*clamp(-ny)+.62*g((z-287)/62))
   wear+=10*g((z-564)/64)*clamp(-ny)
  if name=='rise':
   sewn(x+1,z);sewn((x-23+18*g((z-872)/16))*clamp((-y+15)/14)+100*clamp(y/40),z)
   sewn((np.abs(x)-131-.52*(z-941)),z,1.28)
   sewn(z-955+30*clamp((-y+60)/100)+90*clamp((abs(x)-102)/30)+75*clamp((48-abs(x))/10),x)
  if name=='sleeve':
   sewn((u-.395)*W,V);sewn((.88-u)*W,V)
  if name=='turnup':
   sewn(V-H*.42,U)
  if name=='boot':
   X=abs(x)-161+.105*(y-29)
   sewn(z-32+3*sin(y*.04),U,.9)
   sewn(z-225,U)
   sewn(np.abs(X)-25+60*clamp((y+25)/35)-.23*clamp((149-z)/69)*(149-z),z)
   sewn(y+133-.006*X*X+100*clamp((46-z)/10),x)
   sewn(z-69+19*clamp((-y-4)/60)+38*clamp((45-y)/36),U)
   sewn(10-abs(X)+70*clamp((y-80)/-20),z)
   dirt+=clamp(1.1+.41*big+.22*mid+.24*grain)*(.45*g((z-140)/98)+.95*g((z-34)/24)+.71*g((y+168)/40))
   black+=clamp((28-z)/6)*(.38+.4*g(wrap(U/24)*7))
  if mat in ['belt','web','stripe','vest','cap','visor']:
   if name=='vest':
    sewn(z-1116,U);sewn(z-1351-43*clamp((abs(x)-75)/60),U)
    sewn(146-abs(x)-27*clamp((z-1244)/120),z,1.43)
   if name in ['belt','watchband','cap-tab']:
    sewn(V-H*.23,U);sewn(H*.77-V,U)
    hole=g(wrap(x/25)*7)*g((z-1031)/3)*clamp((-y-107)/20)
    black+=.9*hole;dent-=1.5*hole
   if name in ['webbing','stripe','cinch']:
    sewn(V-8,U);sewn(H-V-8,U)
    sewn(U-3,V);sewn(W-U-3,V)
    if name=='webbing':
     d=wrap(u*6)*W/6;sewn(d,V,.91);sewn(-d,V,.91)
     black+=.19*g(d/4)
    if name=='stripe':
     rgb*=.92
     dirt+=clamp(.18*big+.19*mid+grain*.082+.18+g((V-8)/6)*.32+g((H-8-V)/6)*.3)
     rgb-=fill(dirt)*np.array([57,63,68],np.float32)
     dirt=0
   if name=='shoulder':
    sewn((.5-abs(wrap(u*2)))*W/2-5,V)
   if name=='cap':
    slit=clamp((y-78)/6)*clamp((1-(x/39)**2-((z-1711)/32)**2)*48)
    black+=slit*.53;dent-=slit*1.
    d=wrap(u*6)*W/6;sewn(d,V,.92);sewn(-d,V,.92)
    sewn(V-42,U,.9)
    r=np.hypot((abs(wrap(u*6))-.5)*W/6,V-73)
    black+=.77*g(r/3.1);thread+=g((r-3.2)/.62)
    dirt+=clamp(big+.22*mid)*.18
   if name=='visor':
    for i in [9,14,19,24]:sewn(np.abs(V-H*.5)-i,U,.94)
    sewn(U-5,V);sewn(W-U-5,V)
    black+=.48*clamp((.5-v)*10)
    dirt+=.34*clamp(mid*.22+big*.42)*g((v-.56)/.18)
  if name in ['bellows','flap','kit','lid','loop','slider']:
   j=3 if name not in ['slider','loop'] else 3
   sewn(V-c.v[j]+1,U,1.07);sewn(V-c.v[j]-4,U,.93)
   if name=='bellows':
    d=y-9+.032*(z-690)
    for i in [-18,18]:
     sewn(d-i,z);dent+=2*g((d-i-6)/6);black+=.4*g((d-i+1)/3.1)
   if name=='kit':sewn(wrap(u*2)*W*.5,V)
   if name=='lid':wear+=9*g((v-.47)/.1)
  if name=='band':
   sewn(wrap(u*2)*W*.5,V,.85)
  if mat=='pad':black+=.32*g(wrap(u*15+.4*cos(v*3))*11)*g((v-.34)/.21)
  if mat=='lace':height+=.074*sin(a*3+b*2.2)
  if mat in ['knit','cuff','pant','cargo','flap','vest','stripe','web']:
   rough+=.029*sin(a*6.15)*cos(b*6.02)
  wear=wear+np.maximum(K,0)*(205 if metallic else 109)*(1+.23*grain)
  black=black+np.maximum(-K,0)*1.55
  height+=dent
  rgb=rgb*fill(np.clip(1-black,.21,1.12))+fill(wear)
  rgb+=fill(thread)*np.array([58,48,36],np.float32)
  rgb+=fill(dirt)*np.array([42,32,20],np.float32)
 rough=rough+.039*grain+.037*mid-.11*K
 AO=clamp(AO)
 shade=.34+.66*AO
 if name=='face':shade=.64+.36*AO
 rgb*=fill(shade)
 return saturate(rgb),height,saturate(np.stack([AO,clamp(rough),clamp(metal)],axis=-1)*255)
def render(c,A,seed):
 X,Y,w,h,rot=c.rect
 us=(np.arange(w,dtype=np.float32)+.5)*c.u[-1]/w;vs=(np.arange(h,dtype=np.float32)+.5)*c.v[-1]/h
 xi=np.interp(us,c.u,np.arange(c.n)).astype(np.float32);yi=np.interp(vs,c.v,np.arange(c.m)).astype(np.float32)
 k=(A.shape[1]-1)//(c.n-1)
 S=norm(diff(c.p,1));T=norm(diff(c.p,0))
 N=norm(np.cross(S,T))*(-1 if c.reverse else 1)
 B=np.concatenate([S,N],axis=-1).astype(np.float32)
 arrays=np.empty((h,w,3,3),np.uint8)
 for j in range(0,h,144):
  j0=max(0,j-1);j1=min(j+145,h)
  x=xi[None,:];y=yi[j0:j1,None]
  U,V=np.broadcast_arrays(us[None,:].astype(np.float32),vs[j0:j1,None].astype(np.float32))
  R=pos(x*k,y*k,A)
  albedo,H,orm=shader(c,R,U,V,c.u[-1]/w,c.v[-1]/h,seed)
  basis=pos(x,y,B)
  t=norm(basis[:,:,:3]);n=norm(basis[:,:,3:]);b=norm(np.cross(n,t))*(-1 if c.reverse else 1)
  normal=R[...,3:6]
  D0,D1=np.gradient(H)
  if c.name=='face':
   normal=normal*.42
   D0*=.58;D1*=.58
  a=np.clip(dots(normal,t),-.42,.42)-np.clip(D1*w/c.u[-1],-1.1,1.1)*.66
  b=np.clip(dots(normal,b),-.42,.42)-np.clip(D0*h/c.v[-1],-1.1,1.1)*.66
  if rot:a,b=-b,a
  nn=saturate((norm(np.stack([a,b,np.ones_like(a)],axis=-1))*.5+.5)*255)
  p=slice(j-j0,min(h-j0,j+144-j0))
  arrays[j:j+144]=np.stack([albedo[p],nn[p],orm[p]],axis=-2)
 if rot:arrays=np.rot90(arrays,-1)
 return np.pad(arrays,((10,10),(10,10),(0,0),(0,0)),mode='edge')
def run():
 cs=design();assemble(cs)
 start=time.time()
 high=np.load('tmp/high.npz')
 for group in ('head','body'):
  if len(sys.argv)>1 and group not in sys.argv:continue
  out=np.zeros((4096,4096,3,3),np.uint8)
  for i,c in enumerate(cs):
   if c.group!=group:continue
   image=render(c,high['c%d'%i],i)
   x,y,w,h,rot=c.rect;hh,ww=image.shape[:2]
   out[y-10:y-10+hh,x-10:x-10+ww]=image
  for i,f in enumerate(['color','normal','orm']):
   path='tmp/'+group+'_'+f+'.jpg'
   Image.fromarray(out[::-1,:,i].copy()).save(path,quality=95,subsampling=0)
   print(path,time.time()-start,flush=True)
if __name__=='__main__':run()
def far_images():
 for a in ['color','normal','orm']:
  im=Image.new('RGB',(1024,1024))
  for x,name,w in [(0,'body',752),(752,'head',272)]:
   im.paste(Image.open('tmp/'+name+'_'+a+'.jpg').resize((w,1024),Image.Resampling.LANCZOS),(x,0))
  im.save('tmp/far_'+a+'.jpg',quality=95,subsampling=0)
if __name__=='__main__':far_images()
