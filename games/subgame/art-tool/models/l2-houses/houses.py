def step(x,y,width):
 a=roundrect(width,.301,-.12,.12,x,-y-.518)
 b=roundrect(width+.025,.302,.053,.10,x,-y-.518)
 c=roundrect(width-.05,.289,.124,.11,x,-y-.518)
 course('slate',b,a);course('rock',c,b,0,.33);planar('rock',c)
def inset(p,old,k,l,b,t,proj,arch=False):
 # Carve the casing, lip and recessed joinery from a wall opening.
 w=b-l;h=t-old
 def loop(dx,dz,d,sz):
  if arch:
   rx=w/2-dx;rz=h*.27-dz
   return [p(l+dx,old,d),p(l+dx,.54,d)]+[p((l+b)/2-rx*cos(pi*u),t-h*.27+rz*sin(pi*u),d) for u in lin(8)]+[p(b-dx,.54,d),p(b-dx,old,d)]
  return [p(l+dx,old+sz,d),p(l+dx,t-dz,d),p(b-dx,t-dz,d),p(b-dx,old+sz,d)]
 def stitch(a,c,ka):
  for i,(s,e) in enumerate(cycle(a)):
   j=(i+1)%len(a)
   if arch and i==len(a)-1:continue
   quad(ka,s,e,c[j],c[i])
 A=loop(0,0,0,0);B=loop(.024,.022,proj*.77,.018)
 C=loop(.06,.06,proj,.047)
 stitch(A,B,'tar');stitch(B,C,('oak',0,.02,.8,.29))
 def uv(i):
  if arch:
   return [(.01,1),(.01,.746)]+[(.5-.488*cos(pi*u),.26-.25*sin(pi*u)) for u in lin(8)]+[(.99,.746),(.99,1)]
  return [(0,1),(0,0),(1,0),(1,1)]
 if k in ['glass','teal','rust']:
  D=loop(w*.145,h*(.11 if arch else .15),proj*.73,h*.15)
  inner=([(.127,1),(.127,.74)]+[(.5-.373*cos(pi*u),.26-.18*sin(pi*u)) for u in lin(8)]+[(.873,.74),(.873,1)]) if arch else [(.113,.885),(.113,.115),(.887,.115),(.887,.885)]
  for i,(s,e) in enumerate(cycle(C)):
   j=(i+1)%len(C)
   if arch and j==0:continue
   face(k,[s,e,D[j],D[i]],[uv(0)[i],uv(0)[j],inner[j],inner[i]])
  face(k,D,inner)
 else:face(k,C,uv(0))
 if arch:
  face('tar',[A[0],B[0],C[0],D[0],D[-1],C[-1],B[-1],A[-1]],[(0,0),(0,.5),(0,1),(.12,.75),(.88,.75),(1,1),(1,.5),(1,0)])
 return A
def shutter(p,x,side,lo,hi):
 x1=x+.014*side;x2=x+.355*side
 a=[p(x1,lo,.018),p(x1,hi,.018),p(x2,hi-.028,.07),p(x2,lo-.016,.07)]
 c=[p(x1,lo+.04,.135),p(x1,hi-.015,.135),p(x2,hi-.053,.166),p(x2,lo+.01,.166)]
 for i,(s,e) in enumerate(cycle(a)):quad('tar',s,e,c[(i+1)%4],c[i])
 quad(('shutter',0,0,.61,1),c[1],c[2],c[3],c[0])
