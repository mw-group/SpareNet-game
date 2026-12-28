"""Control cages. Distances here are laid out in the drawing's coordinate system,
with the standing plane at row 996. All joins share their boundary loops."""
import numpy as np
from math import pi, sin, cos, exp, atan2, sqrt, radians
V=[]; F=[]; W=[]; UV=[]; parts=[]; atlas={}
def vertex(x,y,t,w):
 i=len(V)
 V.append([x,y,t])
 W.append(w if type(w)==dict else {w:1})
 return i
def mix(a,b,u):
 return {a:1-u,b:u}
def face(ids,uv,part):
 F.append(list(ids))
 UV.append(list(uv))
 parts.append(part)
def ring(n,fn):
 return [vertex(*fn(i*2*pi/n,i)) for i in range(n)]
def grid(part,rect,rows,levels,seam=None,skip=None,us=None):
 n=len(rows[0])
 if seam==None: seam=n//2
 l,r,a,b=rect
 atlas[part]=rect
 y=[a+(b-a)*s for s in levels]
 u=us if us else [i/n for i in range(n+1)]
 for j in range(len(rows)-1):
  for ii in range(n):
   i=(ii+seam)%n; k=(i+1)%n
   if skip and skip(i,j):continue
   idx=[rows[j][i],rows[j][k],rows[j+1][k],rows[j+1][i]]
   x,X=l+(r-l)*u[ii],l+(r-l)*u[ii+1]
   uv=[(x,y[j]),(X,y[j]),(X,y[j+1]),(x,y[j+1])]
   if idx[2]==idx[3]:
    idx.pop(); uv.pop(); uv[-1]=((x+X)/2,y[j+1])
   if idx[0]==idx[1]:
    idx.pop(0); uv.pop(0); uv[0]=((x+X)/2,y[j])
   face(idx,uv,part)
def patch(loops,part,cx,cy,rx,ry,radii,offset=0):
 # radial islands
 n=len(loops[0]); atlas[part]=(cx-rx,cx+rx,cy-ry,cy+ry)
 def polar(i,f):
  a=i*2*pi/n+offset
  return cx+rx*sin(a)*f,cy-ry*cos(a)*f
 for j in range(1,len(loops)):
  for i in range(n):
   k=(i+1)%n
   ix=[(j-1,i),(j-1,k),(j,k),(j,i)]
   if len(loops[j])==1: ix.pop()
   face([loops[p][q%len(loops[p])] for p,q in ix],[polar(q,radii[p]) for p,q in ix],part)
def norm(v):
 return [(y-v[0])/(v[-1]-v[0]) for y in v]
def gauss(x,s):
 return exp(-(x/s)**2)

