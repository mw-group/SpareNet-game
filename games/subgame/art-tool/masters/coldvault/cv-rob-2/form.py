# All tailor's measurements in mm, right handed, front at negative Y.
import numpy as np
from math import *
from collections import Counter
A=np.array
X,Y,Z=np.eye(3)
V=[]; F=[]; UV=[]; C=[]; W=[]; lookup={}; H=0
def norm(x):return x/max(1.e-9,np.linalg.norm(x))
def sat(x):return max(0,min(1,x))
def sm(x):x=sat(x);return x*x*(3-2*x)
def ga(x):return exp(-x*x)
def sp(x,p):return copysign(abs(x)**p,x)
def mix(a,b,t):return a*(1-t)+b*t
def lr(s):return '.L' if s>0 else '.R'
def wmix(a,b,t):
 if a==b:return {a:1}
 t=sat(t)
 return {a:1-t,b:t}
def ww(z,keys):
 for (z1,a),(z2,b) in zip(keys,keys[1:]):
  if z<=z2:return wmix(a,b,sm((z-z1)/(z2-z1)))
 return {keys[-1][1]:1}
def torso(p):
 x,y,z=p
 return ww(z,[(936,'hips'),(1055,'spine'),(1160,'chest'),(1300,'chest2'),(1410,'chest2'),(1490,'neck'),(1562,'head')])
def leg(s):
 def fn(p):
  x,y,z=p;l=lr(s)
  d=sat((abs(x)-15)/70)
  if z>785:
   t=sm((z-801-19*d+min(0,y)*.14)/(140+32*d))
   return wmix('leg1'+l,'hips',t)
  return ww(z+.13*y,[(90,'foot'+l),(201,'leg2'+l),(490,'leg2'+l),(598,'leg1'+l)])
 return fn
def arm(s):
 def fn(p):
  x,y,z=p;l=lr(s);d=abs(x)
  if z>1250:
   a=sm((d-119+(1400-z)*.14)/84)
   b=sm((d-66+max(0,z-1370)*.2)/91)*sm((z-1265)/100)
   return {'arm1'+l:a,'clavicle'+l:b*(1-a),'chest2':(1-b)*(1-a)}
  return ww(z-.32*(d-(359 if z<1040 else 257)),[(912,'hand'+l),(979,'arm2'+l),(1131,'arm2'+l),(1226,'arm1'+l)])
 return fn
def vid(p,w):
 k=tuple(np.rint(p*1000).astype(int))
 if k not in lookup:
  lookup[k]=len(V);V.append(p)
  wt=w(p) if callable(w) else w
  W.append({wt:1} if type(wt)==str else {k:v for k,v in wt.items() if v>1.e-5})
 return lookup[k]
def face(ids,uv):
 keep=[i for i,k in enumerate(ids) if k not in ids[:i]]
 if len(keep)<3:return
 F.append([ids[i] for i in keep]);UV.append([uv[i] for i in keep])
def chart(kind,rings,w,cap='',scale=1,wrap=True):
 r=A(rings,dtype=float)
 if wrap:r=np.concatenate([r,r[:,:1]],1)
 # narrow terminal bands close onto end faces
 if 'b' in cap:r=np.concatenate([np.repeat(r[:1,:-1].mean(1,keepdims=True),r.shape[1],1),r],0)
 if 't' in cap:r=np.concatenate([r,np.repeat(r[-1:,:-1].mean(1,keepdims=True),r.shape[1],1)],0)
 ids=[[vid(p,w) for p in row] for row in r]
 def arc(dim):
  d=np.linalg.norm(np.diff(r,axis=dim),axis=2).mean(axis=1-dim)
  return np.r_[0,np.cumsum(np.maximum(d,.65))]
 u=arc(1);v=arc(0)
 h=H
 C.append([kind,h,len(F),None,u[-1]*scale,v[-1]*scale])
 for j in range(len(r)-1):
  for i in range(len(u)-1):
   corners=((j,i),(j,i+1),(j+1,i+1),(j+1,i))
   face([ids[b][a] for b,a in corners],[(u[a]/u[-1],v[b]/v[-1]) for b,a in corners])
 C[-1][3]=len(F)
def ang(n):return [2*pi*i/n for i in range(n)]
def oval(c,a,b,n=16,U=X,V=Y,p=1,ph=0):
 return A([A(c)+U*a*sp(sin(t+ph),p)-V*b*sp(cos(t+ph),p) for t in ang(n)])
def path(kind,pts,rads,w='head',n=8,axis=Y,cap='bt',p=1,scale=1):
 pts=A(pts,float);rings=[]
 if isinstance(rads,(int,float)):rads=[rads]*len(pts)
 for i,(c,r) in enumerate(zip(pts,rads)):
  d=norm(pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)])
  u=norm(np.cross(axis,d))
  if np.linalg.norm(u)<.5:u=norm(np.cross(X,d))
  axis=np.cross(d,u)
  a,b=r if isinstance(r,tuple) else (r,r)
  rings.append(oval(c,a,b,n,u,axis,p))
 chart(kind,rings,w,cap,scale)
def dial(kind,c,d,rows,w='head',n=16,p=1,U=X,cap='bt',scale=1):
 d=norm(A(d));v=norm(np.cross(d,U));u=np.cross(v,d)
 chart(kind,[oval(A(c)+d*t,r[0],r[-1],n,u,v,p) for t,*r in rows],w,cap,scale)
