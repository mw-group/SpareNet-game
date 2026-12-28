from form import *
def shrine():
 begin()
 # Carved lantern. Every tier is a return in the same stone profile.
 levels=[(0,.402,.075),(.047,.45,.078),(.16,.45,.085),(.221,.405,.069),(.24,.285,.054),(.307,.213,.055),(.37,.178,.041),(.65,.15,.034),(.754,.172,.037),(.793,.21,.039),(.823,.202,.05),(.913,.333,.06),(.97,.355,.058),(1.018,.317,.052),(1.041,.222,.025)]
 mats=['rock','rock','lightrock','rock','lightrock','rock','rock','rock','lightrock','rock','rock','lightrock','lightrock','rock']
 L=[poly(0,0,z,w,w,c) for z,w,c in levels]
 loft(L,mats)
 A=L[-1]
 B=poly(0,0,1.343,.222,.222,.025)
 for i in range(8):
  j=(i+1)%8
  if i%2:Q(A[i],B[i],B[j],A[j],'lightrock');continue
  def quad(x,t):return mix(mix(A[i],A[j],x),mix(B[i],B[j],x),t)
  Q(quad(0,1),quad(.12,1),quad(.12,0),quad(0,0),'rock')
  Q(quad(.88,1),quad(1,1),quad(1,0),quad(.88,0),'rock')
  outer=[quad(a,b) for a,b in [(.12,1),(.88,1),(.88,0),(.12,0)]]
  inner=[(x*.89,y*.89,z) for x,y,z in outer];ring(outer,inner,'rock');Q(*inner,'lantern')
 levels=[(1.364,.26,.038),(1.37,.403,.053),(1.402,.44,.06),(1.436,.415,.055),(1.49,.245,.065),(1.549,.141,.046),(1.559,.095,.048),(1.601,.074,.042)]
 L=[B]+[poly(0,0,z,w,w,c) for z,w,c in levels]
 loft(L,['rock','trim','rock','lightrock','rock','rock','lightrock','rock'],'lightrock')
 emit('shrine')
def frame():
 begin()
 top={1:[],-1:[]}
 for s in [1,-1]:
  x=s*1.222
  loft([poly(x,0,z,a,b,.037) for z,a,b in [(-.03,.194,.523),(.022,.206,.558),(.169,.206,.558),(.235,.176,.513)]],['rock','lightrock','lightrock'],'lightrock')
  holes=[]
  for j in [1,-1]:
   def post(z,b,c,r):
    return poly((1.245-z*.091)*s,(.365-.10*(z-.235))*j,z,b,b,0)
   levels=[(.235,.112,.027,0),(.40,.103,.026,0),(2.47,.095,.021,0),(2.61,.069,.024,0)]
   loft([post(*k) for k in levels],['dark','post','beam'],vert=True)
   holes.append(post(*levels[0]));top[j].append(post(*levels[-1]))
  socket(holes,material='lightrock')
 # One folded roof and ridge return around the tie beam
 profile=[(.0,2.61),(.232,2.61),(.232,2.823),(.0,2.865)]
 X=[-1.55,-1.22,1.22,1.55]
 def lift(x):return .068*max(0,(abs(x)-1.22)/.33)
 # carve beam directly into the soffit
 for s in [1,-1]:
  profile=[(0,3.425),(.082,3.391),(.119,3.301),(.306,3.148),(.542,3.024),(.707,3.000),(.692,2.907),(.677,2.849),(.512,2.877),(.232,3.043),(.232,2.664),(.202,2.61),(0,2.61)]
  def section(x):return [(x,s*y,z+lift(x)) for y,z in profile]
  for x,t in zip(X,X[1:]):
   a=x/3.10+.5;b=t/3.1+.5
   A=section(x);B=section(t)
   for i,m in enumerate(['jt','jt','jade','jade','jade','jt','honey','trim','trim','beam','rim','dark']):
    uv=[0,.37,.03,.47,.78,.971]
    if m=='jade':mat=tile(m,a,uv[i],b,uv[i+1])
    elif m=='jt':mat=tile(m,a,.10,b,.89)
    else:mat=tile(m,a,0,b,1)
    Q(A[i],B[i],B[i+1],A[i+1],mat)
  for x in (-1.55,1.55):
   p=section(x)
   flat(p[:7]+p[7:10],'jt',(1,2))
   flat(p[9:]+[p[0]],'end',(1,2))
 for s in [-1,1]:socket(top[s],material='dark')
 emit('frame')
