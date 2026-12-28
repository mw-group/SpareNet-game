from model import *
# Rectangle coordinates in texels, origin at the lower left of the atlas.
atlas={'face':(5,5,577,359),'nape':(594,5,424,279),'tail':(594,296,424,68),
 'body':(5,600,500,204),'puff':(859,600,159,105),'scarf':(5,816,567,119),
 'cave':(841,470,104,104),'tongue':(957,470,61,104)}
for k,d in enumerate(['.L','.R']):
 atlas.update({'ear'+d:(5+224*k,376,212,212),'back'+d:(453+194*k,376,182,182),
 'rim'+d:(453+194*k,570,182,18),'root'+d:(859,717+49*k,159,37),
 'arm'+d:(517+171*k,600,159,204),'leg'+d:(584+164*k,816,152,202),
 'thumb'+d:(912,816+99*k,106,87),
 'sole'+d:(841+94*k,376,82,82)})
 for i in range(3):atlas['tip'+str(i)+d]=(5+(3*k+i)*96,947,84,71)
atlas['keeper']=atlas['scarf']
coords=np.zeros_like(UV)
for key,(x,y,w,h) in atlas.items():
 ix=lab==key;u=UV[ix].copy()
 if key=='tail':u=u[:,:,::-1]
 if key=='scarf':u[:,:,0]=.90*(u[:,:,0]-.5)+.5+.056*np.sign(u[:,:,0]-.5)
 if key=='keeper':u[:,:,0]=.5+1.07*(u[:,:,0]-.5)
 if key.startswith('rim'):u[:,:,1]/=.45
 coords[ix]=(u*[w,h]+[x,y])/1024
assert (coords>0).all()
def sat(x):return np.clip(x,0.,1.)
def smooth(a,b,x):
 t=sat((x-a)/(b-a));return t*t*(3-2*t)
def vec(x):return x[:,None]
def lerp(a,b,t):return a+vec(t)*(np.array(b)-a)
def tint(a,v):return a*vec(v)
def linear(x):
 x=np.clip(x,0,255)/255.
 return np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)
def g(x):return np.exp(-x*x)
def gauss(x,y):return np.exp(-x*x-y*y)
rng=np.random.default_rng(353)
table=rng.uniform(-1,1,(512,512)).astype('f')
def noise(x,y):
 u=np.floor(x).astype(int);v=np.floor(y).astype(int)
 a=x-u;b=y-v;a*=a*(3-2*a);b*=b*(3-2*b)
 return ((table[u%512,v%512]*(1-a)+table[(u+1)%512,v%512]*a)*(1-b)+
 (table[u%512,(v+1)%512]*(1-a)+table[(u+1)%512,(v+1)%512]*a)*b)
def fiber(x,y):
 # clustered curved strokes with taper and smaller strands following the grain
 a=x+.008*noise(x*18,y*8)+.003*noise(x*40,y*18)+.0014*np.sin(221*y+75*x)
 return noise(a*58,y*13)*.49+noise(a*157,y*31)*.56+noise(a*350,y*47)*.56+noise(a*590,y*100)*.53+.32*noise(a*260+4*noise(x*19,y*17),y*79)
def knit(u,v):
 # V stitches, in gauge units. Pair of rounded twined threads per stitch.
 v=v+.04*np.sin(u*2*pi)
 q=u+(.04*np.sin(v*2*pi));x=q%1-.5
 y=(v-abs(x)*1.37)%1-.5
 t=np.sqrt((x*1.75)**2+(y*1.29)**2)
 st=np.cos(2*pi*(y+.27))*7
 d=(x-.20*np.sin(pi*v)*np.sign(x))
 yy=(v-.5*np.abs(x))%1
 # two curled, overlapping half loops with dark grooves
 q=abs((x+.5)%1-.5)
 j=(v-q*1.55)%1-.5
 rid=41*g((j+.04)/.262)-17-25*g(q/.073)-16*g((q-.5)/.095)
 return rid+4*np.sin(2*pi*(j*3+q*1.6))