# cheek, brow, chin and occiput. Front contours have closer edge loops.
head=[]
def headpt(a,i,j):
 m=i if i<=12 else i-24
 k=abs(m)
 f=cos(a); s=sin(a)
 x,y,t=0,0,0
 # ring profiles from top of fringe through jawline
 height=[191,211,235,263,280,298,310,324,343,361,373,378]
 width=[89,100,103,96,89,85,82,81,74,61,42,38]
 radius=[95,106,109,108,106,102,100,96,91,78,60,43]
 shift=[0,0,0,-3,-5,-6,-9,-11,-14,-17,-18,-8]
 t=height[j]
 x=width[j]*s
 y=shift[j]-radius[j]*f
 if k<=6 and j>=1:
  # profiles of features; flatten the front planes, break at temple
  xs=[[0,22,44,62,79,96,100],[0,21,43,61,75,94,103],
      [0,23,43,60,75,87,96],[0,24,45,62,75,83,89],
      [0,24,45,62,74,79,85],[0,23,44,61,73,78,82],
      [0,22,42,60,71,77,81],[0,21,41,56,66,72,74],
      [0,18,35,47,54,59,61],[0,12,23,31,37,40,42],[0,10,19,27,33,36,38]]
  ys=[[-105,-106,-99,-88,-73,-44,-3],[-112,-110,-105,-93,-71,-45,-1],
      [-115,-108,-103,-91,-74,-46,-4],[-120,-112,-110,-98,-75,-49,-13],
      [-119,-117,-112,-100,-77,-46,-19],[-124,-121,-116,-102,-79,-46,-18],
      [-111,-110,-106,-95,-73,-41,-14],[-107,-107,-102,-89,-70,-41,-13],
      [-99,-98,-89,-80,-61,-39,-17],[-78,-76,-72,-62,-51,-37,-20],
      [-50,-49,-45,-37,-29,-18,-8]]
  x=xs[j-1][k]*(1 if m>=0 else -1)
  y=ys[j-1][k]
 if j==0:
  # tilted lower edge of the toque with a lock spilling over it
  x=3+87*s; y=2-93*f
  t=203+19*s-14*f
  if -5<=m<=1:
   x,y,t={-5:(-85,-32,186),-4:(-85,-59,180),-3:(-71,-91,178),-2:(-50,-106,169),-1:(-29,-113,157),0:(-5,-106,166),1:(22,-91,193)}[m]
 if j==1:
  t=222+14*s-13*f
  if -6<=m<=2:
   x,y,t={-6:(-107,-11,212),-5:(-104,-55,197),-4:(-92,-86,191),-3:(-69,-109,205),-2:(-48,-121,196),-1:(-27,-125,178),0:(-6,-113,186),1:(18,-102,201),2:(40,-92,211)}[m]
 if j==2:
  t+=7*s-10*f+7
  if m<=-4 and m>=-7:
   x+=-10 if m==-5 else (-5 if m==-6 else 0)
   t-=6 if m==-5 else 0
  if -4<=m<=1: t=[227,225,220,210,209,218][m+4]
 if j==3 and k<=2:
  x=[0,15,40][k]*(1 if m>=0 else -1)
  t=[261,274,262][k];y=[-119,-114,-107][k]
 if j==4 and k>0 and k<=2: t=[0,284,282][k]
 if j==4 and k==1:y=-116
 if j==5 and k==1:y=-119
 if j==6 and k<=3:
  t=[312,311,306,296][k]
  if k==3:t=306
  y=[-128,-129,-122,-104][k]
 if j==7 and k<=2:
  y=[-114,-110,-104][k]
 if j==8 and k<=2:
  y=[-111,-109,-100][k]
 if j==9 and k<=2:
  y=[-106,-103,-94][k]
 if j>=3 and k>=6:
  t-=(0,0,0,1,2,0,0,-2,0,5,13,9)[j]*(-f)
  if k>6 and j<9:
   w=4.6*sin(7*a+t*.067)
   x+=s*w; y-=f*w
 if j in [9,10,11]: t-=(1-f)*[2,3,0][j-9]
 return x,y,t,'head' if j<11 else mix('head','neck',.24)
for j in range(12):
 head.append(ring(24,lambda a,i:headpt(a,i,j)))
def remove_patch(i,j):
 return ((i in (0,23) and j in (3,4)) or (i in (5,6,17,18) and j in (4,5,6)))
hu=[0,19,39,59,80,103,128,157,193,228,266,305,342]
hu=[x/684 for x in hu]+[1-x/684 for x in hu[-2::-1]]
grid('head',(6,690,6,276),head,norm([0,30,64,104,126,151,170,190,215,239,257,270]),skip=remove_patch,us=hu)
# Nose bridge and rounded tip, integrated with the nasolabial folds
def loop(rect,rows):
 l,r,a,b=rect
 return ([rows[a][i] for i in range(l,r)]+[rows[j][r] for j in range(a,b)]+[rows[b][i] for i in range(r,l,-1)]+[rows[j][l] for j in range(b,a,-1)])