def wallface(p,L,R,features,H,mid,stone=False):
 # vertical borders and subdivisions shared across the facade
 low=-1;sk=.54;lo,hi=(1.6,3) if stone else (.98,1.92)
 top=5.1 if stone else 2.57
 def pt(x,z):
  dx=0
  if not stone and x in (L,R):dx=(1 if x==L else -1)*{0:.035,.54:-.041,.98:.072,1.92:-.064}.get(z,0)
  return p(x+dx,H(x) if z==top else z,0)
 zz=[low,0,sk,lo,hi,top]
 splits=[L,R]
 parts={}
 for x,w,k in features:
  l=x-w/2;b=x+w/2;parts[l]=(k,b)
  splits.extend([l,b])
 splits=sorted(splits)
 X=[L]
 for l,r in edges(splits):
  limit=3.39 if stone else 3.48
  n=1 if l in parts else math.ceil((r-l)/limit)
  X.extend([r if i==n else mix(l,r,i/n) for i in range(1,n+1)])
 wl={x-w/2 for x,w,k in features if k=='glass'}
 wr={x+w/2 for x,w,k in features if k=='glass'}
 for a,b in list(edges(X)):
  if a in wr and b in wl:X.insert(X.index(b),(a+b)/2)
 # repeat the stone and slate continuously between openings
 lengths={}
 for k,period in [('base',2.7),('stone',3.6)]:
  u=.014
  for a,b in edges(X):
   if a in parts and parts[a][0]!='glass':
    lengths[k,a]=(.04,.96);u=.02;continue
   size=(b-a)/period
   end=u+size
   if end>1 and u>.28:
    if u<.81 and b-a<1.6:end=1
    else:u=.0;end=size
   lengths[k,a]=(u,min(1,end));u=min(1,end)
 def plain(k,l,r,t,b):
  if k in ['base','stone','deep']:
   u,s=lengths.get((k,l),(0,1))
   if k=='stone' and t>4:
    v=.01;f=.618
   elif k=='stone' and t<5:
    v=1-t/3.1;f=1-b/3.1
   else:v=0;f=1
  else:
   if l in wl:u,s=.372,.628
   elif r in wl:u,s=0,.372
   elif l in wr:u,s=.628,1
   else:
    k='wash'
    u,s=(.01,.99) if (r-l)>2.21 else (.32,.99)
    if l in parts or l==L:u,s=s,u
   v=(top-t)/(top-sk);f=(top-b)/(top-sk)
  quad(k,pt(l,t),pt(r,t),pt(r,b),pt(l,b),u,v,s,f)
 for l,r in edges(X):
  k=parts.get(l,(None,))[0]
  plain('deep',l,r,0,low)
  if k in ('teal','rust','barn'):
   h=2.72 if stone else (2.04 if k=='barn' else 2.16)
   if k=='barn':
    # extra border vertices on straight door jambs
    A=[pt(l,0),pt(l,sk),pt(l,lo),pt(l,hi),pt(l,h),pt(r,h),pt(r,hi),pt(r,lo),pt(r,sk),pt(r,0)]
    B=[p(l+.052,z,.14) for z in (0,sk,lo,hi,h-.04)]+[p(r-.052,z,.14) for z in (h-.04,hi,lo,sk,0)]
    for i,(a,b) in enumerate(cycle(A)):quad('tar',a,b,B[(i+1)%10],B[i])
    face(k,B,[(u,1-z/h) for u in (0,1) for z in ([0,sk,lo,hi,h] if u==0 else [h,hi,lo,sk,0])])
    plain('wall',l,r,top,h)
   else:
    A=inset(p,0,k,l,r,h,.199,True)
    # wall spandrels around curved head
    boundary=A[2:11]+[pt(r,hi),pt(r,top),pt(l,top),pt(l,hi)]
    if stone:boundary=A[2:11]+[pt(r,hi),pt(r,top),pt(l,top),pt(l,hi)]
    # place intermediate jamb point on the neighboring panel through a split below
    uv=[(.5-.45*cos(pi*u),(top-h+h*.27*(1-sin(pi*u)))/(top-sk)) for u in lin(8)]
    face('stone' if stone else 'wash',boundary,uv+[(.95,(top-hi)/(top-sk)),(.95,0),(.05,0),(.05,(top-hi)/(top-sk))])
   continue
  plain('stone' if stone else 'base',l,r,sk,0)
  for b,t in [(sk,lo),(lo,hi),(hi,top)]:
   if k=='glass' and b==lo:
    inset(p,lo,k,l,r,hi,.18)
    if not stone:
     shutter(p,l,-1,lo,hi);shutter(p,r,1,lo,hi)
   else:plain('stone' if stone else 'wall',l,r,t,b)
 # replace coincident boundary edges to join the jambs with adjacent panels
 for l,(k,r) in parts.items():
  if k=='glass':continue
  h=2.72 if stone else (2.04 if k=='barn' else 2.16)
  for x in (l,r):
   if k=='barn':split_edge(pt(x,hi),pt(x,top),pt(x,h))
   else:
    split_edge(pt(x,lo),pt(x,hi),pt(x,h*.73));split_edge(pt(x,sk),pt(x,h*.73),pt(x,lo))
 return [pt(x,top) for x in X],[[pt(x,z) for z in zz] for x in (L,R)]
