"""Interwoven centerlines. Every flower and prickle replaces a wall panel."""
from sculpt import V,Z,unit,ray,mix,spin,seat,anchors,pi,tau,cos,sin,np,groom,tube
from checks import intersections

def curve(giant,j,N):
 if giant:
  a,b,h=anchors[j]
  A=V(*a,-2);B=V(*b,-2)
  d=unit(np.cross(Z,B-A))
  def arc(t):
   v=t*pi
   wave=[-.33,-.45,.46,.36,-.33][j]*sin(2*v)+[.76,.33,-.38,-.39,.48][j]*sin(4*v)*sin(v)
   return mix(A,B,.5-.5*cos(v))+d*wave+(h+2)*Z*sin(v)
  P=np.array([arc(i/(N-1)) for i in range(N)])
  # The highest loop entwines with the right-hand loop as they emerge.
  if j in [0,3]:
   sign=1 if j==0 else -1
   for i,(x,y,z,theta,r) in enumerate([(8.12,-.82,.14,1.26,.935),(7.92,-.52,2.05,2.36,1.1),(7.73,-.26,3.95,3.46,1.16),(7.36,-.11,5.71,4.61,1.43)]):
    P[i+1]=V(x,y,z)-sign*r*ray(theta)
  if j==0:
   P[5]=V(6.14,-1.07,8.63);P[6]=V(5.37,-1.28,11.87)
   P[-2:-5:-1]=[V(-7.34,.76,.49),V(-7.95,-.12,3.28),V(-7.56,.75,5.95)]
  if j==2:
   P[-2:-5:-1]=[V(-7.35,-3.21,.35),V(-6.07,-1.37,2.75),V(-6.29,-1.14,5.97)]
  return P
 # A skewed nest, with two of the five stems weaving very low across it.
 # Endpoints, quadratic horizontal guide, rise and asymmetry.
 p,q,c,h,skew,bow=[
  ((-1.14,-.46),(1.04,.63),(-.31,-1.62),1.14,-.19,.09),
  ((.071,-1.32),(-.45,1.32),(1.79,.38),1.16,.16,.087),
  ((1.30,-.51),(-1.03,.54),(.65,.64),1.33,-.07,-.19),
  ((1.18,1.09),(-.59,-1.30),(-1.47,.43),.948,-.16,.17),
  ((-1.,1.02),(1.23,-1.01),(.21,-.93),.611,.25,-.13)][j]
 A,B,C=V(*p,0),V(*q,0),V(*c,0)
 def arc(t):
  u=.63*t+.37*(.5-.5*cos(t*pi))
  return mix(mix(A,C,u),mix(C,B,u),u)+Z*(-.304+(h+.304)*sin(pi*t)*(1+skew*cos(pi*t)))+ray(.55+j*1.64)*bow*sin(2*t*pi)
 return np.array([arc(t) for t in np.linspace(0,1,N)])

def thorn(s,L,m,n,t,u,big,index):
 sign=1 if index%2 else -1
 if big:
  # Flared base, backward sweep, forward-hooked point.
  size=1.41+.19*cos(index*2.2)
  G=unit(n*.88+t*sign*.475)
  R=s.loop(4,lambda i,h:m+size*(.41*n-.072*sign*t)+.281*u*cos(h-pi*.75)+.458*t*sin(h-pi*.75))
  H=s.loop(3,lambda i,h:m+size*(.767*n+.045*sign*t)+.154*u*cos(h-2.26)+.215*unit(np.cross(G,u))*sin(h-2.26))
  tip=s.pt(m+size*(n*.956+sign*t*.447+.04*u))
  s.band(L,R,'thorn',1,.603,4)
  s.band(R,H,'thorn',.603,.307,3)
  s.cap(H,tip,'thorn',.307,.021,reps=3)
 else:
  if sign<0:L=spin(L,2)
  a,b,c,d=L
  size=.431+.041*cos(index*2.5)
  if index in (6,9):
   s.cap(L,s.pt(m+size*(n*.74+t*sign*.31)),'thorn',1,.08,reps=4)
   return
  elbow=m+size*(.64*n-.114*t*sign)
  g=s.pt(elbow-.078*u*sign)
  h=s.pt(elbow+.078*u*sign)
  tip=s.pt(m+size*(n*.981+sign*.663*t+.03*u))
  s.face([a,b,h,g],'thorn',[(.056,.99),(.944,.99),(.83,.36),(.17,.36)])
  for tri,uv in [
    ([b,c,h],[(.04,.996),(.86,.996),(.45,.36)]),
    ([c,d,tip],[(.96,.996),(.14,.996),(.45,.01)]),
    ([d,a,g],[(.82,.996),(.04,.996),(.51,.38)]),
    ([d,g,tip],[(.98,.996),(.12,.39),(.45,.01)]),
    ([g,h,tip],[(.08,.39),(.91,.39),(.44,.01)]),
    ([h,c,tip],[(.892,.39),(.02,.996),(.5,.01)])]:
   s.face(tri,'thorn',uv)
def rose(s,L,m,n,t,u,big,index):
 # Orient the whorl about the mouth of the calyx.
 r=(1.475 if big else .266)*(1+.095*cos(index*2.52))
 if big and index in (1,4,6):r*=.835
 k=11 if big else 6
 def ring(i,h):
  h-=.75*pi
  return u*cos(h)+t*sin(h)
 H=s.loop(k,lambda i,h:m+n*r*((.60 if big else .838)+.075*sin(h*3+.5))+r*ring(i,h)*(.985+.061*sin(4*h)))
 if big:
  C=s.loop(6,lambda i,h:m+n*.265*r+ring(i,h)*r*.718)
  s.band(L,C,'leaf',.91,.18,4)
  s.band(C,H,'rose',.945,.513,5)
 else:s.band(L,H,'rose',.847,.571,3)
 center=s.pt(m+n*.869*r) if big else H[0]
 up=Z if abs(n[2])<.91 else V(0,1,0)
 hori=unit(np.cross(up,n));vert=np.cross(n,hori)
 for i in (range(k) if big else range(2,k)):
  ids=[H[i-1],H[i],center]
  s.face(ids,'rose',[(.50+.427*(s.p[j]-m)@hori/r,.49-.427*(s.p[j]-m)@vert/r) for j in ids])

