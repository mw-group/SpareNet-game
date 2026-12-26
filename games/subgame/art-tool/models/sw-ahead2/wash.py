"""Second pass on the original unlit painting, in millimetres on the original garment."""
from asset import *
import bpy
def load(p):
 im=bpy.data.images.load(os.path.abspath(p),check_existing=False)
 w,h=im.size
 rgba=np.empty(h*w*4,'f');im.pixels.foreach_get(rgba)
 return rgba.reshape(h,w,4)[::-1,:,:3]*255
import os
grain=np.random.default_rng(9152).uniform(-1,1,(512,512))
def take(a,x,y):
 i=np.asarray(x,int);j=np.asarray(y,int);s=x-i;t=y-j
 return (a[j,i]*(1-s)+a[j,i+1]*s)*(1-t)+(a[j+1,i]*(1-s)+a[j+1,i+1]*s)*t
def noise(x,y):return take(grain,x%510,y%510)
def clip(t):return np.clip(t,0.,1.)
def smooth(t):
 a=clip(t);return a*a*(3-2*a)
def blend(a,b,t):return a+(b-a)*clip(t)
def paint(v):return clip(v[...,None]*[1.021,1,.967]/255)*255
def web(x,y):
 return take(swatches,640+596*clip(x),641+595*clip(y))
def repair(c,X,Y,poly,shade,seed,spacing=32,s=1.):
 # Cut felt. Work in the plane of each panel. The raw edge and the cast
 # shadow are deliberately out of register with the row of blanket stitches.
 poly=np.array(poly,float);pmin=poly.min(0);pmax=poly.max(0)
 ok=(X>pmin[0]-24)&(X<pmax[0]+24)&(Y>pmin[1]-24)&(Y<pmax[1]+24)
 if not np.any(ok):return
 x=X[ok];y=Y[ok];v=c[ok]
 rng=np.random.default_rng(seed)
 a=noise(x*.025+seed,y*.033);b=noise(x*.089,y*.114+seed)
 g=noise(x*.33+seed,y*.24)
 r=x+4.1*a+1.85*b+.95*g
 t=y+4.5*noise(x*.04+41,y*.03)+2.2*noise(y*.1,x*.08)+.93*g
 d=x*0-1e3
 loops=[]
 for (x0,y0),(x1,y1) in zip(poly,np.roll(poly,-1,axis=0)):
  L=np.hypot(x1-x0,y1-y0)
  u=(x1-x0)/L;w=(y1-y0)/L
  d=np.maximum(d,(r-x0)*w-(t-y0)*u)
  count=max(1,round(L/spacing))
  for i in range(count):
   h=(i+.5+rng.uniform(-.20,.20))*L/count
   if L<16:continue
   loops.append((x0+u*h,y0+w*h,u,w,rng.uniform(-.34,.43),rng.uniform(3.0,4.45)*s,rng.uniform(11,16)*s,rng.uniform(-2.4,2.4)))
 # Folds showing through coarse linen, brushed diagonally across the older nap
 a0,b0=(r-pmin[0])/(pmax[0]-pmin[0]),(t-pmin[1])/(pmax[1]-pmin[1])
 raw=web(.08+.84*(a0 if seed%2 else 1-a0),.05+.89*b0)
 brush=noise(r*.028,.035*t+.024*r)+.55*noise(r*.034,.135*t+.081*r)
 linen=shade+(raw-137)*.73+9*brush+6*a+5*b+6*g+13*b0-9*a0
 linen+=.29*(np.minimum(v,125)-66)
 linen+=19*smooth((4-abs(d+3))/3)-23*smooth((4-abs(d+.3))/3.6)
 v*=1-.72*smooth((9-d)*.114)
 v=blend(v,linen,smooth((1.65-d)/3.3))
 for x0,y0,u,w,bias,width,reach,dy in loops:
  sel=(abs(x-x0)<25)&(abs(y-y0)<25)
  xx=x[sel]-x0;yy=y[sel]-y0
  j=xx*w-yy*u+dy
  i=xx*u+yy*w+bias*j+.8*b[sel]+.54*g[sel]+1.3*(j/reach)**2
  h=np.maximum(abs(i)-width+1.1*(j/reach)**2,abs(j)-reach)
  sh=np.maximum(abs(i-1.6)-width-2,abs(j+1.8)-reach-2)
  V=v[sel]*(1-.80*smooth((3-sh)/4.1))
  V*=1-.8*smooth((6-np.hypot(i,abs(j)-reach))/3.)
  v[sel]=blend(V,236-24*(j/reach)**2-26*clip(i/width)+9*g[sel],smooth((1.6-h)/3.2))
 c[ok]=v

