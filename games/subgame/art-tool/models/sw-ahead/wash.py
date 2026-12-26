import bpy
from sculpture import *
rect={'face':(6,6,487,304),'mantle':(504,6,514,304),'skirt':(6,321,463,184),'torso':(480,321,283,184),'plate':(774,321,147,184),'cord':(932,321,86,184),
 'legR':(6,516,190,502),'legL':(207,516,190,502),'armR':(408,516,196,389),'armL':(615,516,196,389),'steel':(822,516,196,390),
 'soleR':(408,916,47,102),'soleL':(466,916,47,102),'crown':(524,916,62,62),'thumbR':(597,916,72,53),'thumbL':(680,916,72,53),'knuckleR':(763,916,53,60),'index':(827,916,53,24),'curl':(827,951,53,25),'indextip':(700,980,43,38),'curltip':(524,989,62,29),'padR':(597,980,41,38),'padL':(649,980,41,38),'knot':(891,916,54,45),'end':(956,916,62,45),'pommel':(891,972,49,46),'point':(951,972,50,46)}
def load(name):
 img=bpy.data.images.load(os.path.abspath(name+'.png'))
 p=np.empty(img.size[0]*img.size[1]*4,np.float32);img.pixels.foreach_get(p)
 return p.reshape(img.size[1],img.size[0],4)[::-1,:,:3].mean(axis=2)*255.
def take(a,u,w):
 u=np.clip(u,0,a.shape[1]-1.001);w=np.clip(w,0,a.shape[0]-1.001)
 i=u.astype(int);j=w.astype(int)
 return mix(mix(a[j,i],a[j,i+1],u-i),mix(a[j+1,i],a[j+1,i+1],u-i),w-j)
def clip(x):return np.clip(x,0,1)
def fade(x):
 t=clip(x);return t*t*(3-2*t)
def noise(x,y):
 return take(grain,x%507,y%507)*2-1
def rag(u,w):
 return take(cloth,638+607*clip(u),636+607*clip(w))
def old(u,w):
 return take(cloth,10+600*clip(u),639+597*clip(w))
def boot(u,w):
 return take(concept,227+u*(20+10*w),901+101*w)
def thread(value,x,y,seams):
 # Chipped ivory strands crossing the actual seams in the source paintings.
 for x0,y0,x1,y1,spacing in seams:
  L=np.hypot(x1-x0,y1-y0)
  a=(x1-x0)/L;b=(y1-y0)/L
  i=(x-x0)*a+(y-y0)*b
  j=(y-y0)*a-(x-x0)*b
  m=(i+.5*spacing)//spacing
  g=np.cos(48*m+1.74*x0)
  d=abs(i-spacing*m+2.4*g+j*(.12+.21*g))
  extent=abs(j+2*g)
  alpha=fade((4.7+.65*g-d)/2.9)*fade((15+2*g-extent)/5)*clip(i+4)*clip(L+5-i)
  value=mix(value,232+11*g-.5*extent,alpha*.88)
 return value
def mend(base,dx,dy,width,height,tilt,shade,num,enabled):
 # A hand-cut square, with the nap laid at an angle to the surrounding cloth.
 # All dimensions (including the rough sewing) are in millimetres.
 X=cos(tilt)*dx+sin(tilt)*dy
 Y=cos(tilt)*dy-sin(tilt)*dx
 sel=(abs(X)<width*.5+24)&(abs(Y)<height*.5+24)&enabled
 X=X[sel];Y=Y[sel];v=base[sel]
 n1=noise(.027*X+num,.032*Y)
 n2=noise(.11*X,.075*Y+num)
 x=X+2.7*n1+1.5*n2
 y=Y+3.4*noise(.038*X,.01*Y)+1.9*n2
 d=np.maximum(abs(x)-width*.5,abs(y)-height*.5)
 # Quiet sample taken from the middle of an old linen repair
 clothx,clothy=[(807,256),(1031,238),(1166,330),(777,519)][num%4]
 fibre=take(cloth,clothx+32*x/width*2-11*y/height,clothy+26*y/height*2)
 clothval=shade+(fibre-fibre.mean())*.97+6*n1+11*n2
 clothval+=.55*(v-v.mean())+9*x/width+12*y/height
 # A slightly darker edge where the wool is turned under
 edge=fade((5-abs(d+2))/4)
 v*=1-.52*fade((9-d)/8)
 clothval-=edge*21
 v=mix(v,clothval,fade((2.4-d)/4.8))
 for i,(a,b,w,h) in enumerate(((x,y,width,height),(-x,-y,width,height),(y,-x,height,width),(-y,x,height,width))):
  sp=w/max(3,round(w/25))
  k=(a+(.5*w))//sp
  g=np.sin(k*36.3+num*4.58+12.34*i)
  h0=np.sin(k*42.38+num*7+32.98*i)
  along=a+(.5*w)-sp*(k+.5+.096*g)
  across=b-.5*h+1.6*g+.94*n2
  A=along+(.13+.21*h0)*across
  B=across+1.5*h0
  diam=3.34+.63*g
  reach=11.4+1.4*h0
  def loop(x,y):
   return np.maximum(abs(x)-diam+.83*(y/reach)**2,abs(y)-reach)
  sew=fade((2-loop(A,B))/4)*clip((.5*w-abs(a))*.38)
  dot=fade((3.9-loop(A-1.1,B+1.5))/4)*clip((.5*w-abs(a))*.33)
  v*=1-.62*dot
  v=mix(v,231+13*g+6*n2-27*(B/reach)**2-18*clip(-A/diam),sew)
 base[sel]=v
 return base
