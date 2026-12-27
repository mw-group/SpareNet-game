import os
import numpy as np
from math import pi
from atlas import *
from draw import raster,sample
from sculpture import smooth,clamp,mix
def read(path):
 try:
  from PIL import Image
  return np.array(Image.open(path).convert('RGB'),float)
 except ImportError:
  import bpy
  im=bpy.data.images.load(os.path.abspath(path));im.colorspace_settings.name='Non-Color'
  a=np.empty(im.size[0]*im.size[1]*4,'f');im.pixels.foreach_get(a)
  return a.reshape(im.size[1],im.size[0],4)[::-1,:,:3].astype(float)*255
def write(path,pix):
 try:
  from PIL import Image
  Image.fromarray(pix).save(path,quality=97,subsampling=0)
 except ImportError:
  import bpy
  h,w=pix.shape[:2]
  im=bpy.data.images.new('Pigment',width=w,height=h,alpha=False)
  im.colorspace_settings.name='Non-Color'
  arr=np.ones((h,w,4),'f');arr[:,:,:3]=pix[::-1]/255;im.pixels.foreach_set(arr.ravel());im.update()
  im.filepath_raw=os.path.abspath(path);im.file_format='JPEG'
  im.save(quality=98)
def noise(x,y):
 # irregular angular daubs
 q=x.astype(float)+17.09;r=y.astype(float)+48.12
 a=np.floor(q).astype(int);b=np.floor(r).astype(int);t=q-a;u=r-b
 def at(i,j):return rnd[(b+j)%256,(a+i)%256]
 return mix(mix(at(0,0),at(1,0),t),mix(at(0,1),at(1,1),t),u)
rnd=np.random.default_rng(417).normal(size=(256,256))
def bell(t):return np.exp(-t*t)
def near(x,y,X,Y,w,h):return bell((x-X)/w)*bell((y-Y)/h)
def wash(x,y):
 return (noise(x/46,y/107)*7+noise(x/19,y/46)*6+noise(x/6,y/30)*5+noise(x/4,y/6)*3)
def occlusion(points,norms):
 # Hemispherical multi-distance accessibility on the sculpt.
 out=np.zeros(len(points));total=np.zeros(len(points))
 for i in range(16):
  t=i*2.39996;z=(i+.5)/8-1;w=(1-z*z)**.5
  a=np.array([w*np.sin(t),w*np.cos(t),z]);b=np.array([np.cos(t),-np.sin(t),0])
  axes=np.array([b,np.cross(a,b),a])
  k=(P-[0,450,1050])@axes.T
  _,_,depth=raster(k[:,:2]*.166+221,F,442,442,k[:,2])
  q=(points-[0,450,1050])@axes.T
  u,v=np.clip((q[:,:2]*.166+221).astype(int),0,441).T
  delta=depth[v,u]-q[:,2]
  dot=clamp(np.sum(norms*a,axis=1))
  out+=smooth((delta-11)/26)*dot
  total+=dot
 return out/np.maximum(.001,total)
