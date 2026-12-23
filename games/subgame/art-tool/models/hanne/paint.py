"""UV-space diffuse paint. Portrait and apron paintings from local imagegen studies.
AO on the final continuous sculpt, highlights, edge wear and tailoring baked here."""
import numpy as np, bpy, os, bake, sculpt
from numpy import sin,cos,pi,sqrt,exp,abs,clip,interp,maximum,minimum
def sample(a,x,y):
    h,w=a.shape[:2]
    x=np.clip(x-.5,0,w-1.001);y=np.clip(y-.5,0,h-1.001)
    i=x.astype(int);j=y.astype(int)
    u=(x-i)[...,None];v=(y-j)[...,None]
    return (1-v)*((1-u)*a[j,i]+u*a[j,i+1])+v*((1-u)*a[j+1,i]+u*a[j+1,i+1])
def load(path):
 im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
 w,h=im.size
 a=np.empty(4*w*h,'f');im.pixels.foreach_get(a)
 bpy.data.images.remove(im)
 return a.reshape(h,w,4)[::-1,:,:3].copy()*255
def sat(x):return clip(x,0,1)
def fade(a,b,x):
 t=sat((x-a)/(b-a));return t*t*(3-2*t)
def G(x,w=1):return exp(-(x/w)**2)
def vec(v):return np.asarray(v)[...,None]
def mix(a,b,f):return np.asarray(a)+vec(sat(f))*(np.asarray(b)-np.asarray(a))
def ramp(v,*colors):
 return np.array([interp(v,np.linspace(0,1,len(c)),c) for c in zip(*colors)]).T
def noise(x,y):
 # smooth, nonrepeating variation
 ix=np.floor(x);iy=np.floor(y)
 u=x-ix;v=y-iy
 def q(a,b):return np.mod(sin(a*127.1+b*311.7)*43758.5453,1)-.5
 return (1-v)*((1-u)*q(ix,iy)+u*q(ix+1,iy))+v*((1-u)*q(ix,iy+1)+u*q(ix+1,iy+1))
def edge(col,t,w=.004,h=1):
 return col+vec(h*(-42*G(t,w)+26*G(t-w*1.35,w*.87)))*[1,.78,.54]
def stitches(col,t,p,w=.003):
 f=fade(.50,.23,abs(p%1-.5))
 return mix(col,[255,197,102],G(t,w)*f*.84)
def brass(col,x,y,r):
 d=sqrt(x*x+y*y)/r
 hl=G((x+.26*r)/(.33*r))*G((y+.35*r)/(.31*r))
 col=mix(col,[46,18,20],fade(1.51,.94,d))
 riv=ramp(d,[255,178,48],[235,141,35],[255,211,86])+vec(hl*88-y/r*34)
 return mix(col,riv,fade(1.11,.89,d))
skin=([80,31,31],[148,64,36],[192,90,47],[235,143,79])
red=([83,16,25],[148,39,31],[207,58,33],[255,116,62])
yellow=([96,41,18],[181,87,18],[236,151,29],[255,203,77])
leather=([44,22,29],[85,40,31],[134,64,35],[181,97,51])
hair=([10,8,13],[20,16,20],[34,29,31],[58,49,47])
blue=([9,14,48],[21,36,99],[36,71,179],[78,130,252])
def scarf(light,f,grain):
 c=ramp(.51+.36*light+.13*cos(6.283*(f-.56))-.16*G(f,.08)-.09*G(1-f,.17),*blue)
 c+=vec(16*G(f-.62,.14)+grain*.56)*[.7,.94,1.1]
 return c
def cloth_base(x,y,z,light):
 # The same three-dimensional paint continues across the armhole.
 cloth=ramp(.5+.43*light,*red)
 cloth+=vec(noise(x*61+z*34,y*66-z*65)*8)
 cloth*=vec(1-.11*G(z-.988,.054)*G(abs(x)-.172,.056))
 return cloth