def plait(x,y):
 # Interlocking cable. Two undulating groups of strands pass over one
 # another in alternation, with narrow knitted columns in the channels.
 a=x%1-.5
 v=y+.018*np.sin(2*pi*x)
 def strand(k):
  p=pi*v
  axis=.235*np.sin(p)*k
  norm=(a-axis)/(.192+.044*np.cos(p)**2)
  mask=smooth(1.1,.90,abs(norm))
  z=np.sqrt(1-sat(norm**2))
  yarn=((norm+.23*np.sin(2*pi*v))*1.66)%1-.5
  st=25*g((yarn+.08)/.335)-9-21*smooth(.30,.51,abs(yarn))
  ridge=-2*np.sin(norm*41-v*7)+3*np.sin(2*pi*(yarn*3.15+v*3.4))
  shade=-72+105*z-18*norm + st + ridge+9*np.cos(p)*k+7*np.sin(2*pi*(6*v+norm*.78))
  under=smooth(-.23,.29,np.sin(p*2)*k)
  shade-=20*(1-under)*g((axis/.185))
  return shade,mask
 a1,m1=strand(1);a2,m2=strand(-1)
 bg=-42+knit(6*x+.5,5*v)*.9
 lo=bg+(a1-bg)*m1;lo+=(a2-lo)*m2
 hi=bg+(a2-bg)*m2;hi+=(a1-hi)*m1
 return lo+(hi-lo)*smooth(-.12,.12,np.cos(pi*v))
def light(nx,ny,nz):
 return np.clip(.54+.46*nz-.19*nx-.22*ny,0,1)
def wool(l,detail):
 c=lerp(np.array([130.,24.,52.]),[251,76,39],l)
 return c+vec(detail)*[1,.77,.63]
def velour(l,f):
 c=lerp(np.array([107.,66.,109.]),[224,190,204],l)
 return c+vec(f)*[31,28,26]
def paw(l,f):
 return lerp(np.array([158.,70.,95.]),[255,182,142],l)+vec(f)*14
def glint(c,x,z,cx,cz,rx,rz,col):
 return lerp(c,col,smooth(1.27,.72,((x-cx)/rx)**2+((z-cz)/rz)**2))
