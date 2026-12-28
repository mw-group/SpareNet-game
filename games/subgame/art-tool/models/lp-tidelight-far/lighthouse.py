from forms import *
N=32
phase=-3*T/N
def hoop(r,z):return circ(N,r,z,phase=phase)
def foundation(m,foot):
 m.node='soft'
 n=64
 L=[]
 def ledge(radius,h,ripple,scale):
  p=[]
  for i in range(n):
   a=T*i/n+phase
   j=i%4
   s=(i//4)*21.733
   groove=[1,.135,.045,.09][j]
   k=.122*sin(3*a+1)+.21*cos(a*7)+.337*sin(s)-.72*groove+.057*cos(i*23)
   r=radius+k*scale
   z=h+ripple*(.37*cos(s+2)+.058*sin(i*8.5)-groove*.63+.09*cos(5*a))
   a+=scale*(.026*cos(i*11)-.031*sin(a*7+h*.58)+[0,-.028,0,.028][j])
   p.append((-r*sin(a),r*cos(a),z))
  return p
 for r,h,b,s in [(1.9,-1.64,.24,.17),(4.32,-.86,.53,.81),(4.36,-.37,.67,1),(4.19,.59,.89,.96),(3.73,.966,.97,.82),(2.89,1.05,.72,.6),(2.59,1.15,.61,.32)]:L.append(ledge(r,h,b,s))
 # Shape individually, leaving the join circular.
 for k,low,high in [(0,-4.469,4.486),(1,-4.525,4.729),(2,-1.756,1.479)]:
  vals=[v[k] for ll in L for v in ll]
  for ll in L:
   for i,p in enumerate(ll):
    value=p[k]*(high/max(vals) if p[k]>0 else low/min(vals))
    ll[i]=tuple(value if j==k else q for j,q in enumerate(p))
 for i,(x,y,z) in enumerate(L[6]):
  a=phase+i*T/n
  r=2.49+.063*sin(5*a)
  L[6][i]=(-r*sin(a),r*cos(a),1.118+.089*cos(i*5))
 for i,(x,y,z) in enumerate(L[5]):
  c=max(1,2.688/sqrt(x*x+y*y))
  L[5][i]=x*c,y*c,z
 m.fan(L[0],(0,0,-1.73),'rock',.27)
 for k,(p,q) in enumerate(zip(L[:5],L[1:6])):
  for i in range(n):
   j=(i+1)%n
   u,w=[0,.21,.48,.82,1][i%4:i%4+2]
   if (i//4)%2:u,w=1-u,1-w
   t=.057*sin(7*(i//4))
   v,V=[.011,.13,.246,.588+t,.92+t,.733][k:k+2]
   m.face([p[i],p[j],q[j],q[i]],'rock',rect(u,w,v,V))
 # cushion moss grows among the rock cracks
 for i in range(N):
  j=(i+1)%N
  v=[(i*2+k)%n for k in range(3)]
  moss=i not in [1,2,3,4,8,9,15,18,19,24,30]
  tile='moss' if moss else 'rock'
  a,b=(i%4)*.25,(i%4+1)*.25
  p,q,r=[L[6][k] for k in v]
  p0,q0,r0=[L[5][k] for k in v]
  if moss:
   # Lift the irregular lip
   q=tuple(q[c]+(max(0,min(.11,1.469-q[2])) if c==2 else 0) for c in range(3));L[6][v[1]]=q
  t,w=(.03,.96) if moss else (.76,.8)
  m.face([p0,q0,q,p],tile,rect(a,a+.125,t,w))
  m.face([q0,r0,r,q],tile,rect(a+.125,b,t,w))
  m.face([p,q,foot[i]],tile,[(a,w),(a+.125,w),(a,.26)])
  m.face([q,foot[j],foot[i]],tile,[(a+.125,w),(b,.26),(a,.26)])
  m.face([q,r,foot[j]],tile,[(a+.125,w),(b,w),(b,.26)])
 m.node='hard'
def balustrade(m,outside,inside):
 # Rail grows out of the parapet. Alternating rectangular holes with a brass top.
 def r(r0,z):
  P=[]
  for i in range(12):
   for h in [-.037,.037]:
    a=i*T/12+h
    P.append((-r0*sin(a),r0*cos(a),z))
  return P
 def connect(p,q,t,v,w):
  # stitch 32 to 24 using increasing angle
  p=p[3:]+p[:3]
  i=j=0
  while i<32 or j<24:
   a=(i+1)/32;b=((j+1)//2)/12+(.037 if (j+1)%2 else -.037)/T
   u=(i%8)/8
   if i<32 and (j==24 or a<b):
    m.face([p[i%32],p[(i+1)%32],q[j%24]],t,[(u,v),(u+.125,v),(u,w)])
    i+=1
   else:
    m.face([p[i%32],q[(j+1)%24],q[j%24]],t,[(u,v),(u+.125,w),(u,w)])
    j+=1
 p,q=r(1.778,12.178),r(1.63,12.178)
 connect(outside,p,'teal',.94,.69)
 connect(inside,q,'teal',.91,.65)
 a,b=r(1.775,12.78),r(1.635,12.78)
 for i in range(0,24,2):
  h=i+1;j=(i+2)%24
  m.face([p[h],p[j],q[j],q[h]],'teal',rect(0,1,.69,.94))
  m.face([a[h],a[j],b[j],b[h]],'teal',rect(0,1,.02,.24))
  m.band([p[i],p[h],q[h],q[i]],[a[i],a[h],b[h],b[i]],'teal',.14,.69)
 A,B=r(1.806,12.81),r(1.618,12.81)
 C,D=r(1.806,12.888),r(1.618,12.888)
 m.loft([a,A,C,D,B,b],'brass',[.04,.31,.67,1,.23,.07],repeat=4)
def model():
 m=Shape('hard')
 base=hoop(2.16,1.17)
 foundation(m,base)
 p=base
 def step(radius,z,t,v,w,repeat=1):
  nonlocal p
  q=hoop(radius,z);m.band(p,q,t,v,w,repeat=repeat,node='hard-light' if t=='lamp' else None);p=q
 def story(lo,hi,r,s,t,centers,width,ratio,kind):
  nonlocal p
  bottom,top=lo+(.04 if kind=="door" else .20),hi-(.141 if kind=="door" else .21)
  cz=(lo+hi)/2-(.061 if kind=="door" else 0)
  v0,v1=(bottom-lo)/(hi-lo),(top-lo)/(hi-lo)
  R=lambda z:r+(s-r)*((z-lo)/(hi-lo))
  step(R(bottom),bottom,t,0,v0)
  q=hoop(R(top),top)
  m.band(p,q,t,v0,v1,skip=[i for c in centers for i in range(c-2,c+2)])
  for c in centers:
   a=T*c/N+phase
   l=list(range(c-2,c+3));h=l[::-1]
   outer=[p[i] for i in l]+[q[i] for i in h]
   A=[(i/N,v0) for i in l]+[(i/N,v1) for i in h]
   def project(u,v,d):
    z=cz+width*(v-ratio/2)
    angle=a+u*width/R(z)
    return (-(R(z)+d)*sin(angle),(R(z)+d)*cos(angle),z)
   def chart(u,v):
    z=cz+width*(v-ratio/2)
    return (c/N+u*width/R(z)/T,(z-lo)/(hi-lo))
   opening(m,kind,outer,A,project,chart,t,ratio,.114 if kind=='arch' else .166,[0,1,2,3,4,6,7,8,9,10])
  p=q
  step(s,hi,t,v1,1)
 step(2.173,1.25,'stone',.11,.57)
 step(2.079,1.31,'stone',.69,.94)
 story(1.31,3.048,2.079,1.87,'lime',[6],.933,1.55,'door')
 for i,(z,r,s) in enumerate([(3.16,1.836,1.681),(5.36,1.668,1.54),(7.56,1.525,1.399),(9.76,1.387,1.276)]):
  t='stone' if i%2==0 else 'brass'
  step(r+.097,z-.083,t,.13,.33)
  step(r+.089,z-.028,t,.51,.9)
  step(r,z,t,.93,.65)
  if i==3:step(s,11.44,'lime',0,1)
  else:story(z,z+2.088,r,s,'red' if i%2==0 else 'lime',[3,8,29],.756,1.35,'arch')
 # fluted transition to lantern gallery
 for args in [
 (1.318,11.51,'stone',.18,.64),(1.419,11.54,'brass',.26,.73),(1.437,11.62,'brass',.53,1),
 (1.658,11.82,'teal',.05,.56),(1.818,11.87,'teal',.22,.72),(1.837,11.97,'teal',.4,.63),
 (1.846,12.036,'brass',.35,.93),(1.837,12.124,'teal',.55,.91)]:step(*args)
 inner=hoop(1.565,12.126)
 balustrade(m,p,inner)
 p=inner
 for args in [
 (1.103,12.126,'teal',.81,.13),(1.089,12.202,'stone',.17,.53),(1.032,12.35,'stone',.73,.92),
 (1.096,12.386,'teal',.19,.65),(1.093,12.47,'brass',.26,.96),(.934,12.51,'teal',.12,.53),
 (.934,13.951,'lamp',0,1,2),
 (1.152,14.033,'brass',.32,.86),(1.393,14.046,'teal',.21,.06),(1.46,14.147,'teal',.21,.74),
 (1.443,14.222,'brass',.44,.96),(1.291,14.308,'dome',0,.104,4),
 (1.101,14.578,'dome',.104,.33,4),(.85,14.838,'dome',.33,.54,4),
 (.558,15.033,'dome',.54,.76,4),(.239,15.165,'dome',.76,1,4),
 (.264,15.232,'brass',.24,.95),(.132,15.296,'brass',.7,.19)]:step(*args)
 s=circ(16,.222,15.408,phase=phase)
 m.sew(s,p,list(range(0,32,2)),'brass',[(i/16,.52) for i in range(16)],[(i/32,.23) for i in range(32)])
 p=m.loft([s]+[circ(16,r,z,phase=phase) for r,z in [(.222,15.525),(.139,15.635),(.061,15.67),(.032,16.143)]],'brass',[.52,.89,.99,.37,.85])
 m.fan(p,(0,0,16.20),'brass')
 return m