def split_edge(a,b,c):
 ia,ib,ic=add(a),add(b),add(c)
 for F,T in zip(faces,st):
  if ia not in F or ib not in F or ic in F:continue
  i=F.index(ia);j=F.index(ib)
  if (i+1)%len(F)!=j:i,j=j,i
  if (i+1)%len(F)!=j:continue
  ratio=(V(c)-V(pts[F[i]])).length/(V(a)-V(b)).length
  F.insert(i+1,ic);T.insert(i+1,tuple(V(T[i]).lerp(V(T[j]),ratio)))
def bridge(k,A,B,axis,repeat=1):
 # stitch differently sampled edges
 i=j=0
 def u(p):return (p[axis]-A[0][axis])/(A[-1][axis]-A[0][axis])
 while i<len(A)-1 or j<len(B)-1:
  x=u(A[i+1]) if i<len(A)-1 else 10
  y=u(B[j+1]) if j<len(B)-1 else 10
  l=u(A[i]);r=u(B[j])
  if x<=y:
   face(k,[A[i],A[i+1],B[j]],[(l,0),(x,0),(r,1)]);i+=1
  else:face(k,[B[j],B[j+1],A[i]],[(r,1),(y,1),(l,0)]);j+=1
def footing(x,d):
 step(x,d,.84)
def house(long):
 init()
 W=5.03 if long else 3.63;D=2.73 if long else 2.63
 X=W+.32;Y=D+.51;rise=.2 if long else 0
 dx=-1.75 if long else -1.26
 ch=[W-.38] if not long else [-W+.38,W-.38]
 def curl(x):return (.322 if long else .217)*(abs(x)/X)**2.7+.026*sin(1.8*x)
 def H(x):return 2.54+curl(x)*.52+.127*math.exp(-((x-dx)/.79)**2)
 fac={};ends={};side={};corn=.44
 for s in (-1,1):
  ft=[(0,1.06,'glass')] if s==1 else ([(dx,1.46,'rust'),(-3.53,1.89,'barn'),(1.25,1.06,'glass'),(3.60,1.06,'glass')] if long else [(dx,1.46,'teal'),(1.62,1.06,'glass')])
  fac[s],ends[s]=wallface(lambda x,z,d:(x,s*(D+d),z),-W+corn,W-corn,ft,H,0)
 footing(dx,D)
 for i,e in enumerate((-1,1)):
  h=H(e*(W-corn))
  top,sides=wallface(lambda y,z,d:(e*(W+d),y,z),-D+corn,D-corn,[],lambda x:h,0)
  for j,s in enumerate((-1,1)):
   a=ends[s][i];b=sides[j];groups=[]
   for g,(A,B) in enumerate(zip(a,b)):
    f=[0,.05,.017,.055,-.01,0][g]
    groups.append([A,(e*(W-.13+f),s*(D+.03+f),A[2]),(e*(W+.04+f),s*(D-.145+f),B[2]),B])
   for g,(m,n) in enumerate(edges(groups)):
    if g==0:strip('slate',n,m)
    elif g==3 and not long and e==1:
     g1=[tuple((V(a)+V(b))*.5) for a,b in zip(m,n)]
     g1[0]=tuple(V(g1[0])+V((-.05*e,0,0)));g1[-1]=tuple(V(g1[-1])+V((0,-s*.05,0)))
     for h0,h1 in [(m,g1),(g1,n)]:strip('rock',h1,h0,[0,.36,.61,1])
     for z in (0,3):split_edge(m[z],n[z],g1[z])
    else:strip('rock' if g%2 else ('rock',1,.06,0,1),n,m,[0,.36,.61,1])
   if e==-1:fac[s]=inv(groups[-1][1:])+fac[s]
   else:fac[s]+=groups[-1][1:]
  side[e]=top
 roofshape(W,D,X,Y,long,ch,H,curl,fac,side)
 details(W,D,X,Y,long,ch,H,curl)
 export('house-b' if long else 'house-a',2500 if long else 2300)
