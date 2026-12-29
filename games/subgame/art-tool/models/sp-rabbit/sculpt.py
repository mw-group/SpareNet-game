"""Patch lofts. Construction coordinates in mm, X right on the front sheet."""
from math import sin,cos,pi,exp,sqrt,atan2
import numpy as np
from collections import defaultdict,Counter
P=[];W=[];F=[];charts={};V={}
def clip(x):return max(0,min(1,x))
def ramp(x,l,h):
 x=clip((x-l)/(h-l));return x*x*(3-2*x)
def blend(a,b,t):
 out=Counter()
 for src,k in [(a,1-clip(t)),(b,clip(t))]:
  if isinstance(src,str):src={src:1}
  for j,w in src.items():out[j]+=k*w
 return dict(out.most_common(4))
def vert(p,w):
 if isinstance(w,str):w={w:1}
 s=sum(w.values());W.append({j:v/s for j,v in w.items() if v>.00001});P.append(np.array(p,float));return len(P)-1
def chart(key,x,y,w,h):
 charts[key]=(x,y,w,h)
 return key
def face(k,q,uv):
 if len(q)==4:
  a,b,c,d=[P[i] for i in q]
  if np.linalg.norm(a-c)>np.linalg.norm(b-d)*1.005:
   q=q[1:]+q[:1];uv=uv[1:]+uv[:1]
  face(k,[q[0],q[1],q[2]],[uv[0],uv[1],uv[2]])
  face(k,[q[2],q[3],q[0]],[uv[2],uv[3],uv[0]])
 else:F.append((k,list(q),np.array(uv)))
def stitch(k,a,b,v,t,shift=0,omit=None):
 n=len(a)
 for i in range(n):
  j=(i+shift)%n;l=(j+1)%n
  if omit and j in omit:continue
  u=i/n;r=(i+1)/n
  if isinstance(b,int):face(k,[a[j],a[l],b],[(u,v),(r,v),((u+r)*.5,t)])
  else:face(k,[a[j],a[l],b[l],b[j]],[(u,v),(r,v),(r,t),(u,t)])
def loft(k,rs,vs,shift=0):
 for a,b,v,t in zip(rs,rs[1:],vs,vs[1:]):stitch(k,a,b,v,t,shift)
def hole(rs,j0,j1,i0,i1):
 n=len(rs[j0]);return [rs[j0][i%n] for i in range(i0,i1)]+[rs[j][i1%n] for j in range(j0,j1)]+[rs[j1][i%n] for i in range(i1,i0,-1)]+[rs[j][i0%n] for j in range(j1,j0,-1)]
def rotate(a,i):return a[i:]+a[:i]
def unit(x):return np.array(x)/np.linalg.norm(x)
def gauss(x):return exp(-x*x)
def side(i):return '.L' if i>0 else '.R'
def align(a,b):
 return min([rotate(z,n) for z in [a,a[::-1]] for n in range(len(a))],key=lambda z:sum(np.linalg.norm(P[i]-P[j]) for i,j in zip(z,b)))
def splitstitch(k,a,b,v,t,sa=0,sb=0):
 # join loops of different lengths at nearest azimuth
 a=rotate(a,sa);b=rotate(b,sb)
 i=j=0;m=len(a);n=len(b)
 while i<m or j<n:
  u=(i+1)/m;l=(j+1)/n
  if abs(l-u)<1e-6:dx=dy=1
  elif u<l:dx,dy=1,0
  else:dx,dy=0,1
  q=[a[i%m]]+([a[(i+1)%m]] if dx else [])+([b[(j+1)%n]] if dy else [])+[b[j%n]]
  uv=[(i/m,v)]+([(u,v)] if dx else [])+([(l,t)] if dy else [])+[(j/n,t)]
  face(k,q,uv)
  i+=dx;j+=dy
