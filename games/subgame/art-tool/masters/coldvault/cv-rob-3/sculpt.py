import numpy as np
from math import *
V=np.array
t=2*pi
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-12)
def clip(x):return min(1,max(0,x))
def ease(x):
 x=clip(x);return x*x*(3-2*x)
def bump(x,s):return exp(-(x/s)**2)
def mix(a,b,v):return a+(b-a)*v
def sp(x,p):return copysign(abs(x)**p,x)
def blend(a,b,v):
 w={};v=clip(v)
 for d,k in ((a,1-v),(b,v)):
  for n,f in ({d:1} if type(d)==str else d).items():
   if f*k>1e-5:w[n]=w.get(n,0)+k*f
 return w
def trunk(x,y,z):
 if z<940:return {'hips':1}
 if z<1050:return blend('hips','spine',ease((z-940)/110))
 if z<1178:return blend('spine','chest',ease((z-1050)/128))
 if z<1320:return blend('chest','chest2',ease((z-1178)/142))
 clav='clavicle.'+('L' if x>0 else 'R')
 shoulder=ease((abs(x)-62)/117)*ease((z-1310)/110)*.68
 return blend(blend('chest2',clav,shoulder),'neck',ease((z-1420)/105)*.5)
def leg(x,y,z):
 s='.L' if x>0 else '.R'
 if z>790:return blend('leg1'+s,'hips',ease((z-790)/185)+.45*ease((45-abs(x))/45))
 if z>380:return blend('leg2'+s,'leg1'+s,ease((z-464)/156))
 if z>133:return blend('foot'+s,'leg2'+s,ease((z-116)/93))
 return blend('foot'+s,'toe'+s,ease((-y-65)/74))
def fixed(n):return lambda x,y,z:{n:1}
def head(x,y,z):return {'head':1}
patches=[]
def grid(name,P,wt=trunk,flip=False,cut=None,mat=0,density=1,wrap=True):
 P=V(P,dtype=float)
 h,w,_=P.shape
 if cut is None:cut=np.ones((h-1,w-1),bool)
 patches.append(dict(name=name,p=P,flip=flip,cut=cut,wt=wt,mat=mat,density=density,wrap=wrap))
 return P
def loop(n,fn,phase=-pi):
 return [fn(phase+t*j/n) for j in range(n+1)]
def sweep(name,path,r,n=8,wt=trunk,ref=(0,-1,0),closed=False,density=1,flat=1):
 path=V(path,float);A=[]
 for i,p in enumerate(path):
  d=unit(path[(i+1)%len(path) if closed else min(i+1,len(path)-1)]-path[i-1 if closed else max(i-1,0)])
  a=unit(np.cross(d,ref)); b=np.cross(d,a)
  rad=(r[i] if isinstance(r,list) else r)
  A.append(loop(n,lambda q:p+rad*(a*sin(q)-b*cos(q)*flat)))
 if closed:A.append(A[0])
 return grid(name,A,wt,density=density)
# The split saddle of the trousers, boot uppers, welt and rubber tread.
def cast(G,pt,ray):
 # fit a sewn/trapped detail down to the support normal
 a,b,c,d=[G[y:y+G.shape[0]-1,x:x+G.shape[1]-1].reshape(-1,3) for y,x in [(0,0),(0,1),(1,1),(1,0)]]
 A=np.vstack((a,a)); B=np.vstack((b,c)); C=np.vstack((c,d))
 e=B-A;f=C-A
 D=unit(V(ray)); p=V(pt)-A
 det=np.sum(np.cross(D,f)*e,1)
 inv=1/(det+1e-12)
 u=(np.cross(D,f)*p).sum(1)*inv; v=np.cross(p,e).dot(D)*inv
 t=(np.cross(p,e)*f).sum(1)*inv
 ok=(u>=0)&(v>=0)&(u+v<=1)&(abs(det)>1e-6)
 return V(pt)+D*(t[ok].max() if ok.any() else 0)