def pad(kind,c,size,w,d=-Y,U=X,p=.32,n=12,scale=1):
 a,b,h=A(size)*.5;q=min(4,h*.52,b*.33,a*.33)
 dial(kind,c,d,[(-h,a-q,b-q),(-h+q,a,b),(h-q,a,b),(h,a-q,b-q)],w,n,p,U,scale=scale)
def loop(kind,c,a,b,r,w,d=-Y,U=X,n=16,m=6,p=.38):
 u=norm(U);v=norm(np.cross(d,u))
 points=A([A(c)+a*sp(cos(t),p)*u+b*sp(sin(t),p)*v for t in ang(n)])
 rings=[]
 for i,pt in enumerate(points):
  dr=norm(norm(points[(i+1)%n]-pt)+norm(pt-points[i-1]))
  rings.append(oval(pt,r,r,m,np.cross(d,dr),d))
 chart(kind,rings+[rings[0]],w)
def report():
 print(len(V),len(C),sum(len(f)-2 for f in F),Counter({k:sum(len(f)-2 for name,_,a,b,*rest in C if k==name for f in F[a:b]) for k in set(c[0] for c in C)}))
# fork the seat into two gusseted trouser legs
def hip(z,a,b,y=0):
 r=[]
 for t in ang(40):
  f=cos(t);x=sin(t)
  lift=sat((914-z)/83)
  h=z+lift*(43*abs(x)**1.3-12*max(0,-f))
  rr=b-27*lift*ga(x/.24)+5*lift*sin(7*t+z/24)
  r.append([a*x,y-f*rr,h])
 return A(r)
