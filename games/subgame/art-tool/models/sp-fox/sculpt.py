"""Ring and patch control cage. All dimensions here in millimetres."""
from math import *
from collections import Counter,defaultdict
import numpy as np
V=[]; W=[]; F=[]; T=[]; A=[]; tags=[]
chart={}; team=['scarf','puff']
def unit(v):return np.array(v)/np.linalg.norm(v)
def clamp(x):return max(0,min(1,x))
def smooth(x):
 t=clamp(x)
 return t*t*(3-2*t)
def mix(a,b,t):
 def ws(a):return {a:1} if isinstance(a,str) else a
 a,b=ws(a),ws(b)
 return {k:a.get(k,0)*(1-t)+b.get(k,0)*t for k in sorted(a.keys()|b.keys())}
def vert(pt,w):
 V.append(np.array(pt,dtype=float))
 if type(w)==str:w={w:1}
 w=dict(sorted([(k,v) for k,v in w.items() if v>1e-5],key=lambda p:(-p[1],p[0]))[:4])
 W.append({k:v/sum(w.values()) for k,v in w.items()})
 return len(V)-1
def face(key,ids,uv):
 def tri(a,b,c):
  F.append([ids[i] for i in [a,b,c]])
  T.append([uv[i] for i in [a,b,c]])
  tags.append(key)
 if len(ids)==3:tri(0,1,2);return
 p,q,r,s=(V[i] for i in ids)
 if (p-r)@(p-r)<(q-s)@(q-s):
  tri(0,1,2);tri(0,2,3)
 else:
  tri(0,1,3);tri(1,2,3)
def join(key,r,s,v,y,start=0,limits=None,hole=False,shift=0):
 # Common ring seam or a fan ending with a pole
 n=len(r); m=len(s)
 if m==1:
  for i in range(n):
   a=(i+start)%n
   face(key,[r[a],r[(a+1)%n],s[0]],[(i/n,v),((i+1)/n,v),((i+.5)/n,y)])
  return
 if n==m:
  for i in range(n):
   a=(start+i)%n; b=(a+1)%n
   if hole and hole(a):continue
   x,u=(i/n,(i+1)/n) if limits==None else limits(i)
   face(key,[r[a],r[b],s[b],s[a]],[(x,v),(u,v),(u,y),(x,y)])
  return
 i=j=0
 while i<n or j<m:
  a=(i+start)%n; b=(j+round(start*m/n)+shift)%m
  d=(i+.5)/n-(j+.5)/m
  ids=[r[a]]; uv=[(i/n,v)]
  if d<1e-6:
   i+=1; ids.append(r[(a+1)%n]);uv.append((i/n,v))
  if d>-1e-6:
   ids.append(s[(b+1)%m]);uv.append(((j+1)/m,y));j+=1
  ids.append(s[b]);uv.append(((j-(d>-1e-6))/m,y))
  face(key,ids,uv)
def grid(key,rows,size,start=0,heights=None,skip=None):
 chart[key]=size
 if heights is None: heights=np.linspace(0,1,len(rows))
 for j,(r,s) in enumerate(zip(rows,rows[1:])):
  join(key,r,s,heights[j],heights[j+1],start,hole=(lambda a:skip(a,j)) if skip else None)
def rim(rows,a,b,c,d):
 return [rows[j][i%len(rows[j])] for i,j in ([(i,c) for i in range(a,b)]+[(b,j) for j in range(c,d)]+[(i,d) for i in range(b,a,-1)]+[(a,j) for j in range(d,c,-1)])]

