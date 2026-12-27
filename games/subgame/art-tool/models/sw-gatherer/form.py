"""Rope-gatherer. All dimensions in metres. -Y forward. Shared loops at branches."""
import numpy as np
from math import pi,sin,cos,sqrt,radians
from collections import defaultdict, Counter
def v(*x):return np.array(x,float)
X,Y,Z=np.eye(3);O=X*0;I=np.eye(3);tau=2*pi
def length(a):return np.linalg.norm(a)
def unit(a):return a/max(length(a),1e-10)
def norm(a):return a/np.maximum(1e-9,np.linalg.norm(a,axis=-1,keepdims=True))
def mix(a,b,t):return a*(1-t)+t*b
def rot(d,a):
 x,y,z=unit(d);s,c=sin(radians(a)),cos(radians(a))
 return I*c+(1-c)*np.outer(unit(d),unit(d))+s*np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
def perp(p,d):return unit(p-np.dot(p,d)*d)
def basis(d,h):
 d=unit(d);h=perp(h,d);return np.stack([d,h,np.cross(d,h)],axis=1)
def turn(a,b):
 c=np.cross(a,b);return rot(c,np.degrees(np.arctan2(length(c),a@b)))
def W(a,b,t):return {a:1-t,b:t}
sides={'R':-1,'L':1}
bones={}; hands={}; arms={}
def bone(n,parent,a,b):bones[n]=(parent,a,b)
bone('root',None,O,-.24*Y)
bone('drum','root',.17*Z,1.45*Z)
bone('spine','root',1.46*Z,v(0,.06,2.13))
bone('chest','spine',v(0,.06,2.13),v(0,-.2,2.86))
bone('coils','chest',v(0,-.2,2.86),v(-.08,-.39,3.62))
eye=v(-.105,-1.342,2.856)
bone('eye','coils',eye,eye-.21*Y)
bone('ends','chest',v(0,-.17,2.82),v(0,.49,2.91))
for k,s in sides.items():
 A=v(1.005*s,-.085,2.787)
 U=unit(v(.625*s,-.095,-.78));F=unit(v(.28*s,-.55,-.8))
 E=A+1.29*U;B=E+1.27*F
 P=perp(v(-s,0,-.5),U);C=perp(-Y,U)
 P=np.cross(U,C)*s
 D=unit(v(.16*s,-.41,-.9));T=perp(v(-s*.74,-.72,.11),D);H=np.cross(D,T)*s
 arms[k]=A,E,B,U,F,P,C;hands[k]=D,H,T
 bone('shoulder'+k,'chest',v(s*.18,0,2.71),A)
 bone('arm'+k,'shoulder'+k,A,E)
 bone('wind'+k,'arm'+k,A,E)
 bone('fore'+k,'arm'+k,E,B)
 bone('hand'+k,'fore'+k,B,B+.42*D)
 bone('fingers'+k,'hand'+k,B+.42*D,B+.6*D+.075*H)
 bone('fingers2'+k,'fingers'+k,B+.6*D+.075*H,B+.68*D+.27*H)
 bone('thumb'+k,'hand'+k,B+.18*D+.184*T,B+.4*D+.28*T+.25*H)
 G=B+.38*D+.259*H
 bone('grip'+k,'hand'+k,G,G+.146*T)
anchor=v(0,0,6)
guide1=v(1.12,-.99,3.39);guide2=v(.91,-.207,3.774)
for j,(a,b) in enumerate(zip([bones['gripL'][1],guide1,guide2],[guide1,guide2,anchor])):
 bone('bundle'+str(j+1),['handL','bundle1','bundle2'][j],a,b)