def folds(u,t,phase):
 # Broad folds and shorter raking strokes, running down the fabric.
 x=32*u+.11*np.sin(18*u+5*t)+.23*np.sin(56*u+t*2.1)+phase
 x+=.14*noise(u*43,t*3)+.046*noise(u*121,t*9)
 n=noise(4.8*x,t*7)
 broad=take(cloth,56+332*(.5+.5*np.sin(.53*x)),752+88*t)
 grain=take(cloth,303+43*np.sin(1.32*x),923+139*t)
 fold=noise(1.1*x,t*1.3)+.52*noise(2.5*x,t*3)+.38*n
 return 4+(broad-45)*.52+(grain-51)*.39+14*fold
def ink(key,u,t,P,N):
 x,y,z=P.T;nx,ny,nz=N.T
 # dry brush broken into different widths along area contours
 g=noise(u*157,t*64);h=noise(31*u+2*t,21*t+3*u)
 b=noise(u*64,t*7);dry=.57*g+.43*h+.23*noise(390*u,250*t)
 Y0=clip((ny*.44+nz*.76+nx*.44)*.67+.48)
 lit=.84+.29*Y0+.10*h+.062*b+.038*g
 def edge(c,d=1):
  return fade((c+.125*dry)*6)*clip(.77+.44*dry+.39*h)*d
 W=0
 if key in ('face','crown'):
  # brow and philtrum take the frontal wash, temples the profile
  a=abs(u-.5)*24
  fx=407-2.76*x
  fy=690-(z-1584)*2.86
  f=take(portrait,np.clip(fx,115,649),np.clip(fy,58,785))
  s=take(portrait,np.clip(1174-y*2.83,831,1444),np.clip(fy-6,67,780))
  back=take(concept,1225-x*.46,np.clip(121-(z-1600)*.48,24,106))
  c=mix(f,s,fade((a-3.45)/1.94))
  c=mix(c,back,fade((a-7)/1.65))
  c=mix(c,back*.82,fade((75-fy)/34))
  c*=.97+.083*Y0+.012*g
  c*=.65+.35*fade((z-1570)/30)
  c=mix(c,(63+10*noise(x*.051,z*.034)+9*nx-11*np.cos(x*.062)),fade((1592-z)/19))
  # Hairline. Keep the original painted fringe and face through the brow.
  # Wrap the temple strands behind the ear, tapering down to the nape.
  side=fade((a-3.35)/1.88)
  temple=take(portrait,1174-y*2.46,fy+5)
  temple=mix(temple,29+temple*.32,fade((z-1712+.31*y)/48))
  temple=mix(temple,26+temple*.42,fade((-y-63)/16))
  fringe=take(portrait,407-2.7*x,fy+12*fade((z-1732)/31))
  hair=mix(fringe,temple,side)
  hair=mix(hair,back*.88+3,fade((a-7.1)/1.8))
  # A few broad curved locks across the part. All projections, including
  # the cap, use the same object-space brush so there is no disk or fan.
  q=x+.23*y-4+.002*y*y
  sweep=(q+9*np.sin(.039*y))*.193+.014*y
  line=noise(q*.125+.5*np.sin(y*.06),y*.021)
  tracks=noise(q*.036+np.sin(y*.033)*.36,y*.018)
  # Ink locks from the same painted study, swept back from his part
  crown=take(portrait,285+1.44*x-.36*y,180+1.37*y+.32*x)
  above=16+.46*np.minimum(97,crown)+4*np.sin(sweep)+2*np.cos(2.35*sweep+.05*y)+5*line+7*tracks
  above+=7*fade(.5+.5*np.sin(sweep-.8))*noise(q*.083,y*.04)
  if key=='crown':c=above
  else:
   hair=mix(hair,above,fade((z-1775)/31))
   c=mix(c,hair,fade((z-1707)/25))
   # A short, scumbled edge at the neckline, with the neck visible below.
   rake=x+.28*(z-1604)+8*np.sin(.05*z)
   g0=noise(rake*.082,z*.023)
   low=(1602+8*np.sin(.07*x)+9*g0+6*np.cos(.29*rake)+.31*abs(x))
   nape=61+8*g0+11*noise(x*.041,z*.032)+9*np.cos(x*.083)-13*fade((z-1584)/20)
   lock=take(concept,1225-.47*x,clip((1726-z)/105)*30+55)*.75+7*g0+5
   c=mix(c,mix(nape,lock,fade((z-low)/6)),fade((a-7.35)/1.65)*fade((1676-z)/52)*fade((z-1573)/12))
  # One dry, tapered brush stroke grazing the crown
  curve=21+.25*x-.008*(x-8)**2+2*np.sin(.12*x)+2.4*tracks
  crest=fade((86-abs(x-4))/29)
  arclimit=fade((z-1786)/20)*crest
  width=7.2+1.1*np.sin(.082*x)+2.2*noise(.048*x,.09*y)+1.4*line
  W=fade((width-abs(y-curve))*.21)*arclimit*(.69+.36*line+.29*tracks+.32*noise(.11*x,.22*y))
 elif key=='mantle':
  f=(u<.5);a=np.where(f,u*2,2-2*u)
  lateral=abs(a-.5)*2
  neck=(t/.332)
  # Scarf. Paint over the shoulder yoke in long nested strokes.
  q=neck+.043*np.sin(24*u+2*neck)+.034*noise(u*14,neck*2.5)+.010*g
  fold=np.interp(q,[0,.135,.21,.246,.34,.41,.48,.60,.63,.74,.78,.90,.97,1.05],
                    [21,57,117,166,187,173,152,127,68,147,175,126,79,44])
  sx=314+(a-.5)*240
  sy=25+94*neck-54*lateral**1.65
  dye=take(cloth,sx,np.clip(sy,20,133))
  streak=noise(u*48,q*12)+.54*noise(u*138,t*21)
  hood=fold+np.clip(dye-70,-43,75)*.79+10*b+9*g+16*streak
  hood-=28*fade((q-.64)*5)*fade((.24-abs(u-.75))*6)
  hood+=15*fade((.034-abs(q-.39-.024*streak))*36)
  hood=mix(22+noise(46*u,16*t)*7,hood,fade((t-.042)*20))
  hood*=(.91+.12*Y0+.05*h)*np.where(f,1,.88)
  tc=clip((t-.332)/.668)
  value=33+folds(u,tc,.1)+10*Y0+6*h+6*b+5*g
  nap=take(cloth,697+92*np.sin(15*u)**2+13*tc,337+78*tc)
  value+=.39*(nap-128)+7*noise(u*146,t*13)
  value+=7*noise(u*24,tc*4+2*lateral)
  value+=9*fade((nz-.22)*2)*clip(1.1+nx)
  value=np.maximum(value,17)*(.49+.54*fade(tc*4.6))
  # Square patches measured along the web of the cloak and down the fall.
  U=(u*32-8)
  front=U*46
  back=(U-16)*46
  value=mend(value,front-72,z-1254,133,130,.22,157,0,f)
  value=mend(value,front+103,z-1323,99,104,-.30,98,1,f)
  value=mend(value,back-82,z-1294,151,147,-.25,137,3,~f)
  value=mend(value,back+26,z-1118,110,107,.21,98,4,~f)
  edgewear=fade((t-.963+dry*.016)*33)
  slits=fade((noise(u*192,tc*6)+.5*g-.48)*2.8)
  value+=edgewear*(19+19*g+16*b)+fade((tc-.883+.057*b)*10)*slits*32
  value*=1-.21*fade((tc-.57)*1.85)*fade((.63-lateral)*4)*np.logical_not(f)
  # Broken paper white confined to the exposed contour of the shoulders
  # Sweep along the shoulder fold. Keep all glints off the cloth face.
  right=abs(u-.5)<.25
  ridge=16+.72*fade((t-.41)*4)+.04*b
  dr=np.where(right,abs(u*32-ridge),np.minimum(u,1-u)*32)
  down=fade((.226-dr+.073*dry)*7.8)*fade((t-.36)*17)*fade((1.05-t)*6.5)
  down*=np.where(right,.89,.38+.43*fade((t-.59)*3.8))
  yoke=.387+.021*np.cos((u-.5)*17)
  crest=fade((.029-abs(t-yoke)+.012*dry)*63)*fade((lateral-.62)*3.1)
  crest*=np.where(right,1,.28)
  # Light breaks on the upper edge of the back turn.
  streak=fade((.046-abs(lateral-.73-.28*tc)+.014*g)*21)*fade((t-.333)*12)*fade((.63-t)*6)
  W=clip(np.maximum(down,crest)*(.70+.65*dry+.48*h)+streak*(~f)*(.57+.22*b))
  value*=1-.37*fade((t-.42)*4)*fade((.16-u)*8)
  c=mix(hood,value,fade((t-.323)*84))
 elif key=='torso':
  crease=t-.303+.046*np.cos(12*u)+.02*h
  c=(115+folds(u,t,.4)+11*h+7*g+9*noise(144*u,18*t))*(.78+.21*Y0+.13*b)
  c+=18*fade((.025-abs(crease-.052))*58)-23*fade((.022-abs(crease-.094))*55)
  c+=.34*(take(cloth,751+75*np.sin(14*u+6*t),324+117*t)-137)
  c*=.56+.44*fade((.39+.11*abs(x)/162-t+.036*b)*7)
  c*=.48+.52*fade((t-.13)*9)
  c*=.64+.36*fade((t-.24)*19)
  c=np.where((t>.136)&(t<.26),take(cloth,48+353*((u*3)%1),640+107*clip((.26-t)/.124))*lit,c)
  for pos in (.408,.835):
   q=(u-pos)*26
   r=(t-.201+q*.009)*13
   knot=take(cloth,502+q*64,695-r*61)
   c=mix(c,knot*lit,fade((1-q*q-r*r)*8))
  c=np.where(t>.87,mix(take(portrait,405-x*2.35,722+137*clip((1575-z)/68))*(.47+.20*Y0),(63+10*noise(x*.051,z*.034)+9*nx-11*np.cos(x*.062)),fade((z-1540)/34)),c)
 elif key=='skirt':
  # Lower part of the same belted jacket. Keep its irregular cut edge.
  f=u<.5
  c=(86+folds(u,t,1.7)+8*h+7*g+10*noise(u*164,t*20))*(.8+.23*Y0+.15*b)
  c*=.53+.51*fade((t-.01)*5)
  c+=15*noise(24*u,2*t)
  bodyfold=take(cloth,745+66*np.sin(16*u-1.24*t),337+81*t)
  c+=.4*(bodyfold-134)+6*noise(82*u,21*t)
  c+=9*fade((t-.38)*3)
  c-=15*fade((.13-abs(t-.18+.05*noise(u*16,t*3)))*9)
  c+=9*fade((.057-abs(t-.275+.04*noise(u*19,t*4)))*22)
  front=(u*32-8)*44
  back=(u*32-24)*45
  c=mend(c,front-89,z-838,148,146,.28,161,3,f)
  c=mend(c,front+83,z-759,111,110,-.15,42,0,f)
  c=mend(c,back-106,z-817,109,112,-.17,45,2,~f)
  c=mend(c,back+103,z-788,137,140,.14,149,1,~f)
  wear=fade((t-.887+.037*b+.029*g)*9)
  c+=wear*(22+24*g+18*noise(u*211,t*7))
  W=edge((abs(x)-183-51*t)/34)*.65+edge((t-.964)*5)*.36
 elif key.startswith('sole'):
  c=take(detail,98+455*t,543+20*u)*.68+9*h
  c*=.57+.48*fade((abs(t-.5)-.18)*7)
  c+=37*fade((np.hypot(u-.5,t-.5)-.392+dry*.025)*14)
  c-=24*fade((.021-abs(t-.31))*59)
 elif key.startswith('leg'):
  side=abs(u-.25);outside=np.cos((u-.25)*2*pi)
  a=(np.sin(2*pi*u))
  # trousers
  c=take(concept,246+32*a,593+176*clip((t-.222)/.294))*.92
  c=mix(old(.11+.49*u,.27+1.75*t)*.75,c,fade((t-.21)*12))
  c+=clip((.34-t)*6)*(6*h+4*b+7*np.cos(6*pi*u))
  c=np.where(t>.509,rag((u+.28)%1,(t-.51)*4.1)*.90,c)
  w=clip((t-.746)/.254)
  bx=np.clip(460-y*1.99,63,569)
  by=np.clip(564-z*2.41,np.interp(bx,[60,166,275,342,380],[477,462,405,360,199]),552)
  bootpaint=take(detail,bx,by)
  c=np.where(t>.746,mix(boot(a*.82,w)*.77,bootpaint,fade((abs(a)-.12)*2.2))*.92,c)*lit
  c=np.where(t>.969,22+18*h+7*g,c)
  W=edge((outside-.738)+.081*nz)*np.where(t>.75,.63,1)*fade((t-.12)*6)
  W*=1-.48*fade((t-.715)*10)
  W+=edge((outside-.71)*.74-.18*b)*fade((t-.75)*7)*.32+edge((t-.944)*11)*fade(outside*2)*.25
 elif key.startswith('arm'):
  a=np.cos(2*pi*(u-.5));q=np.sin(2*pi*u)
  c=(109+1.03*folds(u*.46,t*3,.4)+8*h+8*g)*(.79+.22*Y0+.14*b)
  c*=.38+.54*fade((t-.14)*5.8)
  c+=15*fade((t-.291+.004*g)*62)
  c=np.where(t>.31,28+14*b,c)
  c=np.where(t>.341,rag(u,clip((t-.34)/.45))*(.76+.21*a)*lit,c)
  c*=np.where(t>.34,.48+.52*fade((t-.34)*10),1)
  if key=='armR':
   sx=(u-.239)*219+.13*(t-.6)*620
   sy=(t-.567)*632-.08*sx
   sleeve=old(.21+sx*.001,.24+sy*.004)*.88+9*b+15
   mask=fade((sy+4*g)*.4)*fade((80-sy+3*g)*.4)*fade((sx+2*h)*.4)*fade((72-sx+2*h)*.4)
   c=thread(mix(c,sleeve,mask),sx*2,sy*2,[(1,3,141,3,30),(143,3,143,158,30),(139,157,0,157,31),(0,8,0,144,29)])
  fingers=clip((t-.79)/.21)
  ridges=abs(np.sin((q*1.94+.03+g*.016)*pi))
  hand=(142+22*b+10*h-41*fade(fingers*1.4)+39*ridges-61*fade((.24-ridges)*6)*fade((t-.838)*13))*lit
  if key=='armR':hand=take(detail,367-160*q-25*fingers,732+fingers*419-15*q)*1.05
  else:hand=take(detail,957-146*q,707+fingers*442-20*q*q)
  hand*=1-.51*fade((fingers-.45)*3.6)*fade((.195-ridges)*8)
  c=np.where(t>.79,hand*(.75+.25*fade((t-.79)*29))*lit,c)
  W=edge(a-.752)*.75*fade((t-.335)*11)
 elif key.startswith(('thumb','knuckle','pad')):
  c=(139+13*h+11*b+14*g)*lit
  if key.startswith('knuckle'):c-=54*(1-clip(abs(np.sin(4*pi*t))*3))
 elif key in ('index','curl','indextip','curltip'):
  c=(132+13*g+10*h)*lit
  if key=='curl':c*=1-.58*fade((.19-abs(np.sin((u+.016)*5.5*pi)))*7)
  c*=.93+.12*fade(t*3)
 elif key=='plate':
  y0=clip(t)
  c=take(detail,738+429*u,176-85*4*u*(1-u)+t*(313+110*u))
  c=c*(.81+.29*Y0)+11*b+7*g
  rim=np.minimum(np.minimum(u,1-u),np.minimum(t,1-t))
  c=mix(c,30+15*h,fade((.056-rim)*91))
  c+=142*fade((.026-rim)*145)
  for a,r in [(.078,.816),(.92,.842)]:
   d=((u-a)**2+((t-r)*.96)**2)**.5
   c=mix(c,25+202*fade((r-t+.019)*25),fade((.032-d)*150))
  W=edge(.22-t)*.77+edge((abs(u-.5)-.466)*7)*.61
 elif key=='cord':
  c=take(cloth,np.interp(t,[0,.24,.62,.745,1],[485,506,535,538,550])+np.sin((u-.5)*6.28)*np.interp(t,[0,.12,.25,.6,.72,1],[23,68,16,14,22,51]),640+t*584)*lit
  W=edge(nx-.68)*.65
 elif key=='steel':
  r=(u*2)%1
  c=rag(u,.03+.92*((t*11)%1))*.45*lit
  c=np.where((t<.076)|((t>.24)&(t<.433)),(120+49*h+27*b+15*g+78*nz),c)
  c=np.where((t>.333)&(t<.36),62+45*g,c)
  c=np.where(t>.434,np.where(r<.335,74,np.where(r<.67,183,137))+10*b+18*h+16*g,c)
  W=np.where(t>.43,clip((abs(r-.49)-.32+.052*h)*13)+edge(.095-abs(.34-r)),edge(nz-.56))
 elif key in ('point','pommel'):c=115+21*g+36*h
 else:c=31+15*g+14*b
 return np.clip(mix(np.clip(c,9,244),249,clip(W)),5,250)
