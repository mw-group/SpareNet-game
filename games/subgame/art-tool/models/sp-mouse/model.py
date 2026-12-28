import numpy as np,math
from math import sin,cos,pi,sqrt,atan2,exp
from rig import names
V=[];W=[];F=[];UV=[];lab=[];team={'scarf','puff'}
def norm(a):return a/np.linalg.norm(a)
def mix(a,b,u):return np.array(a)*(1-u)+np.array(b)*u
def wt(a,b,t):return {a:1-t,b:t}
def vert(p,w):
 if type(w)==str:w={w:1}
 assert abs(sum(w.values())-1)<1.e-5 and len(w)<=4,w
 W.append({names.index(k):x for k,x in w.items() if x>0})
 V.append(np.array(p,float));return len(V)-1
def face(ids,uv,key):
 if len(ids)==4:
  # pick a short diagonal, biased toward equal areas
  a,b,c,d=[V[i] for i in ids]
  diag=(sum((a-c)**2)<=sum((b-d)**2)+1.e-9)
  for ii in ([(0,1,2),(0,2,3)] if diag else [(0,1,3),(1,2,3)]):
   face([ids[i] for i in ii],[uv[i]for i in ii],key)
  return
 F.append(ids);UV.append(np.array(uv));lab.append(key)
def ziploop(A,B,key,ua,ub,skip=()):
 n,m=len(A),len(B);i=k=0
 while i<n or k<m:
  a=(i+1)*m;b=(k+1)*n
  ids=[A[i%n]];uv=[ua[i%len(ua)]]
  if a<=b:ids.append(A[(i+1)%n]);uv.append(ua[(i+1)%len(ua)])
  if b<=a:ids.append(B[(k+1)%m]);uv.append(ub[(k+1)%len(ub)])
  ids.append(B[k%m]);uv.append(ub[k%len(ub)])
  if i not in skip:face(ids,uv,key)
  if a<=b:i+=1
  if b<=a:k+=1
def strip(A,B,key,v,w,skip=(),start=0):
 def r(L):return [L[(i+start)%len(L)]for i in range(len(L))]
 ziploop(r(A),r(B),key,[(i/len(A),v)for i in range(len(A)+1)],[(i/len(B),w)for i in range(len(B)+1)],skip)
def disk(A,key,center,uv,cp=(.5,.5)):
 for i in range(len(A)):
  pre=uv[i-1]
  if i==0 and uv[0][0]==0 and uv[0][1]==uv[-1][1]:
   face([A[-1],A[0],center],[pre,(1,pre[1]),cp],key)
  else:face([A[i-1],A[i],center],[pre,uv[i],cp],key)
def polar(n,r,off=0):return [(.5+r*.5*cos(i*2*pi/n+off),.5+r*.5*sin(i*2*pi/n+off))for i in range(n)]
def side(s):return '.L' if s==1 else '.R'
# Pullover. The arm, hip and tail loops branch directly from these courses.
T=[]
for l,(z,x,y,v,w) in enumerate([
 (202,177,136,0,'hips'),(216,205,162,.065,'hips'),(239,218,177,.13,'hips'),(266,216,178,.20,wt('hips','spine',.14)),(277,207,171,.234,wt('hips','spine',.23)),(295,217,182,.275,wt('hips','spine',.34)),(346,212,183,.42,wt('hips','spine',.72)),(415,189,161,.60,wt('spine','chest',.61)),(497,169,136,.795,'chest'),(563,158,132,.95,wt('chest','neck',.12)),(585,144,126,1,wt('chest','neck',.28))]):
 R=[]
 z+=[38,38,38,38,42,43,32,15,0,0,-4][l]
 x*=[.875,.88,.875,.868,.85,.855,.825,.85,1,1,.88][l]
 y*=[.83,.86,.90,.91,.9,.93,.94,.94,1,1,.93][l]
 for i in range(16):
  a=i*pi/8;s=1 if i<8 else -1
  bump=cos(8*a)*2 if l in (2,3,5,6,7) else 0
  p=[(x+bump)*sin(a),-(y+bump)*cos(a)-(7 if l in [3,4,5,6] else 0),z]
  if l>=5:p[1]-=max(0,-cos(a))**2*[0,0,0,0,0,6,22,28,20,10,0][l]
  h=w
  if l<=4 and i not in [0,8]:
   t=[.58,.44,.31,.18,.08][l]*min(1,abs(sin(a))*1.72)
   h={'hips':1-t-.078*l,'spine':.078*l,'leg1'+side(s):t}
  # absorb lateral spine compression through the gathered hem
  if l in (1,2,3,4) and i not in (0,8):
   b=[0,.04,.105,.162,.20][l]*(sin(a)**2)
   h['hips']-=b
   h['chest']=b
  if l==7 and i in [2,6,10,14]:p[0]*=.92
  if l in (5,6,7,8):
   h=[{'hips':.34,'spine':.49,'chest':.17},{'hips':.09,'spine':.56,'chest':.35},{'hips':.03,'spine':.42,'chest':.55},wt('spine','chest',.71)][l-5]
  if 7<=l<=9 and abs(i%8-4)<=1:
   t=1 if i%8==4 else .68
   if l==7:p[0]+=s*(7 if t==1 else 2);p[2]+=13 if t<1 else -3
   if l==8:p[1]*=1.43;p[0]+=s*14
   if l==9:p[2]+=-5 if t==1 else -12
   c=.29 if l==7 else .12 if l==8 else 0
   h={'chest':1-.66*t-c,'shoulder'+side(s):.39*t,'arm1'+side(s):.27*t,'spine':c}
  if l in [2,3,4] and i in [7,9]:p[0]*=.57
  if l<=6 and i in [7,8,9]:
   h=wt('hips','spine',[.0,.04,.065,.09,.13,.26,.52][l])
  R.append(vert(p,h))
 T.append(R)
 if l:
  skip=[2,3,10,11] if l in [8,9] else [6,7] if l in (3,4) else []
  strip(T[l-1],R,'body',last,v,skip,1)
 last=v