class Skin:
 def __init__(m):
  m.p=[];m.w=[];m.f=[];m.uv=[];m.names=[];m.coord=[];m.parts=[]
 def add(m,p,w):
  if type(w)==str:w={w:1}
  w={n:q for n,q in w.items() if q>1e-6}
  assert abs(sum(w.values())-1)<1e-5 and len(w)<=4
  m.p.append(p);m.w.append(w);return len(m.p)-1
 def chart(m,name,box,part=None):
  m.name=name;m.box=box;m.part=part or name
 def face(m,f,uv):
  f=list(f);uv=np.array(uv)
  if len(f)==4:
   a,b,c,d=[m.p[j] for j in f]
   for inds in ([(0,1,2),(2,3,0)] if length(a-c)<length(b-d) else [(1,2,3),(3,0,1)]):
    m.face([f[i] for i in inds],uv[list(inds)])
   return
  m.f.append(f);m.names.append(m.name);m.parts.append(m.part);m.coord.append(uv)
  if m.name=='register':
   uv=uv.copy()
   uv[:,1]=np.where(uv[:,1]<.38,uv[:,1]*.745,.495+.505*(uv[:,1]-.438)/.562)
  x,y,r,b=m.box;m.uv.append(((uv[:,::-1] if m.name in ("eye","crown") else uv)*v(r-x,b-y)+v(x,y))/1024)
 def strip(m,a,b,lo,hi,skip=(),start=0):
  n=len(a)
  for i in range(n):
   j=(i+start)%n;l=(j+1)%n
   if j not in skip:m.face((a[j],a[l],b[l],b[j]),[(i/n,lo),((i+1)/n,lo),((i+1)/n,hi),(i/n,hi)])
 def cap(m,a,end=1,depth=.06,start=0,lift=O):
  n=len(a);p=m.add(np.mean([m.p[i] for i in a],axis=0)+lift,m.w[a[0]])
  for i in range(n):
   m.face((a[(i+start)%n],a[(i+1+start)%n],p),[(i/n,end-depth),((i+1)/n,end-depth),((i+.5)/n,end)])
 def finish(m):
  m.p=np.array(m.p);m.f=np.array(m.f);m.uv=np.array(m.uv);m.coord=np.array(m.coord);m.names=np.array(m.names);m.parts=np.array(m.parts)
  # Orient each continuous component, including the intentionally open bearing.
  e=defaultdict(list)
  for j,f in enumerate(m.f):
   for a,b in zip(f,np.roll(f,1)):e[tuple(sorted((a,b)))].append((j,a<b))
  assert max(map(len,e.values()))==2
  adj=defaultdict(list)
  for E0 in e.values():
   if len(E0)==2:
    (a,s),(b,t)=E0;adj[a].append((b,s==t));adj[b].append((a,s==t))
  flip={};m.shells=[]
  for j in range(len(m.f)):
   if j in flip:continue
   F=[j];flip[j]=False
   for a in F:
    for b,change in adj[a]:
     if b not in flip:flip[b]=flip[a]^change;F.append(b)
     else:assert flip[b]==flip[a]^change
   a,b,c=m.p[m.f[F]].transpose(1,0,2);fn=np.cross(b-a,c-a)
   order=np.where([flip[i] for i in F],-1,1)
   if ((fn*(a-a.mean(0))).sum(1)*order).sum()<0:order*=-1
   for attr in [m.f,m.uv,m.coord]:attr[np.array(F)[order<0]]=attr[np.array(F)[order<0],::-1]
   m.shells.append(len(F))
  # angle-weighted continuous normals
  a,b,c=m.p[m.f].transpose(1,0,2);m.fn=norm(np.cross(b-a,c-a))
  m.n=np.zeros_like(m.p)
  for j in range(3):
   l,m0,r=m.p[m.f[:,[j-1,j,(j+1)%3]]].transpose(1,0,2)
   np.add.at(m.n,m.f[:,j],m.fn*np.arccos(np.clip((norm(l-m0)*norm(r-m0)).sum(1),-1,1))[:,None])
  m.n=norm(m.n);m.wt=np.array([[w.get(n,0) for n in bones] for w in m.w])
  assert len(m.p)==len(set(m.f.flat))
  return m

def spindle(m):
 m.chart('winch',(5,693,765,921))
 # stone, turned lower bead, bed of cable, upper lip, deep bearing
 profile=[(1.065,0,0),(1.112,.045,.025),(1.105,.153,.08),(1.039,.216,.115),(.927,.216,.145),(.952,.246,.162),(1.077,.265,.192),(1.101,.327,.23),(1.085,.416,.278),(.954,.452,.315),(.976,.755,.467),(.936,1.250,.711),(1.093,1.285,.754),(1.1,1.426,.822),(1.065,1.49,.86),(.734,1.49,.97),(.718,1.39,1)]
 for i,(r,z,h) in enumerate(profile):
  a=[]
  for j in range(20):
   t=j*tau/20
   d=r+(.023*sin(4*t+1)+.011*sin(8*t) if i<4 else .008*cos(4*t))
   a.append(m.add(v(sin(t)*d,-cos(t)*d,z+(.012*sin(8*t) if i in (2,3) else 0)),'drum'))
  if i:m.strip(prev,a,ph,h,start=10)
  prev=a;ph=h

