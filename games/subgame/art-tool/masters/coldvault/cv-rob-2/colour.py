from numpy import exp as ex, sin as sn, cos as cs, abs as ab, minimum as mn, maximum as mx
from numpy import clip
canvas=source('fabric')
photo=source('face')
pan=source('tanned')
dark=source('locks')
sk=pan[645:1235,10:608];hide=pan[10:606,10:606];metal=pan[642:1240,648:1240];cotton=pan[10:612,645:1240]
rubber=dark[643:1240,649:1240];strands=dark[:612,:,:];ivory=dark[645:1240,10:610]
def gauss(x):return ex(-x*x)
def smooth(x):
 x=clip(x,0,1);return x*x*(3-2*x)
def tonal(a):return a[:,0]*.28+a[:,1]*.52+a[:,2]*.2
def tileimg(src,x,y):
 def m(x,n):
  ix=np.floor(x).astype(np.int32)%(2*n)
  return mn(ix,2*n-ix-1)
 return src[m(y,src.shape[0]),m(x,src.shape[1])]
def tint(c,k):return c*k[:,None]
def blend(a,b,k):return a+tint(b-a,k)
def shade(k,i,u,v,P,occ,curv):
 w,h=C[i][-2:];a=u*w;b=v*h
 x,y,z=P.T;X=ab(x)
 U=a+i*51;B=b+i*61
 # layered patina and dye, construction stitches incised into high
 p=sn(.037*U+.59*sn(B*.076))+sn(.067*B+.97*sn(U*.135))+sn(.085*U+.045*B)
 freck=sn(1.18*U+1.81*B)+sn(U*.85-2.4*B)+cs(B*.99+.3*U)
 ao=clip(1-occ*1.19,.35,1)
 cv=clip(curv,-1,1)
 tone=1+mn(0,cv)*.53+mx(0,cv)*.16
 ht=0*p
 rough=p*.012+.68;me=p*0
 seam=0*p
 def stitch(d,s,t=1):
  nonlocal tone,ht
  d=ab(d)
  shadow=gauss(d/(1.25*t))
  edge=gauss((d-3.1*t)/(2.2*t))
  thread=gauss((d-3.7*t)/(.55*t))*smooth(.68+1.45*sn(s*1.36))
  tone*=1-.42*shadow+.09*edge+.36*thread-.1*gauss((d-4*t)/(.84*t))
  ht+=t*(-.52*shadow+.37*edge+.43*thread)
 def skin():
  col=tileimg(sk,U*3.2,B*3.3)
  c=blend(col,A([178,114,84],np.float32),p*0+.37)
  return tint(c,.96+.017*p+.007*freck)
 if k in ['seat','trouser','cuff','knot','sash','pocket','flap','wrap']:
  c=tileimg(canvas,U*1.98+2*sn(B*.14),B*2.07)
  g=tonal(c)
  c=blend(c,A([176,115,41],np.float32),.36+0*p)
  c=c*A([.94,.826,.72],np.float32)+A([0,2,12],np.float32)
  ht+=.0027*(g-120)+.057*freck
  tone*=1.01+.022*p
  rough+=.11-.001*(g-130)
  if k=='trouser':
   side=ab(y-np.interp(z,[175,550,820],[30,-14,3]).astype(np.float32)) - 3*sn(.042*z)
   seam=side
   stitch(side,b)
   front=smooth((-y+24)/43)
   knee=gauss((z-528)/69)*(.73+.32*sn(x*.065)+.18*sn(z*.23))*smooth((-y-39)/42)
   tone*=1-knee*(.18+.059*p+.0014*(140-g))-.23*smooth((297-z)/102)-.07*(y>30)*smooth((z-700)/100)
   dx=mn(ab(z-444-4*sn(x*.04)),ab(z-601+3*sn(x*.051)))
   stitch(dx+(1-front)*140,a)
   dirt=smooth(.8+(128-g)*.014)
   c=blend(c,A([58,49,39],np.float32),knee*dirt*.32)
   stitch(z-191-7*sn(a*.056),a)
   center=ab(u-.168)*w
   folds=sn(z*.134+cs(U*.043)*4.2+p*.5)+.41*sn(z*.287+sn(.069*U)*1.9)
   f=(.24+gauss((z-260)/83)+.58*gauss((z-540)/80))*smooth((center-19)/70)
   tone+=.082*f*folds
   ht+=.53*f*folds
  if k=='seat':
   stitch((x-14)+140*smooth((y+60)/25),z)
   stitch(y-2*sn(z*.032),b)
   stitch(z-954,x)
   back=smooth((y-37)/28)
   d=mx(ab(X-86)-57,ab(z-891)-56+mx(0,ab(X-86)-22)*.52)
   stitch(d+(1-back)*140,x+z)
   tone*=1-.23*gauss(x/23)*back
  if k in ['wrap','sash','knot']:
   if k=='wrap':stitch(mn(b,h-b)-7,a)
   if k=='sash':stitch(mn(a,w-a)-.4,b)
   # pull lines radiating towards knot
   f=sn(b*.087+4*sn(.042*a)+p*.3)
   ht+=.49*f
   tone+=.054*f
   tone*=.98-.05*gauss((z-1052)/24)
   tone*=1+.097*sn(x*.04+z*.175+2*sn(x*.06))
  if k in ['pocket','flap','cuff']:
   stitch(mn(b,h-b)-(.23*h if k=='cuff' else h*.15),a)
   if k=='pocket':
    stitch((abs(u-.5)-.15)*w,b)
    stitch((u-.52)*w,b)
    tone*=.95+.04*sn((u-.5)*54)
   if k=='flap':tone*=1.06
 if k in ['vest','arm','yoke','palm','thumb','digit','ear','face']:
  c=skin()
  if k in ["arm","vest"]:ao=1-(1-ao)*(.67+.33*smooth((1240-z)/50))
  ht+=.014*freck
  rough-=.072
  if k=='face':
   px=631+x*6.89+1.5*sn(.085*z)
   py=483+(1646-z)*6.92
   fc=photo[clip(py,0,len(photo)-1).astype(int),clip(px,0,len(photo)-1).astype(int)]
   fade=smooth((-y-28)/34)*smooth((64-12*smooth((1615-z)/45)-X)/12)*smooth((z-1538)/10)
   shade=gauss((z-1646)/4.8)*gauss((X-31)/11)
   c=blend(c,fc,fade)
   rough-=.29*shade*fade
   tone*=1-.085*gauss((X-31)/18)*gauss((z-1641)/10)-.06*gauss((z-1583)/8)*gauss(X/18)
   rough+=.072*fade
   tone*=1+.025*fade
   ht+=.0025*(tonal(c)-132)
   scalp=smooth((y-15-19*gauss((z-1596)/22)+.4*(z-1630)+3*p)/9)
   scalp=mx(scalp,smooth((z-1706+45*smooth((X-52)/16)+1.5*p)/7)*smooth((y+66)/17))
   hair=tileimg(strands,a*6+4*sn(b*.2),b*5)
   c=blend(c,hair,scalp)
   ht+=scalp*.006*tonal(hair)
   tone*=1-.21*gauss((z-1688)/15)-.11*gauss((z-1541)/15)
  if k in ['yoke','vest','arm']:
   front=smooth((-y+25)/50)
   # tank straps continue over trapezius to scooped back
   scoop=front*1366+(1-front)*1405
   collar=(np.sqrt(((z-1458)/(1458-scoop))**2+((X-13)/74)**2)-1)*78
   collar=mn(collar,1446-z+mx(0,abs(X-100)-25))
   collar=np.where(z>1430,X-84,collar)
   opening=(137-X)-26*smooth((z-1302)/104)+.68*mx(0,1310-z)
   opening+=mx(0,1326-z)*1.5
   edge=mn(collar,opening)
   if k=='arm':edge=mn(edge,130-X-18*smooth((z-1304)/65))
   if k=='yoke':edge=mn(edge,1450-z+(X-80)*.52)
   fabric=smooth(edge/.85)
   tex=tileimg(cotton,2.82*(x+.44*y*sn(x*.009)+2*sn(.031*z))+137,2.7*z+52*x*.001)
   cloth=blend(tex,A([169,142,109],np.float32),0*p+.42)*A([1,.97,.934],np.float32)
   rib=sn((x+.37*y*sn(x*.009)+2*sn(z*.052))*2.55)
   rebound=gauss((X-63)/53)*gauss((z-1250)/18)*front
   tone*=1-.21*rebound-.105*gauss((z-1314)/13)*gauss(X/20)*front
   tone*=1-.16*gauss((z-1394-26*(X/110)**2)/7)*front-.17*gauss((z-1421)/17)*gauss(X/23)*front
   tone*=1-.10*gauss((z-1185)/14)*gauss((y-8)/30)
   tone*=1-.19*gauss((z-1156)/45)-.15*gauss((z-1476)/24)
   tone*=1-.14*gauss((X-136)/22)*gauss((z-1320)/55)-.1*gauss((X-212)/48)*gauss((z-1277)/21)
   tone*=1-.095*gauss((X-285)/24)*gauss((y+18)/23)
   tone*=1-.14*gauss((z-1391-.17*X)/4)*front+.075*gauss((z-1398-.17*X)/4)*front
   tone*=1+.042*gauss((X-41)/16)*gauss((z-1424)/45)*front
   tone*=1-.084*smooth((1050-z)/70)
   tone*=1-.050*gauss((z-1189)/26)-.14*gauss((X-195)/24)*gauss((z-1302)/30)
   tone+=.083*gauss((z-1358)/44)*gauss((X-175)/29)
   grain=tileimg(metal,x*3+z*.9,y*4-z*.7)
   grit=clip((tonal(grain)-114)*.009,0,.44)
   tone-=grit*(.28+gauss((z-1181)/45)+gauss((z-967)/48))
   tension=fabric*sn(.177*z+.05*x+sn(.053*x)*1.6)*gauss((z-1183)/68)
   tone+=.078*tension
   ht+=.58*tension
   stitch(edge-1,z+x+y,1.07)
   stitch(edge-9,z+x+y,.64)
   tone*=1-.25*gauss((edge-5)/5)+.033*fabric*rib
   ht+=fabric*(.075*rib+.002*(tonal(tex)-120))+.72*gauss((edge-6)/5)
   c=blend(c,cloth,fabric)
   rough+=.196*fabric
  if k=='palm':
   tone*=.92+.068*sn(8*pi*u-v)
   ht+=.59*sn(8*pi*u-v)
  if k in ['thumb','digit']:
   tone*=.95+.092*sn(v*9*pi)*gauss((v-.55)/.4)
   tone-=.18*gauss((v-.52)/.023)+.1*gauss((v-.74)/.02)
   if k=='digit':
    nail=(np.sqrt(((u-.75)/.116)**2+((v-.837)/.083)**2))
    c=blend(c,A([201,147,125]),smooth((1-nail)*16))
    tone-=.3*gauss((nail-1)/.11)
    ht+=.34*smooth((1-nail)*9)
 if k in ['hair','lock']:
  c=tileimg(strands,U*6.7+5*sn(B*.13+i),B*4.9)
  c=tint(c,1.0+.11*sn(.08*U)+.06*p)
  ht+=.009*(tonal(c)-40)
  rough+=.09
 if k in ['mask','edge','filter']:
  c=tileimg(ivory,U*4,B*4)*.93
  if k=='filter':
   # staggered perforations
   grille=mx(sn(x*1.42+sn(z*1.6)),sn(z*1.66))
   shade=smooth((.26-grille)*7)
   tone*=.72-.61*shade
   ht-=.4*shade
  if k=='edge':tone*=1.08
 if k=='lens':
  glint=smooth((v-.24)*9)
  c=A([17.,33.,32.])+np.zeros((len(v),3))
  c+=tint(A([32,34,37]),gauss((v-.13)/.088)*(.6+.4*sn(u*6.28)))
  rough=rough*.37;me+=.26
 if k in ['pouch','keeper','boot','gstrap','rubber','belt','band','sole','lace','wood','welt','tread','bootwelt']:
  c=tileimg(hide,U*2.7,B*2.7)
  g=tonal(c)
  c=blend(c, tileimg(rubber,U*2.93,B*3.05),p*0+(.93 if k in ['rubber','sole','gstrap'] else .51))
  ht+=.0036*(g-96)
  c+=A([2,6,8],np.float32)
  c=tint(c,1.04+.56*mx(0,cv)+.049*p)
  rough-=.046+.004*(tonal(c)-70)
  if k in ['belt','pouch','keeper','band','gstrap','boot']:
   d=mn(b,h-b)
   stitch(d-(h*.21 if k in ['keeper','pouch'] else 7),a,.83)
   tone+=.14*gauss(d/6)
   if k=='pouch':
    stitch(mn(ab(u-.675),ab(u-.326))*w,b)
    stitch(z-876,x)
    tone*=1.13-.18*gauss((z-885)/11)
    stitch(z-868,x)
    tone*=1+.23*gauss((ab(u-.5)-.165)/.027)
   if k=='boot':
    stitch(y+124,x)
    stitch(z-87-.57*(y-20),x+y)
    stitch(z-79-.57*(y-20),x+y,.75)
    stitch(z-49,x+y,.79)
    stitch(X-163+.13*(y-15)+27+mx(-83-y,0)*2,z,.8)
    toe=gauss((y+177)/50)
    tone*=.91+.55*toe+.15*gauss((z-44)/8)
    c+=tint(A([20,21,16],np.float32),toe*(1+sn(x*.35+cs(z*.38))*.65))
    tone*=1-.46*gauss((X-174)/29)*smooth((-30-y)/16)*smooth((z-79)/22)
    stitch(X-166+.13*y+34+100*smooth((y+29)/20),z)
  if k=='sole':
   rib=smooth(sn(a*.35+sn(z*.3))*5)*smooth((23-z)/5)
   tone*=.81-.4*rib+.44*gauss((z-35)/3)
   ht-=rib*.85
   stitch(z-32,a)
  if k=='welt':tone*=1.45
  if k=='lace':tone*=1.45+.23*sn((b+a)*2)
  if k=='bootwelt':tone*=1.23
  if k=='tread':tone*=.5
  if k=='wood':c=c*A([1.5,.85,.64])
 if k in ['tool','steel','oxide','snap','bronze','brass']:
  c=tileimg(metal,U*4,B*4)
  if k in ['brass','snap','bronze']:c=blend(c,A([96,90,80]),0*p+.39)*A([1.81,1.6,1.36])
  if k=='oxide':c=c*A([1.98,.73,.41])
  if k in ['steel','tool']:c=c*A([1.44,1.5,1.56])
  me+=.76 if k!='oxide' else .15
  rough=rough*.64
  tone*=1+.42*mx(0,cv)
  ht+=.002*(tonal(c)-107)
 c=tint(c,tone*ao)
 rough+=.02*freck-.1*cv
 return c,rough,me,ht