seat=[hip(*p) for p in [(827,198,104,4),(872,201,124,8),(908,194,128,9),(940,182,120,8),(968,171,112,5)]]
def pelvis(p):return leg(p[0])(p)
chart('seat',seat,pelvis)
for s in [1,-1]:
 w=leg(s);L=lr(s)
 # inside seam at index 22. Front at index 4
 a=seat[0];join=A([a[(i*s)%40] for i in range(21)]+[[0,44,801],[0,0,795],[0,-38,805]])
 # compressed concertina at boot, asymmetric diagonals at knee
 profiles=[(167,54,58,0),(177,54,60,2),(183,68,76,11),(194,83,83,14),(209,86,86,15),(223,78,81,15),(230,69,77,13),(242,79,84,14),(260,83,84,13),(277,77,81,9),(295,74,78,7),(315,79,75,10),(351,76,82,7),(397,78,87,6),(437,76,83,5),(465,78,80,7),(481,80,82,7),(498,76,76,8),(511,73,73,6),(530,76,80,4),(562,80,86,6),(587,82,86,7),(604,78,81,8),(616,81,85,8),(642,84,88,6),(689,87,94,5),(729,91,98,6),(772,95,103,7),(802,97,107,6)]
 rings=[]
 for z,a,b,k in profiles:
  x=125-(z-548)*(.092 if z<548 else .069)
  y=np.interp(z,[167,260,400,550,802],[27,23,4,-13,4])
  ring=[]
  for i,t in enumerate(ang(24)):
   t-=pi/3
   q=sin(t);f=cos(t)
   l=sin(3*t+z*.021+s)+.55*sin(5*t-.016*z)+.4*cos(8*t+1)
   g=ga((z-238)/88)
   fold=sin(z*.031+2.4*q+1.9*f+s)
   dr=k*(.67*l+.53*fold)+g*4*sin(6*t+z/17)
   zz=z+min(1,(z-167)/37)*(9*sin(2*t+.016*z+s)+6*q+g*9*sin(3*t+z/41)) 
   for zh,amp,sl,ph in [(211,11,18,0),(250,9,-22,1),(292,6,33,0),(434,6,45,1),(499,10,-24,0),(529,9,34,1),(582,6,34,0),(646,6,-39,1),(765,10,40,0)]:
    h=z-zh+q*sl*s+10*sin(t*2+s)
    dr+=.86*amp*(ga(h/15)-.74*ga((h+17)/9))*(.71+.28*cos(2*t+ph))
   if s<0:
    dr=dr*(1-.85*ga((z-735)/45))
   dr-=12*max(q,0)**4*ga((z-671)/78)
   xx=x+q*(a+dr)
   if z>690:xx=max(6+(802-z)*.032,xx)
   ring.append([s*xx,y-f*(b+dr)+max(0,-f)*9*ga((z-374)/92),zz])
  rings.append(A(ring))
 rings.append(join)
 chart('trouser',rings,w)
 # side cargo pockets, flaps and welt
 u=norm(A([s*.22,.976,0]));d=norm(A([s*.976,-.22,.07]))
 base=A([s*198,-25,679 if s==1 else 647])
 pocket=[]
 for h,b,hump in [(-93,48,7),(-88,58,14),(-76,61,15),(-42,62,16),(-19,60,15),(8,62,19),(53,63,15),(66,59,15),(70,55,12)]:
  row=oval(base+Z*h-X*s*h*.047+d*6,u.dot(u)*b,hump,16,u,d,.33)
  for j,pnt in enumerate(row):
   pnt+=d*(-18*(sin(j*pi/8))**2+2.6*sin(j*2+h*.06))+Z*(3*sin(j*1.7+h*.017))
  row+=d*max(0,h-39)*.18
  for pnt in row:
   pnt+=d*max(0,(base-pnt).dot(d)-6)*.75
  pocket.append(row)
 chart('pocket',pocket,w,'bt')
 # folded flap follows the outside of the bellows
 flap=[]
 for h,k,f,r in [(22,51,20,4),(25,58,20,8),(32,62,20,9),(67,62,20,10),(76,61,14,13),(83,58,7,8),(86,53,6,4)]:
  flap.append([base+Z*(h+sin(t)*3)+d*3+u*k*sp(sin(t),.39)+d*(f-r*sp(cos(t),.49)-13*sin(t)**2) for t in ang(16)])
 chart('flap',flap,w,'bt')
 for k in [-1,1]:
  dial('snap',base+d*30+Z*39+u*40*k,d,[(-3,5),(1,6),(4,4)],w,8)
 # side panels, boot sole with defined welt, vamp over instep
 points=[(0,54,-190,94),(8,59,-194,98),(22,59,-194,98),(28,57,-192,96),(33,59,-193,98),(39,59,-193,98),(44,56,-188,95),(50,56,-186,94),(63,55,-182,90),(74,54,-173,87),(83,52,-151,84),(94,50,-113,81),(109,48,-80,79),(127,46,-60,81),(139,47,-51,82),(149,45,-47,80),(163,48,-45,84)]
 boot=[]
 for z,a,f,b in points:
  ring=[]
  for t in ang(24):
   h=cos(t);yy=mix(f,b,(1-sp(h,.76))*.5)
   xx=sin(t); xx=sp(xx,.83)*a*(.89+.16*h+.12*ga((yy+107)/53))
   upsweep=ga((yy+200)/50)*10+ga((yy+20)/38)*10
   ring.append([s*(163+xx-.131*(yy-15)),yy,max(0,z+upsweep*max(0,1-z/60)-.01)])
  boot.append(A(ring))
 boot.append(rings[0][[(i+4)%24 for i in range(24)]])
 chart('sole',boot[:7],w,'b')
 chart('boot',boot[6:],w)
 for j,(z,y) in enumerate([(85,-146),(94,-115),(105,-87),(119,-68),(135,-56),(152,-49),(164,-47)]):
  for side in [-1,1]:
   x=163-.13*(y-15)
   pt=A([s*(x+side*27),y+6,z-6*max(0,1-j/3)])
   dd=norm(A([s*side*.52,-.82,max(.08,(5-j)*.34)]))
   dial('brass',pt,dd,[(-4,6),(2,6),(4,4)],w,8)
   if j<6:
    zn,yn=[(94,-115),(105,-87),(119,-68),(135,-56),(152,-49),(164,-47)][j]
    top=A([s*(163-.13*(yn-15)-side*27),yn+6,zn-6*max(0,1-(j+1)/3)])
    cr=norm(A([0,-.9,max(.07,(4.5-j)*.48)]))
    span=[mix(pt,top,t)+cr*(3+sin(pi*t)*(8+3.2*side)) for t in [0,.26,.5,.74,1]]
    path('lace',span,3.37,w,6,axis=Y,cap='')
 for side in [-1,1]:
  path('bootwelt',[[s*(163+side*k-.13*(yy-15)),yy,zz] for k,yy,zz in [(30,-139,79),(35,-114,91),(35,-84,102),(33,-58,120),(33,-44,142),(34,-37,166)]],3.5,w,6,axis=X,cap='')
 # recessed arch and projecting heel tread
 for j in range(6):
  yy=72-j*41
  zz=8+9*ga((yy+20)/38)+8*ga((yy+200)/50)
  wd=[22,34,41,48,54,49][j]
  path('tread',[[s*(163+off-.131*(yy-15)),yy+10*ga(off/26),zz] for off in (-wd,-wd*.7,0,wd*.7,wd)],[(10,7)]*5,w,8,axis=Z,p=.44)
# belted junction
belt=[seat[-1]]+[hip(*p) for p in [(971,182,124,4),(977,185,127,4),(1014,180,122,3),(1020,174,116,3)]]
chart('belt',belt,torso)
# fold the jacket into the upper belt line, gathered towards the knot
def waist(t,v):
 f=cos(t);q=sin(t);front=max(0,f)**6
 x=sin(t)*177
 gather=.34+.66*min(1,abs(x-23)/125) if f>0 else 1
 z=1078+(v-.5)*125*gather+11*q+10*sin(3*t+1)+8*sin(2*t-v*4)
 z+=front*6*sin(8*q+v*5)
 wave=sin(v*5*pi+2.5*q+1.38*sin(t*3+v*2))
 dr=sin(pi*v)*17+wave*10+5*sin(11*t+v*3)+5*sin(5*t-v*6)+2*sin(17*t+v)
 return A([q*(160+dr+5*max(0,q)),4-f*(107+dr+21*front),z])