def lower():
 hip=[]
 for z,w,d,cy in [(863,205,128,3),(880,206,133,6),(902,208,137,6),(925,205,135,5),(950,196,130,2),(965,193,128,2),(975,191,126,1)]:
  def point(a):
   s,c=sin(a),cos(a);k=1+.011*cos(13*a+z*.04)+.013*sin(6*a-1)
   return [w*sp(s,.92)*k,cy-d*sp(c,.96)*k-9*bump(s,.13),z-9*c+3*sin(5*a+.03*z)]
  hip.append(loop(48,point))
 H=grid('seat',hip,leg)
 for sign in [-1,1]:
  # crotch arch in the median plane is shared by the two 32-column leg loops
  rim=V([H[0,24+sign*i] for i in range(25)]+[[0,3+119*cos(pi*i/8),824+32*abs(cos(pi*i/8))**3+7*cos(pi*i/8)] for i in range(1,8)])
  rim=np.roll(rim,4,axis=0);rim=np.vstack([rim,rim[:1]])
  def axis(z):return 162-.092*(z-150),float(np.interp(z,[130,280,420,555,805],[28,24,9,-11,0]))
  def shoe(x,y,z):return [sign*(160+x-.106*y),y+.106*x,z]
  boot=[]
  for z,w,front,back,k in [(0,58,188,83,.66),(3,63,194,87,.67),(12,64,196,88,.68),(17,63,195,87,.69),(20,68,198,90,.68),(29,68,198,90,.68),(32,64,194,87,.7),(35,62,192,85,.7),(42,62,191,83,.7),(58,61,181,82,.75),(70,59,161,81,.76),(78,57,128,80,.8),(89,55,98,80,.86),(106,53,74,82,.89),(121,52,58,83,.9),(129,54,53,82,.9),(141,51,47,78,.87),(160,53,43,79,.9),(177,55,41,78,.9),(188,58,41,81,.9),(197,58,41,82,.9),(204,53,37,79,.91),(214,52,34,77,.9)]:
   def point(a):
    c=sp(cos(a),k);s=sp(sin(a),k)
    y=(back-front)*.5-c*(front+back)*.5
    x=w*s*(1+.09*c-.07*bump(y,49)+.04*bump(y-64,30))
    zz=z+max(0,-y-132)**2*.0022*clip((73-z)/36)+11*bump(y+9,34)*clip((24-z)/17)
    if z>70:zz+=sin(3*a+z*.09)*3+6*c
    if z<18 and abs(s)>.8:x*=1-.065*max(0,cos(13*a))
    if 76<z<182:y-=6*bump(abs(s)-.55,.17)*max(c,0)
    return shoe(x,y,zz)
   boot.append(loop(32,point))
  B=grid('boots',boot,leg,sign<0)
  bottom=B[0].copy()
  rows=[]
  for i in range(17):
   u=pi*i/16;rows.append([bottom[i],bottom[32-i]])
  grid('tread',rows,leg,sign<0,wrap=False)
  for j,(z,f,w) in enumerate([(78,140,26),(89,108,27),(102,86,27),(118,69,27),(135,57,27),(152,49,27),(171,46,27)]):
   for s in (-1,1):
    path=[shoe(s*w*a,-f-6*a+10*abs(a)**2-4,z+6-11*a+(2 if s>0 else -2)) for a in (-1,-.55,0,.55,1)]
    rd=unit(V([0.,-1.,.8 if j<3 else .35]))
    path=[cast(B,p,rd)+rd*(5+2.45*s+1-8*int(u%4==0)) for u,p in enumerate(path)]
    sweep('lace',path,3.35,6,leg,(0,-1,1),density=1.15)
  # weighted diagonal folds pulled up from the gaiter and back of knee
  L=[B[-1]]
  pairs=[(205,59,62),(209,66,67),(219,69,72),(227,83,82),(237,90,85),(250,89,86),(258,76,74),(268,79,78),(277,88,86),(289,91,87),(300,87,84),(312,78,78),(327,82,78),(345,85,82),(366,86,85),(394,83,85),(426,79,80),(451,78,79),(467,81,82),(480,79,78),(491,76,76),(501,78,82),(514,85,85),(534,86,86),(556,84,87),(576,85,87),(594,88,89),(625,91,92),(658,96,96),(700,101,100),(738,104,106),(779,106,109),(801,106,111),(819,107,113),(837,107,116)]
  for z,rx,ry in pairs:
   def point(a):
    s,c=sin(a),cos(a);cx,cy=axis(z)
    q=a+.0009*z+sign*.35
    amp=1+3*bump(z-280,82)+2*bump(z-465,62)+1.4*bump(z-770,91)
    h=amp*(1.18*sin(4*q+.014*z)+sin(7*q-.021*z)+.66*sin(10*a+.019*z+sign)+.4*sin(15*a+.003*z))
    h+=4.5*sin(5*q+z*.034)*bump(z-690,106)+4.8*sin(3*a-.046*z+sign)*bump(z-570,50)
    h+=5*cos(2*a+z*.044+sign)*bump(z-328,98)
    h+=10*sin(.087*z+2*s+sign)*bump(z-488,41)*(.5-.5*c)
    zz=z+(sin(a*2.0+z*.032+sign)*7+sin(a*3.0-z*.021)*4+14*s*cos(z*.043+sign)+4*cos(a*4+.03*z))*ease((z-204)/46)
    zz+=22*s*bump(z-503,50)*sign
    p=V([sign*(cx+(rx+h)*sp(s,.91)),cy-(ry+h)*sp(c,.92),zz])
    return p
   ring=V(loop(32,point,phase=-pi/4*(1+ease((z-608)/221))))
   L.append(mix(ring,rim,ease((z-775)/90)))
  L.append(rim)
  L=V(L)
  # relax the crotch transition, keeping the center arch welded
  for rep in range(4):
   for j in range(len(L)-6,len(L)-1):
    L[j,:-1]=.34*L[j,:-1]+.21*(L[j-1,:-1]+L[j+1,:-1])+.12*(np.roll(L[j,:-1],1,axis=0)+np.roll(L[j,:-1],-1,axis=0))
    L[j,-1]=L[j,0]
  for j in range(1,6):
   H[j]=.45*H[j]+.275*(H[j+1]+H[j-1])
  grid('pants',L,leg,sign<0)
  # outward-facing pleated pocket, back removed
  def pocket(tag,z,w,h,base,sgn):
   side=[]
   for u,v in [(1,0),(.98,.52),(.92,.9),(.84,1),(.66,1.04),(.4,1.05),(.15,1.06)]:
    def pt(a):
     y=w*u*sp(sin(a),.36);dz=-h*u*sp(cos(a),.36);cx,cy=axis(z+dz)
     depth=base+v*(28 if tag=='gusset' else 12)-.0036*y*y
     depth+=v*(3*cos(y*.14)+2*sin(.13*y+.12*dz+sign)+3*bump(abs(y)-32,4))
     return [sign*(cx+depth),cy+y-7,z+dz+.1*y+2*sin(y*.048+sign)]
    side.append(loop(20,pt))
   side.append([V([sign*(axis(z)[0]+base+29),axis(z)[1]-7,z]) if tag=='gusset' else V([sign*(axis(z)[0]+base+15),axis(z)[1]-7,z])]*21)
   grid(tag,side,leg,sign<0)
  pocket('gusset',711,86,103,89,sign);pocket('lid',793,92,31,115,sign)
  for y in [-49,39]:snap([sign*(axis(793)[0]+126),y,790+y*.1],[sign,y*.006,0],leg,7)
 return H[-1]
