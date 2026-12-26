from common import *
# Measurements in mm; the longitudinal coordinates of a strip are brush-space.
atlas={}
class Surface:
 def __init__(self):
  self.P=[];self.W=[];self.F=[];self.tex=[];self.part=[]
 def dot(self,p,w):
  self.P.append(np.array(p,float))
  if type(w)==str:w={w:1}
  self.W.append({n:t for n,t in w.items() if t>1e-6})
  return len(self.P)-1
 def tri(self,a,b,c,key,A,B,C):
  self.F.append((a,b,c));self.tex.append([A,B,C]);self.part.append(key)
 def band(self,key,R,T=None,cut=0,skip=None,open=False):
  if T is None:T=np.linspace(0,1,len(R))
  for i,(r,s) in enumerate(zip(R,R[1:])):
   N=len(r);count=N-int(open)
   for j in range(count):
    a=(j+cut)%N;b=(a+1)%N
    if skip and skip(i,a):continue
    A,B,C,D=r[a],r[b],s[b],s[a]
    p,q=j/count,(j+1)/count
    x,y,z,w=(p,T[i]),(q,T[i]),(q,T[i+1]),(p,T[i+1])
    if norm(self.P[A]-self.P[C])<norm(self.P[B]-self.P[D]):
     self.tri(A,B,C,key,x,y,z);self.tri(A,C,D,key,x,z,w)
    else:
     self.tri(A,B,D,key,x,y,w);self.tri(B,C,D,key,y,z,w)
 def join(self,key,a,b):
  # Walk two ordered polylines in lockstep, inserting darts when the counts differ.
  i=j=0
  axis=np.argmax(np.abs(np.subtract(a[-1][1],a[0][1])))
  while i+1<len(a) or j+1<len(b):
   A,X=a[i];B,Y=b[j]
   step=j+1==len(b)
   if not step and i+1<len(a):
    D,V=a[i+1];C,U=b[j+1]
    lead=(np.array(V)+X)-(np.array(U)+Y)
    d=lead[axis]
    step=d<0 if abs(d)>1e-6 else norm(self.P[D]-self.P[B])<=norm(self.P[C]-self.P[A])
   if step:
    i+=1;D,V=a[i];self.tri(A,D,B,key,X,V,Y)
   else:
    j+=1;C,U=b[j];self.tri(A,C,B,key,X,U,Y)
 def loops(self,key,R,T,cut=0):
  prev=None
  for row,t in zip(R,T):
   if not row:continue
   n=len(row)
   pts=[(row[(j+cut)%n],(j/n,t)) for j in range(n+1) if row[(j+cut)%n]!=None]
   if prev:self.join(key,prev,pts)
   prev=pts
 def close(self,key,r):
  n=len(r);uv=[(.5+.5*sin(i*2*pi/n),.5+.5*cos(i*2*pi/n)) for i in range(n)]
  if key.startswith(('crown','knuckle')):
   center=self.dot(np.mean([self.P[a] for a in r],0),self.W[r[0]])
   for j in range(n):self.tri(r[j-1],r[j],center,key,uv[j-1],uv[j],(.5,.5))
   return
  for i in range(1,n-1):
   a,b,c=(i//2,-1-(i-1)//2,(i+1)//2) if i%2 else (i//2,-1-i//2,-i//2)
   self.tri(r[a],r[b],r[c],key,uv[a],uv[b],uv[c])
 def clean(self):
  u=sorted(set(np.ravel(self.F)))
  self.W=[self.W[i] for i in u];self.P=np.array(self.P)[u];self.F=np.searchsorted(u,self.F)
  self.tex=np.array(self.tex)
def wt(a,b,q):
 return {a:1-q,b:q}
def sidestr(d):return 'R' if d>0 else 'L'
def body():
 m=Surface();tor=[]
 # pelvis, belt ridges, tunic, ribcage, shoulder saddle, neck
 for i,(z,r,f,b) in enumerate([(892,173,109,123),(949,180,110,130),(1000,160,100,109),(1010,169,114,117),(1053,164,112,112),(1066,150,99,98),(1100,163,108,100),(1160,153,109,94),(1260,177,124,108),(1350,170,121,107),(1427,187,117,102),(1490,157,83,80),(1513,80,54,64),(1547,54,53,60),(1573,56,63,61)]):
  row=[]
  for j in range(24):
   a=j*pi/12;u,h=sin(a),cos(a)
   fold=1+(.043*sin(a*9+.03*z)+.025*sin(5*a-.04*z))*(5<=i<=10)
   x=r*u*fold;y=(f if h>0 else b)*h*fold
   t=z+(-27*h*h if i==0 else (10*u-5*h) if 2<=i<=5 else (-14*u*u if i==11 else 0))
   if i==9:x*=1-.086*u**6
   if i in (12,13,14):y+=8*(i-12)
   if i<9:w=wt('hips','spine',smooth((z-1055)/150)) if i<8 else wt('spine','chest',.58)
   elif i<12:w=wt('chest','shoulder'+sidestr(x),smooth((abs(x)-40)/130)*[.16,.62,.68][i-9])
   else:w=wt('chest','neck',(.26,.82,1)[i-12])
   row.append(m.dot(v(x,y,t),w))
  tor.append(row)
 T=[0,.08,.14,.163,.238,.257,.33,.41,.55,.67,.77,.84,.889,.945,1]
 for i,row in enumerate(tor):
  if i==1:tor[i]=[]
  elif i not in (0,9,10,11):tor[i]=row[::2]
 m.loops('torso',[r[len(r)//2:]+r[:len(r)//2] for r in tor[:10]],T[:10])
 m.band('torso',tor[9:12],T[9:12],12,lambda i,j:j%12 in (4,5,6,7))
 m.loops('torso',[r[len(r)//2:]+r[:len(r)//2] for r in tor[11:]],T[11:])
 bridge=[m.dot(v(0,d,z),'hips') for d,z in [(55,844),(0,832),(-57,846)]]
 for k,s in sides.items():
  at=lambda i,j:tor[i][(s*j)%24]
  # underside to front, over upper arm to back
  ring=[at(9,j) for j in [6,5,4]]+[at(10,4)]+[at(11,j) for j in range(4,9)]+[at(10,8),at(9,8),at(9,7)]
  arm(m,k,s,ring)
  ring=[at(0,j) for j in range(13)]+bridge[::-1]
  leg(m,k,s,ring)
 head(m,tor[-1]);cloak(m);skirt(m);plate(m);tassel(m)
 fray(m)
 m.clean()
 return m
def fray(m):
 # Split the final hem edges to break mechanically even zigzags.
 rng=np.random.default_rng(829)
 for i in range(len(m.F)):
  key=m.part[i]
  if key not in ('skirt','mantle'):continue
  uv=m.tex[i]
  if sum(p[1]==1 for p in uv)!=2:continue
  k=next(j for j in range(3) if uv[j][1]<1)
  a,b,c=[m.F[i][j%3] for j in range(k,k+3)]
  A,B,C=[uv[j%3] for j in range(k,k+3)]
  P,Q=m.P[b],m.P[c]
  if key=='mantle' and abs(P[0])>297:continue
  if rng.random()<.18:continue
  s=rng.uniform(.26,.74)
  dx=unit(Q-P)
  pt=mix(P,Q,s)+rng.choice([-1.,1.])*rng.uniform(16,36)*(Z-dx*dx[2])
  pt[2]-=6.
  w={n:mix(m.W[b].get(n,0),m.W[c].get(n,0),s) for n in set(m.W[b])|set(m.W[c])}
  w=dict(sorted(w.items(),key=lambda t:-t[1])[:4])
  d=m.dot(pt,w);D=mix(np.array(B),np.array(C),s)
  m.F[i]=(a,b,d);m.tex[i]=[A,B,D]
  m.tri(a,d,c,key,A,D,C)
def leg(m,k,s,ring):
 # +x at outer thigh. 16-edge gusset reduced into a 12-edge leg
 A='leg'+k;B='shin'+k;C='foot'+k
 R=[]
 # section: z, lateral offset, shin line, half width, front and rear depth
 for i,(z,x,y,w,a,b) in enumerate([
 (830,90,2,83,102,105),(774,96,4,79,96,91),(688,97,8,73,88,78),(608,90,14,68,76,69),(557,86,17,61,70,54),(519,85,22,66,73,56),(488,86,17,75,64,60),(458,90,10,66,60,65),(426,94,4,78,67,80),(392,90,1,61,56,65),(372,90,1,64,57,62),(355,91,-4,55,51,55),(316,92,-7,56,52,57),(270,92,-9,46,45,52),(214,89,-10,39,40,44),(165,87,-7,34,39,37),(155,87,-7,44,45,46),(134,87,-6,42,49,46),(105,87,-5,40,50,48),(82,87,-1,45,74,54),(64,87,17,48,121,76),(46,87,58,54,147,121),(18,87,62,57,147,126),(0,87,62,55,145,125)]):
  row=[]
  nr=12 if i in (0,5,6) or i>=20 else 8
  if i in (2,13,17):continue
  for j in range(nr):
   t=j*2*pi/nr;u,h=sin(t),cos(t)
   f=1+(.056*sin(5*t+i*1.9)+.032*cos(3*t-i))*(2<=i<=10)
   xx=x+w*u*f;yy=y+(a if h>0 else b)*h*f;zz=z
   if i<2:zz+=max(-u,0)**3*(-20+10*i)+max(-h,0)*16
   if 3<=i<=10:zz+=u*[8,-13,-5,19,-11,-19,6,12][i-3]+h*8*sin(i+1)
   if 11<=i<=17:zz+=u*6*sin(i)+h*4*cos(i)
   if i>=19:
    xx=x+w*u*(1+.16*h+.19*h*h)-6*max(0,h)
    if i>=20:yy+=h*(1-abs(h))*45
    if i==21:zz+=14*(1-h*h)-6*h
    if i==20:zz+=13*(1-h*h)
   if i<3:wt0=wt('hips',A,[.65-.15*h,.94,1][i])
   elif i<14:wt0=wt(A,B,smooth((587-z)/137))
   else:wt0=wt(B,C,smooth((151-z)/68)) if yy<90 else wt(C,'toe'+k,smooth((yy-92)/87))
   row.append(m.dot(v(s*xx,yy,zz),wt0))
  R.append(row)
 # bridge the fork of the trousers onto each leg with four darts
 cor=[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,11,12]
 for j in range(16):
  a,b=cor[j:j+2]; p,q=ring[j],ring[(j+1)%16]
  uv=(j/16,0),((j+1)/16,0),(b/12,.066),(a/12,.066)
  m.tri(p,q,R[0][b%12],'leg'+k,*uv[:3])
  if a!=b:m.tri(p,R[0][b%12],R[0][a],'leg'+k,uv[0],uv[2],uv[3])
 R[-1]=[idx if j not in (2,5,7,10) else None for j,idx in enumerate(R[-1])]
 m.loops('leg'+k,R,[.066,.12,.273,.32,.359,.39,.427,.457,.49,.51,.53,.57,.69,.744,.76,.82,.856,.897,.936,.972,1])
 m.close('sole'+k,[i for i in R[-1] if i!=None])
def arm(m,k,s,ring):
 A='arm'+k;B='fore'+k;C='hand'+k;D='fingers'+k
 S,E=bones[A][1:];W=bones[B][2]
 out=unit(v(s*.643,0,.766))
 F=unit(W-E)
 R=[ring]
 # flare of torn short sleeve over the bandages
 data=[(62,70,64,70),(129,69,64,72),(202,72,66,76),(245,84,72,84),(238,50,49,55),(276,42,42,45),(315,43,44,45),(344,45,42,43),(382,49,48,48),(425,48,45,45),(467,42,42,43),(530,32,32,37),(563,30,28,34),(582,27,24,31),(608,30,25,36),(638,32,24,43),(669,33,25,43),(696,31,22,41),(714,22,18,37)]
 for i,(d,o,inside,w) in enumerate(data):
  row=[]
  nr=8 if i<10 else 12
  for j in range(nr):
   a=j*2*pi/nr;h=sin(a);u=-cos(a)
   dd=d
   if i==3:dd+=19*sin(a*5+s)+13*cos(3*a+2)+14*u
   if i==4:dd-=8
   p=(S+(E-S)*dd/315 if dd<=315 else E+F*(dd-315)*.001)*1000
   p+=out*(u*(o if u>0 else inside))+Y*(w*h)
   if i<=3:
    p+=out*(u*7*sin(5*a+i*.52))+Y*(9*h*sin(5*a+i*.52))
    if i==0:p=mix(mix(m.P[ring[j*12//nr]],m.P[ring[(j*12//nr+1)%12]],j*12/nr%1),p,.63+.26*u)
    if i<=1:p+=out*(10-10*i)
   if 5<=i<13:p+=F*(6*h*(-1)**i+3*u)
   if i>=14:
    p+=F*(h*(-9 if s>0 else 2)-7*h*h)
    p+=out*(6*h-4)
    if s>0:
     p+=out*([3,7,6,-2,-18][i-14])+F*((0 if i==18 else 4)*max(0,u))
     p+=out*(-10*max(0,h)*max(0,-u))
    else:
     p+=out*([0,1,0,-8,-21][i-14])+F*([0,1,7,15,22][i-14]-9*h*h)
   if i<2:w0=wt('shoulder'+k,A,[.54,.96][i])
   elif d<500:w0=wt(A,B,smooth((d-263)/105))
   elif d<=620:w0=wt(B,C,smooth((d-544)/72))
   else:w0=wt(C,D,smooth((d-641)/66)*.76)
   row.append(m.dot(p,w0))
  R.append(row)
 T=[0,.08,.166,.25,.31,.341,.39,.442,.48,.535,.59,.64,.714,.758,.79,.824,.87,.915,.954,1]
 m.loops('arm'+k,R[:15],T[:15])
 m.band('arm'+k,R[14:],T[14:],0,lambda i,j:i in (1,2) and j in (2,3))
 if k=='R':
  m.close('knuckleR',R[-1])
 else:
  # Resting hand, index pinching towards the thumb, remaining fingers curl together.
  last=R[-1]
  for j,id in enumerate(last):
   p=m.P[id]
   m.P[id]=p-17*F+out*(9-7*(-cos(j*pi/6)))
  for key,js in [('index',[1,2,3,4,5]),('curl',[5,6,7,8,9,10,11,0,1])]:
   root=[last[i] for i in js];tip=[]
   for i,j in enumerate(js):
    if key=='index':
     d=159-3*cos(2*pi*i/5)
     y,z=[(23,-35),(39,-34),(43,-24),(35,-15),(22,-17)][i]
    else:
     d=[157,162,158,149,142,143,154,160,159][i]
     y,z=[(13,-22),(0,-19),(-17,-21),(-28,-27),(-32,-35),(-26,-42),(-15,-46),(2,-46),(14,-42)][i]
    tip.append(m.dot(W*1000+F*d+Y*y+out*z,D))
   m.band(key,[root,tip])
   m.close(key+'tip',tip)
 # Thumb web, root, and pad, tied into thenar edge of palm
 b=[R[15][2],R[15][3],R[15][4],R[16][4],R[17][4],R[17][3],R[17][2],R[16][2]]
 rr=[b]
 for i in range(2):
  t=[]
  H,L=([(637,54,-9),(671,58,-26)] if s>0 else [(654,63,-9),(698,56,-19)])[i][:2]
  for j in range(8):
   a=(j-1)*pi/4
   p=W*1000+(H-582)*F+L*Y+out*((-9 if not i else (-25 if s>0 else -32))+(15-4*i)*sin(a))
   p+=(F*.76-Y*.65 if i else F)*((-13 if i else -18)*cos(a))
   if not i:p+=Y*4*cos(a)
   t.append(m.dot(p,C))
  rr.append(t)
 m.band('thumb'+k,rr)
 m.close('pad'+k,rr[-1])
def head(m,neck):
 # 24 meridians. heights sweep up from chin into mandibular angle
 rows=[(1576,55,94,60),(1585,59,120,66),(1601,63,123,72),(1614,65,119,77),(1625,66,123,82),(1637,67,122,87),(1644,68,138,90),(1650,69,143,93),(1670,71,131,95),(1687,71,118,98),(1700,72,122,99),(1715,76,118,100),(1738,85,113,99),(1761,95,107,101),(1780,91,91,94),(1800,76,64,74),(1811,51,44,49)]
 R=[neck]
 for i,(z,r,f,b) in enumerate(rows):
  a=[]
  for j in range(24):
   l=min(j,24-j);s=1 if j<=12 else -1
   t=l*pi/12;h=cos(t);u=sin(t)
   x=r*u;y=(f if h>0 else b)*h;t0=z
   if i<12:
    t0+=min(1,l/5)**1.5*[14,23,20,16,12,8,7,6,2,0,0,0][i]
    if l<6:
     x=r*[0,.205,.464,.707,.893,.98][l]
     y=[[94,92,84,71,52,33],[120,118,108,84,58,32],[123,122,111,89,62,32],[119,117,110,93,65,32],[123,121,111,95,64,37],[122,119,110,98,68,40],[138,124,108,97,72,43],[143,125,109,99,78,45],[131,115,110,104,88,53],[118,107,104,102,86,58],[122,118,118,111,94,61],[118,116,115,108,91,60]][i][l]
    if l==6:
     x+=[0,0,1,9,18,19,18,18,17,15,12,10][i]; y+=4
    if l==7:y+=4
    if l>=7:x+=u*(8 if i>=4 else 0);y-=min(7,i)*.7
    if i>=9 and l==5:x+=[6,9,9][i-9]
    if l==6 and i==11:x+=2
    if l==7 and i>8:x+=(i-8)*2.5
   else:
    # One swept mass, biased toward the long forelock. Small waves are
    # continuous over the part, through the temple and around the nape.
    th=j*pi/12
    plump=sin(3*th+.7*i)+.56*sin(5*th-.3*i)
    rr=[89,94,90,75,48][i-12]
    dy=[118,118,106,83,56][i-12] if h>=0 else [104,109,104,84,54][i-12]
    x=(rr+plump*2.6)*u+[1,3,4,6,8][i-12]*s
    y=(dy+plump*2)*h+3
    t0=z+2.5*plump+2*sin(th+.2)
    if i==12:
     if l<=4:
      x+=u*(6 if s>0 else -1)
      y+=[2,4,11,17,18][l] if s>0 else [2,2,4,8,12][l]
      t0-=[0,5,16,17,13][l] if s>0 else 0
     if l==5:x+=3;y+=9
     if l==6:x+=2
     if l>=8:y-=6*abs(h)
    if i==13 and j in (1,2,3,4):x+=3;y+=8;t0-=6
    if i==13 and j==0:y+=4
    if i==14 and j in (2,3,4):y+=6
    if i==14 and j in (0,1,23):y+=6
    if i==12 and j in (0,1,23):y-=2
    if i>=14:
     wave=sin(2*th+.22*i)+.52*cos(4*th-.24*i)
     t0+=2.65*wave
     if i==15 and l<4:t0+=4
     if i==16 and j==21:t0+=3
     x+=1.8*u*wave; y+=2.3*h*wave
    if i==15:t0-=3
    if i==16:t0-=1
   w=wt('neck','head',([.56,.87,1][min(i,2)] if l>=4 else 1))
   a.append(m.dot(v(x*s,y,t0),w))
  R.append(a)
 # Preserve the facial loops from ear to ear. The back of the skull
 # needs only five transverse arcs between the ears and the occiput.
 T=[0,.041,.09,.146,.192,.235,.282,.31,.34,.42,.49,.549,.616,.71,.793,.86,.924,.97]
 
 def meridian(row,j):
  return R[row][j%24 if row else j%24//2],((j+12)/24,T[row])
 def arc(i,start,end,step):
  return [meridian(i,j) for j in range(start,end+1,step)]
 m.join('face',arc(0,-6,6,2),arc(1,-6,6,1))
 for i in range(1,12):m.join('face',arc(i,-6,6,1),arc(i+1,-6,6,1))
 for sign in [-1,1]:
  near=[meridian(i,6*sign) for i in range(13)]
  for j in (7,8,10,12):
   levels=range(1,13) if j==7 else (0,2,6,9,12)
   far=[meridian(i,sign*j) for i in levels]
   if j==7:far=[meridian(0,sign*8)]+far
   if j==8:near=near[1:]
   m.join('face',near,far)
   near=far
 for i in (12,13,14,15,16):
  if i==12:a=[meridian(i,j) for j in range(-12,13) if abs(j)<8 or j%2==0]
  step=1 if i<=13 else (2 if i<16 else 3)
  b=arc(i+1,-12,12,step)
  m.join('face',a,b);a=b
 ring=R[-1][::3];peak=m.dot(v(12,16,1819),'head')
 for i in range(8):
  uv=lambda j:(.5+.5*sin(j*pi/4),.5+.5*cos(j*pi/4))
  m.tri(ring[i-1],ring[i],peak,'crown',uv(i-1),uv(i),(.5,.5))
def cloak(m):
 R=[]
 # cowl and cape share a single pleated surface, cut high above each arm
 for i in range(9):
  row=[]
  for j in range(32):
   t=j*pi/16;u,h=sin(t),cos(t);l=abs(u);front=h>0
   k=sidestr(u);deep=(1-l)**1.45
   a=sin(9*t-.32*i)+.61*cos(14*t+.21*i)
   if i<=4:
    r=[73,116,144,152,149][i]
    d=([83,107,144,163,151] if front else [80,122,160,185,168])[i]
    x=u*(r+4*a)
    y=h*(d+4*a)+[8,1,0,0,0][i]
    z=[1540,1583,1569,1557,1545][i]-h*h*([12,56,78,102,116] if front else [0,12,28,94,106])[i]-deep*([0,0,9,17,20] if front else [0,0,10,62,69])[i]+7*sin(t*3+i*.7)
    if i==4:z-=8
    w=wt('chest','shoulder'+k,l*l*.32)
   else:
    q=(i-5)/3
    r=211+194*q
    # contour out over the sleeve then back toward torso at lower edges
    x=(r+(7+8*q)*a)*u*(1-.46*q*h*h)
    y=(184-13*q+(7+7*q)*a)*h*(1+.8*l*l)
    if not front:
     y-=14+(25+17*l*l)*q-(31*abs(h)**3)*q
     y+=smooth((.91-l)/.4)*min(54,max(0,-y-149))*smooth((z-985)/144)
    elif i>=6:
     x0=abs(x)
     limit=np.interp(x0,[0,42,97,138,172,240],[144,137,122,103,84,84])
     y=mix(y,limit+5*a,(.97 if i==6 else .99)*smooth((247-x0)/55))
     if j in (3,4,5) and i==8: z+=48 if j==4 else 24
     if j==4 and i>=7:y-=31
    z=1556-111*h*h-deep*(79 if front else 128)-q*(170+100*abs(h)+(0 if front else 136*deep))
    z+=sin(3*t+.2)*7+24*l**8*q+q*q*(25*sin(7*t)+18*cos(5*t))
    if i==8:z+=(-1)**j*(22+12*cos(7*t));x+=9*sin(19*t)
    if i>=5 and abs(h)<.1 and not front:y+=12+26*q
    if i>5:
     z-=q*(62*l**2*abs(h)+32*sin(3*t)+17*sin(8*t))*abs(h)**.45
     if not front:z+=q*(-128*l*abs(h)+16*deep)
    hwt=smooth((l-.62)/.35)
    if front:
     w=wt('chest','spine',q*.37)
    else:w=wt('cape1','cape2',smooth((q-.5)*2)*.52) if q>.12 else wt('chest','cape1',.52)
    if not front and q>0 and l<.88:
     tuck=smooth((1425-z)/402)*.64*(1-.19*l)
     w={n:v0*(1-tuck) for n,v0 in w.items()}
     w['hips']=tuck
    w={n:v0*(1-hwt) for n,v0 in w.items()}
    w.update({'arm'+k:hwt*(.22+.58*q),'shoulder'+k:hwt*(.78-.58*q)})
   if len(w)>4:w=dict(sorted(w.items(),key=lambda it:-it[1])[:4])
   row.append(m.dot(v(x,y,z),w))
  R.append(row)
 for i in range(6):
  if i in (0,2,4):R[i]=R[i][::2]
  elif i in (1,3,5):
   R[i]=[idx if j%4!=3 else None for j,idx in enumerate(R[i])]
  r=R[i];cut=len(r)*3//4;R[i]=r[cut:]+r[:cut]
 for i in range(6,9):R[i]=R[i][24:]+R[i][:24]
 m.loops('mantle',R,[0,.076,.159,.282,.331,.419,.6,.797,1])
def skirt(m):
 R=[]
 for i,q in enumerate([0,.215,.56,.835,1]):
  row=[]
  for j in range(32):
   t=j*pi/16;u,h=sin(t),cos(t)
   wave=(sin(9*t+.7*q)+.65*sin(14*t-.9*q)+.4*cos(3*t))*q
   r=184+65*q+15*wave
   y=h*((129+43*q if h>0 else 145+35*q)+16*wave)*(1+.29*u*u)
   x=r*u
   z=1003-364*q+8*u-6*h+q**3*(24*u+28*sin(t*5)+15*cos(10*t))
   if i==4:z+=(-1)**j*(24+13*cos(3*t))+(49 if j in [0,15] else 0)
   a=smooth(abs(u)*1.3)*q**.5*.79
   influence=smooth(q*2.5)
   a=(.32+.56*smooth(abs(u)*1.4))*influence if h>0 else influence*(.27+.59*smooth((abs(u)-.39)*1.86))
   w={'hips':1-influence,'leg'+sidestr(u):a,('skirtF' if h>0 else 'skirtB'):influence-a}
   row.append(m.dot(v(x,y,z),w))
  R.append(row)
 for i in (0,1):
  R[i]=[p if j%2==0 else None for j,p in enumerate(R[i])]
 m.loops('skirt',R,[0,.219,.55,.828,1],24)
def plate(m):
 R=[]
 for i,(x,z,d) in enumerate([(174,1594,113),(216,1598,133),(263,1563,158),(299,1518,161),(335,1487,166),(351,1482,172)]):
  row=[]
  for j in range(7):
   a=(j-3)/3
   h=(1-a*a)**.5
   p=v(-(x-9*a*a+7*sin(i+j*1.6)),d*a,z+11+(6 if i>=3 else 0)-(1-h)*(54+4*i)+a*5-14*exp2(i,j))
   row.append(m.dot(p,wt('shoulderL','armL',[.12,.21,.38,.50,.61,.67][i])))
  R.append(row)
 m.band('plate',R,[0,.23,.48,.73,.937,1],open=True)
def exp2(i,j):return math.exp(-((i-2)**2+(j-4)**2)*.5)
def tassel(m):
 R=[]
 for i,(z,x,y,w) in enumerate([(1065,102,108,18),(1038,111,116,38),(1008,123,122,33),(984,129,124,15),(881,156,146,13),(862,162,147,22),(843,163,151,16),(791,175,159,32),(774,179,162,26)]):
  a=[]
  for j in range(4):
   t=j*pi/2
   a.append(m.dot(v(x+w*sin(t),y+w*.68*cos(t),z),wt('hips','legL',smooth((1010-z)/249)*.85)))
   m.P[a[-1]][0]*=-1
  R.append(a)
 m.band('cord',R[:2]+R[3:],[0,.09,.27,.62,.69,.74,.935,1],2)
 m.close('knot',R[0]);m.close('end',R[-1])
def sword():
 m=Surface();R=[];G,Q=rest['gripR'];L,H,N=Q.T
 levels=[(-157,16,14),(-146,23,19),(-126,21,18),(-117,14,14),(-72,16,15),(0,14,14),(52,17,15),(61,31,16),(66,98,14),(86,101,12),(90,33,13),(97,26,11),(162,24,10),(397,21,9),(408,21,9),(425,21,9),(642,18,8),(652,18,8),(665,18,8),(832,15,8),(920,6,6)]
 for i,(z,w,d) in enumerate(levels):
  a=[]
  for j in range(6):
   u=[-1,-.18,.18,1,.18,-.18][j];h=[0,1,1,0,-1,-1][j]
   if i<11 and h:u*=4.65 if i in (8,9) else 3.03
   x=u*w;y=h*d
   if (i,j) in [(14,3),(17,0)]:x*=.52
   a.append(m.dot(G*1000+L*(z-(2*u*u if i in [8,9] else 0))+H*x+N*y,'gripR'))
  R.append(a)
 T=[0,.023,.059,.076,.128,.195,.242,.26,.33,.37,.42,.44,.49,.629,.64,.656,.779,.79,.805,.907,1]
 for i,r in enumerate(R):
  if i in (2,4,5,7,12,19):R[i]=[]
  elif i>=11:
   for j in (1,4):m.P[r[j]]=mix(m.P[r[j]],m.P[r[j+1]],.5)
   R[i]=[r[j] for j in (0,1,3,4)]
 m.loops('steel',R,T)
 m.close('pommel',R[0]);m.close('point',R[-1]);m.clean();return m