tied=[belt[-1]]+[A([waist(t,v) for t in ang(40)]) for v in np.linspace(0,1,18)]
def bodyloop(z,a,b,r,y=4):
 pts=[]
 for t in ang(40):
  f=cos(t);q=sin(t)
  dd=r*(sin(t*6+z/26)+.72*sin(10*t-z/27)+.54*sin(4*t+z/17))
  bust=ga((z-1296)/66)*(27+23*ga((abs(q)-.51)/.38))*max(0,f)**.65
  back=max(0,-f)**2*(6*ga((z-1347)/77)-10*ga(q/.21))
  xx=q*(a+dd)
  yy=y-f*(b+dd)-bust+back
  zz=z+min(r*3,11)*sin(t*2+z/38)+4*q
  pts.append(A([xx,yy,zz]))
 return A(pts)
base=bodyloop(1136,130,91,4,2)
chart('wrap',tied+[base],torso)
tor=[base]+[bodyloop(*p) for p in [(1148,141,95,5),(1160,140,94,4),(1173,134,90,5),(1186,140,93,3),(1202,141,94,4),(1218,139,92,3),(1231,143,92,2),(1247,149,94,2),(1278,155,97,1)]]
# shoulder saddle
saddle=[];mid=[]
for i,t in enumerate(ang(40)):
 q=sin(t);f=cos(t)
 e=sm((abs(q)-.51)/.49)
 saddle.append([q*158,5-f*(102+17*max(0,f)),1375-e*81-6*f])
 mid.append([q*156,5-f*(102+41*max(0,f)),1325-e*39-3*f])
tor+= [A(mid),A(saddle)]
def chest(p):
 x,y,z=p
 if abs(x)<63 or z>=1460:return torso(p)
 l=lr(x)
 t=sm((abs(x)-62)/88)*sm((z-1270)/134)
 a=sm((abs(x)-120)/75)*sm((z-1268)/127)*.39
 return {'arm1'+l:a,'clavicle'+l:t*(1-a),'chest2':(1-t)*(1-a)}
chart('vest',tor,chest)
shoulder={}
for s in [1,-1]:
 top=[saddle[s*4]]+[[s*x,y,z] for x,y,z in [(112,-77,1393),(121,-55,1417),(125,-29,1443),(125,0,1453),(125,31,1445),(120,57,1420),(110,79,1400)]]+[saddle[s*16]]
 shoulder[s]=top
collar=A(saddle[:4]+shoulder[1][:-1]+saddle[16:24]+shoulder[-1][::-1][:-1]+saddle[36:])
neck=[collar]
for j,(a,b,y,z,k) in enumerate([(79,79,4,1454,61),(60,65,4,1471,42),(54,60,7,1494,20),(51,57,7,1512,6),(50,55,6,1523,0)]):
 ring=[]
 for t in ang(32):
  d=4*ga((abs(sin(t))-.66)/.17)*max(0,cos(t))
  ring.append([sin(t)*(a+d),y-cos(t)*(b+d),z-k*abs(cos(t))**2-8*cos(t)])
 neck.append(A(ring))