def snap(pt,d,wt,r):
 n=unit(V(d));a=unit(np.cross(n,[0,0,1]));b=np.cross(n,a)
 grid('stud',[loop(10,lambda q:V(pt)+n*dist+(a*cos(q)+b*sin(q))*w*r) for dist,w in [(-4,1),(2,.98),(4,.81),(5,0)]],wt)
def upper(start):
 # cut arm scyes, pattern the shoulder yoke and roll the edges inwards
 vest=[start]
 sections=[(974,202,134),(970,213,141),(976,219,146),(989,219,147),(996,215,144)]
 for i in range(4):
  for k in (0,.18,.55,.86):sections.append((1001+(i+k)*65,0,0))
 low=len(sections)+1
 for z in [1261,1283,1306,1329,1353,1376,1398,1419,1436,1448,1455]:sections.append((z,0,0))
 for z,w,d in sections:
  def pt(a):
   s,c=sin(a),cos(a)
   width=w or float(np.interp(z,[1001,1120,1240,1335,1398,1436,1448,1455],[212,199,208,229,223,187,149,103]))
   deep=d or float(np.interp(z,[1001,1120,1240,1335,1398,1436,1448,1455],[143,137,147,155,144,117,103,84]))
   r=clip((z-991)/19)
   h=r*(4.2*sin(2*pi*(z-1016)/65+.27*sin(a*8))+2.1*cos(15*a+z*.014)+1.15*sin(25*a-z*.024)+1.6*sin(7*a+z*.061))
   x=(width+h)*sp(s,.89)-30*bump(z-1131,103)*bump(a-1.62,.46)
   y=(deep+h)*-sp(c,.86)-5-8*bump(z-1337,89)*max(c,0)
   zz=z+5*sin(3*a+.04*z)+2*sin(9*a+1)+s*3-14*max(c,0)*ease((z-1300)/160)
   if abs(a)<.15:
    y+=17+9*bump(z-1120,170) if abs(a)<.01 else -3
    if abs(a)>.01:x*=.83+.81*ease((z-1280)/153)+.23*bump(z-980,80)
   return [x,y,zz]
  vest.append(loop(48,pt))
 P=V(vest)
 P[:,-1]=P[:,0]
 # keep the open placket deep and clear of the underlayer
 for row in P[3:-2]:
  row[24,1]+=1.8-18*ease((row[24,2]-984)/17)*ease((1053-row[24,2])/16)

 cut=np.ones((len(vest)-1,48),bool)
 for sg in (1,-1):
  cut[low:low+8,32:40 if sg>0 else 32]=False
  if sg<0:cut[low:low+8,8:16]=False
  path=[(4+j,8) for j in range(4)]+[(8,8+j) for j in range(8)]+[(8-j,16) for j in range(8)]+[(0,16-j) for j in range(8)]+[(j,8) for j in range(4)]
  for i,(j,k) in enumerate(path):
   a=t*i/32
   P[low+j,24+sg*k]=[sg*(184+5*sin(a)-10*cos(a)**2),-2-106*cos(a),1352+94*sin(a)-6*cos(a)]
  # ease the surrounding cloth into the opening
  for j in range(9):
   for k in (7,17):
    p=P[low+j,24+sg*(8 if k==7 else 16)]
    P[low+j,24+sg*k]=.24*p+.76*P[low+j,24+sg*k]
  for j in (low-1,low+9):
   for k in range(8,17):
    p=P[low if j==low-1 else low+8,24+sg*k]
    P[j,24+sg*k]=.41*p+.59*P[j,24+sg*k]
  opening=V([P[low+j,24+sg*k] for j,k in path+[path[0]]])
  limbs(opening,sg)
 # Ease the transition from the yoke over the two armholes.
 for s in (-1,1):
  for j in range(low-2,low+10):
   for k in (6,7,17,18):
    i=24+s*k
    P[j,i]=.52*P[j,i]+.12*(P[j-1,i]+P[j+1,i]+P[j,i+1]+P[j,i-1])
 grid('vest',P,cut=cut)
 for sg in (1,-1):
  # piping at the placket
  sweep('trim',[p[24+sg]+V([sg*1,-4,0]) for p in P[2:-1]],5.5,8)
  flap=[]
  for width,h,depth in [(58,19,0),(56,18,7),(50,14,11),(40,10,12),(0,0,13)]:
   def item(a):
    x=sg*(116+width*sp(sin(a),.45));z=1310-h*sp(cos(a),.45)-.093*(abs(x)-116)
    return [x,-175+(.00196*x*x)-depth,z]
   flap.append(loop(16,item))
  grid('flap',flap,flip=sg<0)
  snap([sg*131,-155,1309],[sg*.44,-.9,0],trunk,6.2)
 # scarf to neckline
 F=[P[-1]]
 for i,(z,w,d) in enumerate([(1458,111,103),(1468,116,119),(1474,118,122),(1481,113,119),(1489,111,116),(1496,115,121),(1505,116,119),(1515,105,110),(1520,109,115),(1531,107,111),(1540,102,106),(1545,90,98),(1540,75,76)]):
  def pt(a):
   c,s=cos(a),sin(a);front=max(c,0)
   v=abs(sin((a-.08)*.5))
   r=(sin(5*a+i*.91)*3+2*cos(a*7-i*.46))
   return [(w+r)*s,-(d+r)*c-7-32*front**4*clip((11-i)/8),z-front*(16+86*(1-v)**4*clip((13-i)/13))+8*sin(2*a+i*.6)+4*sin(6*a-i*.27)]
  F.append(loop(48,pt))
 return grid('scarf',F,lambda x,y,z:blend(trunk(x,y,z),'head',ease((z-1460)/103)*.72))[-1]