# Pear torso, shared collar and shoulder openings
trunk=[]
for j,(z,rx,ry,cy,wt) in enumerate([
 (200,176,116,-1,'hips'),(239,198,151,-5,'hips'),(295,214,169,-5,mix('hips','spine',.27)),
 (349,222,181,-6,mix('hips','spine',.7)),(399,214,173,-4,mix('spine','chest',.26)),
 (420,207,165,-3,mix('spine','chest',.61)),(463,202,162,-2,'chest'),(522,204,156,0,'chest'),
 (569,177,144,1,mix('chest','neck',.18)),(572,151,132,0,mix('chest','neck',.55))]):
 ring=[]
 for i in range(24):
  a=i*pi/12; side='.L' if i<12 else '.R'
  w=wt; d=abs(6-min(i,24-i)); h=z
  if j==0:
   h+=25*abs(cos(a))**3
   w=mix(w,'leg1'+side,.51*abs(sin(a))**.5)
  if j==1:w=mix(w,'leg1'+side,.38*abs(sin(a)))
  if j==2:w=mix(w,'leg1'+side,.14*abs(sin(a)))
  if 4<=j<=9 and d<4:
   t=[.08,.35,.62,.74,.54,.23][j-4]*smooth((4-d)/2.8)
   w=mix(w,mix('shoulder'+side,'arm1'+side,.45 if j<8 else .27),t)
  extra=0
  if j in (4,5,6,7,8):
   extra=([0,13,15,11,9][j-4])*smooth((min(i,24-i)-1)/2)
   h-=[0,8,9,4,0][j-4]*max(0,-cos(a))
  ring.append(vert(((rx+extra)*sin(a),cy-(ry+extra)*cos(a),h),w))
 trunk.append(ring)
grid('coat',trunk,(430,180),12,[0,.12,.24,.37,.49,.54,.65,.79,.91,1],lambda i,j:5<=j<8 and (4<=i<8 or 16<=i<20) or 1<=j<4 and 10<=i<14)
armRings={}
crossing=[vert([0,y,z],'hips') for y,z in [(64,195),(0,187),(-64,195)]]
for sign,side in [(1,'.L'),(-1,'.R')]:
 leg=[trunk[0][:13]+crossing if sign==1 else [trunk[0][0]]+trunk[0][23:11:-1]+crossing]
 for j,(z,cx,cy,rx,ry,wa,wb,t) in enumerate([
 (176,106,-6,89,96,'leg1','leg2',.15),(146,112,-12,81,86,'leg1','leg2',.54),
 (119,114,-3,76,77,'leg2','foot',.12),(95,117,-17,84,93,'leg2','foot',.32),
 (84,120,-47,101,131,'leg2','foot',.76),(62,124,-58,111,146,'leg2','foot',.95),
 (31,125,-58,114,148,'foot','toe',0),(9,125,-57,103,138,'foot','toe',0),
 (0,124,-51,78,102,'foot','toe',0)]):
  r=[]
  for i in range(16):
   a=(i-2)*pi/8
   x=cx+rx*sin(a); y=cy-ry*cos(a)
   h=z
   if j>=3:
    x+=(-y-58)*.088
    if j>=4 and cos(a)>.35:
     h+=[0,12,19,9,0,0,0,0,0][j-4]*cos(a)
     if i in (1,3):
      y+=[0,8,13,9,4][j-4]; h-=[0,8,4,2,0][j-4]
   w=mix(wa+side,wb+side,t)
   if j>=3:w=mix(w,'toe'+side,.89*smooth((-y-67)/97))
   if j==0:w=mix(w,'hips',.21)
   r.append(vert([sign*x,y,h],w))
  leg.append(r)
 leg.append([vert([sign*124,-50,0],'foot'+side)])
 grid('leg'+side,leg,(200,193),10,[0,.085,.16,.24,.325,.44,.53,.61,.68,.77,1])
 # arms taper through bent elbow into a soft mitten with short scalloped digits
 hole=rim(trunk,4,8,5,8) if sign==1 else rim(trunk,16,20,5,8)[::-1]
 if sign<0:hole=hole[-5:]+hole[:-5]
 # index 0 begins toward inner side/front, 2 is inner, 5 behind, 9 outer, 12 front.
 arm=[hole]
 U=unit([.745,0,.667]); B=np.array([0.,1.,0.])
 for j,(x,y,z,ru,rb,a,b,t) in enumerate([
 (232,-3,493,66,76,'shoulder','arm1',.72),
 (269,-6,461,66,70,'shoulder','arm1',.94),
 (301,-11,430,65,66,'arm1','arm2',.47),
 (322,-19,399,63,62,'arm1','arm2',.91),
 (350,-30,366,55,57,'arm2','hand',.35),
 (367,-36,348,57,69,'arm2','hand',.73),
 (386,-40,326,62,79,'hand','fingers',.09),
 (402,-44,309,60,78,'hand','fingers',.39),
 (419,-48,288,56,75,'hand','fingers',.84),
 (429,-50,272,45,70,'hand','fingers',.98),
 (432,-51,264,27,60,'hand','fingers',1)]):
  r=[]
  for i in range(14):
   ang=(i-2)*pi/7
   du=-cos(ang); db=sin(ang)
   if j>=7:
    db=[-.82,-.45,0,.45,.82,.99,.92,.72,.38,0,-.38,-.72,-.92,-.99][i]
    du=[-.56,-.73,-1,-.73,-.56,0,.54,.81,.78,1,.78,.81,.54,0][i]
   pos=np.array([x,y,z])+U*(ru*du)+B*(rb*db)
   if j<=2:
    pos[0]+=[37,18,4][j]*max(0,-du)**1.3
    pos[2]-=[13,5,0][j]*max(0,-du)
   if j>=7:
    curl=[0,5,10,16][j-7]
    pos-=U*curl
    pos+=np.array([.67,0,-.74])*((1-abs(db)**2)*curl*.3-(i in (1,3,8,10))*curl*.74)
   pos[0]*=sign
   r.append(vert(pos,mix(a+side,b+side,t)))
  arm.append(r)
 arm.append([vert([sign*426,-51,234],'fingers'+side)])
 armRings[side]=arm
 grid('arm'+side,arm,(169,233),6,[0,.115,.24,.35,.45,.56,.626,.699,.76,.83,.896,.945,1],lambda i,j:5<=j<8 and i in (13,0,1))
 # thumb web, projected along the thumb joint
 th=[rim(arm,13,16,5,8)]
 center=np.mean([V[i]*[sign,1,1] for i in th[0]],0)
 axis=unit([-.43,-.65,-.66])
 first=V[th[0][0]]*[sign,1,1]-center
 tangent=unit(first-axis*(first@axis))
 other=unit(np.cross(axis,tangent))
 for j,(loc,ra,wt) in enumerate([([327,-96,316],32,.56),([328,-122,292],31,.86),([335,-133,272],23,1)]):
  r=[]
  for i in range(12):
   a=i*pi/6
   p=loc+ra*(tangent*cos(a)+other*sin(a))
   r.append(vert(p*[sign,1,1],mix('hand'+side,'thumb'+side,wt)))
  th.append(r)
 th.append([vert([sign*341,-136,263],'thumb'+side)])
 grid('thumb'+side,th,(81,55),6)