# leg and foot, gathered into a single crotch
bridge=vert((0,0,220),{'hips':.68,'leg1.L':.16,'leg1.R':.16})
for s in (1,-1):
 d=side(s);leg='leg'+d;A=[T[0][(s*i)%16] for i in range(9)]+[bridge]
 for n,(z,cx,cy,rx,ry,v,w) in enumerate([
  (204,102,1,78,83,.1,wt('hips','leg1'+d,.66)),
  (161,110,-7,71,75,.21,wt('leg1'+d,'leg2'+d,.54)),
  (115,114,1,65,69,.34,wt('leg2'+d,'foot'+d,.2)),
  (95,117,-11,73,85,.43,wt('leg2'+d,'foot'+d,.58)),
  (89,124,-46,92,121,.54,'foot'+d),
  (68,129,-60,105,143,.67,'foot'+d),
  (39,130,-60,110,146,.79,'foot'+d),
  (14,129,-58,104,137,.91,'foot'+d),
  (1,127,-54,87,116,1,'foot'+d)]):
  B=[]
  N=12 if n<4 else 18
  for i in range(N):
   a=i*2*pi/N-.86*(max(0,4-n)/4)
   f=max(0,cos(a))
   r=1+(0.09*cos(a*9)-.012)*f**3 if n in (5,6,7) else 1
   x=cx+sin(a)*rx*(1+.16*cos(a))*(1+.05*f)+.1*f*ry
   y=cy-ry*cos(a)*r;zz=z+(-10*f if n==4 else -4*f if n==5 else 0)
   h=w if n<4 else wt('foot'+d,'toe'+d,min(.94,max(0,(-y-70)/87)))
   # Follow the long axis of the thigh on folded poses: the shared rig
   # shortens the lower leg by translating the knee in the high kicks.
   wa=[.42,.37,.35,.337,.0,.0,.0,.0,.0][n]
   wb=[.06,.18,.16,.115,.095,.087,.07,.07,.07][n]
   wc=[0,.02,.08,.13,.17,.21,.235,.25,.25][n]
   h={'hips':wa,'leg1'+d:1-wa-wb-wc,'leg2'+d:wb,'foot'+d:wc}
   if n>=4:
    u=min(1,max(0,(-y-72)/92))
    wb=.401-.143*sin(a)
    h={'leg1'+d:1-wb-wc,'hips':wb,'foot'+d:wc*(1-u),'toe'+d:wc*u}
   x=121+(x-114)*(.80 if n<3 else .817)
   y*=.86
   if n>=4:
    if n==4:zz-=2
    if n in (5,6,7):y-=4*cos(9*a)*f**4
   B.append(vert((x*s,y,zz),h))
  # continuous through the ankle 
  strip(A,B,leg,0 if not n else v0,v,start=0);A=B;v0=v
 C=vert((s*129,-59,0),{'leg1'+d:.349,'hips':.401,'foot'+d:.25})
 disk(A,'sole'+d,C,polar(18,1,-pi/2))