def limbs(opening,sg):
 side='.L' if sg>0 else '.R'
 def articulated(x,y,z):
  if z>1228:
   return blend(trunk(x,y,z),'arm1'+side,.35+.65*ease((abs(x)-165)/86+(1360-z)/161))
  if z>1055:return blend('arm2'+side,'arm1'+side,ease((z-1123)/111))
  return blend('hand'+side,'arm2'+side,ease((z-921)/65))
 def arm(x,y,z):
  # preserve volume along the medial side of each biceps as the arms swing in
  influence=.15*ease((z-985)/179)*ease((1405-z)/96)
  if sg<0:influence*=.68
  else:
   return blend(articulated(x,y,z),'clavicle.L',.173*ease((z-916)/190)*ease((1340-z)/142))
  return blend(articulated(x,y,z),'chest2',influence)
 rings=[opening]
 for x,y,z,rx,ry,tilt in [(194,-1,1355,92,108,.96),(201,-1,1356,90,105,.88),(208,0,1358,86,99,.78),(223,1,1354,83,96,.66),(234,3,1342,81,92,.54),(240,4,1321,77,85,.43),(243,6,1305,72,79,.36),(244,7,1294,68,76,.33),(245,10,1277,69,76,.34),(247,13,1256,68,74,.36),(251,17,1238,63,68,.34),(254,20,1219,56,60,.32),(256,22,1201,51,54,.33),(259,22,1184,50,50,.29),(263,19,1172,51,51,.34),(270,15,1152,56,55,.4),(279,8,1130,59,56,.41),(289,0,1107,56,54,.4),(302,-10,1083,51,49,.39),(314,-20,1059,46,44,.37),(326,-30,1035,42,40,.36),(337,-41,1009,37,38,.32),(347,-49,984,32,36,.28),(354,-55,965,31,36,.23),(358,-60,951,30,36,.2)]:
  def pt(a):
   s,c=sin(a),cos(a)
   h=8*bump(c-.92,.4)*bump(z-1267,43)+6*bump(c+.9,.43)*bump(z-1285,48)-5*bump(s-.9,.42)*bump(z-1284,23)
   h+=6*bump(c+.98,.23)*bump(z-1187,18)-4*bump(c-.9,.5)*bump(z-1184,11)+5*bump(s-.83,.3)*bump(z-1143,42)
   h+=3*bump(z-1070,89)*cos(5*a+z*.009)+bump(z-1010,90)*sin(9*a+.021*z)
   
   if sg==1:
    ex=15*bump(z-1135,94)+4*bump(z-1080,89)
    ey=-10*bump(z-1129,103)-8*bump(z-1044,55)
    h-=2*bump(z-1130,72)
   else:
    ex=-14*bump(z-1054,59)+6*bump(z-1282,43)
    ey=-4*bump(z-1075,45)
   ex*=ease((z-951)/46)*ease((1354-z)/43)
   ey*=ease((z-951)/46)
   if sg>0:
    ex+=10*bump(z-986,64)*ease((z-951)/31)
    h-=1.8*bump(z-986,42)*ease((z-951)/31)
    ex+=3*bump(z-1115,42)+5*bump(z-1082,61)*max(0,-s)
   return [sg*(x+ex+(rx+h)*s*sqrt(1-tilt**2)+20*bump(z-1184,87)+7*bump(z-1065,68)+max(0,-s)*14*bump(z-1135,102)+5*bump(z-1121,114)),y+ey-(ry+h)*c,z+(rx+h)*s*tilt-12*c*ease((1184-z)/91)]
  ring=V(loop(32,pt,0))
  if sg>0:
   ring[:,0]-=9.1*bump(z-965,36)*np.clip((ring[:,0]-352)/27,0,1)
  rings.append(ring)
 grid('binding',rings[:3],arm,sg>0)
 grid('skin',rings[2:],arm,sg>0,density=1.07)
 palm=[rings[-1]]
 for x,y,z,rx,ry in [(361,-63,941,29,37),(362,-66,929,31,40),(363,-67,911,34,45),(364,-68,898,34,46),(366,-66,883,30,49),(368,-66,870,27,51),(369,-66,860,25,50),(369,-66,850,22,49)]:
  def pt(a):
   s,c=sin(a),cos(a)
   return [sg*(x+rx*sp(s,.81)-(5 if sg>0 else 0)*max(s,0)*bump(z-948,22)-6*bump(z-905,29)*max(0,c)),y-ry*sp(c,.8),z-10*c+6*s*(z-850)/100+8*c*clip((887-z)/33)]
  palm.append(loop(32,pt,-pi))
 palm[0]=np.roll(V(rings[-1][:-1]),16,axis=0).tolist()+[rings[-1][16]]
 bottom=[]
 # divide hand across the knuckle line into four finger sections
 for i in range(33):
  c=(16-abs(16-i))/16
  y=-17-98*c
  x=369+(1 if i<16 else -1)*(min(1,5*c,5*(1-c))*(20+1.75*cos(8*pi*c)))
  z=853-6*cos(c*pi)+1.7*cos(8*pi*c)
  bottom.append([sg*x,y,z])
 # i=0 is back, i=8 is negative x, i=16 is front
 bottom=V(bottom[::-1]);palm[-1]=bottom
 cut=np.ones((8,32),bool);cut[2:5,14:18]=False
 P=grid('palm',palm,arm,sg>0,cut,density=1.18)
 for f in range(4):
  b=4*f
  a=bottom[b:b+5].tolist();c=bottom[28-b:33-b].tolist()
  mid=lambda p,q:((V(p)+q)*.5).tolist()
  R=[a+[mid(a[-1],c[0])]+c+[mid(c[-1],a[0]),a[0]]]
  length=[66,83,94,88][f]; y=-29-24.5*f; z=853-6*cos((f+.5)*pi/4)
  for j,(k,r) in enumerate([(.09,12.2),(.21,12),(.38,10.7),(.47,11.6),(.56,10.6),(.71,9.3),(.79,9.7),(.92,8.7),(.98,6),(1,0)]):
   def pt(q):
    # outer side is at index 8
    a=-cos(q);c=sin(q);xr=r*(1+.18*bump(k-.1,.15))
    return [sg*(370+6*sin(k*pi)-34*k*k+xr*a*cos(1.12*k)),y-r*c-(f-1.5)*k*1.5,z-k*length-xr*a*sin(1.12*k)]
   R.append(loop(12,pt,-pi/3))
  def finger(x,y,z,f=f):
   n='index' if f==3 else 'fingers'
   return blend('hand'+side,blend(n+'1'+side,n+'2'+side,ease((823-z)/27)),ease((864-z)/33))
  grid('digit',R,finger,sg>0,density=1.28)
 # thumb opposition
 rim=[P[2,i] for i in range(14,18)]+[P[j,18] for j in range(2,5)]+[P[5,i] for i in range(18,14,-1)]+[P[j,14] for j in range(5,2,-1)]
 thumb=[rim+rim[:1]]
 for x,y,z,r in [(345,-108,903,18),(337,-114,893,17),(328,-120,881,15),(322,-129,870,14),(320,-135,862,14),(319,-140,853,12),(320,-144,845,11),(322,-146,839,8),(324,-148,836,0)]:
  thumb.append(loop(14,lambda a:[sg*(x+r*sin(a)),y-r*.67*cos(a),z+r*.74*cos(a)],-pi*2/7))
 grid('thumb',thumb,lambda x,y,z:blend('hand'+side,blend('thumb1'+side,'thumb2'+side,ease((877-z)/25)),ease((-y-97)/22)),sg>0,density=1.2)