# plume. Cross-sections follow parallel transport, rolled tip
rows=[rim(trunk,10,14,1,4)]
path=np.array([[0,155,317],[-16,221,293],[-56,280,266],[-116,336,245],[-190,386,245],[-261,420,262],[-325,446,295],[-381,462,345],[-425,468,410],[-464,472,482],[-484,467,551],[-492,457,619],[-498,446,678],[-508,433,735],[-526,423,783],[-556,415,819],[-596,407,834],[-643,402,835]],float)
for j in range(1,len(path)):
 path[j]+=[19*smooth(j/10),140*smooth(j/8),24*smooth(j/6)*smooth((17-j)/10)-77*exp(-((j-2.65)/2.05)**2)]
u=unit([1,-.15,0])
for j in range(1,len(path)-1):
 axis=unit(path[j+1]-path[j-1])
 u=unit(u-axis*(axis@u)); v=np.cross(axis,u)
 ra=[0,64,69,88,126,155,177,192,203,208,211,206,188,164,131,91,49][j]
 r=[]
 for i in range(14):
  a=pi*(i-2)/7+pi/2
  pt=path[j]+ra*(cos(a)*u+sin(a)*v*.87)
  w=mix('hips','tail1',smooth(j/4.5))
  if j>2:w=mix(w,'tail2',smooth((j-2.7)/4.6))
  if j>7:w=mix(w,'tail3',.37*smooth((j-7)/7))
  w=mix(w,"hips",(.276+.16*exp(-((j-4)/2.9)**2))*smooth(j/4))
  r.append(vert(pt,w))
 rows.append(r)