nose=loop((-1,1,3,5),head)
# Give the outer loop a little more room under the nose
for i in (-1,0,1): V[head[5][i]][2]=302
n1=[vertex(x,y,t,'head') for x,y,t in [(-13,-132,277),(0,-135,268),(13,-132,277),(20,-132,288),(16,-132,296),(0,-138,300),(-16,-132,296),(-20,-132,288)]]
n2=[vertex(x,y,t,'head') for x,y,t in [(-10,-145,281),(0,-147,278),(10,-145,281),(14,-144,287),(10,-143,292),(0,-146,294),(-10,-143,292),(-14,-144,287)]]
patch([nose,n1,n2,[vertex(0,-149,286,'head')]],'nose',763,822,62,54,[1,.68,.38,0],-pi/4)
for side in [-1,1]:
 ear=loop((5,7,4,7),head) if side==1 else loop((-7,-5,4,7),head)
 if side==-1: ear=[ear[(2-i)%10] for i in range(10)]
 # ear area
 for q,i in enumerate(ear):
  x,y,t=V[i]
  if q in (0,1,2): t-=7
  if q in (5,6,7): t+=3
  if q in (9,8): y=-32
  if q in (3,4): y=11
  if q==2:y=7
  if q==5:y=5
  if q in (0,7,8,9):
   x-=1.7*side
   y=[-33,-28,-30,-31][[0,7,8,9].index(q)]
  if q in (0,2): t+=6
  if q in (5,7): t-=5
  if q in (2,5): y=1
  V[i]=[x,y,t]
 e1=[vertex(x*side,y,t,'head') for x,y,t in [(89,-40,278),(98,-24,272),(103,-13,279),(105,-2,295),(99,-6,312),(92,-12,320),(87,-22,328),(81,-34,320),(80,-39,310),(81,-42,295)]]
 e2=[vertex(x*side,y,t,'head') for x,y,t in [(94,-37,282),(103,-29,278),(111,-22,283),(113,-21,294),(110,-22,308),(102,-25,319),(91,-31,324),(85,-35,319),(85,-36,307),(87,-36,295)]]
 patch([ear,e1,e2,[vertex(97*side,-26,298,'head')]],'ear'+str(side),880 if side>0 else 976,821,41,53,[1,.75,.56,0],-pi/4)
# crown: flattened and folded peak, corrugated puff, inset band
def chef(a,i,j):
 s,f=sin(a),cos(a)
 m=i if i<=12 else i-24
 t,rx,ry,cx,cy=[(30,52,51,35,5),(48,101,94,31,5),(75,125,119,28,3),(103,125,120,25,1),(127,110,105,20,1),(133,89,90,15,1),(166,85,87,8,2),(171,90,94,7,2),(196,91,97,3,2)][j]
 w=(cos(a*8+j*.49+.5)+.36*sin(3*a+.7)+.26*sin(5*a))*[3,7,9,8,6,1,0,0,0][j]
 x=(rx+w)*s+cx; y=cy-(ry+w)*f
 t+=s*rx*.238-f*ry*.134+(-w*.65 if j<=2 else w*.35)
 if j==0:t-=4*f
 if j==4:t-=9
 if j==5:t-=7
 if j in [6,7,8] and -4<=m<=0:
  t+=({-4:1,-3:2,-2:1,-1:-9,0:-5}[m]*[.6,1,1][j-6])
 if j==8:
  if -5<=m<=1:
   tx,ty,tt=V[head[0][i]]
   x=.45*x+.55*tx
   y=ty+5
   t=tt-5
  else:t=V[head[0][i]][2]-7
 return x,y,t,'head'