chart('yoke',neck,chest)
# Deltoid, elbow, forearm, carpus
for s in [1,-1]:
 w=arm(s);l=lr(s)
 start=A([saddle[i*s] for i in range(4,16)]+shoulder[s][::-1][:-1])
 rows=[start]
 for x,y,z,a,b,k in [(155,0,1372,74,73,.935),(179,1,1366,73,71,.84),(196,2,1341,69,67,.68),(208,7,1307,60,65,.49),(219,11,1274,52,62,.41),(229,13,1248,49,59,.39),(242,19,1210,43,49,.4),(250,20,1194,43,44,.41),(258,22,1179,42,43,.4),(264,18,1163,42,46,.4),(274,11,1142,46,51,.39),(286,0,1111,47,51,.4),(300,-14,1077,43,47,.4),(317,-30,1041,36,40,.41),(335,-45,1004,29,35,.37),(347,-54,974,25,32,.32),(356,-60,956,25,32,.29),(360,-62,943,25,32,.24)]:
  row=[]
  a0,b0=a,b
  for i in range(20):
   a,b=a0,b0
   t=(i-1)*pi/10;f=cos(t);q=sin(t)
   a*=1-.105*ga((z-1242)/124)-.06*ga((z-1110)/80)
   b*=1-.108*ga((z-1232)/179)
   breadth=(1+.12*ga((z-1100)/52)*sin(2*t+.5)+.08*ga((z-1270)/70)*cos(t*3))
   v=sm((1178-z)/65)*sm((z-955)/100)
   if 960<z<1175:
    breadth+=.055*ga((z-1127)/50)*sin(3*t-z*.018)
   row.append([s*(x-q*a*sqrt(1-k*k)*breadth+f*v*6),y-f*(b+7*ga((z-1179)/19)*max(0,-f)**3),z-q*a*k+f*b*.26*v+4*ga((z-1365)/18)*max(0,-q)])
  rows.append(A(row))
 chart('arm',rows,w)
 for j,row in enumerate(rows[1:6]):
  for i,pt in enumerate(row):
   q=sin((i-1)*pi/10)
   a=[.29,.52,.76,.91,.98][j]+.094*(-q)*[1,1,1,.5,.1][j]
   b=(1-a)*(.95-.57*max(0,q))
   W[vid(pt,w)]={'arm1'+l:a,'clavicle'+l:b,'chest2':1-a-b}
 if s==1:
  for j,(x,y,z,r,h) in enumerate([(343,-51,987,31,25),(352,-57,966,29,10),(337,-48,1005,33,8)]):
   d=norm(A([-.37,.29,.89]))
   dial('band' if j!=1 else 'lace',[x,y,z],d,[(-h*.5,r-2,r+4),(-h*.45,r,r+6),(h*.45,r,r+6),(h*.5,r-2,r+4)],w,20,1,cap='')
  pad('brass',[356,-90,991],(22,17,9),w,n=8)
 # palm, bridge to four digits
 palm=[rows[-1]]
 for x,y,z,a,b in [(362,-65,931,25,35),(364,-70,916,26,43),(366,-73,896,25,48),(368,-74,875,20,48),(370,-75,862,17,46)]:
  palm.append(A([[s*(x-a*sp(sin(t),.76)+6*cos(t)),y-b*sp(cos(t),.76),z-4*sin(t)+3*cos(t)] for t in [(i-1)*pi/10 for i in range(20)]]))
 # thumb root is cut from thenar pad
 m=len(F);chart('palm',palm,'hand'+l)
 for j in [3,2]:
  for i in [4,3,2,1]:
   del F[m+20*j+i];del UV[m+20*j+i]
 C[-1][3]=len(F)
 thumb=[A([palm[2][i] for i in range(1,6)]+[palm[3][5]]+[palm[4][i] for i in range(5,0,-1)]+[palm[3][1]])]
 for x,y,z,r in [(341,-110,895,18),(332,-120,881,16),(322,-130,865,14),(319,-134,857,13),(321,-138,843,12),(325,-141,830,12),(329,-142,819,11),(331,-143,813,8),(332,-143,810,4)]:
  thumb.append(A([[s*(x+r*cos(t)),y+r*sin(t),z-6*cos(t)-4*sin(t)] for t in [-.72-i*pi/6 for i in range(12)]]))
 chart('thumb',thumb,lambda p:ww(p[2],[(850,'thumb2'+l),(877,'thumb1'+l),(895,'thumb1'+l),(915,'hand'+l)]),'t',1.15)
 end=palm[-1]
 # arc between palm webs over each finger base
 def web(i):
  if i==0:return [end[19],end[0],end[1],end[2],end[3]]
  if i==4:return [end[13],end[12],end[11],end[10],end[9]]
  a=end[19-i*2];b=end[3+i*2]
  return [a,mix(a,b,.24)-Z*5,mix(a,b,.5)-Z*8,mix(a,b,.76)-Z*5,b]
 for j,(y,width,length) in enumerate([(-109,11,81),(-86,11.7,88),(-63,10.9,82),(-42,9.6,68)]):
  first=web(j)+[end[4+j*2]]+web(j+1)[::-1]+[end[(18-j*2)%20]]
  if j==3:first=web(3)+[end[10],end[11],end[12]]
  key='index' if j==0 else 'fingers'
  r=[A(first)]
  for t,a in [(.1,1.04),(.26,.91),(.43,.93),(.53,.99),(.61,.87),(.76,.84),(.84,.85),(.94,.75),(1,.44)]:
   x=375-3.5*j-6*t-23*t*t-6*max(0,t-.53)*j
   r.append(A([[s*(x-width*a*sin(b)),y-(6-j*3)*t-width*a*cos(b),857-length*t+5*t*sin(b)] for b in [(i-2)*2*pi/len(first) for i in range(len(first))]]))
  chart('digit',r,lambda p:ww(p[2],[(805,key+'2'+l),(827,key+'1'+l),(844,key+'1'+l),(864,'hand'+l)]),'t',1.23)
# the knotted sleeves
for s in [1,-1]:
 rings=[]
 for j,(x,y,z,h,r) in enumerate([(7,-145,1078,32,25),(38,-154,1077,37,26),(63,-154,1078,46,24),(94,-142,1081,53,25),(127,-107,1089,60,22),(150,-85,1090,59,20),(166,-49,1087,56,18),(176,-11,1084,55,13)]):
  row=[]
  for t in ang(20):
   x1=x+max(0,1-j/6)*13
   a=j*.185+.04
   wave=(10+4*j/7)*sin(5*t+.15*j)+5*sin(8*t+j*.32)
   row.append([s*(x1+(r+wave)*sin(t)*sin(a)+4*j/7),y-(r+wave)*sin(t)*cos(a),z+cos(t)*(h+wave)+s*j*1.5])
  for pt in row:
   pt[0]-=s*max(0,abs(pt[0])-157)*.18
   if s<0:pt[0]+=6*sm(j/4)-7*sm((j-5)/2)
   if s>0:
    pt[0]-=12*ga((pt[1]+98)/38)*sm((pt[0]-141)/35)
    pt[1]-=7*ga((pt[1]+98)/38)*sm((pt[0]-141)/35)
  rings.append(row)
 chart('sash',rings,torso,'bt')
# thread one cuff across the sash, let the other fall between the thighs
def hang(p):
 x,y,z=p
 t=sm((z-1000)/85)
 if x<0:t=max(t,.06*sm((1006-z)/54))
 return wmix('hips','spine',.71*t)