head=chart('face',6,6,546,322);back=chart('back',564,6,454,285)
# bottom through crown. More controls through cheeks / sockets.
profil=[(687,194,167),(704,258,211),(722,300,235),(747,319,254),(783,337,274),(820,348,281),(862,350,282),(890,345,279),(915,337,275),(944,324,269),(973,311,261),(1000,301,254),(1026,291,247),(1066,272,235),(1106,249,217),(1142,214,186),(1170,168,143),(1191,101,90)]
h=[];xgrid=[0,25,51,79,111,145,181,215,247,281,313,339,350]
zh=[0,23,49,71,91,112,136,152,167,183,199,216,231,251,269,285,300,312,322]
for j,(z,r,d) in enumerate(profil):
 a=[]
 for i in range(40):
  si=i if i<=20 else i-40
  s=1 if si>=0 else -1;ix=abs(si)
  ang=(np.arcsin(xgrid[ix]/350) if ix<=12 else (pi/2+(ix-12)*pi/16))
  if ix<=12:ang+=((ix*pi/24)-ang)*max(ramp(z,1010,1150),ramp(z,790,665))
  x=r*sin(ang);y=-d*cos(ang)+7;zz=z
  w='head'
  if ix<12:
   # muzzle pads, the two cheek bulbs, ridge of nose
   y-= (23*gauss((x-170)/105)*gauss((z-859)/80)+42*gauss((x-44)/72)*gauss((z-844)/62)+23*gauss(x/36)*gauss((z-872)/24))
   e=gauss((x-144)/88)
   y+=e*gauss((z-979)/64)*8
   y-=e*gauss((z-940)/32)*14
   y-=e*gauss((z-1013)/30)*11
   if j in (7,8,9,10,11,12):
    q=clip((x-35)/189)*2-1
    zz+= [8*q*q,3*q*q,6*q,16*q,22*q,19*q][j-7]*ramp(x,0,62)*ramp(x,260,218)
   lid=[0,.09,.56,.995,.06,.04][j-7] if 7<=j<=12 else 0
   bw={10:.005,11:.94,12:.95,13:.57,14:.13}.get(j,0)
   lid*=ramp(x,20,73)*ramp(x,246,194)
   bw*=ramp(x,11,51)*ramp(x,245,183)
   if lid+bw>0:w={'head':1-lid-bw,'lid'+side(s):lid,'brow'+side(s):bw}
   if j<7:
    mw=ramp(x,240,84)*[0,.07,.23,.43,.64,.66,.24][j]*ramp(x,0,65)
    jw=ramp(x,215,45)*[.0,.21,.54,.75,.64,.27,0][j]*(1-mw)
    w={'head':1-mw-jw,'jaw':jw,'mouth'+side(s):mw}
  a.append(vert((x*s,y,zz),w))
 h.append(a)
for j in range(len(h)-1):
 for i in range(-12,28):
  if 3<=j<6 and -4<=i<4:continue
  if 13<=j<17 and (10<=i<14 or i>=26 or i<-10):continue
  front=i<12; k=head if front else back
  def uv(ii,jj):
   a=(1-(zh[jj]/322))
   if not front:return ((ii-12)/16,a)
   u=(xgrid[abs(ii)]/350 if abs(ii)<8 else (.706+(abs(ii)-8)*.0735))
   u=u*.68+abs(ii)/12*.32
   return (.5+(1 if ii>=0 else -1)*u*.5,a)
  face(k,[h[j][i],h[j][i+1],h[j+1][i+1],h[j+1][i]],[uv(i,j),uv(i+1,j),uv(i+1,j+1),uv(i,j+1)])
crown=vert((0,7,1202),'head')
for i in range(-12,28):
 front=i<12;k=head if front else back
 face(k,[h[-1][i],h[-1][i+1],crown],[uv(i,17),uv(i+1,17),((uv(i,17)[0]+uv(i+1,17)[0])/2,0)])
# mouth loops, painted dimples and lip inset. Top and lower arcs meet at corners.
border=hole(h,3,6,-4,4)
mouth=chart('lips',6,847,230,76)
rr=[border]
for j in range(4):
 a=[]
 for i in range(22):
  t=(i-4)*pi/11;x=sin(t);lo=cos(t)
  s=1 if x>0 else -1
  width=[107,96,91,78][j];xx=width*x
  zz=815+[34,15,13,19][j]*-lo+23*x*x-4*gauss((abs(x)-.5)/.27)*(lo<0)
  yy=-[321,323,310,197][j]+[25,21,19,6][j]*x*x
  mw=abs(x)**2.1*[.71,.91,.9,.53][j];jw=(1-mw)*ramp(lo,-.12,.42)*[.82,.98,.99,.84][j]
  w={'head':1-mw-jw,'jaw':jw,'mouth'+side(s):mw}
  a.append(vert((xx,yy,zz),w))
 rr.append(a)
for j in range(4):
 vs=[0,.20,.33,.44,.9]
 stitch(mouth,rr[j],rr[j+1],vs[j],vs[j+1],15,[14,15] if j==2 else [])
socket=hole(rr,2,3,14,16)
throat=rr[-1]
# pair of incisors cut from a single scalloped arch, short rounded bevel
te=chart('teeth',248,847,132,64)
outline=[(0,-334),(6,-338),(24,-337),(33,-332),(36,-325),(35,-314),(28,-309),(0,-305),(-28,-309),(-35,-314),(-36,-325),(-33,-332),(-24,-337),(-6,-338)]
tr=[]
for z,f,dy in [(828,.85,1),(818,1,-5),(784,1,-8),(774,.87,-7)]:
 tr.append([vert((x*f,-327+(y+322)*f*.64+dy,z+(3 if x==0 and z<800 else -abs(x)/11)),'head') for x,y in outline])
loft(te,tr+[vert((0,-335,774),'head')],[.09,.25,.76,.9,1],7)
splitstitch(te,rotate(socket[::-1],4),tr[0],0,.09,3,7)
tong=chart('tongue',392,847,134,92)
tr=[]
for y,z,r,d,t in [(-218,812,34,9,0),(-239,813,36,10,.16),(-266,814,38,10,.63),(-283,814,34,10,.92),(-296,814,24,9,1)]:
 tr.append([vert((r*sin(i*pi/5),y,z+d*cos(i*pi/5)-2*gauss(sin(i*pi/5)/.28)),blend('jaw','tongue',t)) for i in range(10)])