def site():
 begin()
 for j in [1,-1]:
  y=.745*j
  for i in [1,-1]:
   x=.993*i
   L=[poly(x,y,z,r,r,0) for z,r in [(0,.052),(.245,.052),(1.413,.052),(1.50,.038)]]
   loft(L,['beam','birch','honey'],'end',vert=True)
  # Slotted rails and diagonal braces hug opposite faces of the posts.
  for a in [-1,1]:
   p=(-1.085,1.287 if a>0 else .092);q=(1.085,1.287 if a>0 else 1.282)
   v=j*(.745+a*.052)
   w=.048
   def z(x):return p[1]+(q[1]-p[1])*(x-p[0])/(q[0]-p[0])
   def surface(x,t):return (x,v,z(x)+t*w)
   xx=[-1.085,-1.045,-.941,.941,1.045,1.085]
   for i,(x,t) in enumerate(zip(xx,xx[1:])):
    if i%2:
     h=[surface(X,Z) for X,Z in [(x,1),(t,1),(t,-1),(x,-1)]]
     # opening aligns with the two post edges
     for k,(ps,m,uv) in enumerate(faces):
      if m not in ['beam','birch']:continue
      if len(ps)!=4 or not all(abs(b-v)<.00001 and x-1e-5<u<t+1e-5 for u,b,c in ps):continue
      if min(r[2] for r in ps)>z(x)-w or max(r[2] for r in ps)<z(t)+w:continue
      faces.pop(k);H=max(r[2] for r in ps);G=min(r[2] for r in ps)
      Q((x,v,H),h[0],h[1],(t,v,H),m)
      Q(h[3],(x,v,G),(t,v,G),h[2],m)
      break
    else:Q(surface(x,1),surface(t,1),surface(t,-1),surface(x,-1),'dark')
   A=[surface(x,t) for x,t in [(xx[0],1),(xx[-1],1),(xx[-1],-1),(xx[0],-1)]]
   B=[(x,y+a*j*.087,z) for x,y,z in A]
   for k in [1,3]:
    t=(k+1)%4
    Q(A[k],A[t],B[t],B[k],'end')
   for k,m in [(1,'honey'),(-1,'dark')]:
    for x,t in zip(xx,xx[1:]):
     g=surface(x,k);r=surface(t,k)
     Q(g,r,(t,r[1]+a*j*.087,r[2]),(x,g[1]+a*j*.087,g[2]),m)
   for x,t in zip(xx,xx[1:]):
    P=lambda X,Z:(X,v+a*j*.087,z(X)+Z*w)
    Q(P(x,1),P(t,1),P(t,-1),P(x,-1),sliceuv('post' if a>0 else 'beam',x/2.17+.5,t/2.17+.5))
 # Stacked timber with pinched seams and irregular overhangs
 L=[];M=[]
 for i,(dx,dy,c) in enumerate([(0,0,'birch'),(.043,.05,'beam'),(.023,.032,'honey'),(-.022,0,'birch')]):
  z=i*.107+.002
  if i==0:L.append(poly(-.1,0,z,.631,.265,0))
  L.extend([poly(dx-.1,dy,h,a,b,0) for h,a,b in [(z+.022,.674,.301),(z+.074,.674,.301),(z+.107,.625,.258)]])
  M.extend(['dark',[c,'end',c,'end'],'honey'])
 loft(L,M,'pine')
 emit('site')
def glass():
 begin()
 # Sill: a single open-centred bent curb, not four overlapping boards.
 L=[poly(0,0,z,a,b,c) for z,a,b,c in [(0,2.55,1.25,.061),(.055,2.58,1.28,.066),(.28,2.57,1.27,.055),(.36,2.575,1.275,.052),(.39,2.556,1.252,.016),(.39,2.397,1.096,.016),(.33,2.40,1.1,.044),(.02,2.39,1.09,.038)]]
 loft(L,['beam','pine','beam','birch','birch','honey','pine'])
 # bent pale enamel ribs, with open mortises for three long rails
 mortise={}
 holes={-1:[],1:[]}
 for i in range(6):
  x=(i-2.5)*.931
  profile=[(1.174,.39,.054,.056),(1.174,.53,.065,.066),(1.174,.58,.045,.048),(1.174,1.404,.045,.048),(1.159,1.525,.045,.048),(1.031,1.641,.042,.042),(.452,2.039,.041,.041),(.155,2.145,.044,.044),(.052,2.19,.045,.046)]
  center=[]
  for s in [1,-1]:
   L=[]
   for k,(y,z,a,b) in enumerate(profile):
    theta=[0,0,0,0,.46,.975,1.085,1.338,pi/2][k]
    L.append([(x+p,s*(y+q*cos(theta)),z+q*sin(theta)) for p,q in outline(a,b,0)])
   for k,m in enumerate(['beam','honey','ivory','ivory','ivory','ivory','ivory','ivory']):
    if k==0:mat=['beam','rim','beam','rim']
    elif k==1:mat=m
    else:mat=['ivory','ivory','lightrock','ivory']
    if k==3:
     for idx,j in [(1,1),(3,-1)]:
      if not (0<=i+j<6):continue
      mat[idx]=None
      mortise[(i,j,s)]=[A[q] for A,q in [(L[k],idx),(L[k],(idx+1)%4),(L[k+1],(idx+1)%4),(L[k+1],idx)]]
      if j<0:mortise[(i,j,s)].reverse()
    ring(L[k],L[k+1],mat,vert=True)
   center.append(L[-1]);holes[s].append(L[0])
  A,B=center
  ring(A,B,['ivory','ivory' if i==5 else None,'lightrock','ivory' if i==0 else None])
  for idx,j in [(1,1),(3,-1)]:
   mortise[(i,j,0)]=[A[idx],A[(idx+1)%4],B[(idx+1)%4],B[idx]]
 for i in range(5):
  for s in [-1,0,1]:
   A=mortise[i,1,s];B=mortise[i+1,-1,s]
   B=[min(B,key=lambda q:(q[1]-p[1])**2+(q[2]-p[2])**2) for p in A]
   ring(A,B,['ivory','ivory','ivory','lightrock'],vert=True)
 for s in [1,-1]:socket(holes[s],material='birch')
 emit('glass')