def mantle(m):
 m.chart('mantle',(5,5,625,341))
 # low pinched skirt, weight over belly, top folds rolling forward
 T=[]
 for i,(z,w,d,y,x,h) in enumerate([
 (1.397,.678,.678,0,0,0),(1.54,.686,.68,0,0,.048),(1.562,.974,.888,.014,0,.10),
 (1.619,1.079,.922,.017,.012,.138),(1.775,.962,.814,.025,.034,.19),
 (1.971,.821,.697,.042,.05,.258),(2.137,.816,.732,.018,.06,.315),
 (2.29,.944,.831,-.035,.066,.37),(2.48,1.05,.92,-.08,.046,.435),
 (2.69,1.145,.98,-.129,.012,.50),(2.9,1.17,1.018,-.163,-.014,.571),
 (3.112,1.16,.992,-.19,-.014,.64),(3.203,1.047,.934,-.234,-.016,.69),
 (3.309,1.068,.897,-.241,-.033,.748),(3.424,.962,.822,-.254,-.033,.802),
 (3.505,.794,.696,-.25,-.083,.86),(3.602,.606,.514,-.254,-.106,.91),
 (3.65,.366,.331,-.278,-.091,.955),(3.665,.191,.157,-.3,-.06,.979)]):
  a=[]
  for j in range(24):
   t=tau*j/24;l=sin(t);f=cos(t)
   u=abs(l);q=max(f,0)
   delta=(.057*sin(7*t+z*1.4)+.043*sin(11*t-z)+.026*cos(3*t+z*5)) if 2<=i<=8 else 0
   az=[0,0,1,1,.72,.47,.3,.2,.44,.52,.7,.9,.94,.9,.73,.53,.36,.24,.09][i]
   dz=az*(.066*sin(t*5-z*2)+.058*sin(t*3+z*5)-.076*sin(t))
   if i in (2,3):dz=max(-.035,dz)
   if 8<=i<=14:dz-=(.088+.079*sin((i-8)*.56))*q**3
   if i>=10:
    dz+=az*(.054*cos(t*4+i)+.021*sin(t*9+i))
    delta=.042*sin(t*5+i*.7)+.022*cos(t*8-i*.3)
   p=v(x+(w+delta)*l,y-(d+delta)*f,z+dz)
   if i<=1:wt='spine'
   else:
    r=np.clip((z-1.81)/.69,0,1)
    co=np.clip((z-2.79+.24*q)/.53,0,1)
    sh=np.clip((u-.53)*2,0,1)*np.clip((z-2.08)/.55,0,1)*np.clip((3.43-z)/.41,0,1)*.62
    wt={'spine':(1-r)*(1-sh),'chest':r*(1-co)*(1-sh),'coils':co*(1-sh),'shoulder'+('L' if l>0 else 'R'):sh}
   if 7<i<11 and j in [5,6,7,17,18,19]:a.append(None)
   else:a.append(m.add(p,wt))
  if i:m.strip(T[-1],a,ph,h,[4,5,6,7,16,17,18,19] if 7<i<=11 else [],12)
  T.append(a);ph=h
 m.cap(a,1,.021,12,.016*Z);return T