def bake(objects,models):
 global grain,portrait,concept,cloth,detail
 # Check the spacing of the chart bounds even on the smallest end caps.
 boxes=list(rect.values())
 gap=min(max(x2-x-w,x-x2-w2,y2-y-h,y-y2-h2) for i,(x,y,w,h) in enumerate(boxes) for x2,y2,w2,h2 in boxes[:i])
 print('Minimum chart spacing in pixels',gap)
 assert gap>=8
 detail=load('detail')
 grain=np.random.default_rng(443).random((512,512))
 portrait,concept,cloth=map(load,['portrait','concept','cloth'])
 A=np.zeros((1024,1024)); mask=A.astype(bool)
 for ob,m in zip(objects,models):
  uv=ob.data.uv_layers.new()
  T=np.zeros_like(m.tex)
  for key in sorted(set(m.part)):
   X,Y,W,H=rect[key]
   ids=np.where(np.array(m.part)==key)[0]
   ts=m.tex[ids]*[W,H]
   T[ids]=ts+[X,Y]
   # interpolate surface attributes per texel; rasterize face by face, paint by region
   field=np.zeros((H,W,6))
   for idx,u0 in zip(ids,ts):
    a,b,c=u0-.5
    lo=np.maximum(np.ceil(np.min([a,b,c],0)).astype(int),0);hi=np.floor(np.max([a,b,c],0)).astype(int)
    jj,ii=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
    ab=np.linalg.inv(np.array([a-c,b-c]).T)@(np.stack([ii,jj])-c[:,None])
    w=np.array([*ab,1-ab.sum(0)])
    ok=(w>=-1e-7).all(0)
    field[jj[ok],ii[ok]]=w[:,ok].T@np.column_stack((m.P[m.F[idx]],m.N[m.F[idx]]))
   t,u=np.mgrid[:H,:W];q=field.reshape(-1,6);N=q[:,3:]
   valid=np.linalg.norm(N,axis=1)>.001
   N/=np.maximum(.001,np.linalg.norm(N,axis=1)[:,None])
   value=ink(key,(u.ravel()+.5)/W,(t.ravel()+.5)/H,q[:,:3],N)
   A[Y:Y+H,X:X+W]=value.reshape(H,W)
   mask[Y:Y+H,X:X+W]=valid.reshape(H,W)
  T/=1024;T[:,:,1]=1-T[:,:,1]
  uv.data.foreach_set('uv',T.astype('f').ravel());m.uv=T
 print('UV use',mask.mean())
 for i in range(9):
  old=mask.copy()
  for axis in [0,1]:
   for delta in [-1,1]:
    sel=~mask&np.roll(old,delta,axis)
    A[sel]=np.roll(A,delta,axis)[sel];mask[sel]=True
 A[~mask]=36
 rgba=np.ones((1024,1024,4),'f');rgba[:,:,:3]=np.clip(A[::-1,:,None]*[1.021,1,.967]/255,0,1)
 img=bpy.data.images.new('Ash',width=1024,height=1024,alpha=False)
 img.pixels.foreach_set(rgba.ravel());img.filepath_raw=os.path.abspath('tmp/ash.jpg');img.file_format='JPEG';img.save(quality=98)
 mat=bpy.data.materials.new('Ash');mat.use_nodes=True
 tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=img
 mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
 for ob in objects:ob.data.materials.append(mat)
