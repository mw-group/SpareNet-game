import numpy as np
from math import pi, sin,cos,exp,sqrt,atan2
P=[]; W=[]; F=[]; arm_rings=[]
T=2*pi
def sat(t):return min(1,max(0,t))
def ease(t):
 t=sat(t);return t*t*(3-2*t)
def side(s):return '.L' if s>0 else '.R'
def mix(a,b,t):
 t=sat(t);d={}
 for w,k in [(a,1-t),(b,t)]:
  for key,r in ({w:1} if isinstance(w,str) else w).items():d[key]=d.get(key,0)+r*k
 return d
def put(p,w):
 P.append(np.array(p,dtype=float))
 if isinstance(w,str):w={w:1}
 d=dict(sorted(w.items(),key=lambda e:-e[1])[:4])
 W.append({k:v/sum(d.values()) for k,v in d.items() if v>1e-6})
 return len(P)-1
def face(name,pts):
 F.append((name,[a[0] for a in pts],np.array([a[1:] for a in pts])))
def row(name,A,B,y,z,cut=None,cyc=True,us=None):
 n=len(A)-int(not cyc);m=len(B)-int(not cyc)
 i=j=0
 def v(a,i,n,t):return (a[i%len(a)],us[i] if us is not None else i/n,t)
 while i<n or j<m:
  ii=i;jj=j
  if i==n or (j<m and (i+.5)/n>(j+.5)/m+1e-6):j+=1
  elif j==m or (i+.5)/n<(j+.5)/m-1e-6:i+=1
  else:i+=1;j+=1
  if cut and cut(ii):continue
  pts=[v(A,ii,n,y)]
  if ii!=i:pts.append(v(A,i,n,y))
  if jj!=j:pts.append(v(B,j,m,z))
  pts.append(v(B,jj,m,z))
  face(name,pts)
def loft(name,rs,ts=None,cut=None,cyc=True,us=None):
 if ts is None:ts=np.linspace(0,1,len(rs))
 for k,(a,b) in enumerate(zip(rs,rs[1:])):
  row(name,a,b,ts[k],ts[k+1],(lambda i:cut(k,i)) if cut else None,cyc,us)
def cap(name,a,p,t,h):
 for i in range(len(a)):
  face(name,[(a[i],i/len(a),t),(a[(i+1)%len(a)],(i+1)/len(a),t),(p,(i+.5)/len(a),h)])
def opening(rs,r1,r2,c1,c2):
 def get(r,c):return rs[r][c%len(rs[r])]
 return [get(r1,i) for i in range(c1,c2)]+[get(i,c2) for i in range(r1,r2)]+[get(r2,i) for i in range(c2,c1,-1)]+[get(i,c1) for i in range(r2,r1,-1)]
def cycle(r,i=0,s=1):return [r[(i+s*j)%len(r)] for j in range(len(r))]
# rings indexed from front center, increasing towards +X
def ellipse(n,x,y,z,w,cy=0):
 return [put((x*sin(T*i/n),cy-y*cos(T*i/n),z),w) for i in range(n)]