def headpaint(x,y,z,nx,ny,nz,key,l):
 ax=np.abs(x);k=smooth(0,1,np.abs(nx))
 # Fur sweeps away from the nose and over the jaw. Blend into vertical
 # wisps on the crown.
 a=ax+.042*np.sin((z-.67)*11)+.029*np.sin(15*y)
 ftop=fiber(a+.2*y,z)
 fside=fiber(z+.39*ax+.018*np.sin(ax*19)+.095*y,ax+.3*y)
 f=fside+(ftop-fside)*smooth(.865,1.04,z-.38*ax)
 f=f*(1-.46*smooth(.27,.35,ax))+.66*fiber(y+.18*np.sin(z*13),z)*smooth(.27,.35,ax)
 c=velour(l,f)
 c+=vec(gauss((z-1.128)/.12,x/.23))*[11,6,9]
 c-=vec(g((z-.687)/.043))*[33,29,27]
 c+=vec(smooth(.6,.92,nx-.21*ny)*smooth(.785,.94,z))*[26,12,2]
 # headband, over the crown
 band=(y+.023-.018*np.cos(x*11));t=smooth(.935,1.076,z)
 b=(band+.075)*6.666
 braid=plait(b,7*x+1.2)+8*f
 c*=vec(1-.38*g(band/.052)*t)
 c=lerp(c,wool(l,braid),smooth(.039,.033,abs(band))*t)
 if key=='nape':return c
 # ivory cheeks, warm eye patches and rose blusher
 a=ax+.004*f;h=z+.004*f
 front=smooth(-.11,-.23,y)
 mask=((a/.212)**2+((h-.79-.075*g(a/.116))/.115)**2)
 c=lerp(c,lerp(np.array([194,120,112]),[255,232,186],l)+vec(f)*15,smooth(1.46,.61,mask)*front)
 eyeo=gauss((a-.121)/.091,(h-.956)/.112)*front
 c=lerp(c,np.array([255,220,177])+vec(f)*18,sat(eyeo*1.28))
 c=lerp(c,np.array([255,118,108])+vec(f)*21,.89*gauss((a-.196)/.066,(h-.869)/.041)*front)
 for px,pz,r in [(.17,.876,.0042),(.203,.862,.005),(.184,.853,.0036),(.215,.879,.0032),(.236,.861,.003)]:
  c=glint(c,ax,z,px,pz,r,r,[197,80,76])
 # raised cream muzzle
 m=gauss(ax/.108,(z-.857)/.041)
 c=lerp(c,lerp(np.array([224,155,138]),[255,241,208],l)+vec(f)*11,sat(1.54*m))
 c-=vec(gauss(x/.005,(z-.85)/.023))*[97,102,76]
 for px,pz,r in [(.058,.866,.0042),(.073,.856,.0034),(.047,.854,.0035)]:
  c=glint(c,ax,z,px,pz,r,r,[147,71,58])
 # tapered whisker strokes painted on the cheek
 for a0,width,base,slope in [(.100,.146,.869,.123),(.113,.154,.859,.015),(.125,.114,.848,-.11)]:
  q=(ax-a0)/width
  line=z-base-slope*(ax-a0)-.004*np.sin(q*pi)
  t=sat(q*14)*sat(3.3-3.25*q)*front
  c=lerp(c,[126,60,75],t*smooth(.0038,.0005,abs(line+.0015))*.48)
  c=lerp(c,[255,237,189],t*smooth(.0023,.0004,abs(line))*.87)
 # button nose with small top highlight and two nostrils
 h=(z-.878)/.024;u=x/.034
 r=np.sqrt((u/(1+.21*np.clip(h,-1,1)))**2+h*h)
 c=lerp(c,[125,56,63],.79*gauss(x/.04,(z-.867)/.026))
 nose=lerp(np.array([170.,40,60]),[255,112,92],sat(.46+.52*h-.16*u))
 nose+=vec(gauss((u+.26)/.46,(h-.55)/.23))*[38,63,58]
 nose=glint(nose,ax,z,.019,.873,.005,.004,[123,29,46])
 nose=glint(nose,x,z,-.014,.891,.007,.0033,[255,239,198])
 c=lerp(c,nose,smooth(1.05,.96,r))
 # eyes, with painted iris reflected light, lashes and glints
 dx=(ax-.117)/.063;dy=(z-.942+.003*dx*dx)/.0375
 r=np.sqrt(dx*dx+dy*dy)
 c=lerp(c,[121,55,51],.6*gauss(dx/1.13,(dy-.12)/1.4))
 c=lerp(c,[61,26,36],smooth(1.135,1.048,r))
 sclera=lerp(np.array([255.,241,203]),[221,148,117],sat(.56*dy+.35*dx*dx))
 c=lerp(c,sclera,smooth(.98,.90,r+.117*dy))
 u=(ax-.106)/.042;v=(z-.941)/.038
 ir=np.sqrt(u*u+v*v)
 iris=lerp(np.array([50.,21.,29.]),[186,82,31],sat(-v+.14))
 iris+=vec(gauss(u/.76,(v+.76)/.17))*[38,37,7]
 iris-=vec(smooth(.76,1,ir))*[46,36,9]
 iris=lerp(iris,[37,17,29],smooth(.742,.6,np.hypot(u,v-.013)))
 iris=lerp(iris,[111,71,73],.41*gauss(u/.76,(v-.42)/.33))
 for px,pz,r1,r2 in [(-.327,.37,.24,.25),(.295,.09,.095,.09),(.277,-.754,.13,.067)]:
  iris=glint(iris,u*np.sign(x),v,px,pz,r1,r2,[255,249,220])
 c=lerp(c,iris,smooth(1.05,.965,ir)*smooth(.979,.916,r+.11*dy))
 # brow and outer lash tip
 h=(ax-.124)/.057
 line=z-(1.047-.023*h*h-.007*h)
 c=lerp(c,[133,67,56],.46*gauss(h/.95,(line+.006)/.02))
 brow=lerp(np.array([57,26,39]),[105,52,45],sat(line/.025+.51))+vec(f)*11
 c=lerp(c,brow,smooth(1.07,.88,np.hypot(h,line/.015+.26*h)))
 # swept tuft on forehead. Locks curve toward the bobble.
 for i,(ox,oz,iw,ih,m) in enumerate([(-.012,1.134,.090,.036,.021),(.032,1.155,.057,.033,.017),(-.049,1.163,.049,.023,.023)]):
  a=(x-ox)/iw
  b=z-oz-.018*a*a-m*a
  r=a*a+(b/ih)**2
  c=lerp(c,[101,59,77],.48*sat(2.1-(a*a+((b+.013)/ih)**2)))
  fc=fiber(b,x)
  hair=velour(sat(.81+.2*b/ih+.13*np.cos(4*a)),fc)
  c=lerp(c,hair,smooth(1.1,.78,r+fc*.24))
 return c