top=vertex(36,6,21,'head')
hat=[[top]*24]+[ring(24,lambda a,i:chef(a,i,j)) for j in range(9)]+[head[0]]
grid('hat',(6,690,286,489),hat,norm([0,32,70,99,122,142,155,176,181,199,204]))
print('head',len(V))
# Body. The collar rises into the neck; sides branch at the armholes.
def transition(aa,bb,part,rect):
 l,r,a,b=rect
 i=j=0; m=len(aa); n=len(bb)
 atlas[part]=rect
 while i<m or j<n:
  diff=(i+1)/m-(j+1)/n
  ii=i+(diff<.5/n-1e-6); jj=j+(diff>-.5/n+1e-6)
  p=[(aa[(i+m//2)%m],(l+(r-l)*i/m,a))]
  if ii!=i:p.append((aa[(ii+m//2)%m],(l+(r-l)*ii/m,a)))
  if jj!=j:p.append((bb[(jj+n//2)%n],(l+(r-l)*jj/n,b)))
  p.append((bb[(j+n//2)%n],(l+(r-l)*j/n,b)))
  face([v for v,uv in p],[uv for v,uv in p],part)
  i,j=ii,jj
def bod(a,i,j):
 f,s=cos(a),sin(a)
 k=min(i,20-i)
 t,rx,ry,cy=[(380,39,40,-5),(385,55,56,-5),(396,65,66,-4),(407,63,66,-3),(401,81,64,0),(392,110,70,0),(449,116,77,-1),(495,103,77,-3),(528,112,82,-5),(562,119,88,-6),(573,116,89,-7),(595,119,92,-6),(608,114,88,-4),(640,122,91,-4)][j]
 x=rx*s;y=-ry*f+cy
 if j in (0,1,2,3):
  t=[383,389,398,406][j]+[6,7,9,11][j]*f
  if k==0:y-=[0,4,11,11][j]
 if j in [4,5,6,7]:
  t+=[0,0,0,0][j-4]+(f*f)*[21,41,12,0][j-4]
  if k==0:
   y-=[21,13,4,4][j-4]
   t+=[0,8,0,0][j-4]
  if k in (3,4,5,6,7):
   idx=min(k,10-k)-3
   if j==4:
    x=(1 if s>0 else -1)*[65,78,83][idx]
    t=[399,394,393][idx]
   if j==5:
    x=(1 if s>0 else -1)*[86,102,113][idx]
    y=(-1 if k<=5 else 1)*[46,26,0][idx]
    t=[409,399,396][idx]
   if j==6:
    x=(1 if s>0 else -1)*[86,104,112][idx]
    y=(-1 if k<=5 else 1)*[58,34,0][idx]
    t=449
   if j==7:
    x=(1 if s>0 else -1)*[80,90,92][idx]
    y=(-1 if k<=5 else 1)*[47,26,0][idx]
    t=[467,479,483][idx]
 if j==4 and k>=2 and k<=8:
  t=[416,410,403,399,402,406,411][k-2]
  y-=4 if k<5 else -4
 if j==5 and 2<=k<=8:
  t=[430,420,411,405,411,420,430][k-2]
 if j==3 and k in [2,3,4,5,6,7]:
  x*=1.072
  t-=3
 if j in [8,9,10,11,12,13]:
  # full front with broad planar apron face
  if k<=4:
   x=(1 if s>0 else -1)*[0,.274,.543,.792,.93][k]*rx
   y=cy-ry*[1.04,1.02,.95,.82,.59][k]
  if j>=8 and j<=11:
   y+=5*gauss(k-3,1.25)
  if k>5:
   y+=gauss(k-10,1.6)*[0,2,7,10,10,7][j-8]
  if k>3:
   t+=sin(a*3+.3)*[7,6,5,6,4,2][j-8]
  if j==13:
   t+=[10,3,-1,-3,-4,-4,-2,1,3,5,9][k]
   if k==4:y=-65
   if k==5:y=-22
   if k in (5,6):x*=.972
   if k==6:y=18
   if k>=8: y-=8
 if j>=7:
  x*=1-[.044,.102,.089,.081,.079,.062,.038][j-7]*gauss(k-5,2)
 w=[mix('neck','head',.42),mix('neck','chest',.22),mix('neck','chest',.52),mix('neck','chest',.70),mix('neck','chest',.84),{'chest':1},{'chest':1},mix('chest','spine',.21),mix('chest','spine',.5),mix('spine','chest',.19),mix('spine','hips',.12),mix('spine','hips',.41),mix('spine','hips',.65),mix('spine','hips',.90)][j]
 if j in (4,5,6,7) and 3<=k<=7:
  frac=[.03,.14,.123,.063][j-4] * (1 if k in [3,7] else 1.07)
  # Local blends fitted to the twist of the dives and the throw.
  frac={(5,3):.145,(5,4):.2498,(6,3):.143,(7,3):.173,(7,4):.13741,(7,5):.17241}.get((j,k),frac)
  w=mix('chest','arm'+('R' if s>0 else 'L'),frac)
 return x,y,t,w
torso=[ring(20,lambda a,i:bod(a,i,j)) for j in range(14)]
transition(head[-1],torso[0],'neck',(6,690,499,505))
grid('body',(6,690,505,765),torso,norm([0,13,29,37,52,73,102,133,160,189,200,220,233,260]),skip=lambda i,j:j in (5,6) and (3<=i<7 or 13<=i<17))
print('torso',len(V))
# Separate branches of the trouser, joined in the saddle of the crotch
bridge=vertex(0,2,706,'hips')
def legpt(i,j,side):
 a=pi*(i-2)/6
 dx,dy=sin(a),-cos(a)
 leg,shin,foot=['%s%s'%(b,'R' if side==1 else 'L') for b in ('leg','shin','foot')]
 if j<3:
  x=[(4,32,62,90,111,117,112,96,68,33,8,3),(6,32,59,87,110,111,104,90,64,33,12,6),(5,30,57,85,111,106,100,88,60,31,15,9)][j][i]
  y=[(-93,-92,-89,-82,-70,-21,25,58,75,72,49,2),(-84,-83,-80,-76,-68,-19,20,44,58,51,29,-4),(-79,-78,-77,-74,-69,-22,5,33,42,36,14,-15)][j][i]
  t=[(708,697,693,690,688,690,693,698,704,708,714,722),(749,747,745,743,741,744,746,750,751,751,751,753),(792,792,791,788,784,783,789,787,783,782,785,788)][j][i]
  wt=mix(leg,'hips',[.44,.48,.47,.5,.5,.24,.23,.23,.23,.23,.52,.46][i]) if j==0 else mix(leg,shin,(.16 if j==1 else .38))
  if i in (0,1,2,3,4):
   if j==1:wt={leg:.70,shin:.12,"hips":.18}
   if j==2:wt={leg:.61,shin:.35,"hips":.04}
  return x*side,y,t,wt
 t,x,y,rx,ry=[(799,57,-10,46,47),(818,56,-7,49,47),(835,57,-7,47,43),(847,56,-2,43,40),(853,56,-2,51,49),(879,56,-3,50,48),(890,56,-2,46,44),(894,56,-2,40,39),(919,56,-3,39,41),(932,56,-19,43,57),(948,56,-38,48,81),(967,56,-41,50,92),(974,56,-41,53,95),(991,56,-41,52,95),(996,56,-41,48,90)][j-3]
 if j in (3,4,5,6):t+=sin(a*2.0-.8*j)*[5,8,6,4][j-3]
 if j>6 and j<11: t+=dx*2
 if j>=11:
  # rounded square toes, branded welt, narrow heel
  dx,dy=np.sign(dx)*abs(dx)**.74,np.sign(dy)*abs(dy)**.74
  x+=max(0,-dy)*(j-10)*1.3
  rx*=1-.16*max(0,dy)
  if j==11: t-=10*dy
  if j==12:
   y-=12*max(0,-dy)
   t+=3*dy
  if j>=14:t-=max(0,-dy-.68)**2*31
 if j<7:w=mix(leg,shin,[.51,.65,.81,.889][j-3])
 else:w=mix(shin,foot,[0,.03,.1,.2,.4,.68,.92,1,1,1,1][j-7])
 if j==7:w=mix(leg,shin,.946)
 if j==8:w=mix(leg,shin,.987)
 return side*(x+rx*dx),y+ry*dy,t,w
for side in [-1,1]:
 join=[torso[-1][(i*side)%20] for i in range(11)]+[bridge]
 for i,id in enumerate(join[:-1]):
  L='legR' if side>0 else 'legL'
  W[id]=mix('hips',L,[0,.06,.305,.22,.28,.32,.32,.30,.22,.13,0][i])
 legs=[join]+[[vertex(*legpt(i,j,side)) for i in range(12)] for j in range(18)]
 grid('leg'+str(side),(700,1018,6 if side>0 else 387,377 if side>0 else 758),legs,norm([0,51,85,122,149,170,186,198,208,231,243,250,279,303,329,347,354,367,374]),seam=10)
 patch([legs[-1],[vertex(56*side,-38,996,'footR' if side==1 else 'footL')]],'sole'+str(side),753 if side>0 else 870,954,52,64,[1,0],-pi/3)
print('legs',len(V))
# Sleeves, turned up cuffs, forearms and lined keeper's gloves.
def glove(side,dist,rad,wide):
 # bend the fingers from the knuckles, palm angled inwards
 bend=max(0,dist-235)
 x=108+.618*dist+max(6,9-(dist-200)*.032)-.21*bend-.0015*bend*bend
 y=-9-.066*(dist-230)
 t=435+.786*dist+.136*bend
 angle=-.63
 dx=cos(angle)*rad-sin(angle)*wide
 dy=sin(angle)*rad+cos(angle)*wide
 tilt=.618 if dist<=235 else max(-.16,.48-.006*bend)
 return x*side+side*dx*sqrt(1-tilt**2),y+dy,t-tilt*dx
def armpt(i,j,side):
 s,rx,ry=[(37,49,50),(65,47,46),(83,43,42),(96,45,44),(108,40,41),(112,46,48),(122,49,50),(144,48,49),(154,43,44),(156,36,37),(178,35,34),(193,31,32),(197,37,38),(207,40,41),(227,39,40),(233,34,36),(245,35,39),(260,38,44),(276,29,44),(290,27,43)][j]
 a=(i-2)*pi/6; f=cos(a); dy=sin(a)
 if j<=9: s+=sin(a*2+j*.4)*[0,5,7,4,3,3,2,2,3,2][j]
 if j<12:
  x=108+.618*s+.786*f*rx
  t=435+.786*s-.618*f*rx
  y=dy*ry-max(0,s-120)*.08
  if j<=9:
   x+=max(0,-f)*[7,12,9,9,8,7,7,6,5,5][j]
   if j<=6:
    inward=max(0,-dy)*max(0,-f)
    x+=inward*7
    y-=inward*5
  if j==1:x+=5*max(0,-f)
  if j==0:
   x+=f*2+16*max(0,-f)
   t-=f*6+4*max(0,-f)
  x+=[2,8,10,10,11,12,13,13,13,12,11,10][j]
  if j==0 or j==1:
   t+=dy*3
  if j==0:
   x+=3
   t+=4
  pt=x*side,y,t
 else:
  rad=rx*f; wide=ry*dy
  if j==19:
   wide=[-39,-19.5,0,19,37,43,37,19,0,-19.5,-39,-45][i]
   rad=[15,19,20,18,14,1,-14,-16,-17,-17,-15,0][i]
   s-=max(0,wide)*.15
  pt=glove(side,s,rad,wide)
 suff='R' if side==1 else 'L'
 a,b,c='arm'+suff,'fore'+suff,'hand'+suff
 if j<=2:w=mix('chest',a,[.91,.97,.99][j])
 elif j<=10:w=mix(a,b,[.095,.205,.246,.386,.62,.715,.792,.923][j-3])
 else:w=mix(b,c,[.04,.08,.17,.39,.62,.82,.96,1,1][j-11])
 if j==0:
  w=mix('chest',a,{7:.915,8:.85,9:.995,10:.965}.get(i,.91))
 if i==11 and j in (5,8,9):
  w=mix(a,b,{5:.256,8:.73,9:.832}[j])
 return (*pt,w)
for side in [-1,1]:
 suff='R' if side==1 else 'L'
 h='hand'+suff
 join=loop((3,7,5,7),torso) if side>0 else loop((13,17,5,7),torso)
 if side<0:join=[join[(4-i)%12] for i in range(12)]
 join=join[2:]+join[:2]
 arm=[join]+[[vertex(*armpt(i,j,side)) for i in range(12)] for j in range(20)]
 del arm[4]
 l=6 if side>0 else 353
 grid('arm'+str(side),(l,l+337,775,968),arm,norm([0,32,58,75,100,107,117,139,149,154,172,185,191,200,218,225,239,254,270,283]),seam=7,skip=lambda i,j:(i in (9,10) and j in (16,17)))
 thumb=loop((9,11,16,18),arm)
 def thumbpt(i,j):
  a=(i-1)*pi/4
  r=[17,16,13][j]
  x=[220,220,224][j]+sin(a)*r*.63-cos(a)*r*.69
  t=[660,676,689][j]-cos(a)*r*.76+sin(a)*r*.1
  y=[-40,-48,-49][j]-sin(a)*r
  return vertex(side*x,y,t,h)
 th=[[thumbpt(i,j) for i in range(8)] for j in range(3)]
 patch([thumb]+th+[[vertex(226*side,-49,695,h)]],'thumb'+str(side),975,914 if side>0 else 987,41,31,[1,.71,.45,.24,0],-pi/4)
 base=arm[-1]
 kn=[base[11]]+[vertex(*glove(side,290,0,w),h) for w in [-19.5,0,19]]+[base[5]]
 for j in range(4):
  start=[kn[j],base[j],base[j+1],kn[j+1],base[9-j],base[10-j]]
  def digitpt(i,k):
   a=i*pi/3
   d=[308,324][k]+([1,4,0,-6][j])*(.6+.4*k)
   rd=-(2 if k==0 else 8)+sin(a)*[18,14][k]
   wd=[-32.4,-10.8,10.8,32.4][j]-[9.05,8.3][k]*cos(a)
   return vertex(*glove(side,d+sin(a)*k*4,rd,wd),h)
  digit=[[digitpt(i,k) for i in range(6)] for k in range(2)]
  tip=vertex(*glove(side,328.5+[1,4,0,-6][j],-11,[-32,-10.7,10.7,32][j]),h)
  patch([start]+digit+[[tip]],'finger%d_%d'%(side,j),l+39+j*86,998,38,20,[1,.62,.285,0],-pi/2)
print('gloves',len(V))
def crease(row,nextrow,first,last,weight,offsets):
 # add an arc of edges, terminating on the adjacent cheek/hair planes
 mids={}
 for j in range(first,last+1):
  x,y,t=np.array(V[row[j]])*(1-weight)+np.array(V[nextrow[j]])*weight+offsets[j-first]
  mids[row[j]]=vertex(x,y,t,'head')
 for i,f in enumerate(list(F)):
  if f[0] not in row or f[-1] not in nextrow or len(f)!=4:continue
  a,b,c,d=f
  if a not in mids and b not in mids:continue
  aa,bb,cc,dd=UV[i]
  m1,m2=mids.get(a),mids.get(b)
  e=tuple(np.array(aa)*(1-weight)+np.array(dd)*weight)
  h=tuple(np.array(bb)*(1-weight)+np.array(cc)*weight)
  if m1 and m2:
   F[i]=[a,b,m2,m1];UV[i]=[aa,bb,h,e]
   face([m1,m2,c,d],[e,h,cc,dd],parts[i])
  elif m1:
   F[i]=[a,b,m1];UV[i]=[aa,bb,e]
   face([m1,b,c,d],[e,bb,cc,dd],parts[i])
  else:
   F[i]=[a,b,m2];UV[i]=[aa,bb,h]
   face([a,m2,c,d],[aa,h,cc,dd],parts[i])
crease(head[6],head[7],-3,3,.46,[(0,-1,1),(0,-3,1),(0,-5,0),(0,-4,1),(0,-5,0),(0,-3,1),(0,-1,1)])
crease(head[1],head[2],-6,0,.45,[(-5,0,1),(-3,-6,-1),(-4,-8,3),(-1,-7,0),(1,-5,0),(0,-5,1),(0,-2,3)])
crease(head[1],head[2],3,7,.53,[(0,-1,1),(4,-3,1),(6,-1,1),(4,1,-1),(3,2,0)])
# Remove temporary interior points from the branched loops
used=sorted({x for f in F for x in f})
remap=dict((v,i) for i,v in enumerate(used))
V=np.array([V[i] for i in used])
V[:559,0]*=1.09
V[-19:,0]*=1.09
W=[W[i] for i in used]
F=[[remap[i] for i in f] for f in F]
print('net',len(V),sum(len(f)-2 for f in F))