def field(rect,aa):
 # UV to rest coordinates. Chart seams share physical coordinates.
 x,y,w,h=rect
 V,N,U,J,W,F=body
 pts=(U*1024-[x,y])*aa
 ok=((pts>=-.02)&(pts<=[w*aa+.02,h*aa+.02])).all(1)
 result=np.zeros((h*aa,w*aa,6),'f')
 vals=np.column_stack((V*1000,N))
 for f in F[ok[F].all(1)]:
  p=pts[f]-.5
  l,t=np.maximum(np.ceil(p.min(0)).astype(int),0);r,b=np.floor(p.max(0)).astype(int)
  jj,ii=np.mgrid[t:b+1,l:r+1].reshape(2,-1)
  ab=np.linalg.inv((p[:2]-p[2]).T)@(np.stack([ii,jj])-p[2,:,None])
  bc=np.vstack((ab,1-ab.sum(0)))
  ix=bc.min(0)>-1e-6
  result[jj[ix],ii[ix]]=bc[:,ix].T@vals[f]
 return result
def hand(c,k,x,y,z,u,t):
 # The separate index and curled fingers are still the old mesh. Wrap
 # knuckle ridges, tendon strokes and negative spaces across the cap seams.
 X,Y0,Z0=rest['handL'][1].T@(np.array([x,y,z])-1000*rest['handL'][0][:,None])
 palm=smooth((X-2-17*smooth((Y0-100)/48))/19)
 scrub=noise(.098*Z0,.08*Y0)+.52*noise(.34*X,.11*Z0)
 coarse=noise(.21*Z0-.047*Y0,.022*Y0)
 if k in ('thumbL','padL'):
  c[:]=118+.77*(c-130)+12*scrub+7*coarse
  c[:]+=28*smooth((Z0-51)/8)-22*smooth((Y0-105)/20)+29*smooth((9-abs(Y0-80))*.11)
  c[:]-=31*smooth((4-abs(Y0-91+.2*X))*.35)
  return
 a=Z0-2.4*np.sin(.044*Y0)-.047*(Y0-120)+scrub*.59
 ctr=np.clip(np.floor((a+43)/21),0,3)
 local=a+32.5-21*ctr
 ridge=1-clip(abs(local)/11)
 ext=smooth((Y0-62)/49)
 groove=smooth((4-abs(abs(local)-10.5))/3.8)*smooth((Y0-57+6*coarse)/57)
 knuckle=smooth((19-abs(Y0-87-ctr*2+Z0*.1)+scrub)/16)
 broad=134+21*coarse+13*scrub-21*palm+11*np.sin(.047*Y0)
 broad+=ext*(56*ridge-19)+31*knuckle*ridge
 broad+=21*smooth((7-abs(local+3))/6)*smooth((Y0-23)/46)
 # Dark hooked strokes at the shallow web and the two finger creases
 broad-=21*ext+15*smooth((Y0-140)/11)*palm
 for d in [91,123,142]:
  f=Y0-d+1.8*np.sin(Z0*.23)-2.5*ctr+scrub
  broad-=39*smooth((4-abs(f))/3.1)*smooth((8-abs(local))/3)
  broad+=29*smooth((4-abs(f+4))/4)
 nail=smooth((7-abs(local))/2.6)*smooth((Y0-142+2*ctr)/6)*(1-palm)
 broad+=39*nail+8*ridge
 broad=blend(broad,22+14*scrub,groove*.91)
 broad+=39*smooth((Z0-20)/15)*ext
 broad-=23*smooth((-Z0-17)/18)
 if k in ('index','indextip'):
  broad+=22*(1-palm)
  broad-=53*smooth((24-Z0)/6)
 # Preserve the dark contact line below the bandage
 broad+=9*coarse+14*noise(.068*Z0,.034*Y0)+6*scrub+18*smooth((6-abs(local-3+1.2*scrub))/4)
 broad+=32*smooth((6-abs(local-3+1.6*coarse))/5)*knuckle
 broad-=27*smooth((8-abs(Y0-15-Z0*.18))/7)+8*ext
 c[:]=blend(c,broad,(.64+.26*ext)*smooth((Y0+6)/30))