for s in [1,-1]:
 if s==1:
  route=[(30,-166,1073,24,17),(45,-173,1058,28,21),(59,-179,1056,28,17),(72,-171,1052,33,22),(81,-167,1050,29,25),(89,-165,1049,25,16)]
  u=norm(A([.1,0,1]));v=norm(A([.4,1,-.06]));d=norm(np.cross(v,u))
 else:
  route=[(5,-173,1072,18,19),(-13,-184,1050,23,20),(-22,-178,1047,26,20),(-31,-175,1040,28,17),(-39,-174,1036,25,19),(-44,-173,1026,18,14)]
  u=norm(A([1,0,-.016]));v=norm(A([0,1,.13]));d=norm(np.cross(v,u))
 rows=[]
 for j,(x,y,z,a,b) in enumerate(route):
  c=A([x,y,z])
  rows.append([c+u*(a+5*sin(6*t+j*.4))*sin(t)-v*(b+4*sin(5*t+j*.36))*cos(t)+d*(3*sin(3*t)) for t in ang(16)])
 chart('sash',rows,hang,'b')
 rows=[rows[-1]]
 for h,k in [(0,1.14),(5,1.19),(46,1.21),(50,1.16),(48,.82),(34,.78)]:
  rows.append(oval(c+d*h,a*k,b*k,16,u,v,.62))
 chart('cuff',rows,hang,'t')
 dial('snap',c+d*30-u*8-v*(b+4),-v,[(-3,8),(2,8),(5,6)],hang,12)
chart('knot',[[[x+7*cos(t),-177-r*cos(t),1080-(r+7)*sin(t)] for t in ang(20)] for x,r in [(-11,25),(-5,33),(2,34),(8,29),(16,34),(28,36),(33,31),(39,35),(48,32),(53,24)]],hang,'bt')
# belt buckle, pouches & insulated screwdrivers
loop('brass',[18,-135,989],39,25,5,torso)
for s in [1,-1]:
 pad('keeper',[s*91,-114,990],(26,61,16),torso,n=12,d=norm(A([s*.36,-1,0])))
for i,(x,y,z,dx) in enumerate([(-206,-78,805,-1.63),(-226,0,812,-6.92)]):
 d=norm(A([dx,-1,0]));u=norm(np.cross(Z,d));c=A([x,y,z])
 def pw(p):
  t=.012+.062*sm((p[2]-775)/178)
  return wmix('leg1.R','hips',t)
 pad('keeper',c-d*8+Z*5-X*5,(74,150,17),pw,d,u,.3)
 for side in [-1,1]:
  dial('snap',c+d*39+Z*54+u*side*29-X*7,d,[(-4,5),(0,6),(3,4)],pw,10)
  path('welt',[c+u*side*k*.93+d*h+Z*a-X*7*sm((a+20)/70) for k,h,a in [(31,26,-63),(35,32,-54),(37,35,-21),(38,35,13),(39,36,45),(39,37,54)]],3.5,pw,n=6,axis=d)
 lines=[]
 for a,b,h in [(31,15,-70),(39,20,-65),(43,24,-52),(43,25,10),(44,27,43),(46,31,48),(46,30,63),(42,26,66),(39,22,61),(38,21,38),(35,19,24)]:
  row=oval(c+Z*h+d*11-X*7*sm((h+20)/70),a*.932,b,16,u,-d,.44)
  for j,p in enumerate(row):p+=d*(3.4*sin(3*j+h*.09))+Z*3*cos(j*.7)
  lines.append(row)
 chart('pouch',lines,pw,'bt',1.22)
 for j in range(3):
  btm=c-X*7+Z*26+d*(13 if j!=1 else 4)+u*((j-1)*23)
  lng=[72,101,81,93,61,69][3*i+j];axis=norm(Z+u*(.125*(j-1)))
  dial('tool',btm,axis,[(0,6),(lng-26,6),(lng-24,9),(lng-19,9)],pw,8)
  dial(['oxide','steel','wood','steel','wood','tool'][i*3+j],btm,axis,[(lng-19,8),(lng-14,10),(lng+1,10),(lng+6,7)],pw,10)
# retaining strap under pouch
for x,y in [(-198,-60),(-201,-24)]:
 path('keeper',[(x*.87,y,994),(x,y-6,963),(x-12,y-9,919),(x-14,y-4,859)],[(20,8)]*4,lambda p:wmix('leg1.R','hips',sm((p[2]-881)/103)),n=10,axis=norm(A([x,y,0])),p=.34)
chart('band',[oval([-112,-1,736+h],a,a+9,24,X-Z*.085,Y+Z*.055,.96) for h,a in [(-19,91),(-17,101),(-12,104),(14,104),(19,98)]],leg(-1))
loop('brass',[-137,-117,740],22,19,3.5,leg(-1),n=12)
# reinforcement strips and keeper at the back of the belt
for theta in [1.31,1.93,2.68,3.63,4.15,5.2]:
 d=norm(X*sin(theta)-Y*cos(theta))
 c=A([184*sin(theta),4-126*cos(theta),992])
 pad('keeper',c,(27,70,18),torso,d,np.cross(Z,d),.41,12)
 dial('brass',c+d*8+Z*17,d,[(-2,6),(2,6),(4,4)],torso,8)