def build():
 # pelvic bridge, rib cage
 body=[]
 for k,(z,x,y,cy,w) in enumerate([
 (.220,.186,.129,-.003,'hips'),(.259,.199,.155,-.010,'hips'),(.299,.207,.178,-.014,mix('hips','spine',.34)),
 (.340,.201,.185,-.016,mix('hips','spine',.78)),(.395,.18,.176,-.013,mix('spine','chest',.12)),
 (.435,.169,.172,-.009,mix('spine','chest',.47)),(.486,.179,.164,-.007,'chest'),
 (.536,.169,.147,-.006,'chest'),(.554,.153,.128,0,mix('chest','neck',.18)),(.589,.136,.126,0,mix('chest','neck',.37))]):
  ring=ellipse(24,x,y,z,w,cy)
  for i,v in enumerate(ring):
   a=T*i/24;s=1 if i<12 else -1
   if k<3:
    P[v][2]-=(.029 if k==0 else .012 if k==1 else 0)*abs(sin(a))**2
    W[v]=mix(w,'leg1'+side(s),[.76,.37,.09][k]*ease(abs(sin(a))*1.5))
   elif k>=4:
    u=ease((abs(sin(a))-.68)/.29)*[.09,.38,.79,.78,.60,.14][k-4]
    W[v]=mix(w,mix('shoulder'+side(s),'arm1'+side(s),.22),u)
    P[v][0]+=s*u*(.024 if k>5 else .009)
  body.append(ring)
 loft('trunk',body,cut=lambda k,i:(5<=k<8 and (4<=i<8 or 16<=i<20)) or (1<=k<4 and 10<=i<14))
 # crotch
 cr=[body[0][0]]+[put((0,-.085+.057*i,.165+.006*abs(i-1.5)**2),'hips') for i in [0,1,2,3]]+[body[0][12]]
 # 17 samples per leg
 for s in [-1,1]:
  suf=side(s)
  ring=cycle(body[0],0,s)[:13]+cr[-2:0:-1]
  ring=cycle(ring,2)
  legs=[ring]
  for k,(z,x,y,cy,cx,wt) in enumerate([
   (.159,.092,.107,-.014,.111,mix('leg1'+suf,'leg2'+suf,.43)),
   (.134,.089,.098,-.010,.115,mix('leg1'+suf,'leg2'+suf,.79)),
   (.112,.094,.11,-.023,.119,mix('leg2'+suf,'foot'+suf,.21)),
   (.099,.108,.139,-.050,.123,mix('leg2'+suf,'foot'+suf,.54)),
   (.079,.113,.150,-.054,.126,mix('leg2'+suf,'foot'+suf,.86)),
   (.047,.116,.154,-.055,.127,'foot'+suf),
   (.018,.110,.147,-.054,.128,'foot'+suf),
   (.003,.098,.130,-.053,.127,'foot'+suf),
   (.000,.067,.085,-.050,.126,'foot'+suf)]):
   r=[]
   for j in range(20):
    a=(j-1)*T/20;sa=sin(a);ca=cos(a)
    u=abs(sa)**.86*np.sign(sa);v=abs(ca)**.84*np.sign(ca)
    cx1=cx+x*u+.011*v*ease(k/3)
    yy=cy-y*v;zz=z
    if k<2:
     zz-=.017*(1-k*.5)*abs(sa)**2
     cx1-=.005*ca
    if 2<=k<=7:
     toes=(j in [0,2])*(1 if k<7 else .5)
     zz+=ca*[.010,.005,.007,.003,0,0,0,0][k-2]-.013*toes*max(0,(6-k)/4)
     yy+=toes*.017
    if k<=4:
     a0=[.18,.08,0,0,0][k]
     pivot=ease((-yy-.048)/.114)
     wf=[.13,.32,.57,.82,.96][k]
     wf+=pivot*[0,.07,.21,.19,.06][k]
     wt2=mix(mix(mix('leg1'+suf,'hips',a0),'leg2'+suf,[.24,.49,.59,.83,.95][k]),'foot'+suf,wf)
    else:wt2=wt
    r.append(put((s*cx1,yy,zz),mix(wt2,'toe'+suf,ease((-yy-.088)/.085)*.86*ease((k-2)/2))))
   legs.append(r)
  loft('leg'+suf,legs,[0,.119,.205,.282,.379,.49,.57,.65,.72,.82])
  cap('leg'+suf,legs[-1],put((s*.126,-.045,0),'foot'+suf),.82,1)
  # arm - ring starts on inside of forearm, runs toward back
  q=opening(body,5,8,4 if s==1 else 16,8 if s==1 else 20)
  shoulder=cycle(q,2,s)
  arm=[shoulder]
  b1,b2,h,f,th=[st+suf for st in ['arm1','arm2','hand','fingers','thumb']]
  # inner elbow vector (-.68,0,-.73)
  for k,(x,y,z,r,d,wt) in enumerate([
   (.213,-.003,.488,.078,.088,mix('shoulder'+suf,b1,.91)),
   (.254,-.005,.470,.078,.087,mix(b1,b2,.09)),
   (.283,-.011,.436,.078,.081,mix(b1,b2,.32)),
   (.308,-.017,.410,.074,.078,mix(b1,b2,.79)),
   (.338,-.025,.379,.063,.069,mix(b2,h,.17)),
   (.356,-.032,.36,.063,.073,mix(b2,h,.48)),
   (.376,-.037,.34,.068,.082,mix(b2,h,.85)),
   (.404,-.044,.311,.066,.084,mix(h,f,.40)),
   (.425,-.05,.287,.059,.079,mix(h,f,.83)),
   (.442,-.056,.265,.046,.071,f),
   (.452,-.057,.251,.026,.060,f)]):
   q=[]
   for j in range(14):
    a=T*j/14;u=cos(a);v=sin(a)
    if k>=6:
     u=np.sign(u)*abs(u)**.82
     v=np.sign(v)*abs(v)**.88
    off=.020*(j in [1,6,8,13])*ease((k-7)/2)
    r0=r*.94-off*.36;d0=d*.89
    xx=x-.70*u*r0+.07*d0*v-.66*off+.037*ease((k+1)/3)-.004*ease((k-6)/3)
    yy=y+d0*v+.035*ease((k+1)/2)-.013*ease((k-4)/3)
    zz=z-.714*u*r0-.09*v*d0+.75*off+.024*ease((k+1)/4)
    wt1=mix(wt,'shoulder'+suf,[.076,.103,.074,.043,.015,0,0,0,0,0,0][k])
    q.append(put((s*xx,yy,zz),wt1))
   arm.append(q)
  arm_rings.append((suf,arm))
  loft('arm'+suf,arm,[0,.109,.21,.32,.40,.49,.56,.64,.73,.80,.87,.93],cut=lambda k,i:6<=k<8 and 10<=i<13)
  # A scalloped closure pinches between each of the three fingers
  ridges=[]
  for j in range(14):
   a=T*j/14;u=cos(a);v=sin(a);d=.016*(j in [1,6,8,13])+.006*v*v
   ridges.append(put((s*(.490-.011*u-.68*d),-.04+.047*v,.264-.011*u+.74*d),f))
  row('arm'+suf,arm[-1],ridges,.93,.971)
  cap('arm'+suf,ridges,put((s*.495,-.04,.259),f),.971,1)
  base=opening(arm,6,8,10,13)
  # thumb out of palmar edge towards -y & inward, base edge toward wrist
  a=np.array([-.51*s,-.82,-.24]);a/=np.linalg.norm(a)
  m=np.array([s*.394,-.09,.341]);b=P[base[0]]-m;b-=a*(b@a);b/=np.linalg.norm(b)
  c=np.cross(a,b)
  if c@(P[base[2]]-m)<0:c=-c
  thumb=[base]
  for p,r,w in [((s*.391,-.095,.334),.039,.56),((s*.378,-.117,.316),.035,.93),((s*.377,-.127,.305),.024,1)]:
   thumb.append([put(p+r*(b*cos(T*i/10)+c*sin(T*i/10)),mix(h,th,w)) for i in range(10)])
  loft('thumb'+suf,thumb,[0,.37,.64,.84])
  cap('thumb'+suf,thumb[-1],put((s*.375,-.133,.297),th),.84,1)
 # curving tail
 tail=[cycle(opening(body,1,4,10,14),2)]
 path=[(0,.15,.32,0),(-.018,.218,.311,.074),(-.05,.269,.288,.066),(-.106,.318,.270,.063),(-.178,.361,.253,.065),(-.239,.389,.252,.068),(-.302,.404,.264,.071),(-.372,.410,.295,.074),(-.431,.409,.346,.075),(-.475,.402,.409,.076),(-.494,.396,.474,.076),(-.495,.392,.529,.075),(-.481,.383,.58,.074),(-.458,.374,.621,.074),(-.426,.364,.65,.071),(-.384,.352,.668,.065),(-.356,.342,.672,.051),(-.337,.337,.669,.031),(-.330,.334,.666,0)]
 path=[(x-.052*ease((i-3)/8)+.016*ease((i-12)/6),y+.098*ease((i-1)/7)-.085*ease((i-9)/8),z+.044*ease(i/6)-.049*ease((i-9)/6),r*(1-.09*ease(i/3))) for i,(x,y,z,r) in enumerate(path)]
 for _ in range(4):
  for j in range(3,15):
   path[j]=tuple(.22*np.array(path[j-1])+.56*np.array(path[j])+.22*np.array(path[j+1]))
 b=np.array([0.,0.,-1.])
 for i in range(1,len(path)-1):
  a=np.subtract(path[i+1][:3],path[i-1][:3]);a/=np.linalg.norm(a)
  b-=a*(a@b);b/=np.linalg.norm(b)
  c=np.cross(a,b)
  w=mix(mix(mix('hips','tail1',ease(i/2.3)),'tail2',ease((i-.9)/9.8)),'tail3',ease((i-7.2)/10.5))
  tail.append([put(path[i][:3]+path[i][3]*(b*cos(T*j/12)+c*sin(T*j/12)),w) for j in range(12)])
 loft('tail',tail,np.arange(len(tail))/18)
 cap('tail',tail[-1],put(path[-1][:3],'tail3'),17/18,1)
 # folded wool collar, team boundary edge loops shared with throat and chin
 collar=[body[-1]]
 for k,(x,y,z) in enumerate([(.176,.161,.566),(.202,.189,.579),(.211,.197,.602),(.207,.193,.623),(.194,.188,.633),(.209,.199,.647),(.21,.201,.667),(.195,.191,.686),(.159,.149,.702)]):
  r=[]
  for j in range(24):
   a=T*j/24
   w=mix(mix('chest','neck',.60+.13*k),'head',.08*k)
   r.append(put((x*sin(a),-y*cos(a)-.003,z+(.003+.001*k)*sin(a+.77*k/8)+.006*(k<=1)),w))
  collar.append(r)
 # The fixed rear keeper carries the crown colour across the two tucks.
 # Release only the knitted scarf faces from the main skin.
 start=len(F)
 loft('scarf',collar,cut=lambda k,i:2<=k<4 and i in (22,23,0))
 for j in range(start,len(F)):
  name,poly,uv=F[j]
  a=uv[:,0].mean()*24
  if 11<a<13:
   F[j]=('keeper',poly,np.array([uv[:,1],(uv[:,0]*24-11)/2]).T)
  else:
   uv[:,0]=(uv[:,0]-(13./24)+(1 if a<=11 else 0))*24/22

 end=[cycle(opening(collar,2,4,-2,1),1)]
 # top edge moves forward, underside curves back against bib
 for k,(x,y,z,w,h) in enumerate([(-.041,-.192,.565,.065,.026),(-.044,-.205,.534,.066,.026),(-.050,-.224,.477,.068,.025),(-.054,-.227,.441,.068,.024),(-.055,-.229,.427,.062,.020)]):
  end.append([put((x+w*sin(T*(i-.5)/10),y+h*cos(T*(i-.5)/10),z-.005*sin(T*i/10)),mix('chest','spine',k*.095)) for i in range(10)])
 loft('flap',end,[0,.17,.39,.67,.87,.95])
 cap('flap',end[-1],put((-.055,-.229,.421),'chest'),.95,1)
 head(collar[-1])