loft(tong,tr+[vert((0,-304,814),'tongue')],[.06,.25,.5,.76,.92,1],5)
splitstitch(tong,rotate(throat[::-1],6),tr[0],0,.06,11,5)
# Swept ear surfaces, carved concavity. coordinate frame turns out, over, then down.
for s in [-1,1]:
 if s==-1:
  ear=chart('sail',6,340,220,281)
  path=[(-170,1,1177,89,64,-.48),(-173,2,1190,109,79,-.47),(-180,3,1212,117,85,-.45),(-188,4,1238,110,76,-.41),(-192,4,1248,85,55,-.34),(-209,7,1281,97,51,-.21),(-218,11,1350,108,55,-.03),(-211,22,1424,112,55,.17),(-191,31,1490,109,50,.36),(-162,38,1547,96,47,.52),(-132,41,1590,76,40,.68),(-106,36,1618,51,31,.77),(-91,31,1630,32,22,.83)]
  end=(-73,20,1642); tt=[0,.057,.095,.139,.186,.212,.309,.427,.557,.68,.787,.877,.94,.974,1]
 else:
  ear=chart('lop',238,340,207,268)
  path=[(165,-7,1179,77,55,.45),(164,-25,1210,80,52,.38),(181,-55,1245,89,50,.58),(208,-101,1260,97,52,.89),(241,-154,1255,104,55,1.2),(269,-202,1231,107,60,1.77),(290,-237,1192,109,64,2.54),(305,-259,1155,108,62,2.81),(318,-269,1112,99,59,2.88),(326,-274,1073,81,51,2.93),(330,-275,1049,53,38,2.98)]
  end=(333,-275,1031);tt=[0,.075,.151,.223,.31,.408,.51,.62,.72,.812,.893,.96,1]
 # base loop starts front center. increasing towards outer side, rear and inside
 root=rotate(hole(h,13,17,10,14),14)
 if s<0:root=rotate(hole(h,13,17,-14,-10)[::-1],1)
 rs=[root];tang=[]
 for j,(x,y,z,r,d,an) in enumerate(path):
  if s==-1:
   u=np.array([cos(an),-.09,-sin(an)]);v=np.array([-.09,-1,0])
  else:
   # inside pink faces down at the fold, then inward, furry back outside
   w=unit(np.subtract((path[j+1][:3] if j<len(path)-1 else end),(path[j-1][:3] if j else (155,-5,1110))))
   u=unit([1,.14,-.46+.63*j/10])
   v=unit(np.cross(u,w));u=unit(np.cross(w,v))
  tang.append((u,v))
  row=[]
  b1,b2='ear1'+side(s),'ear2'+side(s)
  for i in range(16):
   a=i*pi/8
   f=(ramp(j,3,6)*ramp(j,13,10) if s<0 else .36*ramp(j,7,3))
   p=np.array([x,y,z])+u*r*sin(a)+v*(d*cos(a)-d*1.11*f*gauss(sin(a)/.59)*(cos(a)>.1))
   ww=blend('head',blend(b1,b2,ramp(j,1,9)*(.48 if s<0 else .22)),ramp(j,-1,7)*(.67 if s<0 else .13))
   row.append(vert(p,ww))
  rs.append(row)
 # align vertices by position, to avoid twist where ear joins skull
 rs[0]=min([rotate(a,n) for a in [root,root[::-1]] for n in range(16)],key=lambda a:sum(np.linalg.norm(P[i]-P[j]) for i,j in zip(a,rs[1])))
 complete=rs+[vert(end,ww)]
 for j in range(len(rs)):
  stitch(ear,complete[j],complete[j+1],tt[j],tt[j+1],8,[1,2] if s<0 and j in (2,3) else [])
 if s==-1:pomroot=hole(rs,2,4,1,3)
# body
vest=chart('coat',457,340,561,160)
bp=[(236,204,156),(266,222,177),(301,226,190),(316,234,201),(337,235,205),(375,228,202),(414,217,193),(449,206,181),(486,196,166),(522,183,151),(553,165,137),(580,143,123)]
body=[]
for j,(z,r,d) in enumerate(bp):
 row=[]
 for i in range(24):
  a=i*pi/12;x=sin(a)*r;y=-cos(a)*d;zz=z
  zz+= (12*gauss(x/60)*(y>0)+21*gauss(x/34)*(y<0))*gauss((z-322)/49)
  f=abs(sin(a))
  w=blend(blend('hips','spine',ramp(z,265,398)), 'chest',ramp(z,370,515))
  if j>=6:w=blend(w,'shoulder'+side(x),ramp(f,.44,.97)*ramp(z,402,530)*.72)
  if j==0:
   zz-=32*abs(cos(a))**4
   w=blend('hips','leg1'+side(x),ramp(abs(x),0,159)*.48)
  if j in (2,3,4):y-=4*(y<0)
  row.append(vert((x,y,zz),w))
 body.append(row)