def portrait(neck):
 # shape rings give chin and jaw room in front of the neck
 N=80
 bot=[];front=[]
 for i in range(N+1):
  l=i-40
  if abs(l)<=28:a=(l/28)*pi*.5*(.80+.20*(l/28)**2)
  else:a=copysign(pi*.5+pi/2*(abs(l)-28)/12,l)
  front.append(a)
  bot.append(neck[round(24+a*24/pi)])
 rows=[bot]
 for z,w,yf,yb in [(1539,70,-99,66),(1525,72,-119,65),(1512,74,-131,66),(1502,77,-143,67),(1501,80,-149,68),(1507,84,-155,69),(1518,87,-157,71),(1528,89,-155,73),(1539,90,-150,77),(1549,91,-142,80),(1559,91,-136,82),(1566,90,-126,83),(1570,90,-123,84),(1574,89,-127,85),(1578,89,-125,85),(1581,88,-121,86),(1584,87,-125,86),(1590,86,-127,87),(1596,85,-124,89),(1601,84,-118,91),(1604,83,-113,92),(1607,82,-110,94),(1610,81,-108,95),(1613,81,-107,96),(1616,81,-106,96),(1620,81,-106,97),(1625,81,-105,98),(1630,81,-104,99),(1634,81,-103,100),(1637,81,-102,100),(1639,81,-101,101),(1641,81,-100,101),(1644,81,-100,102),(1646,81,-100,102),(1648,81,-100,102),(1650,81,-101,102),(1653,81,-102,102),(1657,81,-104,101),(1662,82,-106,101),(1668,83,-105,101),(1675,84,-103,100),(1683,85,-101,99),(1691,86,-100,98),(1700,86,-98,98)]:
  R=[]
  for a in front:
   c,s=cos(a),sin(a);b=abs(s)
   v=ease((z-1560)/80)
   war=ease((1583-z)/77)
   x=w*s
   zz=z+war*(1-max(0,c)**3)*(61+3*sin(3*a))+ (1-c)*.5*(14-28*ease((z-1648)/54))*ease((z-1558)/74)
   # sort the underside of the beard from neck to foremost row
   if len(rows)<5:
    zz=1540+len(rows)*4+(z-1540-len(rows)*4)*max(0,c)**3
   if z<1608:zz=mix(zz,1541+(len(rows)*1.93),ease((.55-c)/.62))
   center=-6-21*war
   y=center+((yf-center)*sp(c,1-.37*war) if c>0 else -(yb-center)*c)
   if z<1580:y+=max(c,0)*war*(20 if len(rows)>=5 else (len(rows)*5+9))
   if len(rows)<5:y+=20*(1-max(c,0))*max(c,0)
   if 5<=len(rows)<12:zz-=9*max(c,0)*bump(z-1520,27)
   X=abs(x);ff=max(0,c)
   if c>0:
    y-=10*bump(X-60,28)*bump(z-1631,27)
    y+=4*bump(X-58,16)*bump(z-1652,18)
    # orbital sockets, domed cornea, double edges of the lids and cheek shelf
    eye=31.1;h=1642.5+.09*(X-eye)+.4*sin(a*6)
    dz=z-h;dx=X-eye
    y+=12*bump(dx,17)*bump(dz,12)
    y-=5.8*bump(dx,10)*bump(dz,7)
    y-=3.4*bump(dx,13)*bump(dz-4.1+.013*dx**2,1.8)+2.8*bump(dx,13)*bump(dz+4.7-.009*dx**2,1.65)
    y+=2.4*bump(dx,14)*bump(dz+7.8,2.35)
    y-=6.5*bump(dx,22)*bump(dz-10.9-.12*dx,6.6)
    y+=2*bump(X-4,1.9)*bump(z-1661,12)
    # nasal ridge, broken tip, alar wings and nostril recess
    y-=float(np.interp(z,[1601,1604,1607,1610,1614,1618,1627,1643,1656,1664],[0,3,16,26,30,26,18,9,3,0]))*bump(x+1.1*sin((z-1612)/10),9.4+2.4*bump(z-1615,5))
    y-=13*bump(X-13,5.9)*bump(z-1609,6)
    y+=5.1*bump(X-11.8,3.2)*bump(z-1606,1.9)
    y+=4*bump(X-18-(1607-z)*.63,3.9)*bump(z-1604,12)
    y-=4*bump(X-12,11)*bump(z-1590,10)
    y+=4*bump(X-27,6)*bump(z-1581,8)
    y+=2.5*bump(X-17,5)*bump(z-1570,5)
    y+=3*bump(X-2,4)*bump(z-1592,8)
    y+=bump(X-35,22)*bump(z-1570,29)*1.9*sin(a*39+z*.13)
   hair=ease((1608-z+b*29)/42)
   noise=hair*(1.4*sin(23*a+z*.089)+1.35*cos(31*a-z*.033)+.9*sin(13*a-z*.18))
   zz+=hair*(1.9*sin(12*a+z*.026)+1.1*sin(23*a))
   if z>=1668:zz-=ease((z-1668)/32)*(16+(1-c)*7)
   # lower beard rolls under the chin and follows the jaw instead of tapering to a point
   j=len(rows)
   if j<=23:
    outer=ease((1.06-c)/1.33)
    rz=[1534,1530,1516,1504,1498,1497,1502,1511,1522,1536,1549,1559]
    zz=mix(rz[j] if j<12 else z,1536+3.25*j,outer)
    if j<12:
     # broad base under the beard
     fore=[81,88,95,103,113,125,132,136,137,136,134,131][j]
     newy=-18-(fore-18)*sp(max(c,0),.78)
     y=mix(y,newy,ease((12-j)/5)*ease((c+.02)/.53))
    y+=bump(X-43,18)*bump(z-1578,9)*cos((z-1581)*.74)*2
    x*=1-.06*bump(j-9,6)
    zz+=1.3*sin(11*a+j*.35)*hair
    noise*=.71
   if z>=1604:y+=3.2*bump(x,5.6)*bump(z-1613,6.3)
   R.append([x+s*noise,y-c*noise,zz])
  rows.append(R)
 rows=V(rows)
 for it in range(3):
  R=rows.copy()
  for j in range(1,len(rows)-1):
   for i in range(N):
    p=R[j,i]
    lateral=ease((abs(p[0])-24)/35)
    k=.27+.34*lateral if j<=21 else .21+.18*lateral
    if j<10:k=.61
    rows[j,i]=mix(p,(R[j,(i-1)%N]+R[j,(i+1)%N]+R[j-1,i]+R[j+1,i])*.25,k)
   rows[j,-1]=rows[j,0]
 grid('portrait',rows,head,mat=1,density=1.35)
 K=[rows[-1]]
 for i,(z,w,f,b) in enumerate([(1697,92,109,107),(1699,98,115,112),(1706,101,117,114),(1723,102,117,116),(1733,100,115,114),(1737,97,113,111),(1735,92,108,106),(1742,90,106,105),(1754,84,98,100),(1767,74,83,88),(1771,59,66,71),(1776,40,43,54),(1778,22,20,33),(1780,0,-6,6)]):
  R=[]
  for j,a in enumerate(front):
   a=mix(a,t*(j/N-.5),ease(i/9))
   c,s=cos(a),sin(a)
   q=ease((14-i)/4) if i<13 else 0
   r=(1.12*sin(34*a)+.5*sin(6*a)+1.8*sin(13*a+i*.2)+2.3*cos(7*a)*ease((i-6)/4))*q
   crown=z-16*(1-ease(i/10))-((1-c)*.5*(48-20*ease((i-3)/6))+2*sin(3*a)+2*s)*q
   if i>=8:
    crown=mix(crown,1780-.00715*w*w+(4*c+2*s)*q,ease((i-7)/4))
   R.append([(w+r)*s+5*(1-q),.5*(b-f)-(.5*(b+f)+r)*c,crown])
  K.append(R)
 grid('wool',K,head,mat=1)
 # ears with a folded helix and lobe
 for s in (1,-1):
  A=[]
  for r,ox in [(1,74),(.98,85),(.86,91),(.71,91),(.62,87),(.44,88),(.24,85),(0,84)]:
   def pt(a):
    z=31*r*sin(a)
    return [s*(ox+.14*z+2*r*sin(2*a)+.21*(1-18*r*cos(a))),1-18*r*cos(a)+z*.25,1618+z]
   A.append(loop(18,pt))
  grid('ear',A,head,s>0,mat=1)