def limb(m,T,k,s):
 A,E,B,U,F,P,C=arms[k];D,H,R=hands[k]
 idx=lambda j: (s*(6-j))%24
 a=[T[7][idx(j)] for j in range(0,3)]+[T[h][idx(2)] for h in (8,9,10)]+[T[11][idx(j)] for j in range(2,-3,-1)]+[T[h][idx(-2)] for h in (10,9,8)]+[T[7][idx(j)] for j in (-2,-1)]
 m.chart('winding',(5 if s<0 else 320,351,310 if s<0 else 625,683),'arm'+k)
 ph=0; opening=np.array([m.p[i] for i in a])
 # spool and swollen cuff. extra room inside elbow
 for i,(d,r) in enumerate([(.126,.502),(.288,.511),(.421,.48),(.54,.417),(.614,.362),(.7,.432),(.97,.41),(1.097,.38),(1.224,.343),(1.29,.335),(1.378,.352),(1.47,.38),(1.61,.421),(1.72,.456),(1.835,.412),(1.964,.462),(2.177,.392),(2.281,.424),(2.366,.399),(2.436,.343),(2.488,.36),(2.542,.222)]):
  prev=a;a=[]
  h=d/2.542
  a0=A+U*d if d<1.29 else E+F*(d-1.29)
  q=np.clip((d-1.09)/.42,0,1)
  axis=unit(mix(U,F,q))
  P1=turn(U,axis)@P;C1=turn(U,axis)@C
  zeta=np.clip((d-2.21)/.34,0,1)
  for j in range(16):
   t=tau*j/16;u=cos(t);l=sin(t)
   t2=t+(.19*sin(3*d+t)-.047)*sin(pi*h)
   off=(.04*sin(t*3+d*6)+.018*cos(t*5-d*4)+.013*sin(d*12+t))*min(1,(2.56-d)*4)
   drift=(.052*sin(t+4*d)+.035*sin(2*t-d*3))*min(1,(2.56-d)*5)*min(1,abs(d-1.29)*3)
   p=a0+(r+off)*(cos(t2)*P1+sin(t2)*C1)+drift*axis
   if i<4:
    p=mix(p,opening[j]+v(.12*s,0,-.032)*(1+i*.6),(.56,.33,.14,0)[i]*(.8+.2*u))
   if zeta>0:p=mix(p,a0+r*(.87*u*H+1.05*l*R),zeta*.84)
   if d<.84:
    b=np.clip((d-.445)/.32,0,1);sh=np.clip((.55-d+.072*u)/.54,0,.86)
    wt={'shoulder'+k:sh,'arm'+k:(1-sh)*(1-b),'wind'+k:b*(1-sh)}
   elif d<1.8:
    b=np.clip(.5+(d-1.29)/.435,0,1)
    wt=W('wind'+k,'fore'+k,b)
   else: wt=W('fore'+k,'hand'+k,np.clip((d-2.442)/.226,0,1))
   a.append(m.add(p,wt))
  m.strip(prev,a,ph,h,start=15);ph=h
  if i==0: collar=a
 palm(m,k,s,a)
 return [opening,collar]