def localshade(L,D,tile,x,y,n):
 ids=D[:,:,-1].astype(int)
 valid=(ids>=0)&(L[:,:,-1]>=0)
 ht=np.zeros(ids.shape,np.float32)
 for i in np.unique(ids[valid]):
  j,t=np.where((ids==i)&valid)
  l,b,w,h,rot=rects[i]
  u=(((x+t.astype(np.float32)+.5)*4096/n-l)/w)
  v=(((y+j.astype(np.float32)+.5)*4096/n-b)/h)
  if rot:u,v=v,1-u
  pts=D[j,t]
  point=L[j,t,7:10] if C[i][0] in ['vest','yoke','arm'] else pts[:,:3]
  col,r,m,e=shade(C[i][0],i,u,v,point,pts[:,6],pts[:,7])
  tile[j,t,:3]=clip(col,0,255)
  tile[j,t,6:]=clip(np.stack([1-pts[:,6],r,m],1)*255,0,255)
  ht[j,t]=e
 N=unit(L[:,:,:3]);T=unit(L[:,:,3:6]);B=np.cross(N,T)*L[:,:,6:7];S=unit(D[:,:,3:6])
 normal=np.stack([np.sum(S*q,axis=2) for q in [T,B,N]],axis=2)
 for j in range(2):
  delta=(np.roll(ht,-1,1-j)-np.roll(ht,1,1-j))*.5*(n/4096)*(4.4 if C[max(0,int(np.max(ids)))][1] else 2.1)
  normal[:,:,j]-=clip(delta,-.53,.53)
 normal[:,:,2]=mx(.5,normal[:,:,2])
 tile[:,:,3:6]=clip(128+unit(normal)*127,0,255)
 for _ in range(max(3,int(n/4096*10))):
  for axis in [0,1]:
   for side in [-1,1]:
    mask=(~valid)&np.roll(valid,side,axis)
    if not mask.any():continue
    j,t=np.where(mask)
    tile[j,t]=tile[(j-side*(axis==0))%512,(t-side*(axis==1))%512]
    valid[mask]=True