def ropes():
 # five equal-gauge coils slung as a single diagonal bundle
 def rail(u,off):
  # Cubic closed path around a padded vest
  key=V([[-154,-6,1473],[-154,-73,1457],[-144,-128,1418],[-108,-166,1363],[-59,-184,1302],[0,-179,1245],[68,-160,1188],[137,-126,1140],[192,-80,1116],[215,-19,1107],[205,49,1111],[157,99,1131],[82,136,1174],[8,153,1229],[-60,154,1295],[-111,138,1360],[-145,106,1416],[-155,61,1456]],float)
  i=floor(u);v=u-i;a,b,c,d=[key[k%len(key)] for k in range(i-1,i+3)]
  p=b+.5*v*(c-a+v*(2*a-5*b+4*c-d+v*(3*(b-c)+d-a)))
  n=unit((c-a)+2*v*(2*a-5*b+4*c-d)+3*v*v*(3*(b-c)+d-a))
  radial=unit([p[0]*.68,p[1],max(0,p[2]-1340)])
  cross=unit(np.cross(n,radial))
  p+=cross*off
  close=min(u%18,18-u%18)
  p[0]+=(10+.23*off)*exp(-(close/2.71)**2)
  p[2]+=(9+.10*off)*exp(-(close/1.21)**2)
  # tuck the coil into the hollow of the left flank
  p[0]-=16.8*bump(u-9,1.42)
  p[1]+=17.5*bump(u-4.68,1.14)+9.3*bump(u-7.1,1.33)
  p[0]+=27*bump(u-2.6,1.34)
  p[1]+=1.4*bump(u-2.85,.91)
  p[0]+=5*bump(u-8.15,1.47)-26*bump(u-9.37,1.08)
  p[2]+=22*bump(u-9.14,1.29)
  p[0]-=7*bump(u-2.74,.75)*ease(-off/35)
  # shape the inner turn to clear the elbow and wrist through the reach
  inside=ease((25-off)/57)
  p[0]-=5*bump(u-1.0,.65)*inside+8*bump(u-9.53,.89)
  p[1]-=4*bump(u-1.99,.61)*inside+6*bump(u-4.83,.74)*inside
  p[2]+=inside*(7*bump(u-2.0,.82)-6*bump(u-4.76,.65)-8*bump(u-6.47,1.0)-6*bump(u-8.55,.78))
  p[1]+=(5+17*ease((4-off)/45))*bump(u-2.56,1.16)
  p[1]-=4*bump(u-5.91,1.6)
  p[1]+=4*bump(u-15.6,1.48)
  return p+radial*(2*sin(u*2.1+off*.03)+1.7*sin(u*3.04+off*.01)+5+7*bump(u-12,1.5)+9*bump(u-7.5,1.5)+9*bump(u-16,1.1))
 for k in range(-2,3):
  A=[]
  for j in range(63):
   u=j*18/63
   p=rail(u,k*20.05)
   n=unit(rail(u+.22,k*20.05)-rail(u-.22,k*20.05))
   radial=unit([p[0]*.68,p[1],max(0,p[2]-1340)])
   b=unit(np.cross(n,radial));a=np.cross(b,n)
   A.append(loop(8,lambda v:p+(a*cos(v)+b*sin(v))*9.65))
  def cable(x,y,z,strand=k):
   if x<0 and z>1310:
    # track the top of the deltoid as the arm lifts
    f=ease((abs(x)-116)/80)*ease((z-1310)/96)
    edge=ease((z-1347)/69)*ease((y+158)/45)*ease((-y-32)/45)
    shared=blend('chest2','clavicle.R',.33)
    return blend(blend(trunk(x,y,z),'arm1.R',.18*f),shared,edge if strand<=0 else 0)
   return trunk(x,y,z)
  grid('rope',A+A[:1],wt=cable,density=1.19)
 for u in [4.26,4.47,4.68]:
  p=rail(u,0)
  path=[rail(u,off)+[0,-y,0] for off,y in [(-53,-6),(-54,6),(-49,13),(-27,15),(0,16),(26,15),(49,14),(54,6),(53,-6),(44,-11),(0,-12),(-40,-11)]]
  sweep('tie',path,6.8,8,ref=(1,0,-1),closed=True)
 # pear-shaped carabiner, captive screw-lock and hanging eye
 # the inset belt buckle is visible at the open waist
 sweep('brass',[[sp(sin(a),.52)*21,-148,1019+sp(cos(a),.53)*15] for a in np.linspace(0,t,16,endpoint=False)],3.6,7,closed=True)
 sweep('brass',[[-23,-145,1019],[-10,-147,1019],[4,-149,1019],[16,-150,1020],[23,-155,1021]],3.2,7)
 base=V([117,-163,1065])
 path=[]
 for a in np.linspace(-pi,pi,26,endpoint=False):
  path.append(base+[sin(a)*(25+7*cos(a))-.19*41*cos(a),-4*sin(a),41*cos(a)])
 sweep('brass',path,7.3,9,closed=True)
 sweep('lock',[path[i] for i in range(4,9)],[8,10,10,10,8],9)
 sweep('brass',[[106+6*sin(a),-161+15*sin(a),1124+24*cos(a)] for a in np.linspace(0,t,16,endpoint=False)],5.6,8,ref=(1,0,0),closed=True)
 sweep('tie',[[99,-168,1122],[98,-175,1134],[97,-176,1152],[95,-169,1162],[93,-151,1163]],8,8,ref=(1,0,0))
def design():
 patches.clear()
 neck=upper(lower())
 portrait(neck);ropes()
 from collections import Counter
 count=Counter()
 for g in patches:count[g['name']]+=int(g['cut'].sum())*2
 print(count,sum(count.values()))
 return patches
if __name__=='__main__':design()