def palm(m,k,s,a):
 B=arms[k][2];D,H,T=hands[k]
 m.chart('palm',(635 if s<0 else 830,5,820 if s<0 else 1019,170),'palm'+k)
 rings=[a];ph=0
 for i,(d,w,b,h) in enumerate([(.046,.215,.158,.12),(.147,.265,.17,.33),(.235,.304,.169,.52),(.329,.33,.155,.73),(.422,.32,.122,1)]):
  a=[]
  for j in range(16):
   t=j*tau/16;u=cos(t);l=sin(t)
   if i==4:
    x=[0,.15,.293,.33,.344,.33,.293,.15,0,-.15,-.293,-.33,-.344,-.33,-.293,-.15][j]
    y=[.102,.101,.089,.062,0,-.064,-.089,-.116,-.124,-.119,-.082,-.062,0,.061,.088,.101][j]
   else:
    x=w*np.sign(l)*abs(l)**(.82);y=b*np.sign(u)*abs(u)**.78
   z=d-(.047*l*l-.016*l)*h
   p=B+z*D+T*x+H*(y+.016*l*h+.017*h)
   wt=W('hand'+k,'fingers'+k,.31) if i==4 else W('fore'+k,'hand'+k,.75 if i==0 else 1)
   if i in (1,2,3) and j in (2,3,4):wt=W('hand'+k,'thumb'+k,[.25,.55,.42][i-1])
   if i==2 and j==3:a.append(None)
   else:a.append(m.add(p,wt))
  m.strip(rings[-1],a,ph,h,[2,3] if i in (2,3) else [],12)
  rings.append(a);ph=h
 # four finger tubes, bridged webbing
 bridge=[a[12],*[m.add(B+T*x+D*(.41-.26*x*x)+H*(.01+.09*x),W('hand'+k,'fingers'+k,.47)) for x in (-.149,0,.149)],a[4]]
 for g in range(5):
  if g==4:
   idx=[rings[2][2],rings[2][3],rings[2][4],rings[3][4],rings[4][4],rings[4][3],rings[4][2],rings[3][2]]
  else:
   j=g-2
   idx=[a[j],a[j+1],bridge[g+1],a[7-j],a[8-j],bridge[g]]
  x0=635+79*g;y0=180+(s>0)*126
  m.chart('thumb' if g==4 else 'finger',(x0,y0,x0+68,y0+116),k+'digit'+str(g))
  ph=0
  if g<4:
   size=[.84,1,1.075,.987][g];x=(g-1.5)*.151
   for i,(d,l,r,ang,h) in enumerate([(.064,.018,.083,18,.155),(.163,.067,.081,36,.365),(.212,.108,.075,52,.481),(.264,.264,.068,96,.835),(.234,.333,.061,119,.928)]):
    p=B+D*(.433-.36*x*x+.101*x+d*size)+T*(x*(1+(.04 if k=="L" else .13)*h)+.012*h)+H*(.016+l*size+.075*x)
    n=H*cos(radians(ang))-D*sin(radians(ang))
    prev=idx;idx=[]
    for j in range(6):
     t=tau*(j-.5)/6
     w=W('fingers'+k,'fingers2'+k,[0,.15,.56,1,1][i])
     idx.append(m.add(p+r*(1 if g else .89)*(cos(t)*n*1.32+sin(t)*T*(.857+.17*h)),w))
    m.strip(prev,idx,ph,h,start=5);ph=h
   m.cap(idx,1,.072,5,.029*(H-.4*D))
  else:
   for i,(d,t,l,r,h) in enumerate([(.224,.307,.136,.10,.18),(.192,.366,.239,.094,.372),(.234,.404,.392,.091,.531),(.354,.373,.468,.093,.713),(.471,.293,.451,.083,.88),(.518,.248,.433,.062,.951)]):
    p=B+D*d+T*t+H*l
    axis=unit(D*[.08,.5,.76,.81,.69,.655][i]+T*[.72,.49,0,-.46,-.65,-.79][i]+H*[.69,.7,.62,.48,.2,-.1][i])
    if i==0:n=perp(-D,axis);b0=perp(perp(T-H,axis),n)
    else:n,b0=turn(old,axis)@n,turn(old,axis)@b0
    old=axis
    # radial index zero points to web at wrist and palm
    prev=idx;idx=[]
    for j in range(8):
     a1=(j-1)*tau/8
     idx.append(m.add(p+r*(n*cos(a1)+b0*sin(a1)),W('hand'+k,'thumb'+k,min(1,.78+i*.2))))
    m.strip(prev,idx,ph,h,start=7);ph=h
   m.cap(idx,1,.049,7,.021*axis)

def cable(m,points,radii,weights,n,closed=False,stretch=False,guide=None):
 pts=np.array(points);l=len(pts)
 tangent=norm(np.roll(pts,-1,axis=0)-np.roll(pts,1,axis=0))
 if not closed:
  tangent[0]=unit(pts[1]-pts[0]);tangent[-1]=unit(pts[-1]-pts[-2])
 a=perp(I[np.abs(tangent[0]).argmin()],tangent[0])
 dirs=[a]
 for i in range(1,l):dirs.append(turn(tangent[i-1],tangent[i])@dirs[-1])
 total=0.
 if closed:
  q=turn(tangent[-1],tangent[0])@dirs[-1]
  total=np.degrees(np.arctan2(tangent[0]@np.cross(q,a),q@a))
 steps=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
 steps=steps/(steps[-1]+(length(pts[-1]-pts[0]) if closed else 0))
 if not closed:steps=.04+steps*.92
 rings=[]
 for i,p in enumerate(pts):
  q=rot(tangent[i],total*i/l)@dirs[i]
  if guide is not None:q=perp(guide,tangent[i])
  r=radii[i];a=[]
  for j in range(n):
   t=tau*j/n
   a.append(m.add(p+r*(cos(t)*q+sin(t)*np.cross(tangent[i],q)),weights[i]))
  if i:m.strip(rings[-1],a,steps[i-1],steps[i])
  rings.append(a)
 if closed:m.strip(a,rings[0],steps[-1],1)
 else:
  m.cap(a,1,.04)
  m.cap(rings[0],0,-.04)