def color(key,uv,p,n):
 x,y,z=p.T;u,v=uv.T;nx,ny,nz=n.T
 l=light(nx,ny,nz)
 mat=key.split('.')[0];grain=noise(526*x+301*y,440*z+77*y)
 if mat in ('face','nape'):return headpaint(x,y,z,nx,ny,nz,mat,l)
 if mat in ('ear','back','root','rim'):
  dx=2*u-1;dz=2*v-1;r=np.hypot(dx,dz)
  f=fiber(x+.044*np.sin(z*19)+y*.4,z)*.75+fiber(y+z*.24,x)*.53
  c=velour(l,f)
  c+=vec(smooth(.5,.94,nz))*[31,13,3]
  if mat=='ear':
   f=fiber(r*.22,np.arctan2(dz,dx)*.17)
   h=sat(.97-.44*dz-.33*r**2-.41*smooth(.43,.76,r))
   plush=lerp(np.array([171.,66,83]),[255,168,147],h)
   plush+=vec(f)*[15,17,13]
   c=lerp(c,plush,smooth(.776,.695,r+f*.028))
   c+=vec(g((r-.835)/.048))*[12,9,9]
  c*=vec(1-.35*gauss((abs(x)-.195)/.071,(z-1.06)/.136))
  return c
 if mat=='tongue':
  return lerp(np.array([118,32,65]),[255,118,125],sat(.12+.58*v+.32*nz-.25*g((u-.72)/.044)))+vec(grain)*4
 if mat=='cave':
  c=lerp(np.array([48,15,30]),[124,40,48],sat((.62-v)*2.3))
  # at top two front teeth. U increases toward the right, V down the mouth
  du=abs(u-.5);a=du/.119;b=(v-.036)/.084
  t=smooth(1.13,.9,(np.abs(a-.5)*2)**4+b**4)
  ivory=lerp(np.array([255,244,202]),[233,162,134],sat(b*.3+g((u-.5)/.012)))
  return lerp(c,ivory,t)
 if mat=='keeper':
  # ochre snow star, chain stitched onto a dark red back tab
  q=(u-.5)*24;t=(v-.5)*4.4
  detail=(knit(u*72,v*11)+grain*6)*.65
  c=wool(l,detail-25)
  theta=np.arctan2(t,q)+pi/6
  r=np.hypot(q,t);a=(theta+pi/6)%(pi/3)-pi/6
  d=r*np.cos(a);b=np.abs(r*np.sin(a))
  motif=np.maximum(smooth(.064,.022,b)*smooth(.827,.73,r),smooth(.061,.025,abs(b-(d-.39)))*smooth(.22,.13,b)*smooth(.33,.47,d))
  motif=np.maximum(motif,smooth(.16,.12,r))
  motif=np.maximum(motif,smooth(.046,.019,abs(abs(q)-.847))*.87)
  c=lerp(c,np.array([255,203,81])+vec(detail),motif)
  c-=vec(smooth(.89,1.04,abs(q)))*[54,17,13]
  return c
 if mat=='scarf':
  q=v*2.12+.167*np.sin(u*4*pi+.38)-.136
  a=plait(q,24*u+v*.6)*.73+.26*knit(51*u,10*v)+grain*6
  grey=218+31*l+a*.79-34*g((v-.397)/.058)-19*g((v-.739)/.047)-14*g((v-.96)/.1)
  return vec(np.clip(grey-9*g((abs(u-.50)-.041)/.012),166,254))*[1,.989,.983]
 if mat=='puff':
  f=fiber(u*.4+.008*np.sin(24*v),v*.24)
  h=217+35*l+24*f+10*grain-14*g(v/.23)
  return vec(np.clip(h,172,254))*[1,.992,.985]
 if mat=='body':
  q=u+.0625
  a=plait(q*10,v*4.50)+knit(40*q,16*v)*.64
  rib=knit(q*32,v*13)*1.54+17*np.cos(2*pi*32*q)-2
  a=a+(rib-a)*smooth(.291,.25,v)
  a-=16*g((v-.241)/.022)+35*g((v-.99)/.18)+22*g(v/.091)
  a+=7*grain+7*noise(40*x+11*z,19*y+25*z)
  c=wool(l,a);c*=vec(1-.24*g((abs(x)-.16)/.048)*g((z-.43)/.077))
  # alternating strawberry-knit embroidered crosses above the rib
  dx=abs((q*20)%1-.5);dy=abs((v-.303)*7.8)
  t=smooth(.134,.03,abs(dx-dy))*smooth(.37,.21,dx+dy)
  c+=vec(t)*[46,43,21]
  return c
 if mat=='arm':
  k=knit(16*u,12*v)
  a=plait(5*u+.5,4.32*v)+k*.61
  rib=k*1.5+18*np.cos(2*pi*16*u)-3
  a+=(rib-a)*smooth(.35,.383,v)
  a+=grain*7-28*g((v-.36)/.032)-29*g((v-.64)/.032)
  c=wool(l,a)
  c=lerp(c,lerp(np.array([185.,81,32]),[255,198,47],l)+vec(a)*.8,smooth(.039,.03,abs(v-.468-.0085*np.cos(u*2*pi*16))))
  hand=paw(l,grain)-vec(35*g((v-.64)/.05))
  hand-=vec(gauss((v-.9)/.068,np.cos(2*pi*u)/.21))*[13,27,25]
  return lerp(c,hand,smooth(.635,.649,v))
 if mat.startswith('tip') or mat=='thumb':
  return paw(l,grain)-vec(1-v)*[14,22,21]+vec(g((v-.67)/.25))*[4,13,14]
 if mat=='leg':
  f=fiber(abs(x)+.3*y,z-y*.35)
  c=velour(l,f)
  c*=vec(1-.39*g((z-.214)/.052))
  wedge=(abs(x)-.145)/.102
  t=smooth(-.105,-.182,y+.022*wedge*wedge+.0035*f)
  c=lerp(c,paw(l,f),t)
  c-=vec(g((abs(wedge)-.34)/.068)*smooth(-.118,-.174,y))*[49,45,38]
  c+=vec(gauss((abs(wedge)-.26)/.14,(z-.064)/.015)*t)*[19,14,10]
  return c
 if mat=='sole':
  a=u-.5;b=v-.5
  s=gauss(a/.245,(b-.012)/.21)
  for q in [-1,0,1]:s+=gauss((a-.229*q)/.091,(b+.30-.037*q*q)/.095)
  return lerp(velour(l,grain*.38),paw(sat(l+.3),grain),smooth(.29,.68,s))
 if mat=='tail':
  c=lerp(np.array([161.,58,84]),[255,175,137],l)
  c-=vec(v**3)*[4,45,25]
  c+=vec(grain*6+6*np.cos(v*2*pi*40+4*np.sin(u*2*pi))-16*g(v/.08))
  return c
 raise ValueError(key)