def dye(key,u,v,attrs,portrait,ref):
 x,y,z,nx,ny,nz,ao=attrs[:,:7].T
 n=sqrt(nx*nx+ny*ny+nz*nz)+1e-8;nx=nx/n;ny=ny/n;nz=nz/n
 light=(-.49*nx-.57*ny+.66*nz)
 sheen=sat(-.35*nx-.877*ny+.36*nz)
 l=sat(.44+.49*light)
 grain=noise(u*148,v*225)*8+noise(u*71,v*112)*4+noise(u*287,v*430)*10
 var=noise(x*42+z*17,y*37-z*30)*.055
 l=sat(l+var)
 if key=='head':
  a=abs(u-.5);r=u>.5
  # unwrap face onto shaped forehead, cheek, chin and brow loops
  dx=interp(a,[0,.035,.071,.12,.182,.243,.295,.335,.364,.40,.5],[0,43,86,146,216,288,355,391,411,456,540])
  py=interp(v,[0,.112,.172,.242,.276,.344,.442,.539,.625,.669,.713,.77,.834,.904,.949,1],
     [0,12,56,132,202,330,479,634,759,813,881,952,1047,1140,1183,1184])
  py+=fade(.56,.27,v)*fade(.232,.38,a)*262-fade(.71,.93,v)*fade(.13,.33,a)*136
  py+=20*G(v-.41,.079)*G(a-.093,.114)+4*G(v-.51,.053)*G(a-.22,.111)
  py-=23*G(u-.393,.056)*G(v-.371,.064)
  py-=33*(v-.535)*G(v-.536,.10)
  py+=15*G(v-.477,.036)-11*G(v-.592,.034)
  px=646+dx*np.where(r,.985,-1.024)
  px+=np.where(r,-1,1)*fade(.78,.952,v)*dx*.21
  px=clip(px,276+fade(.77,.95,v)*110,1002-fade(.77,.95,v)*110)
  px=px+np.where(r,1,-1)*fade(.259,.305,a)*29*G(v-.497,.114)
  face=sample(portrait,px,py)
  face=mix(face,[113,44,30],fade(.298,.358,a)*fade(.398,.57,v)*fade(.82,.71,v))
  sk=ramp(.44+.22*light,*skin)
  sk+=vec(26*G((v-.68),.117)-22*G((v-.909),.15))
  flow=2*pi*a+v*.8
  hs=ramp(.34+.44*l+.059*cos(13*flow+sin(flow*2)),*hair)
  hs+=vec(11*G(v-.366,.064)*l+6*G(v-.053,.028))*[.5,.8,1.32]
  # Broad sweeps of reflected blue from nape to temples.
  line=v+.74*(a-.34)+2.1*(a-.345)**2
  sheenHair=G(line-.472,.05)+.71*G(line-.645,.074)+.44*G(line-.823,.082)
  hs+=vec((sheenHair*17-6*G(line-.514,.026))*G(a-.38,.082))*[.75,.85,1.19]
  sidehair=.516+.161*G(a-.35,.025)+.07*sin(42*a)
  flank=mix(sk,hs,maximum(fade(.35,.397,a),fade(sidehair+.025,sidehair,v)*fade(.31,.354,a)))
  c=mix(face,flank,fade(.293,.355,a))
  c=mix(c,sk*.68,fade(.909,.971,v))
  c=mix(c,sk*.85,fade(.252,.346,a)*fade(.665,.79,v)*fade(.422,.332,a))
  c*=vec(.96+.055*light+.08*G(v-.44,.27))
  # Repaint the temples from the side, retaining the soft hairline.
  value=c[:,0].copy()
  m=fade(42,14,c[:,1]-c[:,2])*fade(.608,.458,v)*fade(152,82,value)
  m*=maximum(fade(.39,.344,v),fade(.242,.31,a))
  c=mix(c,ramp(value*.0085,*hair)+vec(G(v-.31,.034)*G(a-.14,.082)*13)*[.62,.83,1.17],m)
  arc=.34-.025*G(u-.4,.06)+.025*G(u-.31,.048)
  shade=hs+vec(12*G(v-arc+.025,.014))*[.86,.8,1]
  c=mix(c,shade,fade(arc+.026,arc,v)*fade(.462,.38,u)*fade(.216,.267,u)*fade(.25,.28,v))
  curl=.53-.064*G(a-.310,.031)+.066*G(a-.342,.013)
  c=mix(c,hs,fade(.291,.326,a)*fade(.395,.359,a)*fade(curl+.019,curl,v)*fade(.277,.347,v))
  c=mix(c,hs,fade(.365,.391,a)*fade(.818,.753,v))
  # Two large biased folds with a crisp, slightly irregular welt on both edges.
  hi=.111+.004*sin(2*pi*u)-.012*G(a-.427,.078)
  lo=.268+.005*sin(4*pi*u)-.011*G(u-.399,.067)
  p=(v-hi)/(lo-hi)
  fold=.496+.18*sin(4*pi*u-.5)+.093*sin(2*pi*u+.64)
  f=np.where(p<fold,p/fold,(p-fold)/(1-fold))
  band=scarf(light,f,grain)
  band+=vec(22*G(p-.941,.027)+10*G(p-.056,.031))*[.47,.78,1]
  c=mix(c,hs,maximum(fade(.162,.111,v),fade(.282,.269,v)))
  c*=vec(1-.39*G(p-1.03,.062)-.27*G(p+.04,.13))
  c=mix(c,band,fade(-.009,.01,p)*fade(1.012,.989,p))
  c=mix(c,ramp(.24+.31*l,*skin)*.74,fade(.945,.992,v))
  # Deep umber midtones, keeping the eye whites, cheek light and band clean.
  c*=vec(1-.099*fade(.23,.339,v)*fade(209,139,c[:,1]))
  c=mix(c,[236,129,101],fade(2,27,c[:,1]-c[:,0]*.4)*G(a-.258,.045)*G(v-.633,.042)*r*.27)
  # Shorten the end of the scar in profile. Continue skin colour into
  # the ear socket with side light and a soft jaw shadow.
  cheek=ramp(.309+.248*light+.16*G(v-.626,.138),*skin)
  cheek*=vec(.93-.21*G(v-.815,.068))
  edgeMask=fade(.279,.322,a)*fade(.385,.333,a)*fade(.533,.607,v)*fade(.872,.783,v)
  c=mix(c,cheek,edgeMask)
  # Swept locks at the temples. Shape follows the cheekbone up to the scarf.
  t=fade(.29,.338,a)*fade(.388,.35,a)
  wavelet=.44+.157*G(a-.34,.021)
  c=mix(c,hs+vec(11*G(v-wavelet+.047,.032))*[.68,.67,.93],
      fade(.294,.334,v)*fade(wavelet+.011,wavelet-.006,v)*t)
  c+=vec(11*G(v-.40+.72*(a-.32),.027)*G(a-.344,.044))*[.72,.73,1.06]
  c+=vec(grain*.43)
 elif key.startswith('ear'):
  # Front chart in a plane angled out from the cheek. The helix surrounds
  # a softer return fold and lobe, with light carried onto the back.
  X=(u-.5)/.355;Z=(.5-v)/.355
  rr=sqrt(X*X+Z*Z)
  base=ramp(.217+.226*l+.116*Z+.053*X,*skin)
  rim=sqrt(((X+.049-.11*Z)/.863)**2+((Z-.112)/.83)**2)
  inside=fade(.876,.564,rim)*fade(-.56,-.17,Z)
  c=mix(base,[94,39,28],.82*inside)
  c+=vec(29*G(rim-.93,.162)*fade(-.5,.16,Z)+16*G(rr-.9,.18))*[1,.64,.34]
  fold=sqrt(((X+.32-.09*Z)/.63)**2+((Z+.014)/.563)**2)
  c+=vec(55*G(fold-.91,.213)*fade(-.42,.00,X)*fade(-.327,.025,Z))*[1,.58,.36]
  c-=vec(19*G(fold-.62,.16)*fade(-.31,.06,X)*fade(-.41,-.12,Z))*[1,.57,.27]
  c+=vec(23*G(X+.482,.195)*G(Z+.187,.202)+15*G(Z+.67,.213))*[1,.61,.33]
  c=mix(c,ramp(.174+.176*l,*skin)*.91,fade(.94,1.34,rr))
  # Enamel-like highlight over hammered gold with a dark lower rim
  sx=(X+.065)*2.245;sy=(Z+.577)*4.45
  d=sqrt(sx*sx+sy*sy)
  c=mix(c,[75,29,18],fade(1.43,.98,sqrt(sx*sx+(sy+.12)**2)))
  gold=ramp(.48+.38*sy-.17*sx,[128,55,8],[205,102,11],[250,159,22],[255,222,87])
  gold+=vec(40*G(d-.89,.105)+113*G(sx+.24,.35)*G(sy-.34,.327))*[1,1.15,1.36]
  gold=mix(gold,[255,255,218],G(sx+.21,.224)*G(sy-.36,.212))
  c=mix(c,gold,fade(1.041,.945,d))
  rootfade=fade(1.19,1.374,rr)
  earshade=ramp(.158+.19*l+.058*Z,*skin)
  earshade*=vec(1-.67*fade(-.007,.019,y))
  c=mix(c,earshade,rootfade)
  c*=vec(1-.39*fade(-.024,.011,y)*fade(.203,.166,abs(x)))
  c+=vec(grain*.36)
 elif key in ('plume','curl','fall','sweep','fringe'):
  # Broad, curved light shapes. Cool skylight on top, warm brown bounce
  # underneath. Broken glints only on the crests of the curls.
  k,crest,dip={'plume':(.5,.289,.723),'curl':(1.3,.387,.799),'fall':(2.9,.458,.787),
     'sweep':(4.81,.328,.761),'fringe':(6.32,.474,.744)}[key]
  theta=2*pi*u
  phase=theta+.34*sin(5*v+k)+.2*v
  t=v+.061*sin(phase+k)+.014*cos(2*phase+v*6)
  cl=sat(.42-.32*nx-.132*ny+.381*nz)
  lit=sat(.212+.60*cl+.079*cos(3*phase+k)+.033*cos(5*phase))
  c=ramp(lit,*hair)+vec(4*G(t-.53,.3))
  top=G(t-crest,.102)+.56*G(t-dip,.085)
  reflected=G(t-crest-.136,.106)+.78*G(t-.815,.102)
  bounce=sat(.2+.6*nx+.47*ny-.13*nz)
  moon=sat(.29-.38*nx-.14*ny+.45*nz)
  c+=vec(top*(11+52*moon)*(.79+.18*cos(phase*4+k)))*[.63,.86,1.32]
  c+=vec(.98*reflected*(12+36*bounce)+7*G(t-.26,.15)*bounce)*[1,.56,.28]
  c+=vec(G(t-crest+.006,.036)*(5+6*moon)+3.8*G(t-dip,.06))*[.86,.94,1.36]
  c+=vec((5*G(cos(phase*2+k+.12),.21)+8*G(sin(phase*2-k),.16))*top)*[.8,1,1.26]
  c+=vec((top+.5*reflected)*(noise(phase*8,t*5)*16+noise(phase*3,t*8)*11)+grain*.29)
  c+=vec(13*G(t-crest,.07)*(1+.57*cos(4*phase))*G(sin(phase+k),.86))*[.52,.79,1.46]
  # A few tapered occlusion strokes along the curves, with short glints
  # only across the lit arch, so the broad dark masses survive minification.
  brush=sin(phase*2+.16*sin(v*5)+k)
  c*=vec(1-.165*G(brush,.21)*G(t-.514,.377))
  c+=vec(G(brush-.38,.21)*G(t-.39,.29)*5)*[1,.93,.99]
  peak=G(t-crest-.031*sin(3*phase),.048)
  c+=vec(peak*(9+13*G(sin(4*phase+.3),.46))*sat(.285+.87*moon))*[.71,.92,1.29]
  c+=vec(G(t-dip+.034*sin(phase*2),.056)*(4+13*sat(.62*ny+.65*nx)))*[1,.78,.47]
  # Reflected forge warmth on outward-facing arcs of the black locks.
  c+=vec(G(.57*nz+.77*nx+.22*ny-.927,.183)*G(t-.52,.242)*18)*[1,.57,.29]
  c*=vec(.63+.37*fade(0,.207,v))
  if key=='fringe':
   c*=vec(.8+.186*l)
   c=mix(c,[33,27,26],fade(.286,.022,v))
 elif key in ('knot','tieA','tieB'):
  if key=='knot':
   f=(v*1.85+.28*sin(2*pi*u)+.19*sin(4*pi*u+1.03))%1
   c=scarf(light+.07,f,grain)
   c*=vec(1-.26*G(v,.071)-.26*G(v-1,.057))
  else:
   f=(u*2+.16*sin(5*v)+.09*sin(3*v))%1
   c=scarf(light+.08,f,grain)
   c*=vec(.83+.17*fade(0,.26,v)-.39*G(v-.286+.081*sin(2*pi*u),.052))
   c+=vec(13*G((u-.24*sin(2*v))%1-.54,.085)*G(v-.631,.243))*[.79,.91,1]
   c+=vec(26*G(v-.184+.074*sin(2*pi*u),.054))*[.57,.73,1.21]
 elif key=='coat':
  a=(u-.5)*2*pi;dist=abs(a);back=dist>pi/2
  t=minimum(dist,pi-dist)
  dx=sin(t);side=np.sign(a)
  # fit the painting to each row. Edges extend into the shadow of the sleeves.
  py=interp(v,[0,.066,.103,.163,.222,.317,.385,.455,.521,.54,.621,.642,.762,.94,.964,1],
     [226,247,263,283,308,357,398,426,442,447,486,494,558,694,717,720])
  dx1=dx*interp(v,[0,.1,.163,.222,.385,.52,.64,.94,1],[44,59,111,133,128,117,118,164,158])
  px=side*dx1+interp(v,[0,.1,.22,.54,.65,.95,1],[301,302,312,322,321,308,308])
  # discard hammer and hanging shadow from front painting
  px=np.where((side<0)&(v>.623)&(dx1>73),319+dx1,px)
  px=np.where((side<0)&(v>.57)&(dx1>85)&(v<=.623),323+dx1*.92,px)
  pb=interp(v,[0,.066,.103,.163,.222,.317,.385,.455,.521,.54,.621,.642,.762,.94,.964,1],
     [235,246,254,269,296,339,387,417,439,443,476,484,555,691,714,718])
  xb=(1232.5+13.5*fade(.514,.59,v))-side*dx*interp(v,[0,.1,.163,.222,.385,.52,.64,.94,1],[45,66,124,137,137,109,111,161,148])
  px=clip(px,interp(v,[0,.53,.63,.95],[212,202,228,159]),interp(v,[0,.50,.62,.74,.95],[398,408,421,446,465]))
  xb=clip(xb,interp(v,[0,.52,.63,.95],[1134,1153,1141,1090]),interp(v,[0,.52,.63,.95],[1350,1330,1335,1391]))
  pb=minimum(pb,707-11*dx**2)
  py=minimum(py,714-19*dx**2)
  px=np.where((v>.44)&(v<.65),clip(px,222,414),px)
  px=np.where((v>.245)&(v<.50)&(side>0)&(px>389),389+.53*(px-389),px)
  xb=np.where((v<.62)&(v>.25),clip(xb,1144,1342),xb)
  c=sample(ref,np.where(back,xb,px),np.where(back,pb,py))
  # Return the far edge of the bib to the red shirt.
  reflected=sample(ref,interp(v,[0,.1,.22,.54,.65,.95,1],[301,302,312,322,321,308,308])-dx1,py)
  c=mix(c,reflected*[.92,.88,.85],(a>0)*fade(.521,.431,v)*fade(.16,.22,v)*fade(.39,.53,dx)*np.logical_not(back))
  c=mix(c,ramp(.84*l,*leather)*[.74,.82,.91],fade(.63,.94,dx)*fade(.5,.543,v)*fade(.647,.625,v))
  c=mix(c,ramp(l*.83,*leather)*[.78,.80,.86],fade(.717,.946,dx)*fade(.50,.55,v))
  c=mix(c,ramp(l,*red),fade(.732,.967,dx)*fade(.54,.51,v))
  # burnish stitched outer hem & preserve a lighting gradient around the sides
  c*=vec(.89+.228*l-.16*dx**3)
  c=mix(c,[36,17,20],fade(.954,.974,v))
  c=stitches(c,v-.942-.006*cos(4*a),u*115,.0031)
  collar=.153-.067*dx**2-.072*back
  c=mix(c,ramp(l*.89,*red),fade(132,197,c[:,2])*fade(.06,.112,v))
  c=mix(c,ramp(.27+.46*l,*skin),maximum(fade(collar+.005,collar-.01,v)*fade(.111,.062,v),fade(.128,.08,v)))
  c=mix(c,ramp(.24+.31*l,*skin)*.74,fade(.09,.012,v))
  c=mix(c,ramp(l*.79,*red),fade(.843,.97,dx)*fade(.525,.49,v)*fade(.072,.135,v))
  c=mix(c,ramp(l*.62,*leather),fade(.85,.97,dx)*fade(.49,.53,v))
  c*=vec(1-.34*G(a+.84,.155)*G(v-.757,.138))
  c=mix(c,ramp(l*.54,*leather),G(a+.73,.147)**3*G(v-.748,.136)**2*.72)
  # Protect the bib and the cross on the back. The upper straps are drawn
  # in object space over a single patch of cloth extending into both sleeves.
  c=mix(c,ramp(l*.62,*leather),fade(.66,.78,dx)*fade(.498,.526,v)*fade(.60,.56,v))
  redcloth=cloth_base(x,y,z,light)
  X=abs(x)
  sidepanel=fade(.808,.906,dx)*fade(.526,.457,v)*fade(.069,.113,v)
  c=mix(c,redcloth,sidepanel)
  # Follow the top of each shoulder, curving over onto the diagonals.
  rear=fade(.057,.09,y)
  slope=maximum(1.142-z,0)
  center=.112+G(y,.058)*.0015-.778*rear*slope
  half=.0225+rear*fade(1.146,1.084,z)*.0042
  d=X-center
  edgeDist=abs(d)-half
  upper= (1-rear)*fade(.221,.187,v)+rear*fade(1.038,1.058,z)
  replace=upper*fade(.036,.010,edgeDist)*fade(1.188,1.17,z)
  replace=maximum(replace,upper*fade(.049,.084,X)*fade(.092,.113,v))
  collar=.088+.056*sat(cos(a))**3+.018*sat(-cos(a))**2
  lip=v-collar
  replace=maximum(replace,fade(.2,.169,v))
  # Shadow cast to one side, bevelled rolled edges, twin running stitches.
  shade=G(edgeDist,.009)*.35+.22*G(edgeDist-.002,.003)
  neck=ramp(.29+.39*l,*skin)
  neck*=vec(.88+.145*fade(.012,.11,v)-.17*G(lip,.01))
  neck=mix(neck,ramp(.24+.31*l,*skin)*.74,fade(.058,.014,v))
  web=redcloth*vec(1-.31*G(lip-.004,.007)+.09*G(lip-.015,.006)-.18*G(lip-.027,.004))
  web=mix(web,neck,fade(.006,-.002,lip))
  c=mix(c,web*vec(1-shade),replace)
  new=ramp(.675+.14*light+.045*G(d,.012)-.063*d/half,
      [85,36,18],[143,69,28],[201,116,46],[249,172,83])
  new+=vec(35*G(edgeDist+.004,.002)-42*G(edgeDist+.008,.0018)-33*G(edgeDist,.002))*[1,.79,.53]
  run=(y+(z-1.16)*np.sign(-y)*.66)*68
  new=stitches(new,edgeDist+.008,run,.00124)
  new+=vec(noise(x*271,z*107+y*167)*12)
  c=mix(c,new,upper*fade(.0016,-.0016,edgeDist)*fade(1.206,1.184,z))
  c*=vec(1-.26*fade(.747,.945,dx)*G(v-.407,.078)*fade(.382,.459,v))
  # Feathered charcoal smudges where sparks and hot work strike the leather
  coal=G(a-.373,.176)*G(v-.908,.039)+G(a+.24,.191)*G(v-.687,.035)+G(a-.365,.095)*G(v-.412,.034)
  soot=noise((u+.16*v)*107,v*54)+.7*noise(u*231,v*145)
  c=mix(c,[30,18,21],coal*sat(.43+.71*soot))
  c+=vec(grain*.71)
 elif key.startswith('arm') or key.startswith('thumb'):
  thumb=key.startswith('thumb')
  a=(u*360-126)*pi/180
  sign=1 if key.endswith('R') else -1
  c=ramp(l,*yellow)
  if not thumb:
   cloth=ramp(l+.067*sin(6*a+v*39)*G(v-.11,.056),*red)
   cloth+=vec(12*sin(15*a+v*43)*G(v-.128,.038))
   cloth=edge(cloth,v-.062-.015*sin(a),.005,.34)
   cloth=mix(cloth,stitches(cloth,v-.076-.015*sin(a),u*39,.0024),.46)*.976
   cloth*=vec(1-.11*G(v-.012,.042))
   cloth*=vec(1-.21*G(v-.156,.011)+.16*G(v-.193,.016)-.21*G(v-.244,.015))
   cloth=edge(cloth,v-.226,.004)
   cloth=mix(cloth,cloth_base(x,y,z,light),fade(.069,.023,v))
   arm=ramp(.44+.45*light+.024*cos(a*4+v*33),*skin)
   arm*=vec(.895+.046*G(v-.387,.058))
   arm+=vec(23*sheen**12+8*G(v-.423,.049))
   arm*=vec(1-.38*G(v-.243,.034)-.17*G(v-.51,.024)-.10*G(v-.333,.023))
   gl=c.copy()
   # Gauntlet rolled rim, welt, side piping
   for v0 in [.548,.667]:
    gl=edge(gl,v-v0,.0047)
    gl+=vec(34*G(v-v0+.01,.006))*[1,1,.61]
   gl=stitches(gl,v-.565,u*37,.0037)
   gl*=vec(1-.31*G(v-.693,.012))
   for u0 in (.418,.85):
    gl=edge(gl,u-u0+.013*sin(v*23),.004,fade(.705,.663,v))
   cuff=.762+.045*sin(a+.42)**2
   gl=edge(gl,v-cuff,.004,fade(.16,.6,sin(a)))
   # divide the broad bent hand into fingers around its knuckles
   gl=stitches(gl,v-cuff-.012,u*33,.0031)
   finger=cos(a+.13)
   for d in [-.53,-.025,.498]:
    q=finger-d+.025*sin(36*v)
    h=fade(.793+.018*abs(d),.865,v)
    gl-=vec((71*G(q,.052)+34*G(q,.111))*h)*[1,.83,.53]
    gl+=vec(G(q-.115,.078)*30*h)
   gl+=vec(18*G(v-.85,.024)*G(cos(4*pi*finger),.5))
   for v0 in [.869,.935]:
    gl=edge(gl,v-v0+.004*cos(8*a),.003,.51)
   c=mix(cloth,arm,fade(.237,.245,v))
   c=mix(c,gl,fade(.51,.518,v))
  else:
   c=edge(c,v-.63+.037*sin(6.28*u),.014,.45)
   c=edge(c,u-.6,.011,.68)
  c+=vec(grain*.71+(grain*.54+sheen**15*12)*(1 if thumb else fade(.018,.10,v)))
  c*=vec(1-.07*G(v-.756,.078))
 elif key.startswith('leg'):
  a=(u-.5)*pi*2
  denim=ramp(.07+.76*l,[20,16,25],[36,30,44],[56,47,62],[88,73,83])
  denim*=vec(1-.38*G(v,.092)-.22*G(v-.317,.034))
  diagonal=v-.245+.049*sin(a+.36)
  denim+=vec((9*G(diagonal+.024,.024)-14*G(diagonal,.015))*G(a-.03,1.26))
  tuck=v-.192-.047*sin(a-.49)
  denim+=vec((6*G(tuck-.028,.023)-11*G(tuck,.015))*G(a-1.34,.75))
  denim*=vec(1-.19*G(v-.185-.032*sin(a),.021)*sat(-cos(a)))
  denim=edge(denim,u-.74-.008*sin(13*v),.004,.31)
  c=ramp(l*.95+.032*sin(16*a+v*18),*leather)
  c*=vec(1-.38*G(v-.519,.037)+.14*G(v-.404,.06)-.23*G(v-.62+.018*sin(2*a),.018))
  for v0 in [.362,.485]:
   c=edge(c,v-v0,.005)
   c+=vec(28*G(v-v0+.009,.005))*[1,.8,.62]
  c=stitches(c,v-.465,u*43)
  for u0 in [.318,.682]:c=brass(c,(u-u0)*.679,(v-.433)*.75,.013)
  c=edge(c,u-.5,.004,fade(.665,.58,v)*fade(.48,.53,v))
  c=edge(c,v-.57-.056*cos(a),.007,fade(.37,.13,abs(u-.5)))
  top=.634+.171*(1-cos(a))+.10*fade(1.6,2.8,abs(a))
  c=edge(c,v-top,.005)
  c=stitches(c,v-top+.016,u*43)
  metal=ramp(.42+.41*light,[38,29,39],[74,64,73],[131,124,132],[205,190,164])
  metal+=vec(78*sheen**34+16*sheen**9+29*G(v-top,.016)+grain*.86)
  metal-=vec(33*G(v-.852,.022))
  for uu,vv in ((.445,.741),(.451,.733),(.554,.726),(.39,.786)):
   slope=1 if uu<.5 else -.54
   d=v-vv+slope*(u-uu)
   metal+=vec((G(d,.0026)*49-G(d-.004,.003)*38)*G(u-uu,.013))
  metal+=vec(28*G(v-.707,.035)*G(u-.54,.15)+noise(103*u,88*v)*25)*[1,.87,.69]
  for u0 in [.267,.733]:metal=brass(metal,(u-u0)*.84,(v-.806)*.67,.008)
  c=mix(c,metal,fade(.007,.015,v-top))
  c=mix(c,ramp(.22+.48*l,*leather),fade(.844,.853,v))
  c=edge(c,v-.875,.005)
  c=stitches(c,v-.89,u*48)
  c*=vec(1-.53*fade(.92,1,v)-.28*fade(.94,.965,v)*G(sin(16*a),.21))
  c=mix(denim,c,fade(.33,.337,v))
  c+=vec(grain*.84)
 elif key.startswith('sole'):
  c=ramp(.145+.115*cos(v*36+abs(u-.5)*4),*leather)
 elif key in ('mallet','faceL','faceR'):
  c=ramp(.36+.425*light,[40,32,42],[89,78,85],[147,134,127],[213,199,188])
  c+=vec(63*sheen**26+grain*2.7+noise(u*42,v*30)*24)
  if key=='mallet':c+=vec(41*G(sin(u*8*pi),.25)+21*G(v-.11,.029)+32*G(v-.901,.025)-29*G(v-.95,.038))
  else:c+=vec(26*G(sqrt((u-.5)**2+(v-.5)**2)-.44,.028))
 else:
  c=ramp(.53+.45*light+.061*sin(97*u+2*sin(v*9)),[60,24,21],[136,59,28],[190,97,39],[244,158,71])
  c=mix(c,ramp(.49+.37*light,*leather),fade(.265,.304,v)*fade(.588,.54,v))
  c=stitches(c,v-.34,u*14,.007)
  c=stitches(c,v-.511,u*14,.007)
  c=brass(c,(u-.091)*.184,(v-.423)*.234,.011)
  c+=vec(grain)
 return c*vec(1-.49*ao)+vec(ao)*[3,1,4]
