"""Mesh construction for the drying terrace. Coordinates in metres, z up."""
from math import sin,cos,sqrt,pi,atan2
from layout import *
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import json
verts=[];faces=[];coords=[];ids={};holes=[]
def idx(p):
 p=tuple(round(float(i),6) for i in p)
 if p not in ids:
  ids[p]=len(verts);verts.append(p)
 return ids[p]
def face(ps,k,tc,flip=False):
 pairs=[]
 for p,t in zip(ps,tc):
  i=idx(p)
  if i not in (q[0] for q in pairs):pairs.append((i,uv(k,*t)))
 if len(pairs)<3:return
 if flip:pairs.reverse()
 f,ts=zip(*pairs)
 faces.append(f);coords.append(ts)
def quad(a,b,c,d,k,u=0,v=0,U=1,V=1,flip=False):
 face((a,b,c,d),k,[(u,v),(U,v),(U,V),(u,V)],flip)
def stitch(a,b,k,lo=0,hi=1,us=None,flip=False,skip=()):
 n=len(a)
 if us is None:us=[i/n for i in range(n+1)]
 for i in range(n):
  if i in skip:continue
  j=(i+1)%n
  quad(a[i],a[j],b[j],b[i],k,us[i],lo,us[i+1],hi,flip)
def quadloop(x,y,z,a,b=None,c=0):
 if b is None:b=a
 if c: pts=[(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]
 else:pts=[(-a,-b),(a,-b),(a,b),(-a,b)]
 return [(x+i,y+j,z) for i,j in pts]
def ring(x,y,z,r,n,a=-pi):
 return [(x+r*cos(a+i*2*pi/n),y+r*sin(a+i*2*pi/n),z) for i in range(n)]
def planar(ps,k,axis=2,flip=False):
 a,b=[i for i in range(3) if i!=axis]
 low,top=min(x[a] for x in ps),max(x[a] for x in ps)
 l,t=min(x[b] for x in ps),max(x[b] for x in ps)
 face(ps,k,[((p[a]-low)/(top-low),(p[b]-l)/(t-l)) for p in ps],flip)
def surface(loop,ins,k,mapuv,rev=False,axes=(0,1),extra=()):
 # Use the original double precision coordinates for each socket rim.
 pts=[];paths=[]
 for ps in [loop]+ins:
  paths.append(list(range(len(pts),len(pts)+len(ps))))
  pts.extend(ps)
 pts.extend(extra)
 proj=[Vector((p[axes[0]],p[axes[1]])) for p in pts]
 vs,_,fs,src,_,parents=delaunay_2d_cdt(proj,[],paths,0,1e-7)
 for f,g in zip(fs,parents):
  if len(g)==1 and g[0]==0:
   ps=[pts[src[i][0]] for i in f]
   face(ps,k,[mapuv(p[axes[0]],p[axes[1]]) for p in ps],rev)
def count():return sum(len(i)-2 for i in faces)
def deck():
 # Sloped fascia beyond the exact floor limits seats the overhanging left posts.
 a=quadloop((X0+X1)/2,0,0,(X1-X0)/2,Y)
 rim=[];slope=[]
 for i in range(4):
  start,end=a[i],a[(i+1)%4]
  n=3 if not i%2 else 2
  def lip(p,z):
   return (OUTBOARD if p[0]<=X0+1e-6 else p[0],p[1],z)
  for j in range(n):
   p,q=[tuple(s+(t-s)*r/n for s,t in zip(start,end)) for r in (j,j+1)]
   if i!=3:
    rim.append(p)
    quad(lip(p,-.014),lip(q,-.014),q,p,'band')
   else:slope.append(lip(p,-.014))
   quad(lip(p,-.1),lip(q,-.1),lip(q,-.014),lip(p,-.014),'fascia' if not i%2 else 'band')
 rim.append(a[3])
 slots=[]
 slope+=[(OUTBOARD,-Y,-.014),a[0]]
 for j in range(-8,9):
  y=.8*j
  l,h=y-.035,y+.035
  slots.extend([(X0,l,0),(-3.365,l,0),(-3.365,h,0),(X0,h,0)])
  slope.extend([(X0,l,0),(-3.435,l,-.01),(-3.435,h,-.01),(X0,h,0)])
 rim.extend(reversed(slots))
 slope.append(a[3])
 surface(slope,[],'band',lambda x,y:((y+Y)/(2*Y),(x-OUTBOARD)/(X0-OUTBOARD)))
 surface(rim,holes,'deck',lambda x,y:((x-X0)/(X1-X0),(y+Y)/(2*Y)))
def eaves():
 # The glaze carries six courses. Terminate the scallops at the lower drip lip.
 for s in (-1,1):
  edge=OUTBOARD if s<0 else X1
  fascia=[(edge,-Y+2*Y*i/2,-.1) for i in range(3)]
  inner=[]
  for j in range(30):
   y=-7.5+j*.452 if j<2 else (Y+.452*(j-28) if j>=28 else -Y+2*Y*(j-2)/26)
   step=.452 if j<2 or j>=28 else 2*Y/26
   ys=[0,.119,.462,.772,.927,1]
   zs=[.043,.009,-.021,-.007,.031,.043]
   def row(x,z,t):return [(s*x,y+step*a,z+b*t) for a,b in zip(ys,zs)]
   A=row(3.542609,-.076,1)
   B=row(5.757391,-.723,1)
   D=row(5.749,-.807209,0)
   for i in range(5):
    quad(A[i],A[i+1],B[i+1],B[i],'tile',ys[i],0,ys[i+1],1,s>0)
    if i==2:quad(B[i],B[i+1],D[-1],D[0],'medal',ys[i],.5,ys[i+1],.01,s>0)
    else:
     b=0 if i<2 else 5
     face([B[i],B[i+1],D[b]],'medal',[(ys[i],.72+zs[i]*5),(ys[i+1],.72+zs[i+1]*5),(ys[b],.01)],s>0)
   if 2<=j<28:inner.extend(A[:-1])
   if j==27:inner.append(A[-1])
   if j in [0,29]:
    i=0 if j==0 else 5
    d=(s*3.542609,A[i][1],-.13)
    quad(d,D[i],B[i],A[i],'tile',.019,1,.12,0,(s<0)^(i>0))
  # Join the corrugated high edge to the ledge beneath the deck.
  i=j=0
  while j<len(inner)-1 or i<len(fascia)-1:
   if i==len(fascia)-1 or (j<len(inner)-1 and inner[j+1][1]<(fascia[i][1]+fascia[i+1][1])*.5):
    face([fascia[i],inner[j],inner[j+1]],'cap',[(0,.4),(.55,.69),(1,.76)],s<0)
    j+=1
   else:
    face([fascia[i],inner[j],fascia[i+1]],'cap',[(0,.4),(.55,.69),(1,.4)],s<0)
    i+=1
def rails():
 for s in (-1,1):
  x=3.4*s
  for j in range(-8,9):
   y=j*.8
   for z,t in [(0,.42),(.48,.83)]:
    a,b=(quadloop(x,y,h,.035) for h in [z,t])
    if s==-1 and not z:
     for i in (0,3):a[i]=(*a[i][:2],-.01)
     stitch(a,b,'trim',skip=[0,2])
     for i in (0,2):
      l=i+1
      p=(X0,a[i][1],0)
      u=(i+.5)/4
      face([a[i],p,b[i]],'trim',[(i/4,0),(u,.023),(i/4,1)])
      face([p,a[l],b[l],b[i]],'trim',[(u,.023),(l/4,0),(l/4,1),(i/4,1)])
    else:
     if not z: holes.append(a)
     stitch(a,b,'trim')
  for z in [.45,.86]:
   # rail ends and intervals between the supporting uprights
   bounds=[-6.5]+[j*.8+b for j in range(-8,9) for b in (-.035,.035)]+[6.5]
   def row(y):
    return [(x+a,y,z+b) for a,b in [(-.035,.03),(.035,.03),(.045,0),(.035,-.03),(-.035,-.03),(-.045,0)]]
   us=[.013,.223,.361,.51,.712,.843,.992]
   for j,(l,r) in enumerate(zip(bounds,bounds[1:])):
    if j%2:
     v,w=0,.072
     exclude=[3] if z>.8 else [0,3]
    else:
     v,w=.072,1
     exclude=[]
     if not j:v=.91
     if j==34:w=.16
    stitch(row(l),row(r),'rail',v,w,us,skip=exclude)
   planar(row(-6.5),'brass',1,True)
   planar(row(6.5),'brass',1)
def rope_end(x,y,z):
 return [(x+u,y,z+t) for u,t in [(-.013,-.008),(0,.013),(.013,-.008)]]
def laundry_posts():
 for s in (-1,1):
  for y in poles:
   x=2.75*s
   a=quadloop(x,y,0,.17,c=.028)
   holes.append(a)
   for z,r,b,v,w in [(.079,.162,.027,0,.81),(.1,.143,.02,.81,1)]:
    t=quadloop(x,y,z,r,c=b);stitch(a,t,'rock',v,w,[0,.22,.25,.47,.5,.72,.75,.97,1])
    a=t
   post=quadloop(x,y,.1,.045,c=.011)
   surface(a,[post],'foot',lambda i,j:((i-x)/.286+.5,(j-y)/.286+.5))
   us=[.004,.219,.265,.457,.513,.714,.767,.949,.996]
   a=post
   for z,r,v,w in [(1.891,.037,0,.925),(1.973,.042,.925,.964)]:
    t=quadloop(x,y,z,r,c=.011);stitch(a,t,'wood',v,w,us)
    a=t
   b=quadloop(x,y,2.026,.074,.033)
   for j in range(4):
    i=2*j;h=(j+1)%4
    quad(a[i],a[i+1],b[h],b[j],'wood',us[i],.964,us[i+1],1)
    face([a[i+1],a[(i+2)%8],b[h]],'wood',[(us[i+1],.964),(us[i+2],.964),(us[i+1],1)])
   # T bar with central socket
   def section(d):
    return [(x+d,y+yy,zz) for yy,zz in [(-.033,2.026),(.033,2.026),(.033,2.088),(.021,2.1),(-.021,2.1),(-.033,2.088)]]
   steps=[-.25,-.074,.074,.25]
   for j,(d,e) in enumerate(zip(steps,steps[1:])):
    for i,(u,v) in enumerate([(.714,.51),(.467,.263),(.265,.222),(.219,.017),(.017,0),(.955,.755)]):
     A,B=section(d),section(e)
     q=[A[i],A[(i+1)%6],B[(i+1)%6],B[i]]
     if i==0 and j==1:continue
     if i in (1,5) and j!=1 and abs(q[0][1])<5.6:
      yp=q[0][1]
      a,b,c,l=(q[0],q[3],q[2],q[1]) if i==1 else (q[1],q[2],q[3],q[0])
      f,g,h=rope_end(x+.19*(j-1),yp,2.065)
      for ps in [[a,b,h,f],[b,c,h],[c,g,h],[c,l,g],[l,f,g],[l,a,f]]:
       face(ps,'cross',[(u+(v-u)*(zz-q[0][2])/(q[1][2]-q[0][2]),(xx-x)*2+.5) for xx,yy,zz in ps],i==1)
     else:quad(*q,'cross',u,d*2+.5,v,e*2+.5)
   planar(section(-.25),'brass',0,True);planar(section(.25),'brass',0)
def laundry():
 for s in [-1,1]:
  for row,rack in enumerate(racks):
   x=s*(2.56+.38*row)
   for start,end in zip(poles,poles[1:]):
    def ropeZ(y):
     f=(y-start-.033)/(end-start-.066)
     return 2.065-.108*f*(1-f)
    def string(y1,y2):
     def ends(y):
      z=ropeZ(y)
      return rope_end(x,y,z)
     stitch(ends(y1),ends(y2),'rope',0,min(1,(y2-y1)*1.65))
    last=start+.033
    for j,(cy,d) in enumerate(rack):
     if not start<cy<end:continue
     string(last,cy-.28)
     last=cy+.28
     ph=1.35*j+row*.79+s*.45
     # Section around both faces of the hanging towel. The two ends meet at the hem.
     def column(u):
      a=sin(13*u+ph);b=sin(6*u+ph*.63)
      z=ropeZ(cy+(u-.5)*.56)
      bottom=1.451+.016*(a*.44+.53)+.017*(b+.9)+.016*(abs(u-.5)*2)**7
      def v(dx,height,t,drift=0):
       f=(u-.5)*(.56+.017*t)
       return (x+dx+(.015*a+.019*b+.016*sin(ph))*t+.018*drift*t,cy+f+t*.012*sin(ph),height)
      top=rope_end(x,cy+(u-.5)*.56,z) if u in (0,1) else [v(-.021,z-.003,0),v(0,z+.025,0),v(.021,z-.003,0)]
      return top+[
        v(.017,1.82,.42,-.4),v(.019,bottom,1,.6),
        v(-.019,bottom+.009,1,.6),v(-.017,1.82,.42,-.4)]
     us=[0,.083,.35,.647,.917,1]
     k='t'+str(d)
     for i,(u,l) in enumerate(zip(us,us[1:])):
      a=column(u);b=column(l)
      for h,(v,w) in enumerate(zip([.96,1,.96,.62,0,0,.62],[1,.96,.62,0,0,.62,.96])):
       g=(h+1)%7
       if h==4:quad(a[h],a[g],b[g],b[h],'hems',.02,.15,.98,.32)
       else:face([a[h],a[g],b[g],b[h]],k,[(u,v),(u,w),(l,w),(l,v)])
     for u in (0,1):
      a=column(u)
      for ii in [[0,2,3,6],[6,3,4,5]]:
       face([a[i] for i in ii],k,[(abs(u-.032) if i in [2,3,4] else u,[.96,1,.96,.62,0,.004,.62][i]) for i in ii],u==0)
    string(last,end-.033)
def build():
 for f in [rails,eaves,laundry_posts,laundry,tubs,garden,deck]:
  n=count()
  f()
  print(f.__name__,count()-n,count())
 with open('tmp/projection.json','w') as fp:
  json.dump([[verts[i] for i in f] for f in faces if any(verts[i][2]>0 for i in f)],fp)

def turned(x,y,n,profile,k):
 r,z,v=profile[0]
 a=ring(x,y,z,r,n)
 holes.append(a)
 for r,z,t in profile[1:]:
  b=ring(x,y,z,r,n)
  stitch(a,b,k,v,t)
  a=b;v=t
 return a
def tubs():
 for s in [1,-1]:
  x,y=s*1.7,s*5.5
  seat=turned(x,y,16,[(.254,0,0),(.323,.274,.666),(.35,.296,.71),(.346,.331,.76),(.334,.34,.786),(.302,.334,.83),(.284,.226,1)],'bucket')
  cuts=[]
  for j,k in enumerate([0,1,2,0,1]):
   angle=j*pi*2/5+.23+(s-1)*pi/2
   h=[.414,.391,.397,.388,.42][j]
   n=9
   def ellipse(z,r,offset):
    cs=cos(angle);sn=sin(angle)
    return [(x+(offset+r*1.12*cos(i*2*pi/n))*cs-r*sin(i*2*pi/n)*sn,y+(offset+r*1.12*cos(i*2*pi/n))*sn+r*sin(i*2*pi/n)*cs,z+(0 if z==.226 else -.012*cos(i*2*pi/n))) for i in range(n)]
   a=ellipse(.226,.085,.17)
   b=ellipse(h-.026,.094,.181)
   c=ellipse(h,.077,.181)
   cuts.append(a)
   stitch(a,b,'rolled'+str(k),0,.815)
   stitch(b,c,'rolled'+str(k),.815,1)
   planar(c,'roll'+str(k))
  surface(seat,cuts,'cap',lambda a,b:((a-x)*1.7+.5,(b-y)*1.7+.5))
def bloom(x,y,z,k,direction,tilt=.67,R=.107):
 # five scooped lobes and turned-up pollen centre
 da=Vector((cos(direction),sin(direction),0))
 sideways=Vector((-da.y,da.x,0))
 up=Vector((0,0,1));normal=up*cos(tilt)+da*sin(tilt)
 vertical=up*sin(tilt)-da*cos(tilt)
 o=Vector((x,y,z))
 def pos(t,r,d):
  return o+(cos(t)*vertical+sin(t)*sideways)*R*r+normal*d*R
 def tex(t,r):
  return (.5+.493*r*sin(t),.5+.493*r*cos(t))
 small=R<.08
 n=10 if small else 15
 key='flower'+str(k)
 def outer(i):
  t=2*pi*i/n
  r=1 if i%(n//5) else .68
  return pos(t,r,.21 if r==1 else .09),tex(t,r)
 top=o+normal*.247*R
 for i in range(n):
  p,u=outer(i);q,v=outer((i+1)%n)
  a,b=i*pi*2/n,(i+1)*pi*2/n
  if small:
   face([p,q,top],key,[u,v,(.5,.5)],True)
  else:
   m,l=pos(a,.276,.118),pos(b,.276,.118)
   face([p,q,l,m],key,[u,v,tex(b,.24),tex(a,.24)],True)
   face([m,l,top],key,[tex(a,.24),tex(b,.24),(.5,.5)],True)
 # Sew the blossom underside to the stalk
 foot=o+Vector((0,0,-.58*R))-da*.19*R
 b=ring(foot.x,foot.y,foot.z,.012,4)
 # reverse the clockwise contour, start on the nearest spoke
 q=round((direction/(2*pi))*n)
 for i in range(n):
  j=int(i*4/n+.5);jj=int((i+1)*4/n+.5)
  p,u=outer((q-i)%n);r,v=outer((q-i-1)%n)
  if j==jj:face([b[j%4],r,p],key,[(.54,.29),v,u])
  else:face([b[j%4],b[jj%4],r,p],key,[(.52,.29),(.59,.28),v,u])
 return b
def leaf(x,y,a,r,z,k):
 c=cos(a);s=sin(a)
 def p(dist,t,h):return (x+dist*c-t*s,y+dist*s+t*c,h)
 # Triangular root on the soil, opening into a thick folded blade
 k1=p(.055,-.012,.218)
 k2=p(.076,0,.218)
 k3=p(.055,.012,.218)
 b=p(r*.68,-r*.252,z-.027)
 c0=p(r*.62,0,z+.013)
 d=p(r*.68,r*.252,z-.027)
 e=p(r,.009,z-.041)
 g=p(r*.70,0,z-.052)
 face([k1,c0,k3],k,[(.42,.04),(.5,.62),(.58,.04)])
 for i,j,a in [(b,0,k1),(d,1,k3)]:
  face([a,i,c0],k,[(.4+.2*j,0),(j,.61),(.5,.62)],j==1)
  face([c0,i,e],k,[(.5,.62),(j,.61),(.5,1)],j==1)
  face([a,k2,g,i],'shade',[(.32+.36*j,.03),(.5,.05),(.5,.61),(j,.56)],j==1)
  face([g,e,i],'shade',[(.5,.61),(.5,1),(j,.56)],j==1)
 return [k1,k2,k3]
def garden():
 for s in [-1,1]:
  for j,xx in enumerate([1.3,1.75,2.15]):
   x,y=s*xx,-s*5.7
   a=turned(x,y,10,[(.102,0,0),(.115,.022,.085),(.145,.18,.535),(.169,.197,.576),(.167,.242,.725),(.139,.25,.807),(.132,.218,1)],'clay')
   phase=sin(j*4)*.07
   tips=[]
   for i in range(8):
    tips.append(leaf(x,y,phase+i*pi/4,.209-.025*(i%2),.387+.028*(i%2)+.012*cos(i*3+j),'leaf' if not i%2 else 'leaf2'))
   # one main flower, with two smaller blooms on the shoulders
   cuts=[]
   for m in [0,-1,1]:
    d=s*pi*.5+.33*sin(j+s) if not m else pi*(m-1)*.5+.398*m*s+sin(j*4)*.07
    reach=.138+.005*sin(j*9+m) if m else .018
    ox=x+reach*cos(d);oy=y+reach*sin(d)
    z=.482+.014*sin(j*5+m) if m else .55+.016*cos(j*3+s)
    b=bloom(ox,oy,z,j,d+(.28*m*s if m else .21*sin(j*4+s)),.63+.08*cos(j*5+m),.065 if m else .1)
    base=ring(x+.032*m,y+.016*s*abs(m),.218,.009 if m else .011,4)
    cuts.append(base)
    stitch(base,b,'green',.12,.49)
   surface(a,cuts+tips,'soil',lambda u,v:((u-x)*3+.5,(v-y)*3+.5))