def insignia(m):
 m.chart('eye',(5,931,516,1019))
 P=[];r=[]
 for j in range(50):
  t=tau*j/50
  a=.213+.083*cos(5*t+.57)
  P.append(eye+rot(Z,-5)@rot(Y,-14)@v(a*cos(t*2),.08*sin(5*t+.57),.914*a*sin(t*2)))
  r.append(.061+.002*sin(3*t))
 cable(m,P,r,['eye']*50,6,True)
 # rope carried in a high arc across the crown
 m.chart('crown',(526,931,1019,1019))
 path=[(-.855,-.713,3.06),(-.755,-.97,3.105),(-.57,-1.136,3.13),(-.34,-1.196,3.19),(-.106,-1.23,3.303),(.168,-1.193,3.361),(.382,-1.04,3.454),(.54,-.765,3.54),(.652,-.464,3.615),(.63,-.14,3.622),(.524,.193,3.578),(.29,.393,3.54),(.02,.5,3.489),(-.31,.525,3.45),(-.572,.438,3.40),(-.796,.29,3.31),(-.964,.063,3.236),(-1.033,-.196,3.158),(-.97,-.489,3.092)]
 cable(m,path,[.083+.008*sin(i*2) for i in range(len(path))],['coils']*len(path),6,True)
def leases(m):
 for j,t in enumerate((-.89,-.435,.017,.471,.933)):
  x0=635;y0=432+51*j
  m.chart('register',(x0,y0,x0+119,y0+40),'pin'+str(j))
  # rearward end of a turned sorting pin and the tag cord, a single bent strip
  a0=v(sin(t),cos(t),0);u=v(cos(t),-sin(t),0)
  p=a0*[.926,.882,.87,.873,.93][j]+v(.02,-.119,2.827+.12*cos(t*2+.62))
  prev=None
  for i,(dist,z,r,h) in enumerate([(0,0,.084,0),(.235,.073,.069,.207),(.286,.084,.087,.286),(.327,.088,.077,.337)]):
   g=p+dist*a0+Z*z
   a=[m.add(g+r*(cos(l*tau/5)*u+sin(l*tau/5)*unit(Z-.31*a0)),'chest') for l in range(5)]
   if i:m.strip(prev,a,ph,h)
   prev=a;ph=h
  m.cap(a,.36,.023)
  g=p+.18*a0-.046*Z;rz=rot(a0,[11,-6,5,-8,9][j]);u=rz@u
  for i,(d,w,b,h) in enumerate([(-.004,.014,.014,.438),(.136,.017,.016,.565),(.151,.091,.014,.59),(.39+.064*sin(j*4),.102,.014,.965)]):
   a=[m.add(g-d*(rz@Z)+u*w*l+a0*(r*b+d*.14),'chest') for l,r in [(-1,-1),(1,-1),(1,1),(-1,1)]]
   if i:m.strip(prev,a,ph,h)
   prev=a;ph=h
  m.cap(a,1,.035)