def head(base):
 # cheek, lip, orbital and crown cross sections
 profiles=[
 (.706,.211,.193,.185),(.728,.269,.232,.211),(.751,.328,.255,.23),
 (.781,.361,.271,.252),(.799,.376,.272,.26),(.817,.381,.277,.265),
 (.840,.384,.280,.27),(.861,.400,.285,.269),(.883,.388,.284,.267),
 (.904,.365,.282,.266),(.928,.343,.278,.262),(.958,.328,.269,.257),
 (.979,.318,.258,.249),(1.009,.305,.244,.239),(1.037,.296,.229,.228),
 (1.067,.28,.212,.215),(1.103,.253,.186,.192),(1.139,.217,.162,.169),
 (1.164,.178,.134,.143)]
 front=[cycle(base,-6)[:13]];rear=[cycle(base,6)[:13]]
 for k,(z,rx,ry,ryb) in enumerate(profiles):
  f=[]
  for j in range(-16,17):
   s=1 if j>=0 else -1;i=abs(j);sf=side(s)
   a=i*pi/32
   x=rx*sin(a)
   xs=[0,.024,.046,.067,.091,.117,.143,.170,.194,.217,.24,.262,.282,.298,.31,.318,.32]
   if i<=10:xt=xs[i]
   else:xt=rx-(rx-.24)*((16-i)/6)**1.7
   t=ease((k-.5)/2.5)*ease((17.5-k)/3)
   x=x*(1-t)+xt*t
   y=-ry*sqrt(max(0,1-(x/rx)**2))
   zz=z
   # rounded double fluff break at edge
   if k in [4,5,6,7,8]:
    zz+=ease((x-.24)/.15)*[.001,.004,-.001,.006,0][k-4]
   # muzzle depth, sculpted paired lobes and turned corners
   if k<=11:
    bump=[.004,.027,.053,.064,.066,.069,.078,.079,.074,.051,.027,.012][k]
    y-=bump*exp(-(x/.115)**3)
    y-=.016*exp(-((x-.046)/.041)**2-((z-.837)/.041)**2)
    if i==0 and 4<=k<=7:y+=.007
    # triangular, round-edged leather nose
    if i<3 and 7<=k<=10:
     y-=[[.019,.005,.0],[.036,.031,.018],[.031,.025,.017],[.0,.0,.0]][k-7][i]
     zz+=[[0,.004,.005],[-.003,0,.004],[-.001,0,-.003],[-.004,0,0]][k-7][i]
    if 2<=k<=7:
     zz+=([.003,.013,.023,.018,.011,.004][k-2]*exp(-((x-.099)/.039)**2))
     if i<4 and k in [4,5]:zz+=.003*cos(x*52)
   eye=exp(-((x-.149)/.085)**4)
   if 8<=k<=13:
    y-=[.004,.008,.016,.015,.006,.0][k-8]*eye
    zz+=[.0,-.006,-.002,.004,.005,.002][k-8]*eye
   # lower cheek lifts above scarf
   zz+=.012*ease((k-2)/2)*ease((10-k)/4)*ease((x-.105)/.19)
   w='head'
   if k<6:
    w=mix(w,'neck',max(0,.37-k*.105))
    w=mix(w,'chest',.30*ease((x-.085)/.13)*ease((6-k)/4))
    w=mix(w,'jaw',[.12,.23,.45,.83,1.,0][k]*exp(-(x/.103)**3))
   if 2<=k<=7 and i in range(1,8):
    w=mix(w,'mouth'+sf,[.148,.43,.76,.76,.55,.19][k-2]*[.066,.30,.75,1,.77,.37,.09][i-1])
   if 9<=k<=16:
    w=mix(w,'lid'+sf,[0,.427,.961,.98,.32,.05,0,0][k-9]*[0,0,.1,.60,.96,1,1,1,1,.76,.38,.09,0,0,0,0,0][i])
    w=mix(w,'brow'+sf,[0,0,0,.08,.63,.83,.66,.12][k-9]*ease((x-.02)/.06)*ease((.275-x)/.066))
   if k>=16:
    zz+=.021*ease((k-15)/3)*(x*s/.178)
   f.append(put((x*s,y,zz),w))
  front.append(f)
  b=[f[-1]]
  for i in range(1,16):
   a=i*pi/16;xx=rx*cos(a);yy=ryb*sin(a)
   if 3<=k<=8:xx*=1-.08*sin(a)
   b.append(put((xx,yy,z+.021*ease((k-15)/3)*xx/.178),mix('head','neck',max(0,.34-k*.115))))
  b.append(f[0]);rear.append(b)
 # ear trenches across side seam
 ty=np.array([0,20,41,62,83,99,115,133,151,169,186,204,224,242,262,281,301,324,344,363])/363
 # first ring changes resolution
 for k in range(len(front)-1):
  row('face',front[k],front[k+1],ty[k],ty[k+1],lambda i:(k==5 and 12<=i<20) or (13<=k<18 and (i<3 or i>=29)),False)
  if k in [1,3,5,7,9,11]:continue
  start=k-1 if k in [2,4,6,8,10,12] else k
  row('back',rear[start],rear[k+1],ty[start],ty[k+1],lambda i:13<=k<18 and (i<2 or i>=14),False)
 # lip interior and tongue rooted in the mouth floor
 mouth=[]
 for k in range(6):
  a=[]
  for j in range(-4,5):
   lo=front[5][16+j];hi=front[6][16+j]
   if k in [0,5]:v=lo if k==0 else hi
   else:
    t=k/5; u=cos(j*pi/10)
    p=(1-t)*P[lo]+t*P[hi]
    p[1]+=sin(pi*t)*(.089*u+.000)
    p[0]*=(1-.13*sin(pi*t))
    p[2]+=[0,-.021,-.024,.024,.018,0][k]*u
    w=mix(W[lo],W[hi],[0,.08,.21,.79,.93,1][k])
    v=put(p,w)
   a.append(v)
  mouth.append(a)
 loft('mouth',mouth,cyc=False,cut=lambda k,i:k in [2,3] and 2<=i<6)
 for j in [0,-1]:
  a=front[5][11 if j==0 else 21];b=front[6][11 if j==0 else 21]
  # replace corner bridge by a fan toward next face column
  for q in F[:]:
   if q[0]=='face' and a in q[1] and b in q[1] and mouth[0][j] in q[1]:F.pop(next(l for l,x in enumerate(F) if x is q))
  for k in range(5):
   x=0 if j==0 else 1;u=.5 if j==0 else .5
   v=a if k<2 else b
   name='corner'+str(j)
   face(name,[(mouth[k][j],x,k/5),(mouth[k+1][j],x,(k+1)/5),(v,1-x,.13 if k<2 else .87)])
   if k==2:face(name,[(mouth[k][j],x,k/5),(a,1-x,.13),(b,1-x,.87)])
 tongue=[cycle(opening(mouth,2,4,2,6),2)]
 for cy,cz,x,z,w in [(-.289,.810,.037,.014,.28),(-.308,.809,.039,.013,.65),(-.321,.813,.036,.010,.94),(-.331,.812,.027,.008,1)]:
  tongue.append([put((x*sin(T*i/12),cy,cz-z*cos(T*i/12)),mix('jaw','tongue',w)) for i in range(12)])
 loft('tongue',tongue,[0,.27,.55,.74,.89])
 cap('tongue',tongue[-1],put((0,-.337,.812),'tongue'),.89,1)
 # ears rising above zygomatic arch
 for s in [-1,1]:
  sf=side(s)
  rows=[(f[-4:]+b[1:3] if s==1 else f[3::-1]+b[-2:-4:-1]) for f,b in zip(front,rear)]
  ear=[cycle(opening(rows,13,18,0,5),2)]
  for k,(cx,cy,cz,r,h) in enumerate([(.305,-.01,1.101,.083,.071),(.31,-.016,1.129,.095,.064),(.326,-.019,1.157,.087,.057),(.338,-.017,1.181,.069,.046),(.346,-.013,1.197,.044,.031)]):
   ring=[]
   for i in range(16):
    a=(i-.5)*T/16;u=r*cos(a);v=h*sin(a)
    dip=max(-sin(a),0)**8*[.009,.025,.016,.005,0][k]
    w=mix('head',mix('ear1'+sf,'ear2'+sf,ease((k-1)/4)),.34+.15*k)
    ring.append(put((s*(cx+u*.846+.21*v),cy+v+dip-.18*u,cz-u*.534),w))
   ear.append(ring)
  loft('ear'+sf,ear,[0,.28,.45,.59,.74,.86])
  cap('ear'+sf,ear[-1],put((s*.351,-.012,1.206),mix('ear1'+sf,'ear2'+sf,.74)),.86,1)
 # mustard cap tilted toward the right temple
 top=cycle(front[-1][:-1]+rear[-1][:-1],16)
 hat=[top]
 for k,(z,x,y,cx) in enumerate([(1.181,.141,.123,-.012),(1.183,.15,.133,-.013),(1.202,.159,.141,-.018),(1.241,.148,.136,-.027),(1.255,.136,.123,-.030),(1.255,.122,.11,-.03),(1.279,.107,.098,-.037),(1.301,.080,.074,-.042),(1.315,.047,.047,-.046)]):
  hat.append([put((cx+x*sin(T*i/20),-.006-y*cos(T*i/20),z+.20*x*sin(T*i/20)), 'head') for i in range(20)])
 loft('hat',hat,[0,.117,.162,.258,.454,.526,.591,.727,.878,1])
 pom=[hat[-1]]
 for k,(z,r) in enumerate([(1.324,.065),(1.35,.079),(1.381,.078),(1.410,.062),(1.425,.036)]):
  q=[]
  for i in range(14):
   a=T*(i+.23*(k%2))/14;d=r+.004*sin(a*5+3*k)
   q.append(put((-.046-(z-1.31)*.31+d*sin(a),-.009-d*cos(a),z+.19*d*sin(a)+.003*sin(a*2+k)),'head'))
  pom.append(q)
 loft('pom',pom,[0,.14,.31,.50,.68,.85])
 cap('pom',pom[-1],put((-.08,-.01,1.435),'head'),.85,1)