def savepic(px,path):
 h,w=px.shape[:2]
 im=bpy.data.images.new('print',width=w,height=h,alpha=False)
 im.colorspace_settings.name='sRGB'
 im.pixels.foreach_set(np.ascontiguousarray(px,dtype='f').ravel())
 im.filepath_raw=os.path.abspath(path);im.file_format='PNG';im.save()
 bpy.data.images.remove(im)
def material(o):
 ref=load('concept.png');portrait=load('face.png')
 attr=bake.surface_bake(o,o.data,samples=96)
 out=np.zeros((1024,1024,3),'f')
 mask=attr[:,:,7]>.5
 for key,(x,y,w,h) in sculpt.boxes.items():
  rg=np.s_[y:y+h,x:x+w];a=attr[rg]
  j,i=np.where(mask[rg])
  out[rg][j,i]=dye(key,(i+.5)/w,(j+.5)/h,a[j,i],portrait,ref)
 out=bake.expand(out,mask.copy(),12)
 out[~np.any(out,axis=2)]=[73,35,32]
 pix=np.ones((1024,1024,4),'f');pix[:,:,:3]=sat(out[::-1]/255)
 savepic(pix,'tmp/bake.png')
 im=bpy.data.images.load(os.path.abspath('tmp/bake.png'),check_existing=False)
 sc=bpy.context.scene
 fmt=sc.render.image_settings;fmt.file_format='JPEG';fmt.color_mode='RGB'
 sc.view_settings.view_transform='Standard'
 for q in [95,93,91,89,87,85,83,81,79]:
  fmt.quality=q;im.save_render(filepath=os.path.abspath('tmp/paint.jpg'),scene=sc)
  n=os.path.getsize('tmp/paint.jpg')
  if n<=246000:break
 print('JPEG',n,q)
 im=bpy.data.images.load(os.path.abspath('tmp/paint.jpg'),check_existing=False)
 im.pack()
 mat=bpy.data.materials.new('body');mat.use_nodes=True;mat.use_backface_culling=True
 bs=mat.node_tree.nodes.get('Principled BSDF')
 tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
 mat.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
 mat.node_tree.nodes.active=tex
 o.data.materials.append(mat)