H=1
# cranial vault, facial planes and local landmarks
def makerow(z,a,b,y):
 pts=[]
 for i in range(64):
  k=min(i,64-i)
  if k<=20:
   t=1.57079632679*[0,.035,.07,.105,.136,.173,.21,.249,.288,.332,.38,.427,.477,.53,.58,.64,.70,.77,.84,.92,1][k]
  else:t=pi/2+(k-20)*pi/24
  f=cos(t);q=sin(t)
  x=a*q*(1-.066*ga((z-1560)/33));yy=y-f*b
  if f>0:
   # flatten the malar plane, round mandible
   yy-=f*q*q*(32+12*ga((z-1625)/45))
   yy+=ga((z-1645)/9)*ga((x-32)/19)*10
   yy-=ga((z-1659)/7)*ga((x-29)/22)*6
   yy-=ga((z-1626)/13)*ga((x-43)/14)*5
   yy+=ga((z-1601)/22)*ga((x-47)/14)*4
   yy-=ga((z-1582)/24)*ga(x/26)*4
   yy+=ga((x-19-(1604-z)*.27)/3)*ga((z-1593)/18)*1.8
   # bridge, alae, nostril rim
   m=np.interp(z,[1596,1600,1603,1606,1610,1614,1622,1633,1646,1656,1671],[0,5,14,22,25,23,18,14,10,6,0])
   width=8.4+2.6*ga((z-1610)/8)
   yy-=m*ga(x/width)+9*ga((z-1607)/5)*ga((x-12)/5)-3*ga((z-1604)/2)*ga((x-9)/3)
   # philtrum and lip junction
   yy-=ga((z-1596)/6)*ga((x-4)/2)*2
   yy-= (5*ga((z-1585)/4)+6*ga((z-1576)/4)-1.5*ga((z-1581)/1.4))*ga(x/19)
   yy+=2.6*ga((z-1569)/3.7)*ga(x/16)
   yy-=4.2*ga((z-1558)/8)*ga(x/18)
   # eyelid rim wraps the globe
   e=(x-31)/15
   if abs(e)<1.25:
    ed=max(.03,1-e*e)**.65
    dy=z-1646-1.6*e
    yy-=(5.2*ga(dy/5.8)+3.3*ga((dy-4*ed)/1.7)+2.3*ga((dy+5*ed)/2))*ga(e/.94)
    yy+=1.1*ga((dy-7*ed)/1.55)*ga(e/.93)
  pts.append([x if i<=32 else -x,yy,z])
 return A(pts)
# measured profile from menton to hairline
prof=[(1539,38,53,-34),(1543,42,67,-27),(1550,49,78,-20),(1558,54,84,-14),(1566,58,89,-10),(1570,60,91,-8),(1574,61,93,-7),(1577,62,94,-6),(1581,63,95,-5),(1584,64,96,-4),(1587,65,97,-3),(1591,66,98,-2),(1596,67,99,-1),(1600,68,100,0),(1603,69,100,0),(1605,69.5,100.5,.5),(1608,70,101,1),(1611,70.5,101.5,1.5),(1615,71,102,2),(1622,72,102,2),(1630,73,102,2),(1636,73,101,2),(1640,73,100,2),(1642,73,100,2),(1645,73,100,2),(1648,73,101,2),(1650,73,101.5,2),(1652,73,102,2),(1655,73,102,2),(1660,73,102,2),(1667,74,103,2),(1676,75,103,2),(1686,76,102,2),(1698,76,100,3),(1710,75,96,4)]
faceRows=[]
for z,a,b,y in prof:
 r=makerow(z,a,b,y)
 for p in r:
  x,yy,_=p
  t=sm((yy+88)/103)
  p[2]+=t*sm((1588-z)/48)*24
  p[1]+=t*max(1549-z,0)*3
  if yy>-4:p[2]-=sm((yy+4)/70)*sm((z-1660)/50)*56
  if yy>5:
   p[1]+=sm((yy-5)/70)*sm((z-1550)/47)*8
   if z>1660:p[2]-=sm((z-1660)/50)*sm((yy-5)/70)*53
  if z>1676:
   p[2]-=sm((z-1676)/34)*sm((abs(x)-38)/35)*26
 faceRows.append(r)