rows.append([vert(path[-1],mix(mix('tail2','tail3',.37),'hips',.276))])
grid('brush',rows,(371,365),5)
# A single scarf band joins the two neck boundaries
collar=[trunk[-1]]
for j,(z,rx,ry,tw) in enumerate([(586,173,155,.33),(598,198,178,.37),(619,220,199,.40),(640,218,195,.48),(657,231,209,.59),(677,225,203,.69),(690,202,180,.84),(695,164,143,.96)]):
 ring=[]
 for i in range(24):
  a=i*pi/12; ripple=3*cos(a*9+j*.5)+1.8*sin(4*a-j)
  ring.append(vert([(rx+ripple)*sin(a),-(ry+ripple)*cos(a)-9,z+(sin(a+.37)*8+sin(a*2+j*.32)*3)*(.21 if j in (0,7) else .68)],mix('neck','head',tw)))
 collar.append(ring)
collar_h=[0,.141,.25,.364,.46,.535,.65,.8,1]
chart['scarf']=(420,91)
chart['keeper']=(46,86)
for j,r in enumerate(collar):
 for i in (11,12,13):
  V[r[i]][1]+=9*sin(pi*j/8)
 if j==0:continue
 # continue the green ribbon from the cape over the collar
 for start,finish,key in [(13,35,'scarf'),(11,13,'keeper')]:
  for i in range(start,finish):
   a,b=i%24,(i+1)%24
   x=(i-start)/(finish-start);u=(i+1-start)/(finish-start)
   v,h=collar_h[j-1:j+1]
   face(key,[collar[j-1][a],collar[j-1][b],r[b],r[a]],[(x,v),(u,v),(u,h),(x,h)])
# Head meridians. More loops in the expression zone. Broad sloping cheek fans.
head=[collar[-1]]
# height, width, face depth, back depth, muzzle offset, cheek upsweep
profiles=[
 (714,215,202,183,5,0),(729,274,235,218,23,4),(747,318,260,243,38,8),
 (764,356,275,260,58,13),(788,390,282,272,75,19),(808,411,286,278,82,24),
 (821,434,287,282,86,29),(837,451,289,286,92,32),(854,458,291,288,105,29),
 (875,442,294,290,103,20),(895,410,295,292,73,15),(919,396,293,291,39,10),
 (943,360,288,288,19,5),(966,344,284,283,11,0),(991,334,274,278,5,0),
 (1017,325,264,268,1,0),(1047,312,246,254,0,0),(1082,287,218,229,0,0),
 (1120,248,184,195,0,0),(1159,187,135,147,0,0),(1186,118,87,95,0,0)]