def tails(m,bind):
 for i,(k,d,theta,direction) in enumerate([('R',.85,195,1),('R',1.83,144,-1),('R',2.31,208,1),('L',.746,191,-1),('L',1.68,191,1),('L',2.22,235,1)]):
  x0=764+(i%4)*66;y0=432+(i//4)*131
  m.chart('tail',(x0,y0,x0+56,y0+120),'tail'+str(i))
  a,e,b,u,f,P,C=arms[k]
  w='wind'+k if d<1.29 else 'fore'+k
  D=bind.t[w][1]@(u if d<1.29 else f)
  o=bind.point(w,a+u*d if d<1.29 else e+f*(d-1.29))
  t=radians(theta)
  l=bind.t[w][1]@(I if d<1.29 else turn(u,f))@(P*cos(t)+C*sin(t))
  h=np.cross(l,D)*direction
  path=[o+l*radius+h*side+Z*drop+D*adv for radius,side,drop,adv in [(.432,-.04,0,0),(.52,.06,.04,.02),(.613,.155,.01,.05),(.656,.224,-.087,.117),(.648,.261,-.21,.175),(.694,.319,-.314,.178)]]
  cable(m,path,[.046,.048,.041,.042,.031,.017],[w]*6,5)
 for j,s in enumerate((-1,1)):
  x0=764+(j+2)*66;y0=563
  m.chart('tail',(x0,y0,x0+56,y0+120),'wisp'+str(j))
  p=[v(s*x,y*(1 if j else -1),z) for x,y,z in [(.42,.46 if j else .47,3.6),(.694,.697 if j else .554,3.706),(.918,.72 if j else .58,3.612),(1.106,.474,3.546),(1.31,.53,3.409),(1.446,.475,3.241)]]
  cable(m,p,[.047,.05,.046,.04,.032,.014],[W('coils','ends',q) for q in [0,.12,.36,.54,.66,.83]],5)

def build_body(rest):
 m=Skin();spindle(m);T=mantle(m)
 for k,s in sides.items():limb(m,T,k,s)
 from control import deform
 m.wt=np.array([[w.get(n,0) for n in bones] for w in m.w])
 m.p=list(deform(m,rest.matrix()))
 from adjust import fix,fit
 fix(m);insignia(m);leases(m);tails(m,rest)
 m=fit(m.finish())
 # Smooth the skin across shoulder girdle and armpit, through neighbouring edges only.
 adj=[set() for q in m.p]
 for f in m.f:
  for i in f:adj[i].update(f)
 for it in range(4):
  Q=m.wt.copy()
  for i in np.unique(m.f[np.isin(m.parts,['armL','armR','mantle'])]):
   x,y,z=m.p[i]
   if abs(x)<.56 or z<1.91 or z>3.24 or abs(x)>1.69:continue
   row=.42*m.wt[i]+.58*m.wt[list(adj[i])].mean(0)
   row[np.argsort(row)[:-4]]=0
   Q[i]=row/row.sum()
  m.wt=Q
 for k in sides:
  for it in range(4):
   Q=m.wt.copy()
   for i in np.unique(m.f[m.parts=='arm'+k]):
    if m.wt[i,list(bones).index('wind'+k)]+m.wt[i,list(bones).index('fore'+k)]>.998:
     row=m.wt[list(adj[i])].mean(0)
     Q[i]=row
   m.wt=Q
 # On the inside of the bent elbow, let the underlying arm carry the crease.
 ix=np.unique(m.f[m.parts=='armL'])
 E=rest.t['foreL'][0];U=rest.t['armL'][1]@arms['L'][3];V=rest.t['foreL'][1]@arms['L'][4]
 bend=unit(V-U)
 for j in ix:
  p=m.p[j]-E
  t=np.clip((.57-length(p))/.32,0,1)*np.clip((unit(p)@bend-.34)/.41,0,1)
  if not t:continue
  shift=m.wt[j,list(bones).index('windL')]*t
  m.wt[j,list(bones).index('windL')]-=shift
  m.wt[j,list(bones).index('armL')]+=shift
 # Bound the small weight diffusion tails.
 for row in m.wt:
  row[np.argsort(row)[:-4]]=0;row/=row.sum()
 return m

def build_bundle(rest):
 m=Skin()
 g=rest.t['gripL'][0]
 t=rest.t['handL'][1]@hands['L'][2]
 pts=[g-.364*t,g-.206*t,g-.055*t,g+.103*t,g+.225*t-.039*Y,g+.327*t-.061*Y,v(1.041,-1.714,2.952),v(1.06,-1.264,3.223),guide1,v(1.107,-.75,3.544),v(1.021,-.478,3.686),guide2,v(.797,-.137,3.947),v(.643,-.08,4.282),v(.505,-.054,4.632),v(.342,-.025,5.06),v(.173,-.01,5.514),anchor]
 w=['handL']*6+[W('handL','bundle1',.16),W('bundle1','bundle2',.18),W('bundle1','bundle2',.55),W('bundle1','bundle2',.88),W('bundle2','bundle3',.21),W('bundle2','bundle3',.55),W('bundle2','bundle3',.86)]+['bundle3']*5
 m.chart('tow',(775,693,1019,921))
 cable(m,pts,[.08,.083,.083,.085,.084,.085,.09,.097,.104,.102,.105,.109,.103,.107,.111,.107,.102,.104],w,14)
 for p in m.p[-16:-2]:p[2]=6.0
 # Split the long band and run both halves along the grain of the sheet
 cut=m.coord[14*8][0,1]
 for i,u in enumerate(m.coord):
  n=1 if u[:,1].mean()>cut else 0
  m.uv[i]=np.stack((775+244*(u[:,1]-cut*n)/(1-cut if n else cut),693+119*n+109*u[:,0]),axis=1)/1024
 return m.finish()