def plants(s,big):
 counts=[24,17,18,15,12] if big else [8]*5
 paths=groom(big,counts)
 k=6 if big else 5
 panels=[]
 for j,P in enumerate(paths):
  N=len(P)
  radii=[]
  for i in range(N):
   h=sin(pi*i/(N-1))
   r=.533+.232*(1-h)+.061*cos(i*1.414+j) if big else .157+.012*(1-h)+.021*cos(i*1.765+j)
   radii.append(r)
  start=len(s.p);ix=len(s.panels)
  tube(s,P,radii,k,.146 if big else .119,{},'vine',3 if big else 1,1 if big else 4)
  if big:seat(s,start,N,k,j)
  else:
   roundlight(s,P,k,start,ix)
   for ii in [start,start+(N-1)*k]:
    for p in s.p[ii:ii+k]:p[2]=-.333
  for a,(f,L) in enumerate(s.panels[ix:]):
   x,y,w,z=[s.p[l] for l in L]
   normal=unit(np.cross(y-x+w-z,z-x+w-y));C=(x+y+z+w)/4
   if C[2]>(.16 if not big else .68):panels.append((f,L,j,(a//k+.5)/(N-1),normal,C))
 targets=[]
 if big:
  for i,t in enumerate([.276,.327,.462,.518,.58,.733,.787]):
   targets.append(('rose',0,t,unit(V(.14*(-1)**i,-1,.32 if i%2 else -.21))))
  for j,reps in enumerate([5,5,4,4,3]):
   for i in range(reps):
    t=.127+.733*(i+.14*sin(j+i))/(reps-1)
    directions=unit(V(-cos(pi*t)*(-1)**j,-.21+.95*(-1)**i,.6*(-1)**(i+j)))
    targets.append(('thorn',j,t,directions))
 else:
  for j,t,v in [(0,.425,(-.31,-1,.61)),(1,.445,(.58,-.84,.63)),(2,.53,(-.25,1,.46))]:
   targets.append(('rose',j,t,unit(V(*v))))
  for j,t,a in [(0,.283,-2.88),(0,.594,-1.97),(1,.607,-.11),(2,.398,.22),(2,.71,2.99),(3,.599,-2.94),(4,.672,-1.36)]:
   targets.append(('thorn',j,t,unit(ray(a)+.86*Z)))
 loc=[];cut=set()
 for idx,(mode,j,u,F) in enumerate(targets):
  def rank(q):
   ix,L,k,t,N,C=q
   spacing=sum(max(0,1-np.linalg.norm(C-pos)/(2.38 if big else .42))*1.4 for pos in loc)
   penalty=0 if big or mode=='rose' else np.linalg.norm(s.p[L[0]]-s.p[L[3]])*1.45
   if not big and mode=='thorn':penalty+=.58*abs(N[1])-.48*N[2]
   return penalty+(14 if big and mode=='rose' else 6.5)*abs(t-u)-N@F+spacing
  for ix,L,k1,t,n,m in sorted([q for q in panels if q[2]==j and q[0] not in cut],key=rank):
   nf=len(s.f);nv=len(s.p)
   a,b,c,d=[s.p[i] for i in L];T=unit(c+d-a-b)
   U=unit(np.cross(T,n))
   (rose if mode=='rose' else thorn)(s,L,m,n,T,U,big,idx)
   xyz=np.array(s.p[nv:])
   upper=[9.82,7.56,18.42] if big else [1.69,1.66,2.184]
   lower=[-11.04,-9.16,.18] if big else [-1.446,-1.65,.047]
   if not ((xyz>upper).any() or (xyz<lower).any()) and not [(a,b) for a,b in intersections(s,nf) if a not in [ix,ix+1] and a not in cut]:
    cut.update([ix,ix+1]);loc.append(m);break
   del s.f[nf:];del s.uv[nf:];del s.tags[nf:];del s.p[nv:]
 if not big:
  # Dusky leaves painted against the stem, following the same curvature.
  for j in range(5):
   ix,L,*_=min([q for q in panels if q[2]==j and q[0] not in cut],key=lambda q:abs(.39-q[3])-.25*q[4][2])
   s.face(L,'leaf',[(.025,.98),(.975,.98),(.975,.02),(.025,.02)])
   cut.update([ix,ix+1])
 for i in sorted(cut,reverse=True):
  for data in [s.f,s.uv,s.tags]:del data[i]
 if not big:
  a,b=s.bounds()
  s.p=list((np.asarray(s.p)-a)/(b-a)*V(2.784,3.207,2.286)+V(-1.267,-1.621,-.333))

def roundlight(s,P,k,start,ix):
 from layout import pad,rects
 x,y,w,h=rects['vine']
 # Painted highlights stay on the outward curve of the moving stem.
 for f,L in s.panels[ix:]:
  for face in [f,f+1]:
   for jj,i in enumerate(s.f[face]):
    r=(i-start)//k
    n=unit(s.p[i]-P[r])
    lamp=.5+.5*n@unit(V(-.41,-.46,1))
    U=(x+pad+.5+(.04+.45*lamp)*(w-2*pad-1))/1024
    s.uv[face][jj]=(U,s.uv[face][jj][1])