def roofshape(W,D,X,Y,long,ch,H,curl,fac,side):
 rise=.2 if long else 0
 N=12 if long else 8; xs=[mix(-X,X,t) for t in lin(N)]
 xs[1]=-X+1.1;xs[-2]=X-1.1
 # a continuous ridge and five lapped courses
 def z(x,y):return (4.96+rise)*(1-y/Y)+(H(x)+.04)*y/Y+curl(x)*(1-y/Y)-.125*sin(pi*y/Y)
 def ridge(x,y,h):return (x,y,z(x,0)+h)
 def row(s,x,y,dh,idx=0):
  u=x/X
  return (x+u*.026*sin(y*6),s*y,z(x,y)+dh+.025*sin(x*3.8+idx*3.7+y))
 def span(k,a,b,v,t,skip=False):
  for i,(p,q) in enumerate(edges(a)):
   mid=(p[0]+q[0])*.5
   if skip and any(abs(c-mid)<.38 for c in ch):continue
   n=3 if long else 2
   m=(len(a)-1)//n
   u=(i%m)/m;w=u+1/m
   if (i//m)%2 and (k!="roof" or i//m==1 and not long):u=1-u;w=1-w
   quad(k,p,q,b[i+1],b[i],u,v,w,t)
 # first slate at ridge level
 xx=sorted(set([round(x,4) for x in xs if all(abs(x-c)>.58 for c in ch)]+[round(c+f,4) for c in ch for f in [-.405,.405]]))
 # keep the outermost rake 
 if xx[0]>-X+.01:xx.insert(0,-X)
 if xx[-1]<X-.01:xx.append(X)
 crest=[[ridge(x,y,h) for x in xx] for y,h in [(-.218,-.122),(-.196,.092),(-.08,.185),(.092,.18),(.198,.088),(.219,-.122)]]
 for i,(a,b) in enumerate(edges(crest)):span('ridge',a,b,i/5,(i+1)/5,True)
 rake={-1:{},1:{}};lower={};edge={};ledge={}
 for s in (-1,1):
  a=crest[0 if s<0 else -1]
  b=[row(s,x,.626,.022) for x in xx]
  span('roof',a,b,.56,.71,True)
  lower[s]=b
  for e in (-1,1):rake[e][s]=[a[0 if e<0 else -1],b[0 if e<0 else -1]]
  # reset x positions below chimney apron
  a=[row(s,x,.576,-.102) for x in xs]
  bridge(('deep',0,.2,1,.9),b,a,0)
  for e in (-1,1):rake[e][s].append(a[0 if e<0 else -1])
  for i in range(4):
   # split each last tile twice to round the lower edge
   y=mix(.59,Y,(i+1)/4)
   fx=xs if i<3 else [mix(l,r,t) for l,r in edges(xs) for t in [0,.24,.73]]+[X]
   B=[]
   for j,x in enumerate(fx):
    bump=0 if i<3 else ([0,1,.92][j%3])
    dy=(.037*sin(x*3.9+i*4.6)+.09*bump-.04 if i==3 else .025*sin(x*4+i))
    B.append(row(s,x,y+dy,.018-.025*(1-bump),i))
   v=[.005,.25,.485,.731][i];t=[.247,.479,.721,.972][i]
   if i<3:span('roof',a,B,v,t)
   else:
    for j in range(N):
     m=j//4;u=(j%4)/4;w=u+.25
     if m%2 and not long:u,w=1-u,1-w
     face('roof',[a[j],a[j+1]]+inv(B[j*3:j*3+4]),[(u,v),(w,v)]+[(mix(u,w,b),t-(.039 if b in [1,0] else 0)) for b in [1,.73,.24,0]])
   for e in (-1,1):rake[e][s].append(B[0 if e<0 else -1])
   if i!=3:
    a=[row(s,x,y-.053,-.103,i) for x in xs]
    span(('slate',.1,.65,.94,.99),B,a,0,1)
    for e in (-1,1):rake[e][s].append(a[0 if e<0 else -1])
  edge[s]=B
  C=[(x,s*(Y-.133+.014*cos(3*x)),h-.146-.009*sin(x*6)) for x,y,h in B]
  span(('slate',.04,.57,.96,.99),B,C,0,1)
  ledge[s]=C
  F=fac[s]
  for outer,corner in [(C[0],F[:4]),(C[-1],F[-4:])]:
   for l,r in edges(corner):
    face('tar',[l,r,outer],[(0,.89),(.44,.89),(.22,.08)])
  bridge('tar',C,F[3:-3],0)
 for x in ch:
  ind=min(range(len(xx)),key=lambda i:abs(xx[i]-x+.405))
  A=[lower[-1][ind]]+[r[ind] for r in crest]+[lower[1][ind]]
  B=[lower[-1][ind+1]]+[r[ind+1] for r in crest]+[lower[1][ind+1]]
  chimney(x,A,B,rise)
 for e,j in [(-1,0),(1,-1)]:
  # upper edge of bargeboard, scalloped slate ends above it
  z0=side[e][0][2]
  C=[];T=[]
  for s in [-1,1]:
   R=rake[e][s];bot=ledge[s][j];F=fac[s][j]
   E=[(e*X,s*y,mix(z(e*X,0)-.31,bot[2],y/Y)-.082*sin(pi*y/Y)) for y in [0,.66,1.35,2.15,2.77]]+[bot]
   bridge('slate',R,E,1)
   # close ends of fascia with a carved timber curve
   G=[(e*W,s*y,mix(z(e*X,0)-.53,z0,y/(D-.44))-.11*sin(pi*y/(D-.44))) for y in [0,.84,1.63]]+[F]
   bridge('oak',E,G,1)
   T+=([F]+inv(G[1:-1])+[G[0]]) if s==-1 else G[1:]
   C.append(E[0])
  planar('rock',[r[j] for r in crest]+[C[0]],1,2)
  # gable limewash, use a whole triangular patch with an eaves gradient
  # A tarred tie beam and a central king post, let into the gable
  top=T
  
  B=[top[0],(e*(W+.087),-1.81,z0+.18),(e*(W+.087),-.117,z0+.207),(e*(W+.087),.117,z0+.207),(e*(W+.087),1.81,z0+.18),top[-1]]
  bridge('tar',side[e],B,1)
  for j in [0,1]:
   R=B[:3]+[T[3]]+inv(T[1:3]) if j==0 else inv(B[3:])+[T[3]]+T[4:6]
   face('wash',R,[((a[1]+D)/D if not j else 2-(a[1]+D)/D,.839-(a[2]-z0)/2.41) for a in R])
  face('oak',[B[2],T[3],B[3]],[(0,0),(1,.48),(0,1)])
def chimney(x,L,R,rise):
 q=5.17+rise
 loop=roundrect(.39,.48,max(p[2] for p in L+R)+.05,.10,x)
 # Join the cutout in the curved cap to the stack on all four sides
 quad('stone',loop[0],loop[1],R[0],L[0],0,.39,1,.68)
 quad('stone',loop[4],loop[5],L[-1],R[-1],0,.39,1,.68)
 for a,b in [(L,[loop[i] for i in [0,7,6,5]]),(R,[loop[i] for i in [1,2,3,4]])]:
  bridge('stone',a,b,1)
 prev=loop
 for w,d,h,k in [(.356,.407,.38,'stone'),(.464,.515,.44,'deep'),(.47,.52,.58,'rock'),(.414,.46,.633,'rock')]:
  L=roundrect(w,d,q+h,.112,x+.028*h)
  course(k,L,prev);prev=L
 flue=ring(8,x+.02,0,q+.633,.213,offset=-pi*.75)
 tie('slate',flue,prev,4);prev=flue
 for h,w,k in [(.855,.172,'pot'),(.98,.226,'pot'),(.98,.123,'pot'),]:
  L=ring(8,x+.02,0,q+h,w,offset=-pi*.75);tie(k,L,prev,3);prev=L
 planar('deep',prev)
def details(W,D,X,Y,long,ch,H,curl):
 # peat clamp, cut courses tapering to a rounded shoulder
 R=[]
 for i,(z,w,d) in enumerate([(-.04,.301,1.04),(.30,.31,.982),(.63,.293,.836),(.998,.171,.43)]):
  L=roundrect(w,d,z,.10,W+.329,.5+.032*sin(i*3))
  if i:
   for j,(a,b) in enumerate(cycle(L)):
    v=[1,.72,.4,.02]
    quad('peat',a,b,R[(j+1)%8],R[j],0,v[i],1 if j==2 or j==6 else .31,v[i-1])
  R=L
 planar('peat',R,1,0)
 for e in [-1,1]:
  x=e*(X-(1.411 if long or e==1 else .91))
  z0=4.96+(.2 if long else 0)+curl(x)
  def slope(y):return mix(z0,H(x)+.04,y/Y)-.125*sin(pi*y/Y)
  sides=[]
  for s in [-1,1]:
   P=V((x,s*(Y-.418),slope(Y-.418)+.158))
   u=V((1,0,0));v=V((0,.78,-s*.626));a=u.cross(v)
   sides.append([V((x,s*.195,z0+.279)),V((x,s*.402,slope(.402)+.187)),V((x,s*1.52,slope(1.52)+.162)),P-v*s*.39+a*.082,P-v*s*.187+a*.302,P+v*s*.187+a*.302,P+v*s*.398+a*.092])
   shape=[(-1,-.65),(-.63,-1),(.59,-.96),(1,-.54),(.92,.53),(.4,1),(-.72,.897)]
   r=[[P+u*(i*w)+v*(j*d)+a*z for i,j in shape] for w,d,z in [(.237,.28,-.098),(.29,.29,.069),(.196,.201,.207)]]
   for i in range(2):tie('rock' if i else 'slate',r[i+1],r[i],3)
   face('rock',r[2],[(.5+i*.5,.5+j*.5) for i,j in shape])
  path=inv(sides[0])+sides[1]
  rod(path,[.061]*len(path),5,'rope','rope','rope')
 for x,y,h,w in [(-W+.221,-D-.347,.44,.459),(W-.51,-D-.304,.4,.43),(W-.12,D+.29,.39,.444)]:
  bush(x,y,h,w)
 if long:
  # carpenter's seat in the space between the two house windows
  for x in [1.89,2.98]:
   rod([(x,-D-.389,-.045),(x,-D-.365,.43)],[(.162,.131),(.119,.15)],6,'tar')
  a=roundrect(.864,.251,.443,.093,2.44,-D-.354);b=roundrect(.86,.236,.586,.094,2.44,-D-.354)
  course('oak',b,a);planar('tar',a);planar('oak',b)
def bush(x,y,h,w):
 A=ring(8,x,y,-.05,w,.193);B=[(x+cos(i*pi/4)*w*.79,y+.137*sin(i*pi/4),h*(.9+.17*sin(i*2))) for i in range(8)]
 C=[(x+.104*cos(i*pi/2),y+.086*sin(i*pi/2),h*(1+.25*cos(i*3.6))) for i in range(4)]
 tie('flower',B,A,2,.18,.99)
 for i in range(4):
  face(('flower',0,0,1,.51),[C[i],C[(i+1)%4],B[(i*2+2)%8],B[i*2+1],B[2*i]],[(0,0),(1,0),(1,1),(.5,1),(0,1)])
 planar('flower',C)