for j in range(len(body)-1):
 exclude=({4,5,6,7,16,17,18,19} if 6<=j<10 else set())|({11,12} if 1<=j<4 else set())
 stitch(vest,body[j],body[j+1],1-(bp[j][0]-236)/344,1-(bp[j+1][0]-236)/344,12,exclude)
# cotton tail
tail=chart('tail',6,935,221,83)
rs=[rotate(hole(body,1,4,11,13),1)]
for j,(y,z,r) in enumerate([(216,298,53),(238,295,83),(283,302,92),(321,306,80),(347,309,53)]):
 rs.append([vert((-sin(i*pi/5)*r,y,z-cos(i*pi/5)*r*1.02),blend('hips','tail1',.02+.025*j)) for i in range(10)])
loft(tail,rs+[vert((0,360,312),blend('hips','tail1',.13))],[0,.13,.33,.53,.73,.9,1],5)
# legs divide at a saddle from front to rear
cross=[vert((0,y,z),'hips') for y,z in [(-79,178),(0,167),(79,178)]]
for s in [-1,1]:
 leg=chart('leg'+side(s),6 if s<0 else 274,633,256,202)
 rs=[[body[0][(s*i)%24] for i in range(13)]+cross[::-1]]
 l1,l2,ft,toe=[k+side(s) for k in ('leg1','leg2','foot','toe')]
 lp=[(195,112,-7,100,114),(166,114,-12,89,99),(137,116,-8,81,87),(111,117,-12,80,88),(102,123,-40,91,117),(91,129,-65,105,145),(73,132,-74,117,161),(46,133,-76,120,164),(21,133,-75,116,159),(5,133,-74,102,148),(0,133,-73,80,113)]
 for j,(z,x,y,r,d) in enumerate(lp):
  row=[]
  for i in range(16):
   a=i*pi/8
   if j<4:a=(1-ramp(j,-1,3))*(i*pi/8-pi/4)+ramp(j,-1,3)*a
   xx=sin(a)*r;yy=-cos(a)*d
   zz=z
   if j>=4:
    xx*=1+.18*cos(a);xx-=.107*yy
    if j in [4,5,6]:zz+=-cos(a)*[0,0,0,0,3,9,6][j]
    if i in (1,15):yy+=5
   p=(s*(x+xx),y+yy,zz)
   w=blend(blend(l1,l2,ramp(z,233,105)),blend(ft,toe,ramp(-p[1],86,177)*.9),ramp(z,153,49))
   if j==0:w=blend(w,'hips',.19)
   row.append(vert(p,w))
  rs.append(row)
 loft(leg,rs+[vert((s*132,-73,0),ft)],[0,.146,.23,.318,.39,.47,.57,.648,.72,.79,.853,.92,1],8)