def ambient():
 # Approximate diffuse transfer between mesh facets to bring out contact
 # shadows under the knit roll, behind the ears and between fingers.
 a,b,c=V[F].transpose(1,0,2)
 q=np.cross(b-a,c-a);area=np.linalg.norm(q,axis=-1)
 fn=q/area[:,None];p=(a+b+c)/3
 ao=np.zeros(len(V))
 for ids in np.array_split(np.arange(len(V)),44):
  d=p[None,:,:]-V[ids,None,:]
  r2=(d*d).sum(2)+.00005
  g=np.maximum(0,np.einsum('ijk,ik->ij',d,N[ids])-.003)
  h=np.maximum(0,-np.einsum('ijk,jk->ij',d,fn))
  ao[ids]=np.sum(g*h/r2*area/(area+2*pi*r2)*np.exp(-r2/.026),axis=1)
 return np.clip(ao,0,.71)
def bake(scale=2):
 oc=ambient()
 S=scale*1024
 tex=np.zeros((S,S,3),'f')
 use=np.zeros((S,S),bool)
 for key in atlas:
  sel=np.nonzero(lab==key)[0];bins=[]
  for i in sel:
   a,b,c=coords[i]*S-.5
   d=b-a;e=c-a
   det=d[0]*e[1]-e[0]*d[1]
   lo=np.ceil(np.minimum(np.minimum(a,b),c)).astype(int);hi=np.floor(np.maximum(np.maximum(a,b),c)).astype(int)
   y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
   u=((x-a[0])*e[1]-(y-a[1])*e[0])/det
   v=(d[0]*(y-a[1])-d[1]*(x-a[0]))/det
   ok=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)
   if ok.any():bins.append(np.array((x[ok],y[ok],u[ok],v[ok],np.full(ok.sum(),i))))
  x,y,u,v,ii=np.concatenate(bins,axis=1);x=x.astype(int);y=y.astype(int);ii=ii.astype(int)
  for ids in np.array_split(np.arange(len(ii)),1+len(ii)//130000):
   i=ii[ids];s=np.stack((1-u[ids]-v[ids],u[ids],v[ids]),axis=1).astype('f')
   def interp(q):return np.einsum('ij,ijk->ik',s,q.astype('f'))
   p=interp(V[F[i]]);n=interp(N[F[i]]);n/=np.maximum(.0001,np.linalg.norm(n,axis=1,keepdims=True))
   col=color(key,interp(UV[i]),p,n)
   shade=interp(oc[F[i],None])
   if key in team:col*=1-.21*shade
   elif key not in ('cave','tongue'):
    col*=1-shade*np.array([.47,.54,.37])
    # sunlight catches the top left edges of the toy
    warm=smooth(.65,.975,n@[-.63,.36,.68])
    col+=vec(warm)*[36,21,4]
   tex[y[ids],x[ids]]=np.clip(col,3,255)
   use[y[ids],x[ids]]=True
 print('coverage %.2f%%'%(100*use.mean()),flush=True)
 t=tex.reshape(1024,scale,1024,scale,3).sum((1,3))
 k=use.reshape(1024,scale,1024,scale).sum((1,3))
 t/=np.maximum(k,1)[:,:,None]
 mask=k>0
 for i in range(12):
  grow=mask.copy()
  for d in (1,-1):
   for j in range(2):
    add=np.roll(mask,d,axis=j)&~grow
    a,b=np.nonzero(add);t[a,b]=t[(a-d*(j==0))%1024,(b-d*(j==1))%1024]
    grow|=add
  mask=grow
 return t
if __name__=='__main__':
 from PIL import Image
 a=bake()
 Image.fromarray(a[::-1].astype('uint8')).save('tmp/texture.jpg',quality=97,subsampling=0)