for j,(z,rx,front,back,nose,up) in enumerate(profiles,1):
 r=[]
 for i in range(40):
  k=min(i,40-i);s=1 if i<=20 else -1;side='.L' if s>0 else '.R'
  ang=np.deg2rad([0,5,10,15,20,25.5,31,37,44,53,63,73,82,90,100,111,123,137,151,165,180][k])
  h=z+up*sin(ang)**5
  x=rx*sin(ang)
  if k<=12 and j<=19:
   fixed=[0,28,55,83,111,141,172,202,231,264,297,323,340][k]
   t=smooth((j-.6)/3)*smooth((18.6-j)/4)
   x=x*(1-t)+t*(fixed+(rx-350)*smooth((k-8)/5))
  snout=exp(-((x/(137 if j<=8 else 102))**2))
  y=-(front if k<13 else back)*cos(ang)-nose*snout
  if k<=12:
   y+=max(0,rx-350)*.4*sin(ang)**4*cos(ang)
   if j in (8,9,10,11) and k<3:
    y-=[4,17,23,3][j-8]*[1,.84,0][k]
   if j in (9,10,11,12,13,14):
    y-=exp(-((x-148)/79)**2)*[0,6,15,22,15,6][j-9]
   if j in (4,5,6,7,8,9):
    h+=[0,1,4,10,20,19,13,6,2,0,0,0,0][k]*[.24,.58,1,1,.74,.42][j-4]* (1.14 if s>0 else .87)
    if j in (6,7) and k==0:h+=4
    if j==6:h+=3
    if j in (6,7):h+=4*smooth((x-54)/56)
   if 10<=j<=14:
    h+=min(1,max(-.8,(x-142)/84))*10*exp(-((x-153)/119)**4)
  w='head'
  if k<=8:
   jaw=(1-smooth((k-2)/6))*[0,.24,.58,.8,.91,.97,1,0,0,0][j] if j<=9 else 0
   if j<=9:w=mix(w,'jaw',jaw)
   if 3<=j<=10:
    amt=[.1,.18,.58,.91,1,.84,.52,.21,.04][k]*[.12,.29,.64,1,1,.52,.18,.04][j-3]
    if k==0:amt=0
    w=mix(w,'mouth'+side,amt*.84)
   if 11<=j<=15 and k>0:
    amt=[0,.05,.36,.78,1,1,1,.84,.44][k]*[.02,.44,.86,.68,.2][j-11]
    w=mix(w,'lid'+side,amt)
   if 13<=j<=18 and k>0:
    amt=[0,.27,.8,.95,.98,1,1,.94,.63][k]*[.025,.22,.76,1,.74,.25][j-13]
    w=mix(w,'brow'+side,amt)
  if 9<=k<=17 and j>=15:
   wt=.28*smooth((j-15)/3)*smooth((21-j)/2)*min(1.,(k-8)/3,(18-k)/3)
   w=mix(w,'ear1'+side,wt)
  x-=56*smooth((x-161)/292)*smooth((j+.2)/3)*smooth((17-j)/6)
  y+=24*smooth((-y-117)/221)*smooth((16-j)/6)
  y-=7*smooth((j-4)/4)*smooth((12-j)/3)*smooth((65-x)/47)
  if j==9 and k<=2:h+=7*(1-k/2)
  if k>=9:
   x-=16*smooth((x-220)/115)*exp(-((z-782)/68)**2)
   y*=1.+.085*exp(-((j-8)/4)**2)
   h+=6*exp(-((j-9)/2.1)**2)*sin(ang)**4
   x+=11*exp(-((j-11.7)/.82)**2)*sin(ang)**8
   x-=6*exp(-((j-10.6)/.62)**2)*sin(ang)**8
  r.append(vert([s*x,y,h],w))
 head.append(r)
# cap the crown around the base of the pom
cap=[]
for i in range(16):
 a=i*pi/8
 cap.append(vert([-31+59*sin(a),-10-53*cos(a),1196-5*cos(a)],'head'))
