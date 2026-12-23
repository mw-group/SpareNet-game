from kit import *
# Each course occupies the same perimeter loops. Alternating piers and midstones
# allow the bond to shift by a half stone without terminating an edge.
WALLS={
'wall-long':(3,5,[-.17,.57,1.24,1.97,2.72],[3.44,3.23,3.44,3.23,3.42]),
'wall-end':(1.6,3,[-.14,.64,1.41,2.12,2.87,3.56],[4.64,4.56,4.41]),
'wall-low':(2.5,4,[-.14,.63],[1.53,1.32,1.51,1.31])}
Y=[0,275,505,745,986,1253]
X=[[0,318,630,973,1253],[0,237,603,924,1253],[0,357,736,1096,1253],[0,229,611,969,1253],[0,342,677,1020,1253]]
def wall(name):
 m=Shape(name);W,n,H,T=WALLS[name];N=2*n
 rng=m.rng;ran=rng.uniform;end=name=='wall-end';low=name=='wall-low'
 # Offsets and small arris nicks are carried through the loops.
 offsets=[0]+[ran(-.094,.094) for i in range(N-1)]+[0]
 jit=[[ran(-.059,.059) for i in range(N+1)] for h in H]
 high=[T[i//2] if i%2 else min(T[max(0,i//2-1)],T[min(n-1,i//2)])-.036 for i in range(N+1)]
 def contour(k,f,groove=False,cap=False,buried=False):
  ztop=k==len(H)-1
  pts=[]
  for i in range(N+1):
   x=-W+2*W*i/N+offsets[i]
   edge=i in (0,N);sx=-1 if i==0 else 1
   v=H[k]+jit[k][i]
   e=high[i] if ztop else H[k+1]+jit[k+1][i]
   z=v+(e-v)*f
   if buried:z=-1.005
   if end and z>2.65:
    # Radiating beds of the springing stones.
    x+=max(0,(z-2.7))*[0,0,.04,.10,.182,.22,0][i]
    if k>=4:z+=[0,0,0,-.05,-.12,-.18,-.21][i]*sin(min(1,(z-2.7)/1.74)*pi)
   depth=.505+ran(-.022,.024)
   if groove:depth-=.056
   elif (i+len(H)-k-1)%2==0:depth-=.043
   if edge:
    x+=sx*(-.092 if cap else -.068 if groove else ran(-.051,-.011))
    if end and i==N:x-=.06*exp(-((z-3.2)/.6)**2)
    depth-=.087
   if cap:depth-=.092
   pts.append((x,depth,z))
  front=[(x,-d,z) for x,d,z in pts]
  back=[(x,d+ran(-.012,.012),z+(ran(-.027,.021) if not buried else 0)) for x,d,z in pts[::-1]]
  def cheek(i,s):
   x,d,z=pts[i];return (x+s*(.066 if not cap else .057),0,z+(.028 if cap else 0))
  return m.pts(front+[cheek(-1,1)]+back+[cheek(0,-1)])
 prev=contour(0,0,True,buried=True)
 def band(L,k,va,vb,buried=False):
  nonlocal prev
  alt=(len(H)-k-1)%2
  for i in range(len(L)):
   j=i%(N+2);side=i//(N+2);check=j>=N
   stone=(j+alt)//2
   f=0 if (j+alt)%2==0 else .5
   if check:f=(j-N)*.5;stone=7
   row=4 if k==0 else 0 if k==len(H)-1 else [1,3,2,1][(k+side)%4]
   if end and k>=4 and not check and ((i>=2 and i<N) or side and j<4):
    if k==len(H)-1:row=1 if stone%2 else 2
   if k==len(H)-1 and not end and stone==2 and not check:row=2
   a=(stone+2*k+side*3)%4
   if row==2 and a==3:a=1
   if row==3 and a==0:a=2
   u0,u1=X[row][a:a+2];y0,y1=Y[row:row+2]
   if row==0 and a==0 and k==0:u0,u1=u1,u0
   x0=u0+(u1-u0)*f;x1=x0+(u1-u0)*.5
   t0=y1-(y1-y0)*vb;t1=y1-(y1-y0)*va
   if buried:t0=1040;t1=1253
   m.f(join(prev,L,i),'wall',box(x0/1253,t0/1253,x1/1253,t1/1253))
  prev=L
 band(contour(0,0,True),0,0,0,True)
 for k,z in enumerate(H):
  if end and k==4:
   arch(m,prev)
   tuft(m,-1.03,-.49,-.04,-1,1.06,4)
   tuft(m,.7,.48,-.04,1,.97,4)
   return m
  top=k==len(H)-1
  rows=[(.19,False),(.84,False),(1,True)] if top or low or k==1 or (end and k==4) else [(.59,False),(1,True)]
  va=0
  for vb,groove in rows:
   L=contour(k,vb,groove,top and groove);band(L,k,va,vb);va=vb
 # Bridge cap across wall, moss on both shoulders and worn stone at the crown.
 for i in range(N):
  j=2*N+2-i
  idx=[prev[i],prev[i+1],prev[j-1],prev[j]]
  st=box((i%2)*.5,0,(i%2)*.5+.5,1)
  if i==0:idx.append(prev[-1]);st.append((0,.5))
  if i==N-1:idx.insert(2,prev[N+1]);st.insert(2,(1,.5))
  m.f(idx,'slab' if i//2==2 or (end and i>=2) else 'moss',st)
 for j in range(2 if n==5 else 4):
  tuft(m,(-.68+.39*j)*W,(-1)**(j+1)*.49,-.04,(-1)**(j+1),ran(.86,1.19),3 if n==5 else 4)
 return m
def farwall(name):
 W,n,H,T=WALLS[name];m=Shape(name+'-far')
 seq=[(-W,-1.005),(W,-1.005),(W,T[-1]-.12)]
 for i in reversed(range(n)):
  a=-W+2*W*i/n;b=a+2*W/n
  seq.extend([(b-.14,T[i]),(a+.14,T[i]-.022)])
 seq.append((-W,T[0]-.1))
 front=m.pts([(x,-.523,z) for x,z in seq]);back=m.pts([(x,.523,z) for x,z in seq])
 k='fend' if n==3 else 'fwall';m.cap(front,k,False,(0,2));m.cap(back,k,True,(0,2))
 for i in range(len(seq)):
  key='ftop' if 1<i<len(seq)-1 else 'fstone'
  m.f(join(back,front,i),key)
 return m
def plinth():
 m=Shape('plinth')
 profile=[(-1,1.58,.215),(.05,1.60,.22),(.48,1.59,.19),(.596,1.50,.15),(.635,1.365,.14),(.78,1.365,.15),(.84,1.50,.174), (1.026,1.5,.18),(1.11,1.4,.157)]
 for level,(z,w,d) in enumerate(profile):
  pts=[]
  for i in range(4):
   for j,x in enumerate([-w+d,0,w-d]):
    u,y=x,-w
    if j==1 and level in [2,3,6,7]:y+=.038
    for _ in range(i):u,y=-y,u
    pts.append((u,y,z-(.025 if j==1 and level in (2,3,7) else 0)))
  L=m.pts(pts)
  if level:
   for i in range(len(L)):
    j=i%3;idx=join(B,L,i)
    if level<=2:
     a=[0,342,677,1020][(i+i//3)%4];e=min(1253,a+327)
     m.f(idx,'wall',box(a/1253,.79 if level==2 else .83,e/1253,1))
    else:
     st=[None]*3+[(.05,.42),(.18,.77),(.45,1),(.57,1),(.26,.95),(.02,.26)]
     y,v=st[level];m.f(idx,'rim',box(.09*(i%4),y,.94,v))
  B=L
 mid=m.pts([(0,0,1.11)])[0]
 for i in range(4):
  idx=[L[(3*i+j)%12] for j in range(1,5)]+[mid]
  m.f(idx,'slab',[(1,0),(.115,0),(0,.115),(0,1),(1,1)])
 return m
def column(stub=False):
 m=Shape('stub' if stub else 'pillar');n=10
 profile=[(-1,.575),(-.09,.585),(.005,.75),(.257,.735),(.35,.673),(.38,.568)]
 if stub:profile.extend([(.96,.56),(1.36,.55),(1.38,.431)])
 else:profile.extend([(2.54,.516),(3.56,.47),(3.65,.567),(3.76,.53),(4.074,.678),(4.17,.73),(4.334,.719),(4.40,.651)])
 for k,(z,r) in enumerate(profile):
  pts=[]
  for j,(x,y) in enumerate(ring(n)):
   dz=0
   if stub and k>=7:
    dz=[.21,.3,.2,.16,.11,-.14,-.19,-.14,-.07,-.21,-.18,.17][j]
    if k==7:dz-=.05
   rad=r+(.017*sin(3.3*j) if stub and k>5 else 0)
   pts.append((x*rad,y*rad*1.048,z+dz))
  L=m.pts(pts)
  if k:
   for i in range(n):
    idx=join(B,L,i);u=i%3/3
    if k in [1,2,3]:
     a=[0,342,677,1020][(i//2)%4];d=min(1253-a,320)
     y,v={1:(.818,1),2:(.937,1),3:(.793,.937)}[k]
     m.f(idx,'wall',box((a+d*(i%2)*.5)/1253,y,(a+d*(i%2+1)*.5)/1253,v))
    elif k==6 or (k==7 and not stub):
     t,b=(.345,1) if k==6 else (0,.345)
     if stub:t=.48
     m.f(idx,'shaft',box(u,t,u+1/3,b))
    elif stub:
     m.f(idx,'shaft',box(u,.11 if k==8 else .23,u+1/3,.23 if k==8 else .48))
    elif k==10:m.f(idx,'bud')
    else:
     y,v={4:(0,.6),5:(.55,.78),8:(.35,1),9:(0,.35),11:(.61,1),12:(.16,.65),13:(0,.18)}[k]
     m.f(idx,'rim',box(u,y,u+1/3,v))
  B=L
 m.cap(L,'slab')
 if not stub:
  # A spiral vine, slightly arched between alternating pairs of leaves
  def spiral(t):
   a=-1.56+t*8.24;r=.61-.086*t
   return A([r*cos(a),r*sin(a),.28+3.4*t]),A([cos(a),sin(a),0]),A([-sin(a),cos(a),0])
  for j in range(11):
   p,N,S=spiral(j/10)
   D=norm(np.cross(N,S+.69*A([0,0,1])))
   Q=m.pts([p+(.072*N*x+.081*D*y) for x,y in ring(3)])
   if j:
    for i in range(3):m.f(join(B,Q,i),'leaf',box(.21+i*.14,.04,.4+i*.14,.94))
   B=Q
  for j,t in enumerate([.075,.138,.241,.36,.45,.556,.63,.712,.774,.854,.95]):
   p,N,S=spiral(t);s=(-1)**j*.158
   leaf(m,p,N*.118+S*s+[0,0,-.388],S*.368+[0,0,s*.7],N*.074)
 return m
def arch(m,B):
 # Radial voussoirs on a recessed, filled springer. The old wall collision
 # envelope is solid here. The crown and the upright share the outer arris.
 borders=[]
 for side in [0,1]:
  A0=B[:7] if not side else B[8:15][::-1]
  def p(x,z,d=.49):return m.pts([(x,d*(2*side-1),z)])[0]
  def face(ids,st,key='wall'):
   m.f(ids[::-1] if side else ids,key,st[::-1] if side else st)
  def quad(a,b,c,d,row,i):
   u,v=X[row][i:i+2]
   face([a,b,c,d],box(u/1253,Y[row]/1253,v/1253,Y[row+1]/1253))
  out=[A0[3]];inn=[A0[5]];mid=[A0[4]]
  for j in range(1,9):
   phi=pi-j*pi/16;d=.52 if j%2 else .46
   for group,r in [(out,1.59),(mid,1.115),(inn,.681)]:
    rr=r+sin(j*17+r)*.032
    group.append(p(1.57+rr*cos(phi),2.88+rr*sin(phi),d-(.063 if j==8 else 0)-(.024 if group!=mid else 0)))
  for j in range(8):
   r=[1,2,1,3][j//2];col=[1,2,3,1][j//2]
   u,v=X[r][col:col+2]
   for l,(a,b) in enumerate([(inn,mid),(mid,out)]):
    st=box((u+(v-u)*(j%2)*.5)/1253,(Y[r]+(Y[r+1]-Y[r])*(1-l)*.5)/1253,(u+(v-u)*(1+j%2)*.5)/1253,(Y[r]+(Y[r+1]-Y[r])*(2-l)*.5)/1253)
    face([a[j],a[j+1],b[j+1],b[j]],st)
  # Spandrel
  c=p(1.51,3.16,.355)
  for i in range(8):
   ids=[c,inn[i+1],inn[i]]
   face(ids,[(.48,.98),(.5+.46*cos(pi-(i+1)*pi/16),.96-.32*sin((i+1)*pi/16)),(.5+.46*cos(pi-i*pi/16),.96-.32*sin(i*pi/16))],'crag')
  face([A0[5],A0[6],c],[(0,.79),(.1,.79),(.09,.67)])
  left=p(-1.56,3.605,.406);center=p(-.79,3.636,.503)
  tl=p(-1.48,4.57,.355);tm=p(-.65,4.65,.406);tr=p(.36,4.535,.37)
  face([A0[0],A0[1],A0[2],out[0],out[1],out[2],center,left],[(.289,.593),(.355,.593),(.495,.593),(.585,.593),(.585,.487),(.585,.403),(.417,.405),(.289,.405)])
  face([left,center,out[2],out[3],out[4],tr,tm,tl],[(0,.219),(.086,.216),(.201,.208),(.233,.135),(.251,.066),(.251,0),(.115,0),(0,0)])
  face([tr,*out[4:]],[(.251,.005),(.251,.219),(.313,.164),(.37,.114),(.437,.083),(.5,.03)])
  borders.append([A0[6],c,inn[8],mid[8],out[8],tr,tm,tl,left,A0[0]])
 for i in range(9):
  f,g=borders
  idx=[f[i],g[i],g[i+1],f[i+1]]
  if i==0:idx.insert(1,B[7])
  if i==8:idx.insert(3,B[-1])
  st=box()
  if i==0:st.insert(1,(.5,1))
  if i==8:st.insert(3,(.5,0))
  k=['crag','crag','wall','wall','slab','moss','moss','wall','wall'][i]
  if i==2:st=box(.193,.316,.479,.402)
  if i==3:st=box(.193,.222,.479,.316)
  if i==7:st=box(.5,0,.774,.219)
  if i==8:st=[(.483,.594),(.775,.594),(.775,.403),(.624,.404),(.483,.403)]
  faceidx=idx
  m.f(faceidx,k,st)