# proper underside of jaw blending into neck
aa=neck[-1];row0=A([aa[i//2] for i in range(64)])
blend=faceRows[0].copy()
for i,p in enumerate(blend):
 q=aa[i//2]
 blend[i]=mix(p,q,.48)
 blend[i,2]=p[2]-5
 blend[i,1]+=5 if p[1]<-24 else 0
chart('face',[row0,blend]+faceRows,'head',scale=1.26)
for s in [1,-1]:
 # pinna, helical fold & ear bowl
 d=norm(A([s*.82,-.57,0]))
 c=A([s*74,-6,1620])
 dial('ear',c,d,[(-10,12,25),(-5,17,32),(3,16,31),(8,14,29),(9,10,25),(4,9,23),(1,6,14)],n=16,U=norm(A([s*.57,.82,0])))
 path('ear',[c+d*4+Z*h+Y*b for h,b in [(-16,-4),(-8,3),(3,3),(10,-3),(12,-8)]],3.5,axis=d)
# swept hair, scalloped hairline 
hair=[faceRows[-1]]
for j,(z,a,b,y) in enumerate([(1719,78,99,4),(1720,82,104,6),(1729,87,107,8),(1742,89,108,13),(1751,87,103,16),(1761,79,92,22),(1769,65,77,31),(1775,46,54,44),(1776,29,34,52),(1772,16,21,58)]):
 row=[]
 for i,pt in enumerate(faceRows[-1]):
  t=atan2(pt[0]/75,(4-pt[1])/96)
  t+=j*.031*sin(t)+j*.015
  u=sin(t);f=cos(t)
  h=z+(pt[2]-1710)*max(0,1-j/8)-7*(1-j/10)
  k=(2.4*sin(13*t+j*.4)+2*sin(9*t-j*.5)+1.2*sin(23*t+j*.5))*min(1,j*.37)
  row.append([u*(a+k),y-f*(b+k),h+k*.68])
 hair.append(A(row))
chart('hair',hair,'head','t')
# gathered chignon at back
dial('hair',[0,111,1694],Y,[(-38,45,54),(-16,68,69),(11,68,66),(32,57,56),(47,31,33),(49,13,14)],n=28)
for i in range(8):
 t=i*pi/4
 pts=[]
 for j in range(14):
  j=j*9/13
  a=t+.24*j+.16*cos(j+i)
  k=43+21*sin(j*.45)+6*cos(j*1.4+t)+4*sin(t*2.5)
  pts.append([sin(a)*k,75+j*10,1695.48+k*cos(a)])
 path('lock',pts,[10,13,15,16,16,17,19,18,16,16,15,14,11,7],n=8,axis=X)
# flyaway locks
for s in [1,-1]:
 for j in range(8):
  pts=[];r=[]
  for i in range(20):
   t=i/19;i=t*(10+1.1*sin(4*j+s));yy=[-55,-29,12,26,49,66,87,98][j]
   amp=sin(i*(.91+.07*j)+.44*s+2*j)
   pts.append([s*(61+(17+4*sin(j))*sin(t*pi)+5*j/4+7*amp+7*cos(.9*i+2*j+s)-14*t*t),yy+10*sin(i*(.93+j*.048)+j)+10*t+14*t*(j==1),1709-5*j-t*[103,106,105,151,158,144,127,155][j]+8*sin(3*j+s)])
   r.append(max(3,(9+2*sin(i+.5*j))*(1-t*.88)))
  path('lock',pts,r,n=6)
# goggles, brow band
def goggles():
 strap=[]
 for a,b,h in [(84,104,-11),(91,111,-12),(93,113,-8),(93,113,8),(91,111,12),(85,105,11)]:
  strap.append([[a*sin(t),7-b*cos(t),1679+h+26*cos(t)] for t in ang(36)])
 chart('gstrap',strap,'head')
 for s in [1,-1]:
  d=norm(A([.27*s,-1,.47]));c=A([43*s,-91,1714])
  dial('rubber',c,d,[(-18,30),(-13,39),(-7,41),(0,40),(4,37),(8,36),(10,37),(18,37),(21,35)],n=32,cap='')
  dial('bronze',c,d,[(17,37),(20,39),(26,39),(28,37),(28,33),(26,32),(22,32)],n=32,cap='')
  dial('lens',c,d,[(21,33),(23,32),(25,26),(27,16),(27.6,7)],n=32,cap='t')
  # vents on outside of cups
  for k in range(3):
   dial('brass',c+d*9+X*35*s+Z*(k-1)*11+Y*9,[s,-.23,.1],[(-5,4),(0,4),(2,3)],n=8)
  loop('bronze',[s*92,-15,1685],16,17,3.4,'head',s*X,norm(Y-Z*.22),12)
  pad('band',[s*89,-36,1691],(24,23,10),'head',s*X,Y-Z*.22,n=8)
 path('bronze',[(-17,-116,1722),(-8,-119,1726),(0,-119,1728),(8,-119,1726),(17,-116,1722)],5,n=8)
 loop('bronze',[0,121,1654],16,15,3.5,'head',Y,n=12)
goggles()
# contoured cup beneath chin & dual harness
def mask():
 c=A([0,-82,1505]);d=norm(A([0,-1,.06]))
 dial('mask',c,d,[(-25,56,23),(-17,65,31),(-9,63,34),(4,58,34),(18,49,32),(28,37,29),(34,24,24)],n=24,p=.81)
 loop('edge',c-d*9,62,34,4.2,'head',d,n=24,p=.83)
 for s in [-1,1]:
  d1=norm(d+s*X*.97);c1=c+X*s*46+d*16
  dial('edge',c1,d1,[(-7,16),(-3,18),(3,18),(6,16),(6,13),(2,13)],n=16,cap='t')
  dial('filter',c1,d1,[(3,13),(4,11)],n=16,cap='t')
  path('edge',[[s*x,y,z] for x,y,z in [(57,-76,1524),(57,-66,1541),(59,-47,1559),(65,-29,1583),(69,-16,1598)]],[(5,3.3)]*5,n=6,axis=X,p=.42)
  path('mask',[[s*x,y,z] for x,y,z in [(54,-62,1511),(54,-35,1510),(55,-5,1510),(51,27,1513),(36,55,1517),(0,67,1519)]],[(7,4)]*6,w=lambda p:wmix('head','neck',sm((p[1]+64)/56)),n=8,axis=X,p=.41,cap='')
 dial('edge',c,d,[(29,23),(34,25),(41,24),(43,22),(43,18),(39,17)],n=24,cap='')
 dial('filter',c,d,[(39,19),(41,16),(42,8)],n=24,cap='t')
mask()
# Filter retainer and guard ribs
for z in [-10,0,10]:
 x=sqrt(18**2-z*z)
 path('edge',[[-x,-124,1506+z],[0,-127,1506+z],[x,-124,1506+z]],3.05,n=6,cap='')
report()