head.append(cap)
hv=[0,.052,.104,.143,.18,.213,.237,.262,.288,.32,.36,.403,.452,.494,.533,.58,.63,.688,.75,.818,.893,.953,1]
chart['mask']=(623,398);chart['nape']=(338,318)
for j in range(22):
 r,s=head[j:j+2]
 if j in [0,21]:
  key='neckline' if not j else 'crown'
  chart[key]=(404,33) if not j else (203,32)
  join(key,r,s,0,1,len(r)//2)
  continue
 for i in range(40):
  if j==6 and (i<4 or i>=36):continue
  if 16<=j<19 and (10<=i<16 or 24<=i<30):continue
  key='mask' if i<13 or i>=27 else 'nape'
  if key=='mask':
   k=i if i<13 else i-40
   def tx(k):
    return .5+copysign([0,.029,.057,.085,.113,.142,.17,.198,.228,.262,.302,.352,.423,.5][abs(k)],k)
   x,x1=tx(k),tx(k+1)
  else:x,x1=(i-13)/14,(i-12)/14
  v,v1=[(hv[a]-hv[1])/(hv[21]-hv[1]) for a in [j,j+1]]
  b=(i+1)%40
  face(key,[r[i],r[b],s[b],s[i]],[(x,v),(x1,v),(x1,v1),(x,v1)])
# recessed mouth patch with integrated tongue, retracting into the jaw
lips=[]
for j in range(6):
 r=[]
 for i in range(-4,5):
  if j==0 or j==5 or abs(i)==4:r.append(head[6+(j>=3)][i]);continue
  t=[0,.14,.35,.49,.83,1][j]
  low,hi=head[6][i],head[7][i]
  p=V[low]*(1-t)+V[hi]*t
  p[2]+=[0,-4,-5,0,6,0][j]*(1-(i/4)**2)
  p[1]+=[0,11,21,43,25,0][j]*(1-.65*(i/4)**2)
  w=mix(W[low],W[hi],t)
  wt=[0,.1,.235,.12,0,0][j]*[1,.89,.25,.03][abs(i)]
  r.append(vert(p,mix(w,'tongue',wt)))
 lips.append(r)
chart['mouth']=(165,69)
for j in range(5):
 for i in range(8):
  ids=[lips[j][i],lips[j][i+1],lips[j+1][i+1],lips[j+1][i]]
  pts=[(i/8,j/5),((i+1)/8,j/5),((i+1)/8,(j+1)/5),(i/8,(j+1)/5)]
  if ids[0]==ids[3]:ids.pop();pts.pop()
  elif ids[1]==ids[2]:ids.pop(2);pts.pop(2)
  face('mouth',ids,pts)
for sign,side in [(1,'.L'),(-1,'.R')]:
 hole=rim(head,10,16,16,19) if sign==1 else rim(head,24,30,16,19)
 if sign<0:hole=hole[6::-1]+hole[:6:-1]
 # from front bottom, up outer edge, inward at top. ring index 0 = inner front, 4 = outer front
 rows=[hole]
 for j,(x,y,z,rx,ry,dip,wt) in enumerate([
 (264,0,1116,91,122,15,.29),(268,-5,1160,91,107,47,.64),
 (272,-11,1212,95,88,45,.21),(286,-17,1260,88,68,37,.56),
 (301,-17,1308,66,49,27,.83),(322,-12,1352,41,34,11,.98),
 (327,-7,1377,25,23,0,1)]):
  r=[]
  for i in range(18):
   a=(i+1.35)*pi/9
   dx=sin(a); dy=-cos(a)
   yy=ry*dy+(dip*exp(-((dx/.57)**4)) if dy<0 else 0)
   # ear faces a little outward
   p=[sign*(x+dx*rx-yy*.12),y+yy+dx*rx*.12,z-(62 if j==0 else 42 if j==1 else 14 if j<5 else 6 if j==5 else 1)*dx]
   w=mix('head','ear1'+side,wt) if j<2 else mix('ear1'+side,'ear2'+side,wt)
   r.append(vert(p,w))
  rows.append(r)
 rows.append([vert([sign*330,-3,1388],'ear2'+side)])
 grid('ear'+side,rows,(193,157),10,[0,.15,.275,.432,.59,.737,.855,.947,1])
# off centre pom, integral with crown
rows=[cap]
for j,(z,ra) in enumerate([(1206,73),(1230,86),(1262,90),(1294,83),(1320,62),(1337,34)]):
 r=[]
 for i in range(16):
  a=i*pi/8
  d=ra+2.7*sin(i*11+j*7)+1.9*cos(i*3+j*1.6)
  r.append(vert([-33+d*sin(a),-10-d*cos(a),z+2*sin(i*3-j)],'head'))
 rows.append(r)
rows.append([vert([-33,-10,1344],'head')])
grid('puff',rows,(168,103),8)
# Consistent orientation propagated over sewn borders
def orient():
 edges=defaultdict(list)
 for f,(i,j,k) in enumerate(F):
  for a,b in ((i,j),(j,k),(k,i)):edges[tuple(sorted((a,b)))].append((f,a<b))
 for k,v in edges.items():
  if len(v)!=2:print('edge fault',k,v)
 adj=defaultdict(list)
 for e in edges.values():
  if len(e)!=2:continue
  (i,a),(j,b)=e
  adj[i].append((j,a==b));adj[j].append((i,a==b))
 seen={}
 for f in range(len(F)):
  if f in seen:continue
  todo=[(f,False)]
  while todo:
   i,b=todo.pop()
   if i in seen:
    assert seen[i]==b;continue
   seen[i]=b
   if b:F[i].reverse();T[i].reverse()
   for j,t in adj[i]:todo.append((j,t^b))
orient()
used=sorted(set(np.ravel(F)))
lut={i:k for k,i in enumerate(used)}
V=np.array([V[i] for i in used])
W=[W[i] for i in used]
F=np.array([[lut[i] for i in f] for f in F])
T=np.array(T)
tags=np.array(tags)
if __name__=='__main__':
 print(len(F),len(V),Counter(tags),sum(a*b for a,b in chart.values()))
 for key in chart:
  a,b,c=V[F[tags==key]].transpose(1,0,2)
  print(key, np.round(np.cross(b-a,c-a).sum(axis=0)*.0001,3),np.min(np.linalg.norm(np.cross(b-a,c-a),axis=1)))

# Relax the sewn transitions and interpolate weights on the same cage
from collections import defaultdict
near=defaultdict(set)
parts=defaultdict(set)
for tri,key in zip(F,tags):
 for i in tri:
  parts[i].add(key);near[i].update(tri);near[i].discard(i)
def relax(i):
 p=parts[i]
 if any(n.startswith('thumb') for n in p):return .46 if len(p)>1 else .13
 if any(n.startswith('ear') for n in p) and V[i,2]<1180:return .41
 if any(n.startswith('arm') for n in p) and V[i,2]>402:return .36
 if 'coat' in p and V[i,2]<500:return .25
 if any(n.startswith('leg') for n in p) and V[i,2]>119:return .21
 if 'neckline' in p:return .11
 return 0.
for _ in range(3):
 v2=V.copy();w2=W.copy()
 for i in range(len(V)):
  f=relax(i)
  if not f:continue
  idx=sorted(near[i]);v2[i]+=(V[idx].mean(0)-V[i])*f
  w=Counter()
  for j in idx:w.update(W[j])
  w=mix(W[i],{k:v/len(idx) for k,v in w.items()},f*.85)
  w=dict(Counter(w).most_common(4))
  w2[i]={k:v/sum(w.values()) for k,v in w.items() if v>0}
 V,W=v2,w2

for i,p in enumerate(V):
 if any(n.startswith(('arm','thumb')) for n in parts[i]):
  s=np.sign(p[0])
  t=smooth(((abs(p[0])-232)*.70+(485-p[2])*.72)/198)
  p+=t*np.array([s*25,5,21])
  if abs(p[0])>300:
   p[1]-=.095*(p[1]+26)*t
  p[0]+=s*(7*t*smooth((405-p[2])/84)+16*exp(-((p[2]-414)/60)**2))
  if p[2]<339 and abs(p[0])>408:
   p[2]+=5*exp(-((p[1]+45)/29)**2)*smooth((301-p[2])/45)

for i,p in enumerate(V):
 if any(n.startswith('leg') for n in parts[i]):
  j=smooth((147-p[2])/60)
  p[0]-=.075*j*(p[0]-np.sign(p[0])*121)
  p[1]-=.067*j*(p[1]+57)
 if 'mask' in parts[i] and p[0]<0 and p[2]>956:
  d=(p[2]-1186-.56*(p[0]+53)+.00045*p[1]**2)
  p+=np.array([-.45,-.33,.76])*10*exp(-(d/34)**2)
# Round off sharp changes of curvature at the elbow, hock and pinna
for _ in range(2):
 v=V.copy()
 for i,p in enumerate(V):
  a=parts[i]
  if any(n.startswith('ear') for n in a) and p[2]<1260:amt=.22
  elif any(n.startswith('arm') for n in a) and p[2]>351:amt=.2
  elif any(n.startswith('leg') for n in a) and 103<p[2]<224:amt=.24
  elif 'mask' in a and abs(p[0])>170 and p[2]<801:amt=.19
  else:continue
  v[i]+=(V[sorted(near[i])].mean(0)-p)*amt
 V=v

# progressive transfer across hip and ankle folds
def best(w):
 w=dict(Counter(w).most_common(4))
 return {k:v/sum(w.values()) for k,v in w.items() if v>0}
for i,p in enumerate(V):
 x,y,z=p;s=1 if x>=0 else -1
 l='.L' if s==1 else '.R'
 if ('coat' in parts[i] or 'leg'+l in parts[i]) and z<330:
  if z>117:
   wt=.33*smooth((330-z)/120)*smooth((z-117)/69)*smooth((abs(x)-15)/110)
   W[i]=best(mix(W[i],mix('leg2'+l,'foot'+l,.28),wt))
  if z<188 and z>56:
   W[i]=best(mix(W[i],'foot'+l,.32*smooth((185-z)/75)))
  if z<142:
   p[0]-=s*4*smooth((142-z)/59)
   p[2]*=1-.055*smooth((142-z)/49)
 if 'arm'+l in parts[i] or 'thumb'+l in parts[i]:
  t=exp(-((abs(x)-335)/76)**2-((z-440)/100)**2)
  p[0]+=s*t*6
  p[1]-=(y+15)*.09*t
  if abs(x)>282:
   p[0]+=s*3*smooth((abs(x)-282)/110)
   p[1]-=(y+49)*.025
  # ease the shoulder transition
  if z>360:
   W[i]=best(mix(W[i],'arm1'+l,.18*t))
 if 'ear'+l in parts[i]:
  p[0]-=s*3*smooth((282-abs(x))/101)*exp(-((z-1157)/46)**2)

# lip of the cape, pom and paw silhouette
for i,p in enumerate(V):
 x,y,z=p
 a=parts[i]
 if any(n.startswith('arm') for n in a):
  t=exp(-((z-428)/23)**2)*smooth((abs(x)-189)/83)*smooth((abs(x)-395)/(-63))
  p[1]+=t*(y+14)*.17
  p[0]+=t*np.sign(x)*8
 if 'puff' in a and len(a)==1:
  p[0]-=16*smooth((z-1196)/70)
  p[1]-=13*smooth((z-1196)/70)
  p[:2]+=np.array([x+40,y+12])*.053
 if any(n.startswith('leg') for n in a):
  p[0]+=np.sign(x)*(abs(x)-118)*.033
# Smooth contact bulges at the elbows and knuckles
for _ in range(2):
 v=V.copy()
 for i,p in enumerate(V):
  a=parts[i];x,y,z=p
  if any(n.startswith('arm') for n in a) and z<370:amt=.18
  elif any(n.startswith('leg') for n in a) and z<108:amt=.21 if z>5 else .06
  elif any(n.startswith('ear') for n in a) and z<1220:amt=.24
  else:continue
  v[i]+=(V[sorted(near[i])].mean(0)-p)*amt
 V=v
# Select long curved edges around paws, plume and cheek wings for refinement.
from raster import normals
N=normals(V,F)
edges=dict()
for fi,(tri,key) in enumerate(zip(F,tags)):
 for n in range(3):
  i,j=sorted([tri[n],tri[n-1]])
  x,y,z=(V[i]+V[j])*.5
  area=key.split('.')[0]
  if area=='leg' and z<116:amount=2.13
  elif area=='arm' and z<365:amount=2.06
  elif area=='brush' and tags[fi]=='brush' and T[fi,:,1].mean()>.17:amount=.81
  elif area=='mask' and abs(x)>197 and z<930:amount=1.06
  elif area=='nape' and z>795:amount=.72
  else:continue
  if any(('coat' in parts[k] or 'scarf' in parts[k]) for k in [i,j]):continue
  vec=V[j]-V[i]
  if np.linalg.norm(vec)<34:continue
  bend=vec@(N[j]-N[i])
  if bend<=0:continue
  edges[i,j]=amount*bend
midpoints={}
points=list(V)
for (i,j),_ in sorted(edges.items(),key=lambda e:(-round(e[1],4),e[0]))[:219]:
 p=(V[i]+V[j])*.5
 k=np.linalg.norm(V[i]-V[j])
 vec=V[j]-V[i]
 offset=((N[j]@vec)*N[j]-(N[i]@vec)*N[i])*.138
 offset*=min(1,k*.101/(np.linalg.norm(offset)+1e-8))
 if p[2]<22:offset[2]=max(offset[2],-p[2])
 midpoints[i,j]=len(points)
 points.append(p+offset)
 W.append(best(mix(W[i],W[j],.5)))
V=np.array(points)
newf=[];newt=[];newtags=[]
def cuttri(a,t,name):
 for i in range(3):
  j=(i+1)%3;k=(i+2)%3
  m=midpoints.get(tuple(sorted([a[i],a[j]])))
  if m is not None:
   tc=(t[i]+t[j])*.5
   cuttri([a[i],m,a[k]],[t[i],tc,t[k]],name)
   cuttri([m,a[j],a[k]],[tc,t[j],t[k]],name)
   return
 newf.append(a);newt.append(t);newtags.append(name)
for tri,t,name in zip(F,T,tags):cuttri(tri,t,name)
F,T,tags=np.array(newf),np.array(newt),np.array(newtags)
from fit import adjust
adjust(V,W,F,tags)

armRings={s:[[lut.get(n) for n in row] for row in rings[1:-1]] for s,rings in armRings.items()}