# sleeves and padded hands
for s in (1,-1):
 d=side(s);a1='arm1'+d;a2='arm2'+d;ha='hand'+d;fi='fingers'+d;th='thumb'+d
 # angles from front through top
 def armpt(i,l):return T[l][(s*i)%16]
 A=[armpt(i,l)for i,l in [(3,8),(3,9),(4,9),(5,9),(5,8),(5,7),(4,7),(3,7)]]
 arm=[]
 for n,(cx,cy,z,r,ang,v,h) in enumerate([
 (212,-1,494,70,23,.113,{'chest':.06,'shoulder'+d:.237,a1:.703}),
 (249,-5,470,71,40,.213,wt(a1,a2,.09)),
 (283,-10,442,69,46,.306,wt(a1,a2,.37)),
 (301,-14,424,65,49,.36,wt(a1,a2,.61)),
 (307,-16,416,75,49,.405,wt(a1,a2,.72)),
 (319,-20,402,83,49,.455,wt(a1,a2,.85)),
 (342,-28,377,83,49,.545,wt(a2,ha,.18)),
 (352,-31,366,81,49,.59,wt(a2,ha,.31)),
 (355,-32,362,58,49,.642,wt(a2,ha,.49)),
 (367,-35,349,57,49,.69,wt(a2,ha,.79)),
 (388,-41,326,60,46,.765,wt(ha,fi,.07)),
 (403,-44,310,58,43,.82,wt(ha,fi,.47)),
 (418,-48,296,55,41,.90,wt(ha,fi,.84))]):
  B=[];N=12 if n<=11 else 16
  ang*=pi/180
  for i in range(N):
   a=i*2*pi/N;u=sin(a);f=cos(a)
   k=min(1,max(0,(n-8)*.5));wide=r*(1+.17*k)*f;high=r*(1-.25*k)*u
   if n==12:
    wide*=1.05
    high*=.76
    if i%8 in (3,5): high*=.73
   if n>=1:
    support=[0,.188,.225,.25,.256,.248,.226,.216,.204,.198,.192,.185,.18][n]
    h2={bone:(1-support)*w for bone,w in h.items()}
    split=.24+.58*exp(-((n-6.75)/1.86)**2)*max(0,f)
    h2['shoulder'+d]=support*split
    h2['neck']=support*(1-split)
    if n in (5,6,7,8,9):
     b=[.15,.455,.49,.377,.132][n-5]*(.64+.36*f)
     if n==5:
      h2[a2]+=h2.pop(a1)
     h2[a2]-=b
     h2[ha]=h2.get(ha,0)+b
   else:h2=h
   out=42+12*exp(-((n-7.4)/2.65)**2)*max(f,0) if n>=2 else 36 if n else 21
   high*=1-.095*exp(-((n-4)/3)**2)
   B.append(vert([s*(cx+out+high*sin(ang)-.15*wide+15*exp(-((n-6.5)/2.6)**2)),cy-wide+np.interp(n,[0,2,4,7,10,12],[8,22,22,7,-22,-33]),z+high*cos(ang)+.16*wide+np.interp(n,[0,2,6,12],[5,2,14,40])],h2))
  if not n:
   strip(A[-2:]+A[:-2],B[-3:]+B[:-3],'arm'+d,0,v)
  else:strip(A,B,'arm'+d,v0,v,[2,3]if n in (10,11) else [],start=-3)
  A=B;v0=v;arm.append(A)
 def palm(f,u,v):
  return [s*(460+.65*u-.15*f+.76*v),-81-f-.14*v,336+.76*u+.16*f-.65*v]
 mid1=vert(palm(22,0,0),{fi:.815,'shoulder'+d:.034,'neck':.151});mid2=vert(palm(-22,0,0),{fi:.815,'shoulder'+d:.034,'neck':.151})
 R=A
 for row,start in enumerate([[R[i%16]for i in range(-3,4)]+[mid1],[R[3],R[4],R[5],mid2,R[11],R[12],R[13],mid1],[R[i]for i in range(5,12)]+[mid2]]):
  A=start;tip='tip'+str(row)+d;off=-3*pi/4-row*pi/2
  length=[42,51,39][row]
  for n,(t,r) in enumerate([(.42,1),(.75,.89),(.95,.59)]):
   B=[]
   for i in range(8):
    a=i*pi/4+off
    B.append(vert(palm((1-row)*(45+3*t)+cos(a)*r*21.5,sin(a)*r*25+3*t,t*length),{fi:.815,'shoulder'+d:.034,'neck':.151}))
   strip(A,B,tip,n*.284,(n+1)*.284);A=B
  disk(A,tip,vert(palm((1-row)*48,4,length+1),{fi:.815,'shoulder'+d:.034,'neck':.151}),[(i/8,.852)for i in range(8)],(.5,1))
 A=[arm[l][i]for l,i in [(9,11),(9,0),(9,1),(10,1),(11,1),(11,0),(11,11),(10,11)]]
 for n,(cx,cy,z,r,t)in enumerate([(368,-110,337,30,.56),(364,-134,346,26,.93),(366,-146,352,18,1)]):
  B=[]
  for i in range(8):
   a=pi*i/4
   B.append(vert((s*(cx+56+10*t-cos(a)*r),cy-20+sin(a)*r*.4,z+31+sin(a)*r*.9),{ha:.82*(1-t),th:.82*t,'shoulder'+d:.142,'neck':.038}))
  strip(A,B,'thumb'+d,n*.285,(n+1)*.285);A=B
 disk(A,'thumb'+d,vert((s*434,-172,386),{th:.82,'shoulder'+d:.142,'neck':.038}),[(i/8,.855)for i in range(8)],(.5,1))