def fabric(k,rect,aa):
 i,j,w,h=rect
 q=field(rect,aa)
 yv,xu=np.mgrid[:aa*h,:aa*w]
 u=(xu.ravel()+.5)/(aa*w);t=(yv.ravel()+.5)/(aa*h)
 x,y,z,nx,ny,nz=q.reshape(-1,6).T
 original=atlas[j:j+h,i:i+w]
 C=original.mean(2)[yv.ravel()//aa,xu.ravel()//aa].astype(float)
 source=C.copy()
 grain1=noise(141*u+4*t,51*t)
 b=noise(u*53,t*9);m=noise(u*27,t*15+9*u)
 dry=.49*m+.55*b+.41*grain1+.24*noise(320*u,177*t)+.2*noise(x*.26,y*.21)
 def light(e,amt=1):
  C[:]=blend(C,249,smooth(.57+e+.65*dry)*clip(.84+.55*dry+.28*m)*amt)
 def thin(mask,amt=1):
  # Leave the blacks in the troughs, break the wash up across exposed yarns.
  g=noise(32*u,3*t+8*u)
  streak=web(.5+.4*np.sin(8*u+2*t),t)
  chalk=29+10*grain1+14*b+11*g+.19*(streak-135)+11*ny+6*nz-9*nx
  C[:]+=chalk*mask*amt*smooth((C-11)/33)*(1-.90*smooth((C-110)/103))
 if k=='mantle':
  thin(smooth((t-.33)*24),1.14)
  # Newest repair goes over both old scraps. Front, rear, then the two hood folds.
  repair(C,x,np.where((u<.5)&(t>.332),y-1301.,-900),[(-147,-16),(-114,-89),(101,8),(137,82),(120,109),(-104,17)],143,13,33)
  repair(C,x,np.where((u>.5)&(t>.333),y-1245.,-900),[(-84,-4),(-62,-94),(103,-139),(144,-87),(148,44),(95,66),(-59,58)],48,16,34)
  hood=(t>.077)&(t<.33)
  repair(C,x,np.where((u>.50)&hood,(.215-t)*941,-900),[(-93,6),(-68,-45),(72,-41),(89,19),(54,48),(-84,40)],44,1,28,.93)
  repair(C,x,np.where((u<.50)&hood,(.202-t)*735,-900),[(-9,-29),(8,-43),(86,-19),(96,22),(71,37),(-4,28)],39,9,30,.90)
  # Broken outer light, split where the yoke turns under the arm.
  side=np.minimum.reduce([abs(u-.50-.024*smooth((t-.41)*4)),abs(u),abs(1-u)])
  light((.0082-side)*126,smooth((t-.39)*17)*smooth((1.03-t)*8))
  ridge=.412+.013*np.cos(31*u)
  outside=smooth((np.minimum(abs(u-.25),abs(u-.75))-.103)*17)
  light((.013-abs(t-ridge))*62,outside)
  light((.015-abs(t-.082))*64,smooth((abs(x)-56)/40))
  light((t-.977)*26,.37*clip(dry+.25))
  # shoulder blades either side of the cowl
  light((.011-abs(abs(u-.75)-(.095+.242*(t-.35))))*71,smooth((t-.34)*11)*smooth((.71-t)*8)*.48)
 if k=='skirt':
  thin(.9,1.07)
  side=np.minimum.reduce([abs(u-.5),u,1-u])
  light((.009-side)*115,smooth((t-.075)*8))
  light((t-.972)*26,.43*clip(.33+dry))
 if k=='torso':
  thin(smooth((t-.29)*23)*smooth((.83-t)*13),.87)
 if k.startswith('leg'):
  thin(smooth((.52-t)*40),.67)
  # taper original broad wash into edge highlights
  zone=smooth((t-.09)*11)
  C[:]=blend(C,C*.45+8,smooth((C-166)/65)*zone*clip(.89-.49*dry))
  light((.025-abs(u-.243+.027*b))*37,zone*(1-.52*smooth((t-.78)*9)))
  if k=='legR':
   # Carried across the existing knee seam in cylindrical coordinates.
   repair(C,((u+.5)%1-.5)*420,y-500.,[(-73,-62),(46,-81),(83,-36),(65,67),(-49,85),(-79,53)],148,17,30,1.07)
  # Sweep the outside of the shin in the actual seated view. The trailing
  # leg rolls away from the viewer, so the highlight crosses the binding.
  crest=np.interp(t,[.326,.415,.483,.536,.678,.749,.83,.97],[.122,.137,.174,.132,.141,.094,.074,.128] if k=='legR' else [.151,.157,.165,.145,.154,.172,.178,.192])
  light((.031-abs(u-crest-.017*m-.009*b))*33,smooth((t-.403)*29)*(.91-.23*smooth((t-.72)*11)))
  light((.025-abs(u-.688-.014*b))*33,.49*smooth((t-.44)*24)*clip(.3-dry)*smooth((.8-t)*17))
  light((.019-abs(t-.927))*63,smooth((.23-np.minimum(u,1-u))*6)*.57)
 if k.startswith('arm'):
  thin(smooth((.316-t)*31),.96)
  light((.031-abs(u-.495+.031*m))*27,smooth((t-.225)*14)*smooth((.896-t)*10))
  light((.019-abs(t-.297))*55,smooth((.26-abs(u-.5))*7)*.72)
  if k=='armL':
   repair(C,(u-.328)*290,(.572-t)*635,[(-48,-19),(-35,-67),(31,-57),(47,56),(-27,74)],44,2,26,.89)
 if k in ('armL','thumbL','padL','index','curl','indextip','curltip'):
  hand(C,k,x,y,z,u,t)
 if k in ('face','crown'):
  # Only the outside of the hair mass. Retain the old forelock, face, ears and neck.
  rake=z-12+.28*x+.004*(x+10)**2+3*np.sin(.08*x)
  streak=noise(x*.034,rake*.12);fleck=noise(x*.19,z*.17)
  bristle=noise(x*.065,z*.077)+.44*fleck+.7*streak
  stroke=smooth((11+6*bristle-abs(rake))/5)*smooth((y-1770)/22)
  locks=smooth((6-abs(rake-12-4*bristle))/4)*smooth((y-1786)/29)*.6
  temples=smooth((19-abs(z-10+.42*(y-1768))+4*bristle)/9)*smooth((y-1720)/49)*smooth((abs(x)-69)/15)
  hot=clip(.66+.74*bristle+.4*noise(x*.03,y*.06))
  C[:]=blend(C,249,hot*np.maximum.reduce([.57*stroke,.49*locks,.58*temples]))
  # The skin and forelock remain untouched. Trace the upper and side
  # contours in hair coordinates, following the hand-cut asymmetry.
  bar=z-40+.12*x+.003*x*x-3*np.sin(.067*x)-1.8*np.cos(.13*y)
  flick=noise(x*.03,bar*.12)+.68*noise(x*.13,z*.043)+.4*fleck
  W=smooth((15.2+3*bristle-abs(bar-4*streak))/6)
  W*=smooth((y-1711)/49)*clip(.85+.57*flick+.24*streak)
  # Scumble grazed locks where the crown turns to the temple.
  sidegrain=noise(z*.093+y*.028,y*.052)+.55*noise(z*.22,y*.088)
  W*=blend(1.,clip(.47+.91*sidegrain),smooth((abs(x)-49)/30))
  C[:]=blend(C,250,W)
  side=smooth((14+6*flick-abs(z-15-.19*(y-1718)))/9)*smooth((abs(x)-77)/9)*smooth((y-1705)/36)
  C[:]=blend(C,246,side*clip(.48+.6*sidegrain+.34*bristle))
 if k=='plate':
  light((.054-t)*19,.78)
 if k=='face':
  # Fade in only above the auricle and outside the preserved frontal painting.
  C[:]=blend(source,C,smooth((t*304+6-192)/16)*smooth((abs(u-.5)*487-92)/17))
 # preserve native RGB on unchanged texels
 d=(C-source).reshape(h,aa,w,aa).mean((1,3))
 return np.where(abs(d[:,:,None])<.0001,original,paint(original.mean(2)+d))

# Knife paths shared with the IK target. Top left origin, mm, cut from foot to head.
def tally():
 r=np.random.default_rng(915)
 rows=[]
 for i,y in enumerate([77,170,263]):
  groups=[]
  for j,x in enumerate(([92,216,342],[83,212,342],[98,227,348])[i]):
   cy=y+r.uniform(-8,8)
   tilt=r.uniform(-5,6)
   strokes=[]
   for m in range(4):
    cx=x+(m-1.5)*22+r.uniform(-2.4,2.4)
    dy=cy+r.uniform(-5,5)
    q=tilt+r.uniform(-3,3)
    strokes.append((cx-q,dy+r.uniform(29,39),cx+q,dy-r.uniform(30,39)))
   strokes.append((x-52,cy+r.uniform(17,28),x+51,cy-r.uniform(20,30)))
   groups.append(strokes)
  rows.append(groups)
 return rows
def scores(value,x,y):
 rng=np.random.default_rng(77)
 for row in tally():
  for group in row:
   for i,(x0,y0,x1,y1) in enumerate(group):
    sel=(abs(x-(x1+x0)*.5)<(70 if i==4 else 24))&(abs(y-(y1+y0)*.5)<56)
    a=x[sel]-x0;b=y[sel]-y0;c=value[sel]
    length=np.hypot(x1-x0,y1-y0)
    u=(x1-x0)/length;v=(y1-y0)/length
    t=(a*u+b*v)/length
    s=a*v-b*u
    g=noise(t*9,i+43.6);dust=noise(x[sel]*.7,y[sel]*.7)
    s+=g*.95+.32*dust
    width=rng.uniform(3.12,4.04)*(.78+.24*np.sin(np.pi*t))+.48*dust+.39*g
    w=width*np.minimum(clip(t*4.2),clip((1-t)*6.2))
    core=smooth(1+w-abs(s))*clip(100*t)*clip(100-100*t)
    d=smooth((w+2.4-abs(s-.82))*.52)*smooth(20*t+1)*smooth(21-20*t)
    c=blend(c,6,d)
    c+=26*smooth(1.1-abs(s+w+1.4))*clip(t*9)*clip((1-t)*11)
    value[sel]=blend(c,238.-49*clip(s/w.clip(.1)+.01)+8*dust,core)
 return value
def box(name,aa=4):
 _,_,w,h=rects[name]
 t,s=np.mgrid[:h*aa,:w*aa]
 u=(s+.5)/(w*aa);v=(t+.5)/(h*aa)
 if name in ('lid','rear'):
  x=(1-v if name=='lid' else 1-u)*500
  y=(u if name=='lid' else v)*340
  tx=x*1251/500;ty=y*622/340
  raw=take(swatches,tx,ty)
  # Carry the rope over the lower edge, continue its plain turn around the rear.
  wood=take(swatches,5+600*x/500,644+562*y/340)
  if name=='lid':
   c=raw*.94+.25*wood+8*noise(x*.008,y*.11)-4
   c=blend(c,raw,clip((x-390)*.06))
   c=blend(c,take(swatches,tx,ty-132),smooth((y-280)*.08)*smooth((24-abs(x-428))*.23))
   c=scores(c,x,y)
  else:
   c=wood*.86+4
   d=np.minimum.reduce([x,500-x,y,340-y])
   c=blend(c,raw*.86,smooth((33-d)*.106))
   # beaten corner plates, two hinge straps hammered to the back
   corners=np.minimum(x,500-x)+np.minimum(y,340-y)
   c=blend(c,raw*.82,smooth((91-corners)*.14))
   for hx in (89,365):
    dist=np.maximum(abs(x-hx)-21,abs(y-309)-31)
    c=blend(c,24+noise(x*.067,y*.056)*18,smooth((6-dist)*.26))
    c=blend(c,121+24*noise(x*.067,y*.056),smooth((5-abs(dist+4))*.26))
    c=blend(c,191-2.4*(y-295),smooth((9-np.hypot(x-hx,y-295))*.38))
   c=blend(c,take(swatches,tx,18+(ty%172))*.82,smooth((20-abs(x-428))*.29))
 else:
  i=int(name=='lower')
  d=u*spans[i,-1];x=21+d if not i else 478-d
  # Matching wood end-grain, lid reveal, corner iron straps, rope and highlights.
  c=take(swatches,8+(d*.74)%603,643+v*345+181*i)
  c*= (1.31 if not i else .57)-.38*smooth((d-465)/27)*(1-2*i)
  c+=8*noise(d*.03,v*12)
  q=abs(v-.235-.009*noise(d*.07,v))
  c+=52*smooth(1.6-abs(q-.036)*75)
  c*=1-.94*smooth((.036-q)*55)
  m=np.minimum.reduce([d,abs(d-472),815-d])
  iron=take(swatches,4+np.minimum(abs(m-12)*2,95),4+83*v)
  c=blend(c,iron*.77,smooth((50-m)*.15))
  c+=56*smooth((.063-np.minimum(v,1-v))*18)
  weather=noise(d*.066,v*19)+.6*noise(d*.16,v*4)
  c+=42*smooth((6-abs(m-47+weather))* .23)
  for y0 in (.11,.81):
   bolt=np.hypot(m-30,(v-y0)*152)
   c=blend(c,18,smooth((10-bolt)*.23))
   c=blend(c,146-1350*(v-y0),smooth((7-bolt)*.39))
  if not i:
   # Battered hasp across the lid break.
   dh=np.maximum(abs(x-239)-22,abs(v-.281)*152-33)
   c=blend(c,20+13*weather,smooth((4-dh)*.35))
   c=blend(c,125+37*weather,smooth((4.3-abs(dh+4))* .36))
   c=blend(c,172-1190*(v-.224),smooth((9-np.hypot(x-239,(v-.224)*152))*.44))
   c+=42*smooth((.039-np.minimum(v,1-v))*18)
  c=blend(c,take(swatches,1251*clip(x/500),15+176*v)*(.64 if i else 1.1),smooth((19-abs(x-428))*.27))
 return paint(c.reshape(h,aa,w,aa).mean((1,3)))
def bake():
 global swatches,atlas
 Path('tmp/source.jpg').write_bytes(raw(src,buf,src['images'][0]['bufferView']))
 swatches=load('materials.png').mean(2)
 atlas=load('tmp/source.jpg')
 ref=atlas.copy()
 changed=np.zeros((1024,1024),bool)
 def put(box,rgb):
  i,j,w,h=box;atlas[j:j+h,i:i+w]=rgb;changed[j:j+h,i:i+w]=1
 charts={'face':(6,6,487,304),'crown':(524,916,62,62),'mantle':(504,6,514,304),'skirt':(6,321,463,184),'torso':(480,321,283,184),'plate':(774,321,147,184),'legR':(6,516,190,502),'legL':(207,516,190,502),'armR':(408,516,196,389),'armL':(615,516,196,389)}
 charts.update({'thumbL':(680,916,72,53),'index':(827,916,53,24),'curl':(827,951,53,25),'indextip':(700,980,43,38),'curltip':(524,989,62,29),'padL':(649,980,41,38)})
 for k,r in charts.items():put(r,fabric(k,r,2))
 for name in ['lid','upper','lower','rear']:put(rects[name],box(name))
 for name,(i,j,w,h) in zip(['blade','endA','endB'],[(822,516,196,390),(891,972,49,46),(951,972,50,46)]):
  x,y,a,b=rects[name]
  t,s=np.mgrid[:b,:a];u,v=(s+.5)/a,(t+.5)/b
  if name=='blade':u,v=v,u
  put(rects[name],paint(take(ref.mean(2),i+u*w-.5,j+v*h-.5)))
 for _ in range(4):
  old=changed.copy()
  for axis in (0,1):
   for d in (1,-1):
    sel=(~changed)&np.roll(old,d,axis)
    atlas[sel]=np.roll(atlas,d,axis)[sel];changed[sel]=True
 atlas[:192,:496]=ref[:192,:496]
 img=bpy.data.images.new('Ash',width=1024,height=1024,alpha=False)
 rgba=np.ones((1024,1024,4),'f')
 rgba[:,:,:3]=clip(atlas[::-1]/255)
 img.pixels.foreach_set(rgba.ravel());img.filepath_raw=os.path.abspath('tmp/ash.jpg');img.file_format='JPEG';img.save(quality=98)
 from preserve import preserve
 preserve(np.all(ref==atlas,axis=2))