team={'scarf','flap','pom'}
rects={
 'face':(6,6,572,369),'back':(584,6,1018,318),
 'keeper':(585,330,687,369),'trunk':(6,381,465,558),'tail':(477,381,820,550),
 'mouth':(832,330,1018,418),'tongue':(832,430,949,536),
 'corner0':(961,430,1018,474),'corner-1':(961,486,1018,530),
 'arm.R':(6,570,208,763),'arm.L':(220,570,422,763),
 'leg.R':(434,570,656,763),'leg.L':(668,570,890,763),
 'thumb.L':(902,546,1018,644),'thumb.R':(902,656,1018,754),
 'ear.R':(6,775,202,893),'ear.L':(214,775,410,893),
 'hat':(422,775,792,898),'pom':(804,775,1018,898),
 'scarf':(6,910,753,1018),'flap':(765,910,1018,1018)}
def finish():
 # Add side vertices where the front has denser loops than the rear
 for i,(n,p,u) in enumerate(F):
  if n!='back' or len(p)!=4:continue
  for j in (1,3):
   l=(j+1)%4
   if u[j,0]!=u[l,0] or u[j,0] not in (0,1) or abs(p[j]-p[l])!=96:continue
   v=(p[j]+p[l])//2
   # triangle fan around original diagonal opposite the break
   a,b,c,d=[(j+h)%4 for h in range(4)]
   mid=(u[a]+u[b])*.5
   F[i]=(n,[p[a],v,p[d]],np.array([u[a],mid,u[d]]))
   F.append((n,[v,p[b],p[c]],np.array([mid,u[b],u[c]])))
   F.append((n,[v,p[c],p[d]],np.array([mid,u[c],u[d]])))
   break
