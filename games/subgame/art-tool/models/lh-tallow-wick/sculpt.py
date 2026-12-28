"""Surface control sections. Distances in mm, guide coordinates in turnaround pixels.
Every branch shares the boundary loop it grows from. The atlas is cut separately."""
import math, numpy as np
from math import sin,cos,pi,atan2,sqrt,exp
TAU=2*pi
V=[]; W=[]; F=[]; UV=[]; P=[]; PART=[]; G=[]
def vert(x,y,z,w):
 V.append((float(x),float(y),float(z)))
 if isinstance(w,str): w={w:1}
 s=sum(v for v in w.values() if v>1e-7)
 W.append({k:v/s for k,v in w.items() if v>1e-7})
 return len(V)-1
def mix(a,b,t):return {a:1-t,b:t}
def corner(i,u,v,*p):return (i,(u,v),p)
def tri(part,a,b,c,glow=False):
 if len(set([a[0],b[0],c[0]]))<3:return
 F.append([a[0],b[0],c[0]]);UV.append([a[1],b[1],c[1]]);P.append([a[2],b[2],c[2]]);PART.append(part);G.append(glow)
def quad(part,a,b,c,d,glow=False):
 def sq(i,j):return sum((x-y)**2 for x,y in zip(V[i[0]],V[j[0]]))
 if (part=='sleeve' and a[1][1]<750) or sq(a,c)<=sq(b,d)*1.03: tri(part,a,b,c,glow);tri(part,a,c,d,glow)
 else:tri(part,b,c,d,glow);tri(part,b,d,a,glow)
def strip(k,A,B,skip=(),glow=()):
 n,m=len(A)-1,len(B)-1
 i=j=0
 while i<n or j<m:
  d=(i+1)/n-(j+1)/m
  if i<n and j<m and abs(d)<.46/max(n,m):
   if i not in skip:quad(k,A[i],B[j],B[j+1],A[i+1],i in glow)
   i+=1;j+=1
  elif (d<0 and i<n) or j==m:
   tri(k,A[i],B[j],A[i+1]);i+=1
  else:tri(k,A[i],B[j],B[j+1]);j+=1