def bake():
 concept=read('concept.png');study=read('study.png')
 gray=study.mean(2)
 f,bar,_=raster(UV,None,1024,1024)
 ids=f>=0;faces=f[ids]
 def interp(attr):return np.einsum('ij,ijk->ik',bar[ids],attr[faces])
 p=interp(P[F]);n=interp(N[F]);n/=np.maximum(.00001,np.linalg.norm(n,axis=1))[:,None]
 coord=interp(U)
 if os.environ.get("DRAFT") and os.path.exists("tmp/ao.npy") and len(np.load("tmp/ao.npy"))==len(p):
  ao=np.load("tmp/ao.npy")
 else:
  ao=occlusion(p,n)
  if os.environ.get("DRAFT"):np.save('tmp/ao.npy',ao)
 # Test the contour from the game direction. Only break to paper
 # where a brush two centimetres wide would actually leave the form.
 _,_,depth=raster(P[:,[0,2]]*.5+[530,24],F,1060,1100,P[:,1])
 def border(dx,dy):
  x,y=np.clip((p[:,[0,2]]*.5+[530+dx,24+dy]).astype(int),0,[1059,1099]).T
  return smooth((p[:,1]-depth[y,x]-43)/54)
 lightedge=np.maximum.reduce([border(-8,6),border(-4,9),border(-10,0)])
 out=np.zeros((1024,1024,3))
 vals=np.zeros((len(p),3))
 for name in rects:
  sel=tags[faces]==name
  if not np.any(sel):continue
  x,d,z=p[sel].T;nx,ny,nz=n[sel].T;u,t=coord[sel].T
  a=ao[sel]
  sx=x+.47*d+.17*z;sy=z-.7*d-.29*x
  cloud=wash(sx,sy)
  grain=noise(.39*sx,.48*sy)
  light=(-nx*.51+ny*.32+nz*.79)
  edge=clamp((.65-abs(ny))/.33)*smooth((.78*nz-.62*nx+.16)*2)
  broken=smooth(.51+noise(sx/39,sy/66)*.58+grain*.17+noise(sx/9,sy/15)*.19)
  rust=0
  value=128+62*light+cloud
  rim=edge*broken
  if name in ('front','back') or name.startswith('rim'):
   # Forged iron. Preserve the irregular dry strokes of the concept, and
   # vary the orientation and scale of the mill marks on each face.
   q=clamp((x+850)/1700)
   if name=='back':q=1-q
   ix=1244+447*q+8*np.sin(z*.009)
   iy=836-z*.345+21*np.sin(x*.005)
   if name.startswith('rim'):
    ix=1260+410*u;iy=562-87*t
   pigment=sample(concept,ix,iy)
   iron=pigment.mean(1)
   streak=noise((x-.11*z)/14,z/98)
   rust=clamp((pigment[:,0]-pigment[:,2]-14)/27)*smooth((iron-44)/54)
   value=iron*.84-13+cloud*.46+streak*4
   if name=='back':value=iron*.91-8+cloud*.43
   # broad pressure marks and sheared flaking patches
   value+=noise((x-z*.22)/86,z/54)*6+noise((x-.39*z)/151,z/96)*5
   value+=smooth((noise((x+.8*z)/171,z/109)-.68+cloud*.019)*7)*(16+cloud*.67)
   value+=smooth((abs(x)-760+cloud*.83)/60)*12
   rim*=0
   if name.startswith('rim'):
    value+=([16,-8,-4,42][int(name[-1])]+noise(u*31,t*1.5)*11)
    rim=smooth((t-.81)*10)*broken*(.77 if name in ('rim3','rim0') else .17)
   if name=='front':
    # flow from ribs into the side of the wall
    band=sample(concept, np.clip(322+x*.349+12*np.sin(z*.006),344,567),np.clip(840-z*.423+.082*x,373,836))
    weld=smooth((d-161+cloud*.32)/40)*smooth((250-x+(.8*z-370)+cloud)/130)
    weld*=smooth((z*.59+2-x)/105) * smooth((x+255)/201)
    value=mix(value,band.mean(1)*1.27-18+cloud*.62+light*14,weld)
    rust=np.maximum(rust,clamp((band[:,0]-band[:,2]-21)/38)*weld)
    # brush marks between the drape and the flow
    body=smooth((d-175)/132)*smooth((135-x)/280)
    warp=x+.19*z+86*np.sin(z*.0042+x*.003)+cloud*.55
    field=sample(gray,1280+((warp*.63+370)%438),np.clip(796-(z-220)*.65,40,795))
    c=field*.62+light*18+cloud*.65+16
    c+=near(x,z,-391,1198,320,143)*26
    value=mix(value,c,body)
    rust*=1-body
    # thicker, more fluid wall wash
    value+=weld*(17+13*noise((x-.67*z)/45,z/168)+13*light)
    value-=30*near(x,z,-305,725,380,335)
    value+=19*near(x,z,-255,1150,205,158)
    # faded blanket drops across the sternum
    fold=x+143+.17*(z-784)+21*np.sin(z*.007)
    rag=smooth((z-530-74*np.sin(x*.06)-cloud)/20)*smooth((72-abs(fold)+.37*cloud)/6)*body
    value=mix(value,62+cloud+21*np.sin(fold*.055)-40*bell((fold-65)/9)+16*bell((fold+61)/6),rag)
    rim=broken*(smooth((z-1220)/65)*smooth((d-179)/165)*smooth((nz-.4)*3)*.94)
    value+=18*near(d,z,302,1328,105,34)
    # chips in the arrises
    value+=smooth((148-d)/15)*37+smooth((x-790)/25)*8
    rim=np.maximum(rim,broken*smooth((147-d)/16)*.55)
   rust*=.55
  if name in ['skull','crown']:
   k=abs(u*18-9)
   sy=654-636*t
   mid=np.interp(sy,[18,141,300,444,550,654],[305,309,321,322,316,302])
   left=np.interp(sy,[18,48,107,192,271,328,385,445,481,541,567,617,654],[249,173,106,78,81,93,105,127,139,146,157,204,245])
   right=np.interp(sy,[18,48,107,192,271,328,385,445,481,541,567,617,654],[361,434,492,527,526,511,495,474,464,449,436,395,354])
   f0=np.interp(k,[0,1,2,3,4,5,6,7,8,9],[0,.18,.398,.70,.9,.992,.975,.94,.9,.8])
   sx=mix(mid,np.where(u<.5,left,right),f0)
   face=sample(gray,sx,sy)
   side=135+light*57+cloud*.84
   value=mix(face*1.08-12,side,smooth((k-3.75)/1.72))
   if name=='crown':value=182+cloud
   rim=broken*smooth((.37-abs(ny))/.28)*smooth((nz-nx*.75-.25)*2.3)
   if name=='skull':rim*=smooth((k-2)*2)
   value-=22*bell((z-1122)/99)
  if name=='ear':
   sx=u*566+616;sy=860-850*t
   value=sample(gray,sx,sy)*1.10-12+cloud*.40
   value+=light*10
   rim=broken*smooth((.45-ny)*4)*smooth((nz-nx*.64-.21)*2)
   a*=.30
  if name=='earback':
   value=117+45*light+cloud
   rim*=.66
  if name=='neck' or name=='tragus':
   value=124+51*light+cloud+noise((z+.31*x)/17,d/65)*10
   if name=='neck':
    stretch=z+.39*x-.25*(d-445)
    value+=14*np.sin(stretch*.096)+noise(stretch/10,x/69)*9+10*bell((stretch-1136)/12)
    value-=22*bell((stretch-1081)/8)+17*bell((stretch-1160)/15)
    value=mix(42+cloud*.72,value,smooth((t-.08)/.43))
    # blanket at the base of the throat
    k=x*.9+.35*z-202+cloud*.27
    value=mix(71+cloud+19*light+22*np.sin(k/11)-43*bell((k-14)/13),value,smooth((k-1)/6))
   if name=='tragus':value*=.79
  if name in ('arm','cloth','hem'):
   # heavy, dull charcoal cloth, stitchwork within the paint
   if name=='arm':
    bx=1229+534*clamp((u-.294)*1.75)
    by=np.clip(50+t*2750,20,833)
    val=sample(gray,bx,by)*.88
    val=mix(54+noise(u*13,t*6)*17,val,smooth((u-.22)*15)*smooth((.88-u)*18))
    val+=light*22+cloud*.59+7
    val+=near(u,t,.53,.11,.07,.052)*24
    val+=19*bell((t-.16)/.009)-23*bell((t-.175)/.009)
    val=mix(58+light*23+cloud,val,smooth(t/.047))
    val-=bell((t-.195)/.018)*28
    value=mix(val,144+light*57+wash((u-.13*t)*412,t*1302)*1.02,smooth((t-.181)/.024))
    value-=32*bell((t-.214)/.026)
    value-=15*bell((t-.447)/.015)
    value-=52*smooth((t-.906)/.097)
    # sinews along the forearm, varied broad facets on the bones
    b=u+.044*np.sin(8*t+1)+.023*noise(t*8,u*9)
    value+=smooth((t-.49)/.09)*(19*np.sin(b*34)+noise(b*33,7*t)*9-14)
    value+=13*noise(u*22,t*10)*smooth((t-.192)/.06)
    value+=24*near(u,t,.556,.417,.136,.027)
    rim=broken*smooth((.56-abs(ny))*4.8)*smooth((nz-nx*.71-.23)*2)
    rim*=np.where(t<.2,.74,1)
   else:
    bx=1229+490*clamp(u+.14*t)
    by=39+763*clamp(t)
    value=sample(gray,bx,by)*.69+cloud*.48+light*22
    value=mix(33+cloud*.7,value,smooth((t-.04)/.32))
    value+=noise(u*24,t*3)*9+14*np.sin(32*u+t*3)
    rim=broken*smooth((-nx-.6)*5)*smooth((.46-abs(ny))*6)*.75
    if name=='hem':value=34+cloud
  if name=='leg':
   value=111+53*light+wash((u-.22*t)*595,t*1310)+noise(u*23,t*4)*7
   value+=near(u,t,.25,.42,.13,.065)*33+noise(u*9,t*8)*11
   value+=11*np.sin(u*31+t*1.8)*bell((t-.63)/.13)
   value+=noise(u*31,11*t)*8+9*noise(u*11,17*t)
   value+=14*np.sin(u*28+11*t)*bell((t-.49)/.09)
   value-=17*bell((t-.515)/.019)
   value=mix(37+cloud,value,smooth((t-.045)/.275))
   value+=14*light
   rim=broken*smooth((.55-abs(ny))*5.7)*smooth((nz-nx*.7-.055)*2)
  if name in ('leg','felt'):
   v0=z+21*np.sin(x*.017+d*.012)+noise(sx/24,sy/29)*2
   if name=='felt':v0=z+(.91*(d-770)-.45*(x+390))*.47+14*np.sin(x*.021)
   a1=(v0/34)%1
   a2=((v0-.28*x+.36*d)/31)%1
   b=mix(a1,a2,smooth((noise(x/70,z/75)+.6)*2))
   felt=108+light*35+cloud+grain*4+16*np.sin(b*4.3)-33*bell((b-.91)/.129)+13*bell((b-.1)/.05)
   felt-=46*smooth((38-z)/25)
   value=mix(value,felt,smooth((307-z+16*np.sin(x*.03))/8))
   rim*=.87
  if name=='sole':value=34+cloud;rim*=0
  if name=='hand':
   band=t+.075*np.sin(u*2*pi+1.3)
   value=31+light*25+cloud*.84+10*np.sin(u*19+t)
   # compressed fingers and burnished striking pad
   value-=18*bell((band-.46)/.025)+13*bell((band-.42)/.016)
   value+=39*bell((band-.77)/.055)*smooth((light-.1)*3)
   value=mix(85+light*51+cloud,value,smooth((t+noise(u*24,t*5)*.054-.03)/.25))
   value+=smooth((u-.34)/.23)*(16*np.sin(42*u+4*t)+9*np.sin(66*u+t))*bell((t-.415)/.22)
   value+=36*near(u,t,.78,.56,.091,.073)
   rise=t-.14*np.sin(u*5.8)
   for k in range(3):
    r=.60+.095*k
    m=u-.037*np.sin(6*t)-r
    value+=bell((rise-.60)/.238)*(23*bell((m-.037)/.027)-25*bell(m/.013))
    value+=33*near(m,t, .049,.42,.024,.04)
   value+=24*bell((t-.615+.04*np.sin(31*u))/.022)*smooth(light*2.2)
   rim*=.87
  if name in ('finger','nail'):
   value=141+light*54+cloud
   if name=='finger':
    value=mix(41+light*25+cloud,value,smooth((t+.03)/.27))
    value-=26*bell((t-.53)/.032)+18*bell((t-.80)/.021)
   rim*=.72
  if name in ('leg','arm','cloth','hand','neck','skull','crown','ear','felt','front','finger'):
   edge=lightedge[sel]*smooth((ny+.17)/.42)*smooth((.81-ny)/.23)
   rim=np.minimum(rim,.07)+edge*broken*.98
   if name=='front':rim*=smooth((d-173)/118)*smooth((z-320)/130)
   if name=='cloth':rim*=.8
  if name=='earback':rim*=.24
  # Carry the washes across seams in world space. Scapula, upper chest,
  # collar and throat share the same strokes on both sides of the UV cuts.
  if name in ('front','neck','arm','cloth','leg'):
   mask=np.ones_like(t)
   if name=='neck':mask=1-smooth((t-.16)/.41)
   if name=='cloth':mask=1-smooth(t/.28)
   if name=='arm':mask=1-smooth(t/.067)
   if name=='leg':mask=1-smooth(t/.18)
   if name=='front':mask=smooth((d-180)/100)*smooth((z-191)/78)*smooth((96-x)/173)
   arc=x-126*np.sin(z*.004+.185*x*.01)-78*np.sin(d*.009)
   fold=noise(arc/47,z/270)
   pooled=50+light*19+cloud*.72+fold*16+noise(arc/16,z/95)*8
   fold=x+157+.15*(z-777)+21*np.sin(z*.006)+.38*cloud
   width=61+.055*(z-750)
   woven=76+cloud+14*light+21*np.sin(fold*.056)-42*bell((fold-width+5)/9)+18*bell((fold+width-4)/8)
   rag=smooth((z-596-74*np.sin(x*.06)-cloud)/15)*smooth((width-abs(fold))/8)
   pooled=mix(pooled,woven,rag)
   # long diagonal collar band
   w=x*.91+.334*z-174+cloud*.35
   collar=(76+cloud+23*light+18*np.sin(w/12)-41*bell((w-14)/10)+22*bell((w+37)/10))
   pooled=mix(pooled,collar,smooth((97-abs(w+49))/9)*smooth((z-964)/142))
   pooled=mix(pooled,103+light*45+cloud+13*np.sin(.059*w),smooth((w-40)/10)*smooth((z-1077)/119)*smooth((d-263)/152))
   pooled-=21*near(x,z,-350,764,375,267)
   pooled*=.57+.43*smooth((d-238)/164)
   value=mix(value,pooled,mask)
   rust*=1-mask
   if name=='neck':
    rim*=smooth(t/.31)*.72
    value=mix(33+cloud*.6,value,smooth((d-286)/122))
    value+=bell((z+.37*x-1130)/12)*17*smooth((d-328)/95)
   if name=='front':
    shade=smooth((z-1192)/60)*smooth((1450-z)/80)*smooth((x+300)/94)*smooth((68-x)/64)*smooth((353-d)/80)
    value=mix(value,33+cloud*.6,shade)
   if name=='front':rim*=smooth((d-270)/155)
   if name=='cloth':
    rim*=smooth(t/.33)*.6
    value+=16*smooth(t/.29)*smooth(ny*3)
    value+=18*bell((t-.91-.027*np.sin(11*u))/.011)
   if name=='arm':rim*=.74+.19*smooth((t-.26)/.22)
  if name in ('thumb','pad'):
   value=53+26*light+cloud+26*t-17*bell((t-.65)/.072)
   if name=='pad':value=64+22*light+cloud
   rim*=.33
  if name in ('skull','hand','finger','felt'):rim*=.69
  if name=='front':
   rim=np.maximum(rim,.81*smooth((z-1935)/80)*broken*smooth((t-.974)/.021))
  if name=='arm':
   value+=11*bell((u-.74+.038*np.sin(7*t))/.028)*smooth((t-.47)/.19)
   # Soot-dark strokes following the elbow and the raised wrist
   value-=19*bell((u-.65+.049*np.sin(t*9))/.039)*smooth((t-.52)/.12)
   value-=12*bell((t-.925+.026*np.sin(u*10))/.014)
   value+=19*bell((t-.943+.026*np.sin(u*10))/.011)
   value+=17*noise(u*16,t*21)*bell((t-.46)/.041)
  if name=='leg':
   value+=18*near(u,t,.38,.432,.127,.059)-13*near(u,t,.447,.47,.084,.019)
   value+=16*bell((u-.24+.061*np.sin(11*t))/.024)*bell((t-.595)/.173)
   rim*=.84
  if name=='hem':rim*=0
  if name=='ear':rim*=.74
  value-=np.minimum(value*.69,a*(value*.68+21))
  value=mix(value,243+grain*8,clamp(rim)*(1-.78*a))
  value=np.clip(value+grain*2,8,251)
  warmth=np.minimum(1,value/107)
  vals[sel]=np.stack([value+warmth*3+rust*45,value+warmth*.6-rust*4,value-warmth*4-rust*23],1)
 out[ids]=vals
 for i in range(9):
  for axis in [0,1]:
   for offset in [-1,1]:
    q=np.roll(ids,offset,axis)&~ids
    out[q]=np.roll(out,offset,axis)[q];ids[q]=True
 out[~ids]=38
 return np.clip(out,0,255).astype('uint8')
if __name__=='__main__':
 atlas=bake()
 write('tmp/paper.jpg',atlas)