# S-curved tail
A=[T[l][i]for l,i in [(2,7),(3,7),(4,7),(4,8),(4,9),(3,9),(2,9),(2,8)]]
path=np.array([[0,156,303],[-2,199,300],[-17,260,291],[-50,307,267],[-100,341,238],[-165,360,206],[-233,376,179],[-307,415,148],[-386,454,123],[-458,494,115],[-524,541,119],[-580,581,137],[-619,608,169],[-631,615,205],[-623,605,240],[-600,583,261],[-574,554,264],[-554,530,249],[-547,515,239]],float)
ds=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))];ds/=ds[-1]
e=np.array([1,0,0])
for i,p in enumerate(path[1:-1],1):
 t=norm(path[i+1]-path[i-1]);f=norm(np.cross(e,t));e=norm(np.cross(t,f))
 B=[];r=np.interp(ds[i],[0,.16,.67,.96,1],[30,23,19,16,10])
 h=wt('hips','tail1',min(1,i/3)) if i<4 else wt('tail1','tail2',min(1,max(0,(i-4)/6))) if i<=10 else wt('tail2','tail3',min(.88,(i-10)/7))
 for k in range(8):
  a=(k-1)*pi/4;B.append(vert(p+r*(cos(a)*e+sin(a)*f),h))
 strip(A,B,'tail',ds[i-1],ds[i]);A=B
disk(A,'tail',vert(path[-1],h),[(k/8,ds[-2])for k in range(8)],(.5,1))
print('lower',len(F))
# A crown and cheeks lofted from the same loops. Widely spaced vertical
# meridians at the nape give way to much closer spacing across the face.
H=[];head='head'
levels=[
 (718,168,152,149),(732,217,206,190),(752,275,255,224),
 (782,320,282,255),(827,341,293,273),(862,342,295,281),
 (896,334,294,285),(911,326,292,285),(944,308,288,282),
 (975,287,280,275),(1006,278,274,267),(1035,266,261,253),
 (1064,252,243,237),(1109,220,211,211),(1149,179,168,173),
 (1177,123,117,119),(1195,66,65,65),(1200,40,40,40)]