def indices(r):return [a[0] for a in r[:-1]]
def bridge(k,A,B,**kw):
 strip(k,A[len(A)//2:],B[len(B)//2:],**kw)
 strip(k,A[len(A)//2::-1],B[len(B)//2::-1],**kw)
def cap(k,r,x,y,rx,ry,par):
 n=len(r)
 rim=[corner(v,x+rx*sin(TAU*i/n),y-ry*cos(TAU*i/n),*par(i)) for i,v in enumerate(r)]
 for i in range(1,n-1):tri(k,rim[0],rim[i],rim[i+1])
def candle():
 prev=None
 for h,(t,n,r,xc,dc,v) in enumerate([
  (20,6,9.6,9,769,8),(31,6,11.6,4,767,19),(59,6,9.9,-2,760,44),
  (62,10,30,-2,760,62),(59,12,52,-2,760,81),(81,12,58,-3,760,98),
  (150,12,60,-6,760,148),(212,14,72,-4,760,188),(256,20,108,-5,765,218)]):
  row=[]
  for i in range(-n//2,n//2+1):
   a=i*TAU/n; s=sin(a);c=cos(a)
   tt=t+(4*sin(3*a+.3)+3*sin(2*a-.2))*(1 if h>=4 else .0)
   xx=xc+r*s;d=dc+r*c
   if h==8:d+=max(c,0)*32
   id=vert(xx*.86,(732-d)*.847,1995.429-(tt-20)*.862,'head') if i<n//2 else row[0][0]
   row.append(corner(id,894+i*242/n,v,a,tt,v))
  if prev:strip('candle',prev,row)
  else:
   center=vert(.86*xc,(732-dc)*.847,1995.429,'head')
   ring=[corner(w[0],873+10*sin(TAU*i/n),261-10*cos(TAU*i/n)) for i,w in enumerate(row)]
   for i in range(n):tri('coal',corner(center,873,261),ring[i],ring[i+1])
  prev=row
 return prev
# x and depth contours from nose bridge through cheek, ear and locks, across the back of the skull
def head():
 R=candle()
 def ring(t,pts,tt=None):
  N=len(pts)-1
  out=[]
  for i in range(-N,N+1):
   j=abs(i); a=j/N
   x,d=pts[j]
   z=t if tt is None else tt[j]
   if t>=604:z-=max(0,min(1.,(t-604)/42))*max(0,(a-.32)/.68)*23
   # Separate the waves of wax at the temples
   xx=(x*(1 if i>=0 else -1)+2.4*sin(t*.027)+sin(d*.05)*1.6)
   D=d+2.4*sin(xx*.034)
   # offset the large locks and drooping jaw a little from bilateral symmetry
   if 345<t<635 and .33<a<.76:
    z+=sin(a*5+z*.023)*5*(1 if i>0 else -1)
    xx+=4.3*cos(t*.033)*sin(pi*a)
   if t==487 and j==0:z+=4
   if t<343:D+=5*sin(xx*.069)
   q=0 if N!=12 else max(0,min(1,(4.5-j)/2.65))
   jw=0 if z<544 else (.03 if t==547 else .39 if t==555 else .52 if t==570 else .38 if t==604 else .31 if t==626 else .22)*q
   neck=max(0,min(.72,(z-620)/82))
   w={'head':1-jw-neck,'jaw':jw,'neck':neck}
   if t==570 and j<=3:w={'head':.55,'jaw':.44*q,'neck':.45-.44*q}
   if t==604 and j<=3:w={'head':.53,'jaw':.28*q,'neck':.42-.28*q,'chest':.05}
   if t==626 and j<=3:w={'head':.45,'jaw':.19*q,'neck':.48-.19*q,'chest':.07}
   if t==648 and j<=3:w={'head':.39,'jaw':.11*q,'neck':.43-.11*q,'chest':.18}
   if a>.27 and t>=334:
    fade=min(1,(a-.27)/.34)
    lock=max(.0,min(1,(682-z)/323))
    w={k:b*(1-fade) for k,b in w.items()}
    for k,b in [('head',lock),('neck',(1-lock)*.28),('chest',(1-lock)*.72)]:w[k]=w.get(k,0)+fade*b
   if t==676:
    coef=max(0,1-a*2)
    w={'head':.055+.19*coef,'neck':.26+.19*coef,'chest':.685-.38*coef}
   if t==648 and j<=3:D-=22*(1-j*.22)
   if t==676 and j<=2:D-=29*(1-j*.35)
   idx=vert(xx*.86,(732-D)*.847,1995.429-(z-20)*.862,w) if i<N else out[0][0]
   u=382+i/N*374
   fx=x*(1 if i>=0 else -1)
   out.append(corner(idx,u,8+(t-256)*.636,i/N,fx,d,z))
  return out
 r0=[corner(c[0],382+i*37.4,8,i/10,V[c[0]][0]/.86,732-V[c[0]][1]/.847,256) for i,c in zip(range(-10,11),R)]
 H=[r0]
 H.append(ring(302,[(0,931),(28,929),(52,918),(79,899),(109,865),(132,833),(145,787),(141,737),(124,687),(99,644),(65,621),(36,616),(0,608)]))
 H.append(ring(334,[(0,928),(26,918),(54,901),(79,877),(100,858),(121,842),(147,810),(151,756),(158,703),(139,641),(99,616),(61,587),(0,579)]))
 H.append(ring(366,[(0,930),(22,936),(53,922),(80,893),(99,853),(119,838),(145,796),(157,739),(153,681),(150,640),(104,597),(58,582),(0,570)],[370,358,373,389,373,365,362,355,361,369,371,369,366]))
 H.append(ring(404,[(0,927),(20,913),(48,904),(79,896),(98,862),(118,834),(151,823),(161,774),(158,700),(157,647),(116,610),(66,592),(0,584)],[402,402,394,403,410,397,406,409,394,400,410,399,401]))
 H.append(ring(424,[(0,936),(18,907),(49,893),(78,889),(100,854),(122,818),(153,833),(183,782),(174,717),(165,652),(109,617),(67,591),(0,582)]))
 H.append(ring(454,[(0,956),(23,923),(50,909),(83,901),(110,866),(126,819),(162,822),(194,751),(184,694),(164,632),(114,613),(71,594),(0,573)],[454,452,455,455,457,441,445,455,460,449,460,464,450]))
 H.append(ring(487,[(0,980),(26,968),(50,923),(81,898),(104,870),(127,813),(162,828),(191,761),(171,687),(175,641),(129,587),(71,584),(0,547)],[487,487,490,484,479,475,479,483,490,485,496,495,489]))
 H.append(ring(506,[(0,969),(22,950),(48,913),(72,887),(94,863),(116,814),(149,820),(173,756),(174,682),(163,628),(138,584),(77,557),(0,540)]))
 H.append(ring(531,[(0,944),(20,938),(42,922),(66,885),(91,866),(115,807),(135,785),(149,738),(148,678),(147,631),(132,582),(79,551),(0,534)]))
 H.append(ring(547,[(0,934),(21,930),(41,907),(64,888),(91,853),(108,808),(125,765),(149,715),(155,667),(158,622),(136,590),(81,555),(0,535)],[546,547,558,554,551,551,550,548,553,556,555,560,553]))
 H.append(ring(555,[(0,921),(20,918),(39,907),(64,880),(86,848),(101,803),(123,756),(152,711),(165,665),(165,624),(141,592),(88,564),(0,549)],[555,555,568,565,565,566,568,574,571,568,571,577,578]))
 # concentrated chin loops fade out into the curls at the sides
 H.append(ring(570,[(0,933),(21,928),(42,909),(60,879),(77,841),(93,809),(129,746),(158,703),(178,666),(172,628),(140,600),(86,572),(0,558)],[566,566,578,578,577,578,582,590,592,591,590,592,597]))
 H.append(ring(604,[(0,927),(25,920),(39,902),(55,862),(73,822),(92,783),(137,739),(165,702),(177,655),(164,617),(126,589),(77,566),(0,565)]))
 H.append(ring(626,[(0,910),(23,907),(36,885),(50,836),(72,806),(92,763),(133,730),(151,696),(164,654),(154,617),(119,590),(72,565),(0,550)],[626,624,616,609,609,614,621,630,630,628,629,633,635]))
 H.append(ring(648,[(0,851),(22,846),(43,834),(57,828),(77,799),(95,766),(117,729),(137,695),(144,659),(133,623),(105,590),(68,575),(0,565)],[618,618,619,624,636,645,648,655,656,654,656,659,660]))
 H.append(ring(676,[(0,843),(40,837),(72,812),(97,766),(114,719),(116,672),(99,644),(65,617),(0,610)],[648,650,659,666,671,675,675,675,681]))
 for k,(A,B) in enumerate(zip(H,H[1:])):
  if k in (4,5):
   bridge('head',A,B,skip=(1,2))
  else:bridge('head',A,B,glow=(0,) if k==10 else ())
 # a pair of hand-set inset eyes
 for s in [-1,1]:
  ids=[H[i][12+s*j] for i,j in [(4,1),(4,2),(4,3),(5,3),(6,3),(6,2),(6,1),(5,1)]]
  ctr=H[5][12+2*s]
  W[ctr[0]]={'head':1}
  V[ctr[0]]=(s*42,-153,1995.429-404*.862)
  rim=[]
  for k,a in enumerate(ids):
   t=(k-1)*pi/4
   x=s*(48+13*sin(t));z=424-13*cos(t);d=906-(x*s-48)*.28
   id=vert(x*.86,(732-d)*.847,1995.429-(z-20)*.862,'head')
   rim.append(corner(id,382+s*(62.34+13*sin(t)),8+(z-256)*.636,s*(2+.46*sin(t))/12,x,d,z))
  for k in range(8):
   quad('head',ids[k-1],ids[k],rim[k],rim[k-1]);tri('head',rim[k-1],rim[k],ctr,True)
 return H[-1]
def body(neck):
 # Shoulder and sleeve loops interrupt the side of the bodice
 rows=[]
 top=[]
 for i,c in zip(range(-8,9),neck):
  x,y,z=V[c[0]]; t=(1995.429-z)/.862+20
  top.append(corner(c[0],382+i/8*374,307,i/8,x/2.45,(t-660)*.37+256,t))
 rows.append(top)
 for h,(t,z,rx,ry,N) in enumerate([
   (268,1432,158,110,12),(282,1396,213,130,12),
   (306,1344,200,143,12),(333,1285,189,148,12),(347,1252,189,147,12),
   (360,1223,185,146,12),(373,1194,178,139,12),
   (414,1100,149,121,8),(443,1041,145,119,8),
   (450,1024,153,125,8),(468,983,162,130,8),(474,969,157,126,8),
   (519,876,203,158,8),(525,862,200,157,8),(531,854,177,128,8)]):
  row=[]
  for i in range(-N,N+1):
   j=abs(i); a=i/N*pi; s=-1 if i<0 else 1
   if h in (2,3) and j in (5,6,7):
    row.append(None);continue
   X=rx*sin(a);y=-ry*cos(a);zz=z;tt=t
   if h<=6:
    m=min(j,N-j)
    X=s*rx*[0,.244,.421,.567,.782,.935,1][m]
    yy=[1,.976,.94,.84,.65,.37,0][m]
    y=(-1 if j<6 else 1)*ry*yy
    if m==3:y+=(-1 if j<6 else 1)*[0,5,16,21,24,24,0][h]
    if j==12:y+=[0,0,12,14,0,0,0][h]
    if j==0:y-=4
    if h<=2 and j<4:y+=[43,28,8][h]*(1-j*.25)
    if h==0:zz+=7*sin(a)**2-18*(j/N)**2
    if h==1:
     zz+=[0,0,4,6,12,32,43][m]
     tt-=[0,0,0,0,3,10,12][m]
    if h in (2,3,4) and m==4:X+=s*[0,0,18,8,1][h]
    if h in (4,5,6) and m>4:
     X-=s*(1 if m==6 else .69)*[33,27,19][h-4]
     if h==4:zz+=17
    if h==1 and m in (5,6):zz-=9
    if h==0:zz+=8*cos(a)**2
    if h==1 and m==3:zz+=5
    if h==4:zz+=[0,0,0,0,8,7,-2][m]
    if h==5:zz-=6 if j==9 else 0
    if h==6 and j==9:y+=10
   if h>6:
    y+=2.4*sin(i*2.1+h)*sin(a)**2
    if j==0:y-=4
    if h in (7,8):X+=4*cos(i*2.65+h)
    if h in (9,10,11):zz+=5*sin(a)**2
    if h>=12:
     zz+=10*sin(a)**2
     y+=8
     if j==0 or j==N: y*=.86
   if h==0:
    w={'neck':.30-.24*j/N,'chest':.63+.31*j/N,'head':.07-.07*j/N}
    if j in [5,6,7]:
     f=.09 if j==6 else .06
     w['arm'+('L' if i<0 else 'R')]=f
     w['chest']-=f
   elif h<6:
    bind=min(1,max(0,(abs(X)-128)/106))*[0,.41,.57,.59,.64,.22][h]
    if bind>0 and h==1:bind=.30*(abs(X)-117)/90
    if bind>0 and 2<=h<=4:bind=.30*(abs(X)-121)/44
    w={'chest':1-bind,'arm'+('L' if i<0 else 'R'):bind}
   elif h<9:w=({'chest':.80,'spine':.2},{'chest':.32,'spine':.55,'hips':.13},{'chest':.12,'spine':.53,'hips':.35})[h-6]
   elif h<12:w=({'chest':.08,'spine':.49,'hips':.43},{'spine':.31,'hips':.69},{'spine':.26,'hips':.74})[h-9]
   else:
    b=(.33 if h==12 else .35 if h==13 else .39)*min(1,abs(X)/65)
    w={'hips':1-b,'leg'+('L' if i<0 else 'R'):b}
    if j==0:
     c=(.123,.138,.163)[h-12]
     w={'hips':1-c*2,'legL':c,'legR':c}
   idx=vert(X,y,zz,w) if i<N else row[0][0]
   fx=X/2.17 if h<7 else sin(a)*[55,54,58,60,57,79,78,69][h-7]
   if h==0:fx*=.88
   if h==1:fx*=.94
   row.append(corner(idx,382+i/N*374,322+(t-268)*1.24,i/N,fx,tt,(tt-256)/.37+660))
  rows.append(row)
 for h,(A,B) in enumerate(zip(rows,rows[1:])):
  bridge('coat',A,B,skip=range(4,8) if 2<=h<=4 else ())
 shoulders={}
 for s in [-1,1]:
  def c(h,j):return rows[h+1][12+s*j][0]
  shoulders[s]=[c(h,j) for h,j in [(2,4),(1,4),(1,5),(1,6),(1,7),(1,8),(2,8),(3,8),(4,8),(4,6),(4,4),(3,4)]]
  # include the eased lower armscye
  shoulders[s].insert(9,c(4,7));shoulders[s].insert(11,c(4,5))
 pelvis=rows[-1]
 crotch=vert(0,3,803,{'hips':.48,'legL':.26,'legR':.26})
 for s in [-1,1]:
  hip=[pelvis[8+i*s][0] for i in range(9)]+[crotch]
  leg(s,hip)
  armshape(s,shoulders[s])
def leg(s,hip):
 side='L' if s<0 else 'R'
 def line(ids,v,t,dx=None,dy=None):
  n=len(ids)
  row=[]
  for i in range(-n//2,n//2+1):
   a=i/n*TAU
   row.append(corner(ids[(i+n//4)%n],122+(s+1)*121+114*i*2/n,v,s,a,t, (dx[i%n] if dx else sin(a)),(dy[i%n] if dy else cos(a))))
  return row
 # hips run from front seam to back seam; start it on inside of leg
 A=line(hip,662,531)
 for h,(z,t,x,rx,y,ry) in enumerate([
   (805,555,100,89,1,107),(728,593,106,82,1,94),(575,664,108,65,-6,72),
   (523,687,110,64,-13,67),(489,705,110,69,-14,69),(453,722,112,68,-4,67),
   (396,754,114,73,5,74),(287,816,112,59,6,57),(249,843,111,55,1,54),
   (225,855,110,63,0,61),(207,866,110,53,-1,55),
   (198,872,110,70,0,65),(177,880,110,66,0,63),(133,901,110,57,-5,61),
   (111,916,110,60,-15,73),(87,930,111,67,-40,113),
   (65,936,113,75,-63,146),(33,956,114,80,-63,151),(25,961,114,83,-63,154),(1,970,114,82,-63,153)]):
  ids=[];dx=[];dy=[]
  n=10 if h<14 else 12
  for i in range(n):
   a=(i-n//4)/n*TAU
   sa=sin(a);ca=cos(a)
   xx=x+rx*sa;yy=y-ry*ca;zz=z
   if 3<=h<=5:
    zz+=sin(a*2+.2)*(-7 if h==3 else 6)
    if h==4:yy-=max(ca,0)*5
   if h==9:zz+=5*sin(a*3)
   if h>=14:
    f=max(ca,0)
    xx=x+rx*sa*(1+.05*ca)+f*9
    if h>=16:
     xx=x+rx*math.copysign(abs(sa)**.72,sa)*(1+.11*ca)+f*10
     yy=y-ry*math.copysign(abs(ca)**.68,ca)
    if h==15:zz-=5*f
    if h>=17:zz+=6*max(0,-ca-.4)
    if h==19:zz=0 if abs(ca)>.4 else 9
    if h==16:zz+=6*ca
    if h==17:zz+=5*ca
    if h==18:zz+=5*ca
   bone='leg'+side; shin='shin'+side;boot='foot'+side
   if h==0:w=mix('hips',bone,.65-.185*max(0,-sa)-.11*max(0,ca))
   elif h==1:w=mix('hips',bone,.88-.09*max(0,ca)-.135*max(0,-sa))
   elif h<6:w=mix(bone,shin,[0,0,.07,.21,.58,.9][h])
   else:w=mix(shin,boot,[0,0,0,0,.03,.08,.15,.28,.41,.67+.29*max(ca,0),.91,1,1,1][h-6])
   if 2<=h<=7:
    crease=min(1,max(0,.24-ca))
    w=mix(bone,shin,(1-crease)*[.09,.24,.56,.90,.98,1][h-2]+crease*[.36,.457,.524,.602,.70,.93][h-2])
   ids.append(vert(xx*s,yy,zz,w))
   dx.append((xx-x-max(0,ca)*9*(h>=14))/rx)
   dy.append(-yy)
  B=line(ids,662+(t-531)*.806,t,dx[n//4:]+dx[:n//4],dy[n//4:]+dy[:n//4])
  strip('legs',A,B)
  A=B
 cap('sole',indices(A),918 if s==1 else 981,262,25,33,lambda i:(sin(TAU*i/n),cos(TAU*i/n)))
def armshape(s,shoulder):
 side='L' if s<0 else 'R'
 # Arm cylinder is cut under the arm. Angles increase from the front towards the shoulder.
 off=626 if s<0 else 891
 def Arow(ids,v,t,dx,dy,r):
  n=len(ids)
  row=[]
  for i in range(n+1):
   a=(i/n-.25)*TAU
   j=(i-round(n*.25))%n
   row.append(corner(ids[j],off+(i/n-.5)*250,v,s,a,dx,dy,r,t))
  return row
 A=Arow(shoulder,662,0,94,304,29)
 ids=[]
 for i in range(8):
  a=TAU*i/8
  ids.append(vert(s*(223+12*sin(a)), -91*cos(a),1333+90*sin(a),mix('chest','arm'+side,.45)))
 B=Arow(ids,685,.36,99,311,30)
 strip('sleeve',A,B);A=B
 for h,(l,rad,depth,xx,tt,r) in enumerate([
   (111,79,80,106,322,29),(212,64,68,124,358,26),
   (265,63,67,135,377,24),(299,68,74,142,391,25),
   (332,73,75,148,405,30),(379,76,78,154,417,28),
   (453,63,61,164,442,23),(457,80,76,165,444,27),
   (513,79,74,178,472,27),(521,73,70,179,475,25),
   (525,44,43,181,477,16),
   (571,36,33,197,498,13)]):
  n=8 if h else 12
  ids=[]
  for i in range(n):
   a=i*TAU/n-(.46 if h==0 else .35 if h==1 else .18 if h==2 else .0)
   sn=sin(a);ca=cos(a)
   dl=l
   if h==0:dl-=39*max(0,sn);dl+=22*max(0,-sn);depth=84
   if h in (2,4,5):dl+=sin(2*a+1)*9+sn*(-6 if h==2 else 7)
   if h==3:dl-=5*sn
   pos=rad*sn
   x=215+.574*dl+.819*pos;z=1370-.819*dl+.574*pos
   y=-max(0,dl-300)*.110-depth*ca
   if h==0:
    x+=27*max(0,-sn);z+=23+4*sn
    w=mix('chest','arm'+side,.75+y/84*.10)
   elif h<7:w=mix('arm'+side,'fore'+side,[0,.02,.17,.51,.83,.96,1][h])
   else:w=mix('fore'+side,'hand'+side,[.0,.03,.08,.12,.51][h-7])
   ids.append(vert(x*s,y,z,w))
  B=Arow(ids,[724,773,800,826,850,875,918,934,974,984,999,1016][h],h+1,xx,tt,r)
  strip('sleeve',A,B)
  A=B
 hand(s,side,A)
def hand(s,side,wrist):
 # axis across the palm, thickness, length from wrist
 def point(x,y,l,w=1):
  return vert(s*(542+.472*l+.881*x),-30+y-l*.102,903-.881*l+.472*x,mix('fore'+side,'hand'+side,w))
 y0=309 if s<0 else 486
 def palm(ids,v,l):
  n=len(ids)
  return [corner(ids[i%n],771+i/n*244,y0+v,s,i/n,l) for i in range(n+1)]
 A=palm(indices(wrist),0,0)
 rows=[]
 for h,(l,r,d) in enumerate([(27,43,33),(59,54,32),(92,48,20)]):
  ids=[]
  for i in range(10):
   a=TAU*(i/10-.25)
   sn=sin(a);ca=cos(a)
   x=sn*r+min(3,h*2);y=-ca*d
   if h==0 and i in (4,5,6):
    x+=3
    y-=7
   if h==1:
    if i in (3,4):y-=7
    if i==5:y-=9;x-=4
   if h==2:
    j=min(i,10-i)
    x=[-49,-38,-14,12,38,50][j]
    y=0 if j in (0,5) else (-17 if i<5 else 17)
    if j in (0,1):y-=6
    if j in (4,5):y-=4
   L=l+sn*(6 if h==2 else -1)
   ids.append(point(x,y,L,.83 if h==0 else 1))
  B=palm(ids,[24,56,90][h],l)
  rows.append(ids)
  strip('hand',A,B,skip=[4,5] if h==1 else [])
  A=B
 def digit(j,base,coords):
  # From each knuckle web to a curled and tapered fingertip
  def Drow(ids,v):
   n=len(ids)
   return [corner(ids[i%n],771+j*51+i/n*40,y0+v,i/n,j,(v-100)/63) for i in range(n+1)]
  A=Drow(base,100)
  for h,(x,y,l,r,d) in enumerate(coords):
   ids=[]
   for k in range(4):
    a=k*pi/2+pi*.25
    sx=-cos(a)*r*1.22;sy=-sin(a)*d*1.26
    ids.append(point(x+sx*(.72 if j==4 else 1),y+sy,l-(.92 if j==4 else (j-1.5)*.14)*sx))
   B=Drow(ids,[120,144,159][h])
   strip('finger',A,B)
   A=B
  def tip(i):return corner(A[i][0],771+j*51+10*(i if i<2 else 3-i),y0+166,i*.25,j,1.)
  quad('finger',A[0],A[1],tip(2),tip(3))
 v=rows[-1]
 # each web is one shared edge; end fingers also use the outside vertex
 for j,(x,l,w) in enumerate([(-39,148,10),(-14,175,12),(12,183,12.5),(37,171,11.8)]):
  base=[v[j+1],v[j+2],v[8-j],v[9-j]]
  if j==0:base.append(v[0])
  if j==3:base.insert(2,v[5])
  digit(j,base,[(x*1.17,-6+(j%3)*2,108+j*3,w,14),(x*1.42,-13+j*3,l-13,w*.91,11),(x*1.43,-24+j*3,l,w*.52,7.2)])
 digit(4,[rows[1][4],rows[0][4],rows[0][5],rows[0][6],rows[1][6],rows[1][5]],[(67,-28,51,13,15),(80,-29,72,12,13),(93,-38,82,7,8)])
def fissures():
 """Inlay the light in the cloth. Re-triangulate small panels in their own UV space.
 The original tri and barycentric coordinates transfer the surface and joint weights."""
 from mathutils import Vector
 from mathutils.geometry import delaunay_2d_cdt
 from collections import Counter
 for i,key in enumerate(PART):
  if key!='coat':continue
  shift=np.mean([v[0] for v in P[i]])<-.5
  for j,(a,x,t,q) in enumerate(P[i]):
   if shift:a+=2
   P[i][j]=(a,x,t,q)
   UV[i][j]=(382+(a-.5)*374,UV[i][j][1])
 for back in [0,1]:
  selection=[]
  for i,key in enumerate(PART):
   if key!='coat':continue
   if all(abs(a-back)<=.2501 and 332.9<=t<=443.1 for a,x,t,q in P[i]):selection.append(i)
  corners={};edges=Counter()
  for i in selection:
   for j,idx in enumerate(F[i]):
    corners[idx]=(idx,UV[i][j],P[i][j])
    edges[tuple(sorted([idx,F[i][j-1]]))]+=1
  bound=[e for e,n in edges.items() if n==1]
  ids=sorted(set(i for e in bound for i in e))
  c=[corners[i] for i in ids]

  edge=[tuple(ids.index(i) for i in e) for e in bound]
  def insert(x,y):
   for i in selection:
    xy=np.array(P[i])[:,1:3]
    bar=([x,y]-xy[0])@np.linalg.inv(xy[1:]-xy[0])
    bar=np.array([1-bar.sum(),*bar])
    if bar.min()>=-1.e-6:break
   else:raise RuntimeError(('Outside coat',x,y))
   weights={}
   for b,j in zip(bar,F[i]):
    for k,w in W[j].items():weights[k]=weights.get(k,0)+b*w
   idx=vert(*(bar@np.array([V[j] for j in F[i]])),weights)
   c.append((idx,tuple(bar@np.array(UV[i])),tuple(bar@np.array(P[i]))))
   return len(c)-1
  if not back:
   shards=[
    [(-30,354),(-17,369),(-8,374),(-8,380),(-16,375),(-21,385),(-25,405),(-26,385),(-21,372)],
    [(19,342),(20,357),(27,378),(31,382),(26,389),(25,409),(23,436),(18,426),(20,397),(19,389),(10,381),(21,382),(15,357)]]
   for y in (367,408):insert(0,y)
  else:
   shards=[[(0,356),(3,375),(1,383),(13,395),(6,409),(11,437),(1,418),(4,399),(-3,391),(-10,397),(-5,381),(-10,367),(-3,375)]]
   for x in (-28,27):insert(x,370);insert(x,408)
  polys=[[insert(x,y) for x,y in (path[::-1] if back else path)] for path in shards]
  crd,_,faces,src,_,regions=delaunay_2d_cdt([Vector(u) for idx,u,p in c],edge,polys,1,.00001,True)
  for i in reversed(selection):
   for table in [F,UV,G,P,PART]:table.pop(i)
  print("glow faces",Counter(tuple(r) for r in regions))
  for face,lit in zip(faces,regions):
   assert len(face)==3
   tri('coat',*(c[src[v][0]] for v in face),glow=bool(lit))
 # Remove redundant control points
 kept=sorted(set(i for f in F for i in f))
 remap={v:i for i,v in enumerate(kept)}
 for vals in [V,W]:vals[:]=[vals[i] for i in kept]
 F[:]=[[remap[j] for j in f] for f in F]