for s in [-1,1]:
 name=side(s)
 arm=chart('arm'+name,542 if s<0 else 786,620,232,197)
 base=hole(body,6,10,4,8) if s>0 else hole(body,6,10,16,20)
 a1,a2,hand,fi,thu=[x+name for x in ('arm1','arm2','hand','fingers','thumb')]
 rs=[]
 ap=[(224,-1,496,68,60),(252,-2,469,64,62),(274,-6,451,62,60),(294,-10,430,61,58),(315,-16,405,62,60),(341,-26,378,60,55),(356,-32,360,59,51),(371,-36,344,70,49),(388,-41,327,77,47),(404,-44,309,77,43)]
 for j,(x,y,z,r,d) in enumerate(ap):
  t=ramp(j,0,7)
  U=unit([.585*t,1-.275*t,.364*t]);V=unit([.62-.158*t,-.667*t,.78-.195*t])
  T=unit([.667,-.174,-.725])
  row=[]
  for i in range(12):
   a=pi*i/6
   p=np.array([x,y,z])-cos(a)*r*U+sin(a)*d*V
   if j==9:p+=T*5*sin(a)**2
   p[0]*=s
   w=blend(blend(a1,a2,ramp(j,.55,5.9)),hand,ramp(j,4,8))
   if j<=1:w=blend(w,'shoulder'+name,(.55 if not j else .23))
   if j>=8:w=blend(hand,fi,[.13,.44][j-8])
   row.append(vert(p,w))
  rs.append(row)
 base=min([rotate(z,n) for z in [base,base[::-1]] for n in range(16)],key=lambda z:sum(np.linalg.norm(P[z[round(k*16/12)%16]]-P[i]) for k,i in enumerate(rs[0])))
 splitstitch(arm,base,rs[0],0,.111,8,6)
 vv=[.111,.213,.364,.472,.58,.71,.786,.856,.937,1]
 for j in range(len(rs)-1):stitch(arm,rs[j],rs[j+1],vv[j],vv[j+1],6,[11,0] if 6<=j<8 else [])
 # Thumb branches from the radial side of the mitten
 thumb=chart('thumb'+name,541 if s<0 else 786,829,90,94)
 rr=[hole(rs,6,8,-1,1)]
 U1=unit([.98,-.082,.176]);V1=unit([.176,.754,-.633])
 for j,(x,y,z,r) in enumerate([(330,-109,311,28),(327,-129,293,28),(327,-143,276,24),(327,-150,264,16)]):
  row=[]
  for i in range(8):
   p=np.array([x,y,z])+r*(cos(i*pi/4)*U1+sin(i*pi/4)*V1)
   p[0]*=s;row.append(vert(p,blend(hand,thu,[.45,.79,.97,1][j])))
  rr.append(row)
 rr[0]=align(rr[0],rr[1])
 loft(thumb,rr+[vert((s*326,-152,256),thu)],[0,.28,.56,.78,.93,1],4)
 # shared webbing, three knuckles, three tapered tips
 l=rs[-1];o=np.array(ap[-1][:3]);S=np.array([s,1,1])
 l1=vert((o-24*U+6*T)*S,blend(hand,fi,.5));l2=vert((o+24*U+7*T)*S,blend(hand,fi,.5))
 for f,base in enumerate([[l[0],l[1],l[2],l1,l[10],l[11]],[l1,l[2],l[3],l[4],l2,l[8],l[9],l[10]],[l2,l[4],l[5],l[6],l[7],l[8]]]):
  k=chart('digit'+str(f)+name,(541 if s<0 else 786)+f*80,935,70,83)
  rr=[base];n=len(base)
  for j,(t,r,d) in enumerate([(23,22,33),(43,22,30),(55,17,24)]):
   row=[]
   for i in range(n):
    a=i*2*pi/n
    p=o+T*(t*(.85 if f==2 else 1))+U*((f-1)*49-r*cos(a))+V*(sin(a)*d-10*(t/55)**2)
    row.append(vert(p*S,blend(hand,fi,[.74,.95,1][j])))
   rr.append(row)
  rr[0]=align(base,rr[1])
  loft(k,rr+[vert((o+T*(54 if f==2 else 65)+U*(f-1)*48-13*V)*S,fi)],[0,.32,.63,.85,1],n//2)
# The two rolls of wool bridge skull and jacket. Both cut edges share positions and weights.
sc=chart('scarf',457,512,561,96)
rs=[body[-1]]
for j,(z,r,d) in enumerate([(563,179,149),(576,203,185),(600,213,191),(620,199,177),(640,224,193),(662,227,193),(677,215,180)]):
 row=[]
 for i in range(24):
  a=i*pi/12
  p=(r*sin(a),-d*cos(a),z+4*sin(a*2+.3)+4*sin(a+.6)*cos(j*.64))
  w=blend(blend('chest','neck',.29), 'head',ramp(j,-2,8)*.82+.04)
  row.append(vert(p,w))
 rs.append(row)
for j in range(len(rs)-1):
 vs=[1,.91,.815,.66,.52,.37,.21,.1]
 stitch(sc,rs[j],rs[j+1],vs[j],vs[j+1],12,[1,2] if 1<=j<3 else [])
splitstitch(sc,rs[-1],h[0],.1,0,12,20)
# Hanging scarf end
tab=chart('tab',643,829,131,94)
tr=[hole(rs,1,3,1,3)]
for j,(x,y,z,ww,dd) in enumerate([(102,-184,557,54,27),(112,-199,510,55,25),(128,-212,462,61,25),(135,-217,435,62,24),(137,-216,424,53,18)]):
 row=[]
 for i in range(8):
  a=i*pi/4
  u=np.sign(sin(a))*abs(sin(a))**.53*ww
  v=np.sign(cos(a))*abs(cos(a))**.58*dd
  row.append(vert((x+.922*u+.39*v,y+.39*u-.922*v,z+.24*u),blend('chest','neck',.21-.042*j)))
 tr.append(row)
tr[0]=align(tr[0],tr[1])
loft(tab,tr+[vert((136,-216,421),'chest')],[0,.16,.43,.70,.85,.955,1],4)
# cuff pom
pom=chart('pom',239,951,226,67)
rr=[]
for j in range(1,7):
 row=[]
 for i in range(12):
  t=j*pi/7;a=pi*i/6+.07*(j%2)
  r=73*(1+.055*sin(i*2.41+j*4.05))
  row.append(vert((-99+sin(a)*sin(t)*r,-123-cos(a)*sin(t)*r,1267-cos(t)*r),blend('head','ear1.R',.22)))
 rr.append(row)
stitch(pom,rr[0],vert((-99,-123,1194),blend('head','ear1.R',.22)),1/7,0,6)
for j in range(5):stitch(pom,rr[j],rr[j+1],(j+1)/7,(j+2)/7,6,{6,7} if j in (1,2) else [])
stitch(pom,rr[5],vert((-99,-123,1340),blend('head','ear1.R',.22)),6/7,1,6)
knot=chart('knot',888,829,116,87)
clipring=hole(rr,1,3,6,8)
stitch(knot,pomroot,align(clipring,pomroot),0,1)

team={'tab','pom','scarf','knot'}
# Eliminate construction points, consistently orient through shared edges
used=sorted(set(i for k,q,u in F for i in q));mapping={i:j for j,i in enumerate(used)}
P=np.array([P[i] for i in used]);W=[W[i] for i in used]
F=[(k,[mapping[i] for i in q],u) for k,q,u in F]
edges=defaultdict(list)
for j,(k,q,u) in enumerate(F):
 for a,b in zip(q,q[1:]+q[:1]):edges[tuple(sorted([a,b]))].append((j,a<b))
assert all(len(v)==2 for v in edges.values())
todo=set(range(len(F)));shells=[]
while todo:
 flip={next(iter(todo)):False};wait=list(flip)
 while wait:
  j=wait.pop();todo.remove(j);q=F[j][1]
  for a,b in zip(q,q[1:]+q[:1]):
   for k,t in edges[tuple(sorted([a,b]))]:
    if k!=j and k not in flip:flip[k]=flip[j]^(t==(a<b));wait.append(k)
 vol=sum(np.linalg.det(P[F[i][1]])*(-1 if v else 1) for i,v in flip.items())
 for i,v in flip.items():
  if v^(vol<0):
   k,q,u=F[i];F[i]=(k,q[::-1],u[::-1])
 shells.append(len(flip))
tris=np.array([q for k,q,u in F])
def normals(P):
 a,b,c=P[tris].transpose(1,0,2);nf=np.cross(b-a,c-a)
 nf/=np.maximum(.00001,np.linalg.norm(nf,axis=1,keepdims=True))
 N=np.zeros_like(P)
 for i in tris.T:np.add.at(N,i,nf)
 return N/np.maximum(.00001,np.linalg.norm(N,axis=1,keepdims=True))
# Relax paper patterns over shared loops, keeping landmark positions.
data=defaultdict(dict)
for k,q,uv in F:
 for i,(u,v) in zip(q,uv):data[k][i]=(u,v)
def relax(mask,n,factor=.5,weights=0):
 nbr=defaultdict(set)
 for a,b in edges:
  if a in mask:nbr[a].add(b)
  if b in mask:nbr[b].add(a)
 for _ in range(n):
  pt=P.copy();wt=W.copy()
  for i,nb in nbr.items():
   if factor: P[i]=pt[i]*(1-factor)+pt[list(nb)].mean(axis=0)*factor
   if weights:
    w=Counter()
    for j in nb:
     for key,y in wt[j].items():w[key]+=y/len(nb)
    r=blend(wt[i],w,weights);W[i]={key:y/sum(r.values()) for key,y in r.items()}
for s in (-1,1):
 for i,(u,v) in data['arm'+side(s)].items():
  if v==0:
   a=2*pi*(u-.5)
   P[i]=(s*(179-10*sin(a)),-70*cos(a),490+65*sin(a))
  if 0<v<.16:P[i,0]+=s*29*max(0,-sin(2*pi*(u-.5)))
 for i,(u,v) in data['sail' if s<0 else 'lop'].items():
  if v==0:
   a=2*pi*(u-.5)
   P[i]=(s*172+92*sin(a),3-77*cos(a),1138-s*53*sin(a))
 relax({i for i,(u,v) in data['sail' if s<0 else 'lop'].items() if v<.085},2,.43)
 relax({i for i,(u,v) in data['arm'+side(s)].items() if v<.36},3,.52,.46)
 relax({i for i,(u,v) in data['thumb'+side(s)].items() if v<.5},2,.52,.13)
 relax({i for k in data if k.startswith('digit') and k.endswith(side(s)) for i,(u,v) in data[k].items() if v<.4},2,.41,.08)
 relax({i for i,(u,v) in data['leg'+side(s)].items() if v<.43},2,.3,.36)
relax(set(data['scarf']),2,0,.29)
relax({i for i,(u,v) in data['tail'].items() if v<.23},2,.39)
# broaden the wrist; transition from shoulder yoke to tussock of fur on the arm
for s in (-1,1):
 for i,(u,v) in data['arm'+side(s)].items():
  a=2*pi*(u-.5)
  if v>.68:
   P[i]+=np.array([.46*s,-.667,.585])*sin(a)*(5+6*gauss((v-.92)/.11))
  if .17<v<.69:
   P[i]+=np.array([.46*s,-.667,.585])*sin(a)*(6*gauss((v-.47)/.18))
   w2=np.interp(v,[.17,.35,.47,.58,.69],[0,.11,.23,.84,1])
   W[i]=blend(blend('arm1'+side(s),'arm2'+side(s),w2),'shoulder'+side(s),.19*ramp(v,.39,.19))
 for i,(u,v) in data['leg'+side(s)].items():
  if v>.59:continue
  x,y,z=P[i]
  h=z+max(0,-y-100)*-.16
  b=[62,82,104,130,154,190,226,254]
  hips=np.interp(h,b,[0,0,.036,.086,.2,.395,.78,1])
  thigh=np.interp(h,b,[0,.04,.17,.31,.52,.50,.2,0])
  shin=np.interp(h,b,[0,.12,.36,.51,.28,.105,.02,0])
  wt={'hips':hips,'leg1'+side(s):thigh,'leg2'+side(s):shin,'foot'+side(s):max(0,1-hips-thigh-shin)}
  W[i]=blend('hips',wt,ramp(abs(x),0,42))
  if y < -105 and z<106:W[i]=blend(W[i],'toe'+side(s),ramp(-y,109,188)*.85)
  if v>=.46:P[i,2]+=6*gauss((y+158)/77)
 for i,(u,v) in data['sail' if s<0 else 'lop'].items():
  if v==0:
   P[i][1]*=.75
   P[i][2]+=13
  elif v<.26:
   P[i][2]+=17*ramp(v,.26,.10)
 if s>0:
  for i,(u,v) in data['lop'].items():
   P[i][1]+=48*ramp(v,.35,.91)
   P[i][0]-=16*ramp(v,.38,.95)
   P[i][2]-=26*ramp(v,.4,.94)
 else:
  for i,(u,v) in data['sail'].items():
   P[i][1]*=1+.31*ramp(v,.23,.51)
   P[i][0]-=17*gauss((v-.57)/.21)
   P[i][2]-=7*ramp(v,.91,1)
for i,(u,v) in data['pom'].items():P[i]+=np.array([6,-13,8])
# stable neck in a deep bow
for i,(u,v) in data['scarf'].items():
 x,y,z=P[i]
 w=blend(blend('head','neck',ramp(v,0,.48)),'chest',ramp(v,.47,1))
 W[i]=blend(w,'head',.14*ramp(v,.79,.29))
 if .01<v<.98:P[i,:2]*=(1+.046*sin(pi*v)**2)
 if v==1:P[i,2]=549
 if v>.87:P[i,2]+=6*(v!=1)
for i,(u,v) in data['tab'].items():
 if i not in data['scarf']:
  P[i][1]-=14*gauss((v-.21)/.21)
  P[i]+=np.array([-49,4,45])*ramp(v,0,.83)
  W[i]=blend('neck','chest',ramp(v,-.15,.63))
# round cheek silhouette and bring the bottom of the cheek into the jaw
for i in set(data['face'])|set(data['back']):
 x,y,z=P[i]
 P[i,2]+=10*gauss((z-730)/41)*gauss((abs(x)-284)/76)
 P[i,0]*=1+.042*gauss((z-843)/61)
 if y<-115:
  P[i,1]-=15*gauss((z-985)/63)*gauss((abs(x)-127)/100)+18*gauss((z-765)/52)*gauss(x/202)
for i,(u,v) in data['coat'].items():
 x,y,z=P[i]
 if z<422:
  P[i,2]+=12*gauss((z-320)/68)*gauss((abs(x)-200)/47)
  P[i,0]*=1-.045*gauss((z-298)/51)
  P[i,1]*=1-.042*gauss((z-312)/50)
 if z>396:P[i,1]*=.965
for i,(u,v) in data['tongue'].items():
 P[i][2]+=2
for i,(u,v) in data['teeth'].items():
 if i not in data['lips']:
  P[i][1]-=3
  P[i][0]*=1.08

for i,(u,v) in data['tongue'].items():
 if i in data['lips']:continue
 x,y,z=P[i]
 W[i]=blend(blend('head','jaw',.51),W[i],ramp(v,.1,.78)*.97)
 if v<.9:P[i][2]-=1
for i,(u,v) in data['lips'].items():
 if v>.42:
  x,y,z=P[i];P[i][2]+= (4 if z>820 else -6)*gauss(x/59)
for i,(u,v) in data['knot'].items():W[i]=blend('head','ear1.R',.20)
for i,(u,v) in data['pom'].items():W[i]=blend('head','ear1.R',.20)
# tension at the shoulder, hip and ribbing
for i,(u,v) in data['scarf'].items():
 W[i]=blend('chest','head',.90*ramp(v,1.10,-.08)+.02)
 if 0<v<1: W[i]=blend(W[i],'neck',.32*sin(pi*v))
for i,(u,v) in data['coat'].items():
 x,y,z=P[i]
 if i not in data['scarf'] and z>440:
  W[i]=blend(W[i],'chest',.42*ramp(z,438,551))
for i,(u,v) in data['tail'].items():
 if v>0:
  P[i,1]-=22*ramp(v,.04,1)
  P[i,2]-=17*ramp(v,0,.55)
for s in [-1,1]:
 for i,(u,v) in data['arm'+side(s)].items():
  if v==0:
   W[i]=blend(W[i],'arm1'+side(s),.19)
  if v<.35 and v>0:
   a=sin((u-.5)*2*pi)
   W[i]=blend(W[i],'arm1'+side(s),max(0,.32-.26*a))
   P[i,0]+=s*6*ramp(-a,0,1)
  if v>.76:
   # full mitten heel
   P[i,0]+=s*3
 for i,(u,v) in data['leg'+side(s)].items():
  x,y,z=P[i]
  if z<142 and abs(x)>14:
   P[i][0]=s*(126+(abs(x)-126)*.956)
   P[i][1]+=(5 if y<0 else -5)*ramp(abs(y),15,120)
# Shrinkage at the toe and around the arm openings
relax({i for k in ('arm.L','arm.R') for i,(u,v) in data[k].items() if v<.353},1,.21,.18)
for s in (-1,1):
 for i,(u,v) in data['leg'+side(s)].items():
  x,y,z=P[i]
  if 75<z<220 and abs(x)>15:
   aa=gauss((z-139)/45)
   W[i]=blend(W[i],'leg1'+side(s),.31*aa*ramp(y,-199,-87))
 for i,(u,v) in data['arm'+side(s)].items():
  if v==0:
   W[i]=blend(W[i],'shoulder'+side(s),.3)
# Face and ear finish
for i in set(data['face'])|set(data['back']):
 x,y,z=P[i]
 if z>1190:P[i,2]=min(1200,z)
 if y<0:
  P[i,1]-=13*gauss((z-870)/27)*gauss(x/44)
for i,(u,v) in data['sail'].items():
 t=ramp(v,.78,1)
 P[i][2]+=18*t
 P[i][0]+=15*t
for i,(u,v) in data['lop'].items():
 t=ramp(v,.63,1)
 P[i]+=np.array([4,-9,-17])*t
for i,(u,v) in data['teeth'].items():
 if v==.09:
  P[i][2]-=5
  P[i][1]-=1
 if v==.25:P[i][2]-=3
 if v>.74:
  P[i][1]+=1
  P[i][2]+=2+3*gauss((abs(P[i][0])-32)/5)
for i,(u,v) in data['lips'].items():
 if v==.2 and P[i][2]>842:P[i][1]-=7*gauss(P[i][0]/50)
# Turn under the tips of the ears and taper the tail into the rump
for i,(u,v) in data['sail'].items():
 if v>=.94:
  P[i][0]+=10*ramp(v,.94,1)
  P[i][2]+=10*ramp(v,.94,1)
  if v>=.974:P[i][0]-=3
for i,(u,v) in data['tail'].items():
 P[i,1]+=13*ramp(v,.3,1)
# Toe volume, landing surface and ankle blend
for s in [-1,1]:
 for i,(u,v) in data['leg'+side(s)].items():
  x,y,z=P[i]
  toe=ramp(-y,75,175)
  if .42<v<.85:
   P[i][2]+=10*toe*gauss((z-87)/34)
   W[i]=blend(W[i],blend('foot'+side(s),'toe'+side(s),.9*toe),.78*toe)
  if .2<v<.585:
   W[i]=blend(W[i],'leg1'+side(s),.21*gauss((z-107)/27)*(1-toe))
   P[i][0]+=(x-118*s)*.087*gauss((v-.36)/.1)
  if .32<v<.68:P[i][1]+=7*ramp(y,-15,80)
 for i,(u,v) in data['thumb'+side(s)].items():
  P[i][1]-=4*ramp(v,.05,.55)

for s in [-1,1]:
 for i,(u,v) in data['leg'+side(s)].items():
  x,y,z=P[i]
  q=ramp(abs(x),0,39)
  if v>.43:
   ratio=.43-.23*ramp(-y,84,224)
   ratio*=.35+.65*ramp(z,-14,92)
   W[i]=blend(W[i],'leg1'+side(s),ratio*q)
  else: W[i]=blend(W[i],'leg1'+side(s),.42*ramp(v,0,.34)*q)
from features import sculpt_face
original_surface=P.copy()
original_weights=W.copy()
sculpt_face(P,W,mapping,data,gauss,ramp,blend,side)
W=[{b:n/sum(w.values()) for b,n in w.items() if n>0} for w in W]
# Woven tag stitched down back of scarf, on the body material. Split UV border
# is intact, even where the knitted panels have different counts across them.
chart('keeper',477,951,50,67)
for j,(k,q,uv) in enumerate(F):
 if k!='scarf':continue
 t=uv[:,0];du=np.where(t>.5,t-1,t)
 if abs(du.mean())<1./24+.000001:
  F[j]=('keeper',q,np.stack([np.clip(.5+du*10,0,1),uv[:,1]],1))

N=normals(P)
fixed={i for k in data if k not in ('face','lips','teeth','tongue') for i in data[k]}
assert all(np.array_equal(original_surface[i],P[i]) for i in fixed)
assert np.allclose(N[list(fixed)],normals(original_surface)[list(fixed)],rtol=0,atol=1e-10)
assert all(W[i]=={b:w/sum(original_weights[i].values()) for b,w in original_weights[i].items() if w>0} for i in fixed)
if __name__=='__main__':print(len(P),len(F),shells,Counter(k for k,q,u in F))

# Four extra pixels above the lip border keep the muzzle out of the
# JPEG chroma block shared with the feet. The original UVs are retained
# separately to reproduce the exact pre-revision appearance in the proof.
original_charts=charts.copy()
for k in ('lips','teeth','tongue'):
 x,y,w,h=charts[k]
 charts[k]=(x,y+4,w,h-4)