for l,(z,rx,ry,rb) in enumerate(levels):
 R=[];n=40 if l<15 else [32,24,16][l-15]
 for i in range(n):
  a=min(i,n-i)/(n/4)
  s=1 if i<=n/2 else -1;d=side(s)
  if n==40:a=np.interp(a*10,range(21),[0,.111,.222,.33,.441,.563,.704,.883,1.096,1.32,pi/2,1.81,2.00,2.165,2.32,2.46,2.60,2.735,2.87,3.005,pi])
  else:a=a*pi/2
  x=rx*sin(a);y=-(ry if a<=pi/2 else rb)*cos(a)
  # chubby cheeks are fullest forward, and taper below the ears
  x*=1-.059*exp(-((z-829)/93)**2)*sin(a)**4
  q=z;w=head
  if a<1.3:
   y+=22*exp(-((z-808)/60)**2-((x-149)/79)**2)
   y-=exp(-((z-850)/77)**2-(x/134)**2)*56
   y-=exp(-((z-857)/69)**2-((x-190)/95)**2)*13
   y-=exp(-((z-951)/57)**2-((x-119)/61)**2)*22
   y-=exp(-((z-1171)/29)**2-(x/73)**2)*17
   if l in [7,8,9,10] and 1<=i*s%40<=7:
    k=i*s%40
    u={1:.65,2:1,3:1,4:1,5:1,6:1,7:.44}[k]*{7:0,8:.515,9:1,10:.60}[l]
    w=wt(head,'lid'+d,u)
    q-=min(9,(k-3.5)**2*1.12)
    if l in (7,8,9):y+=6*exp(-((x-124)/80)**2)
    if l==10:w={head:1-u-.27,'lid'+d:u,'brow'+d:.27}
   elif l in [11,12,13] and 1<=i*s%40<=7:
    k=i*s%40
    w=wt(head,'brow'+d,{1:.24,2:.89,3:1,4:1,5:1,6:.95,7:.38}[k]*{11:1,12:1,13:.47}[l])
   if l in [1,2,3] and a<.72:
    w=wt(head,'jaw',exp(-(a/.49)**2)*[0,.30,.56,.58][l])
   if l in [3,4,5] and i*s%40==4:
    u=[.26,.52,.29][l-3];w=wt(head,'mouth'+d,u)
    q+=[6,9,3][l-3]*s
  if l in [8,9,10,11,12,13,14] and i*s%40 in [9,10,11]:
   # narrow the ear roots
   y=y*1.11+14
  if l==0:w=wt('neck',head,.52)
  if l==1:
   f=.23*exp(-(a/.35)**2)
   w={'neck':.31,head:.69-f,'jaw':f}
  if l==2:
   f=.54*exp(-(a/.55)**2)
   w={'neck':.15,head:.85-f,'jaw':f}
  if l==5 and a>=.85:q-=6
  R.append(vert((x*s,y,q),w))
 H.append(R)
 if l:
  A=H[l-1];B=R
  for sidekey in ('face','nape'):
   def half(A):
    off=len(A)//4*(-1 if sidekey=='face'else 1)
    return [A[(off+i)%len(A)] for i in range(len(A)//2+1)]
   U=half(A);D=half(B)
   m=len(U)-1;n=len(D)-1
   def pos(i,m,lev):
    return [i/m, (levels[lev][0]-695)/505]
   i=k=0
   while i<m or k<n:
    aa=(i+1)*n;bb=(k+1)*m
    f=[U[i]];u=[pos(i,m,l-1)]
    if aa<=bb:f.append(U[i+1]);u.append(pos(i+1,m,l-1))
    if bb<=aa:f.append(D[k+1]);u.append(pos(k+1,n,l))
    f.append(D[k]);u.append(pos(k,n,l))
    if not (sidekey=='face' and 6<=i<=13 and 3<=l<=6) and not (9<=l<=14 and i in [0,19]):
     face(f,u,sidekey)
    i+=aa<=bb;k+=bb<=aa
print('skull',len(F))
# Muzzle patch. The upper rim hooks around a pair of soft mounds.
A=[H[6][i%40]for i in range(-4,5)]+[H[i][4] for i in (5,4,3)]+[H[2][i%40] for i in range(4,-5,-1)]+[H[i][-4]for i in (3,4,5)]
# keep UV mapping of exterior lips continuous with the head
def muzzleUV(R):
 return [((i-4)*.05+.5,(896-695)/505)for i in range(9)]+[(.7,(levels[i][0]-695)/505)for i in (5,4,3)]+[(.7-i*.05,(752-695)/505)for i in range(9)]+[(.3,(levels[i][0]-695)/505)for i in (3,4,5)]
uv=muzzleUV(A)
# each half, from nose bridge to chin. Mapped from an oval to allow the
# corners to turn up a long way without pushing through the cheeks.
outer=[(0,373,889,0,0),(26,369,887,.02,0),(54,356,882,.1,0),(82,340,881,.22,0),(106,314,874,.37,0),(118,293,858,.52,0),(124,281,839,.63,0),(115,279,814,.5,.12),(99,285,795,.36,.27),(78,300,782,.24,.40),(51,303,774,.13,.52),(26,308,770,.05,.71),(0,310,768,0,.73)]
mid=[(0,390,865,0,0),(22,382,858,.02,0),(47,370,855,.15,0),(69,351,858,.34,0),(86,335,863,.54,0),(99,319,858,.67,0),(104,307,847,.79,0),(96,301,830,.68,.12),(81,301,813,.53,.32),(66,316,801,.37,.49),(45,320,792,.22,.66),(23,324,788,.09,.78),(0,325,786,0,.83)]
lip=[(0,365,844,0,0),(20,360,841,.05,0),(39,354,833,.19,0),(56,345,834,.38,0),(70,336,842,.67,0),(82,326,851,.85,0),(90,319,850,.94,0),(83,321,842,.84,.14),(71,325,830,.67,.32),(58,330,820,.49,.49),(41,334,808,.3,.68),(21,337,804,.12,.87),(0,338,801,0,1)]
# local UV chosen by arc length where the mouth compresses
for l,shape in enumerate([outer,mid,lip]):
 B=[];ub=[]
 for i in range(24):
  s=1 if i<=16 and i>=4 else -1
  k=min(abs(i-4),24-abs(i-4))
  x,y,z,mu,jw=shape[k]
  z-= (1-s)*9*mu
  h={head:max(0,1-mu-jw),'jaw':jw,'mouth'+side(s):mu}
  B.append(vert([x*s,-y,z],h))
  ub.append([.5+x*s*.00138, (np.interp(k,[0,4,6,8,12],[[888,876,835,787,766],[870,859,836,803,787],[849,845,836,819,807]][l])-695)/505])
 ziploop(A,B,'face',uv,ub)
 uv=ub;A=B
# The mouth is a cave with a tongue branching out of its floor.
mouthrim=A
for l in range(2):
 B=[]
 for i,a in enumerate(A):
  x,y,z=V[a];k=min(abs(i-4),24-abs(i-4));s=1 if 4<=i<=16 else -1
  if not l:
   p=[x*.92,y+(7 if k<=2 else 18 if k==3 else 29),z+(-13 if k<=1 else -5 if k==2 else -6 if k>=8 else 0)]
   h=W[a];h={names[k]:v for k,v in h.items()}
  else:
   p=[x*.72,-259-6*cos(k*pi/12),814+24*cos(k*pi/12)+s*3*sin(k*pi/12)]
   wa=.15*sin(k*pi/12)**2;wj=(1-cos(k*pi/12))*.405
   h={head:1-wa-wj,'jaw':wj,'mouth'+side(s):wa}
  B.append(vert(p,h))
 ziploop(A,B,'cave',polar(24,[1,.82][l],-5*pi/6),polar(24,[.82,.55][l],-5*pi/6),range(13,19) if l else [])
 if not l:M=B
 A=B
disk(A,'cave',vert((0,-234,822),wt(head,'jaw',.38)),polar(24,.55,-5*pi/6))
A=M[13:20]+A[19:12:-1]
for l,(y,z,rx,rz,u) in enumerate([(-293,813,34,8,.015),(-315,819,31,9,.085),(-335,820,28,10,.325),(-347,819,21,8,.63)]):
 B=[]
 for i in range(14):
  a=(i-3)*pi/7
  B.append(vert([-rx*sin(a),y+5*sin(a)**2,z-rz*cos(a)],wt('jaw','tongue',u)))
 strip(A,B,'tongue',l*.21,(l+1)*.21);A=B
disk(A,'tongue',vert([0,-354,819],wt('jaw','tongue',.77)),[(i/14,.84)for i in range(14)],(.5,1))
print('face',len(F))
# ears constructed as dishes. Replace the lower inside portion of the
# outer rim with a bridge into the meridians at the temples.
for s in [1,-1]:
 d=side(s);ear='ear'+d;back='back'+d
 def ep(a,r,depth):
  b=cos(a);c=sin(a)
  x=385+r*(180*b-16*c);z=1160+r*(219*c+12*b)
  y=53+(x-385)*.38+depth
  x-=.32*depth
  # taper the dish into the temples
  u=exp(-((z-1010)/163)**2-((x-211)/112)**2)
  x+=60*u
  y+=u*(10-.43*depth)
  t=min(1,max(0,(x-192+(z-1050)*.55)/195))
  u=max(0,min(1,(z-1050)/230))
  return vert([s*x,y,z],{head:1-.48*t,'ear1'+d:.48*t*(1-u*.63),'ear2'+d:.48*t*u*.63})
 C=ep(0,0,2)
 for l,(n,r,dep,uvr) in enumerate([(12,.39,-8,.34),(24,.67,-40,.58),(24,.786,-74,.712),(24,.86,-86,.808),(24,.941,-76,.898),(24,.996,-40,1),(24,.994,0,1),(24,.93,39,.842),(24,.715,71,.638),(12,.42,88,.372)]):
  B=[ep(i*2*pi/n,r,dep)for i in range(n)]
  if not l:disk(B,ear,C,polar(n,uvr))
  elif l==6:
   E=A;D=B
   for i in range(24):
    if not 11<=i<18:face([A[i],A[(i+1)%n],B[(i+1)%n],B[i]],[(i/24,0),((i+1)/24,0),((i+1)/24,.45),(i/24,.45)],'rim'+d)
  else:ziploop(A,B,ear if l<6 else back,polar(len(A),pr),polar(n,uvr))
  A=B;pr=uvr
 disk(A,back,ep(0,0,94),polar(12,pr))
 A=E[11:19]+D[18:10:-1]
 B=[H[l][9*s]for l in range(14,7,-1)]+[H[8][10*s]]+[H[l][11*s]for l in range(8,15)]+[H[14][10*s]]
 strip(A,B,'root'+d,0,1)
print('ears',len(F))
# knitted team scarf. Its two boundaries coincide edge for edge with
# the jumper and the underside of the cheek, including all the weights.
A=T[-1]
for l,(r,z,v) in enumerate([(161,584,.078),(186,591,.138),(196,608,.249),(193,625,.345),(183,637,.39),(200,648,.462),(203,666,.57),(196,682,.674),(185,691,.75),(182,700,.85),(176,711,.928)]):
 B=[]
 for i in range(24):
  a=2*pi*i/24
  dr=3*cos(6*a+l*.43)+2*sin(3*a)
  t=l/10
  w={'chest':.67*(1-t)**2,'head':.47*t*t,'neck':1-.67*(1-t)**2-.47*t*t}
  B.append(vert([(r+dr-21*sin(a)**2)*sin(a),-(r+dr)*.936*cos(a)-5,z+5*sin(a*2+l*.25)-.3*l*cos(2*a)],w))
 strip(A,B,'scarf',v0 if l else 0,v);A=B;v0=v
strip(A,H[0],'scarf',v0,1)
A=H[-1]
for l,(r,z) in enumerate([(65,1219),(77,1248),(74,1281),(58,1304),(34,1320)]):
 B=[]
 for i in range(16):
  a=i*pi/8;q=r+4*cos(i*pi+l*2.15)
  B.append(vert([q*sin(a)-l*2,-q*cos(a)+l*3,z+4*cos(a*5+l)],head))
 strip(A,B,'puff',l*.17,(l+1)*.17);A=B
disk(A,'puff',vert([-9,12,1331],head),[(i/16,.85)for i in range(16)],(.5,1))
print('total',len(F))
# consistent winding; material borders share seam vertices
def orient():
 global V,F,W,UV,lab
 from collections import defaultdict
 adj=defaultdict(list)
 for i,f in enumerate(F):
  for a,b in zip(f,f[1:]+[f[0]]):adj[min(a,b),max(a,b)].append((i,a<b))
 errors=[(k,v)for k,v in adj.items() if len(v)!=2]
 assert len(errors)==0,errors[:5]
 flip={0:False};st=[0]
 while st:
  i=st.pop();f=F[i]
  for a,b in zip(f,f[1:]+[f[0]]):
   for k,o in adj[min(a,b),max(a,b)]:
    if k==i:continue
    new=flip[i]^(o==(a<b))
    if k not in flip:flip[k]=new;st.append(k)
    assert flip[k]==new
 assert len(flip)==len(F)
 for i,y in flip.items():
  if y:F[i].reverse();UV[i]=UV[i][::-1]
 used=np.unique(F);fm={x:i for i,x in enumerate(used)}
 V=np.array(V)[used]*.001;W=[W[i]for i in used]
 F=np.vectorize(fm.__getitem__)(np.array(F));UV=np.array(UV);lab=np.array(lab)
 a,b,c=V[F].transpose(1,0,2)
 if np.sum(a*np.cross(b,c))<0:F=F[:,::-1];UV=UV[:,::-1]
orient()
# Knit keeper centered at the nape, in the jumper material
strap=(lab=='scarf')&(np.abs(UV[:,:,0].mean(1)-.5)<.044)
lab[strap]='keeper'
def normals(P):
 a,b,c=P[F].transpose(1,0,2)
 area=np.cross(b-a,c-a)
 N=np.zeros_like(P)
 for r in range(3):np.add.at(N,F[:,r],area/np.maximum(np.linalg.norm(area,axis=1,keepdims=True),1.e-12)**.65)
 return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1.e-12)
# Relax the transitions where several rings meet.
def relax():
 adj=[set() for _ in V]
 for f in F:
  for k in f:adj[k].update(f)
 blend=np.zeros(len(V))
 for key,mask,value in [('root',np.ones(len(F),bool),.095),('arm',UV[:,:,1].mean(1)<.20,.38),('scarf',UV[:,:,1].mean(1)>.80,.18),('leg',UV[:,:,1].mean(1)<.21,.26)]:
  pts=F[np.char.startswith(lab,key)&mask]
  blend[pts]=np.maximum(blend[pts],value)
 for _ in range(3):
  v=V.copy()
  for i in np.where(blend>0)[0]:
   V[i]=mix(v[i],v[list(adj[i])].mean(0),blend[i])
relax()
# Turn the palms out so the separate finger pads read in front view
for s in (1,-1):
 d=side(s)
 palm=lab=='arm'+d
 factor=np.zeros(len(V))
 factor[F[palm]]=np.clip((UV[palm,:,1]-.515)/.255,0,1)
 for k in ('thumb','tip0','tip1','tip2'):
  factor[np.unique(F[lab==k+d])]=1
 u=norm(np.array([.73,-.145,-.676]))
 for i in np.where(factor>0)[0]:
  base=np.array([.429,-.066,.359])
  v=V[i]*[s,1,1]-base
  angle=-.70*factor[i]
  v=cos(angle)*v+sin(angle)*np.cross(u,v)+(1-cos(angle))*np.dot(u,v)*u
  V[i]=(v+base)*[s,1,1]
  V[i,2]+=max(0,min(1,(abs(V[i,0])-.414)/.048))*.020
  V[i,0]+=s*factor[i]*.012
# 8-edge thumb socket. Fair the first thumb course into the heel of
# the hand and then roll the outer two courses over its pad.
for s in (1,-1):
 d=side(s)
 fl=lab=='thumb'+d
 def row(v):
  return np.unique(F[fl][np.isclose(UV[fl,:,1],v)])
 c=V[row(0)].mean(0)*[s,1,1]
 u=norm(np.array([.10,-.625,.78]))
 ax=norm(np.array([-1,-.25,0]));ay=norm(np.cross(ax,u));ax=norm(np.cross(u,ay))
 for k,(v,r,h,share) in enumerate([(.285,28,17,.16),(.57,25,38,.29),(.855,17,54,.43),(1,0,62,.48)]):
  for a,i in enumerate(row(v)):
   ang=a*pi/4
   p=c+.001*(u*h+r*(ax*cos(ang)+ay*sin(ang)))
   V[i]=p*[s,1,1]
   W[i]={names.index('hand'+d):.82-share,names.index('thumb'+d):share,names.index('shoulder'+d):.122,names.index('neck'):.058}
# Preserve clearance when the mouse wipes its eyes. Bring the soft
# lower muzzle in at its base, retaining the rolled upper lip.
for i in np.unique(F[np.isin(lab,['face','cave','tongue'])]):
 x,y,z=V[i]
 if y<-.04 and z<.972:
  V[i,1]+= .018*exp(-((z-.823)/.094)**4-(x/.158)**4)*min(1,(-y-.04)/.17)
for s in (1,-1):
 d=side(s)
 for i in np.unique(F[np.isin(lab,['arm'+d,'thumb'+d,'tip0'+d,'tip1'+d,'tip2'+d])]):
  x,y,z=V[i];x*=s
  t=exp(-((x-.416)/.101)**4-((z-.383)/.084)**4)*min(1,max(0,(-y-.035)/.055))
  if 10 not in W[i]:continue
  bias=min(.85*W[i][10],.072*t)
  if names.index('shoulder'+d) in W[i]:
   W[i][10]-=bias;W[i][names.index('shoulder'+d)]+=bias
  V[i,0]+=s*.005*t
  rad=exp(-((x-.367)/.050)**2-((z-.413)/.062)**2)*min(1,max(0,(-y-.026)/.060))
  V[i,0]+=s*.011*rad; V[i,1]+=.010*rad; V[i,2]-=.005*rad
N=normals(V)
weights=np.zeros((len(V),len(names)))
for i,w in enumerate(W):
 for k,x in w.items():weights[i,k]=x
def posed(m):return np.einsum('nij,nj->ni',(weights@m[:,:3].reshape(len(names),12)).reshape(-1,3,4),np.c_[V,np.ones(len(V))])
