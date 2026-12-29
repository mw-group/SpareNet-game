"""Parametric high master, near and distance cages. Local coordinates are millimetres."""
from collections import defaultdict
from mathutils.geometry import delaunay_2d_cdt
comb=[(-279,79),(-268,78.93),(-170,75.50),(-155,75),(-154,85),(-158,92),(-167,99),(-185,102),(-258,103),(-274,99),(-279,94)]
# Coordinates in the artist's frame, millimetres right, forward, up
import numpy as np, math
from math import sin,cos,pi,sqrt
from mathutils import geometry,Vector
from dataclasses import dataclass
@dataclass
class Part:
 name:str
 bone:int=38
 def __post_init__(self):
  self.v=[];self.f=[];self.uv=[];self.keys=[];parts.append(self)
 def row(self,v):
  i=len(self.v);self.v.extend(v);return list(range(i,len(self.v)))
 def face(self,f,u,key):
  self.f.append(list(f));self.uv.append(np.array(u,dtype=float));self.keys.append(key)
 def link(self,a,b,u,v,key,skip=()):
  for i in range(len(a)):
   if i in skip:continue
   j=(i+1)%len(a);k=i+1 if len(u)>len(a) else j
   self.face([a[i],a[j],b[j],b[i]],[u[i],u[k],v[k],v[i]],key)
 @property
 def tris(self):return sum(len(f)-2 for f in self.f)
def offset(line,d):
 p=np.array(line,float)
 e=np.roll(p,-1,0)-p
 n=np.stack([-e[:,1],e[:,0]],1)/np.linalg.norm(e,axis=1)[:,None]
 b=np.roll(n,1,0)
 return p+d*(n+b)/np.maximum(.7,1+(n*b).sum(1))[:,None]
# CCW in (forward, height). Front, throat, comb and shelf share one topology.
outer=[(-293,-49),(-253,-47),(-156,-41),(-110,-45),(-61,-62),(-37,-68),(-19,-67),(-4,-62),(-3,-53),(-5,-41),(0,-20),(8,5),(14,21),(20,33),(30,39),(64,39),(71,35),(150,35),(171,39),(216,42),(287,42),(358,45),(386,49),(402,57),(407,65),(407,71),(401,77),(353,77),(274,77),(205,77),(145,77),(65,77),(1,77),(-18,75),(-34,69),(-54,65),(-85,67),(-127,74),(-270,79),(-293,78)]
hole=[(-235,28),(-222,35),(-141,40),(-87,45),(-58,46),(-43,42),(-33,31),(-31,18),(-36,1),(-42,-22),(-52,-34),(-69,-35),(-96,-29),(-178,-5),(-223,9),(-235,17)]
def lengths(pro):
 a=np.array(pro);return np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
charts={}
def chart(key,d=6,**kw):
 if key not in charts or L==1:charts[key]=dict(d=d,**kw)
 return key
def rndrect(x,y,w,h,r,n,sl=0,sh=0):
 a=[]
 for i,(s,t) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
  for b in np.linspace(i*pi/2,(i+1)*pi/2,n+1):
   u=(w-r)*s+r*cos(b);v=(h-r)*t+r*sin(b)
   a.append((x+u+sl*v,y+v+sh*u))
 return np.array(a)
def curve(points,r,steps,ref=None):
 if not steps:return np.array(points)
 a=np.array(points,dtype=float);out=[]
 for i,p in enumerate(a):
  u=a[i-1]-p;v=a[(i+1)%len(a)]-p
  l=np.linalg.norm(u);h=np.linalg.norm(v)
  if ref is not None: a0=ref[i-1]-ref[i];a1=ref[(i+1)%len(a)]-ref[i]
  else:a0=u;a1=v
  if np.dot(a0,a1)/np.linalg.norm(a0)/np.linalg.norm(a1)<-.985:out.append(p);continue
  u*=min(.38,r/l);v*=min(.38,r/h)
  for k in np.linspace(0,1,steps+1):out.append(p+u*(1-k)**2+v*k*k)
 return np.array(out)
def fillet(points,r,steps,rad):
 return (curve(points,r,steps),curve(offset(points,rad),r*.8,steps,np.array(points)))
def slab(nm,lines,width,rad,b=38):
 ob=Part(nm,b)
 main=nm=='chassis';leath=nm=='saddle'
 density={'chassis':4.85,'butt':3.2,'saddle':4.3,'bow':4,'trigger':4.8}[nm]
 # Roll the stock boundary into the return walls. Separate arc unwrap for each return.
 caps=[[],[]]
 for m,line in enumerate(lines):
  if isinstance(line,tuple):line,base=line
  else:base=offset(line,rad)
  line=np.array(line,float)
  a=lengths(list(line)+[line[0]])
  w=np.array([width(y,z) for y,z in line])

  divisions=([6,3,1] if main else [5,2,1])[L]
  klist=[0]
  while a[-1]-a[klist[-1]]>670:klist.append(np.searchsorted(a,a[klist[-1]]+590))
  klist.append(len(line))
  for j,s in enumerate([-1,1]):
   key=chart(nm+'.side'+str(j),density,kind=nm,side=j)
   for k in range(divisions+1):
    angle=pi*.5*k/divisions
    x=s*(w-rad*(1-sin(angle)))
    p=line+(base-line)*(1-cos(angle))
    if leath:
     p=p.copy();p[p[:,1]<82,1]-=.85
    ring=ob.row(np.column_stack([x,p]))
    # Rounded edge stays with the side chart, so none of the edge wear is mirrored.
    u=line+(base-line)*(1-cos(angle))
    if k:ob.link(last,ring,prev,u,key)
    else:
     if j==0: left=ring
     else:
      for piece,(a0,a1) in enumerate(zip(klist,klist[1:])):
       seam=chart(nm+'.return%d-%d'%(m,piece),[3.75,4.1][m] if main else density,kind=nm,wall=True,a=a[a0:a1+1]-a[a0],yz=np.vstack([line,line[0]])[a0:a1+1])
       for i in range(a0,a1):
        h=(i+1)%len(line);u0,u1=a[i:i+2]-a[a0];v0,v1=w[i]-rad,w[h]-rad
        ob.face([left[i],left[h],ring[h],ring[i]],[(u0,-v0),(u1,-v1),(u1,v1),(u0,v0)],seam)
    last=ring;prev=u
   caps[j].append((ring,u))
 for j,s in enumerate([-1,1]):
  key=nm+'.side'+str(j)
  # Recessed ribs, grip scales and countersunk hardware cut into the side skin.
  if main:
   def inlay(loop,profil):
    for k,(d,z) in enumerate(profil):
     a=offset(loop,d)
     row=ob.row([(s*(width(y,h)+z),y,h) for y,h in a])
     if k:ob.link(last,row,uv,a,key)
     else:caps[j].append((row,a))
     last=row;uv=a
    ob.face(row,a,key)
   for f in range(6):
    inlay(rndrect(199+f*30.5,67.75,11.3,3.7,3,[6,2,1][L]),[(0,0),(1.35,-1.5),(1.8 if L<2 else .85,-4.6)][::2 if L==2 else 1])
   for loop in [rndrect(278,55.3,86,5.35,4,[6,3,1][L],sh=.024),rndrect(-15.8,-16,10.6,29,8,[8,3,1][L],sl=.236),rndrect(44,60,21.5,7.7,7,[6,3,1][L])]:
    inlay(loop,[(0,0),(1,-1.6),(2,1.25),(3.2 if L<2 else 1.5,1.65)][::3 if L==2 else 1])
   if L==0:
    for y,z,r in sockets:
     inlay([(y+cos(t)*r,z+sin(t)*r) for t in np.arange(48)*pi/24],[(0,0),(.6,-.75),(1,-1.2),(1.5,-.15),(2,0)])
  points=[];indices=[];bounds=[]
  for row,a in caps[j]:
   bounds.append(list(range(len(points),len(points)+len(row))))
   points.extend(a);indices.extend(row)
  if main and L<2:
   # Flow lines across the palm swell, comb and long tapered planes.
   for y in range(-280,401,[5,17][L]):
    for z in range(-60,76,[5,13][L]):
     if z>40 and y>180:continue
     if min(np.linalg.norm(np.array(points[:len(indices)])-[y,z],axis=1))>4:points.append((y,z))
  if main:bounds[1].reverse()
  vs,_,fs,orig,_,inner=delaunay_2d_cdt([Vector(p) for p in points],[],bounds,1,1e-5)
  ids={}
  for i,q in enumerate(vs):
   assert orig[i],(nm,q)
   h=orig[i][0]
   if h<len(indices):ids[i]=indices[h]
  for f,inside in zip(fs,inner):
   if inside!=[0]:continue
   for i in f:
    if i not in ids:
     y,z=vs[i];ids[i]=ob.row([(s*width(y,z),y,z)])[0]
   ob.face([ids[i] for i in f],[vs[i] for i in f],key)
 return ob
sockets=[(381,63,6),(168,59,7),(12,64,7),(-253,50,6),(-218,-16,7),(-120,58,5),(81,62,4),(135,62,4)]
def width(y,z):
 a=np.interp(y,[-293,-190,-79,-32,25,90,210,340,407],[21,19,15,16,16,21,23.8,23,20])
 return a+1.65*math.exp(-((z+22)/29)**2-((y+12)/24)**2)+.7*math.exp(-((z-52)/16)**2)
def stock():
 line=fillet(outer,8,[4,2,0][L],5.1);cut=fillet(hole,9,[5,2,0][L],5.1)
 slab('chassis',[line,cut],width,5.1)
 pad=[(-323,-48),(-312,-51),(-293,-50),(-293,79),(-304,81),(-321,81),(-325,76),(-320,29),(-321,-21),(-325,-43)]
 slab('butt',[fillet(pad,5,[3,1,0][L],4)],lambda y,z:21.45,4)
 slab('saddle',[fillet(comb,7,[4,2,0][L],5.2)],lambda y,z:22.5+1.2*sin((z-75)*.15),5.2)
 guard=[(6,6),(50,6),(61,9),(69,22),(69,37),(63,38),(63,24),(57,15),(50,12),(8,12)]
 trig=[(32,39),(36,32),(35,24),(31,18),(35,18),(41,24),(43,33),(41,39)]
 for nm,points,w,b in [('bow',guard,7,38),('trigger',trig,4.2,42)]:
  slab(nm,[fillet(points,3,[4,1,0][L],1.45)],lambda y,z:w,1.45,b)

def circle(n):return np.arange(n)*2*pi/n
def strip(a,b,n):return np.column_stack([np.full(n+1,a),np.linspace(0,b,n+1)])
def roundpts(n,a,r,z=93,axis='y',power=1):
 t=circle(n)
 f=lambda v:r*np.sign(v)*abs(v)**power
 x,h=f(np.sin(t)),f(-np.cos(t));A=np.full(n,a)
 return np.column_stack({'y':[x,A,z+h],'z':[x,87-h,150+A],'x':[A,87+x,150+h]}[axis])
def disk(row,ob,key,rad,d,kind):
 uv=roundpts(len(row),0,rad,0)[:,[0,2]]
 ob.face(row,uv,chart(key,d,kind=kind))
def profile(pro,ids):
 arc=lengths(pro)
 for i in ids:
  a,r=pro[i]
  if L==0 and 0<i<len(pro)-1:
   p=np.array(pro[i]);e=np.array(pro[i-1])-p;f=np.array(pro[i+1])-p
   l=np.linalg.norm(e);h=np.linalg.norm(f)
   if np.dot(e,f)/(l*h)>-.995:
    b=min(.58,l*.4,h*.4)
    for t in [0,.33,.67,1]:
     A,R=p+(1-t)**2*b*e/l+t*t*b*f/h
     yield A,R,arc[i]+(2*t-1)*b
    continue
  yield a,r,arc[i]
def revolve(ob,pro,ids,n,d,w,kind,z=93,axis='y',func=None,join=None):
 key=chart(kind,d,kind=kind,pro=pro,w=w)
 for k,(a,r,u) in enumerate(profile(pro,range(len(pro)) if L!=2 else ids)):
  pts=roundpts(n,a,r,z,axis)
  if func:pts=func(pts,a,r)
  row=join if not k and join else ob.row(pts)
  uv=strip(u,w,n)
  if k:ob.link(last,row,prev,uv,key)
  else:first=row
  last=row;prev=uv
 return first,last
ocular=[(-121,19),(-124,19.5),(-126,21),(-126,24.5),(-124.5,26),(-117,26),(-115.5,25),(-115.5,24),(-113,24),(-112.5,25.5),(-109.5,25.5),(-109,24),(-107,24),(-106,26),(-80,26),(-78.5,24.6),(-78.5,23),(-76,23),(-75.5,24.7),(-69,24.7),(-67,26),(-47,26),(-45,24),(-40,24),(-18,16.5),(-14,16),(4,16),(6,20),(8,21),(27,21),(29,20),(31,16),(44,16)]
bell=[(44,16),(64,16),(70,20),(104,20),(109,16),(136,16),(139,20),(141,21),(160,21),(162,20),(164,16),(181,16),(188,17),(232,31),(238,32.5),(271,32.5),(272,31.7),(277,31.7),(278,32.5),(281,32.5),(283,33.8),(300,33.8),(303,32),(303,27.5),(301,26.5),(293,26.5)]
turret=[(17,12.8),(21,15),(23,15),(24,13.5),(28,13.5),(28,16),(30,17),(40.5,17),(42,15.5),(42,13.4),(44.5,12),(44.5,9.5),(43.5,8.7)]
def optics():
 ob=Part('optic');n=[168,84,24][L]
 def rings(pts,a,r):
  x,y,h=pts.T;h-=150
  if 68<=a<=106:
   blend=min(1,(a-68)/2,(106-a)/2)
   f=lambda x:x*(1-blend)+blend*np.sign(x)*r*abs(x/r)**.74
   x=f(x);h=f(h)
  if -106<=a<=-80 and L<2:
   # longitudinal scallops with eased ends
   mod=np.cos(circle(n)*14)
   dr=(.95 if L==0 else .8)*np.minimum(1,.62+.62*mod)
   x=x*(1-dr/r);h=h*(1-dr/r)
  return np.column_stack([x,y,150+h])
 back,join=revolve(ob,ocular,[0,2,4,8,13,14,17,20,22,23,25,26,28,29,31,32],n,7.55,158,'ocular',150,func=rings)
 _,front=revolve(ob,bell,[0,2,3,4,5,7,8,10,11,14,19,20,21,23,25],n,5.1,168,'bell',150,func=rings,join=join)
 for rim,nm,a,r,s in [(back,'lens',-121,19,-1),(front,'objective',293,26.5,1)]:
  glass=Part(nm);key=chart(nm,14 if s<0 else 5,kind=nm)
  edge=glass.row([ob.v[i] for i in rim]);uv=roundpts(n,0,r,0)[:,[0,2]]
  for k in np.linspace(1,0,[14,5,2][L]+1)[1:-1]:
   row=glass.row(roundpts(n,a+s*1.65*(1-k*k),r*k,150))
   glass.link(edge,row,uv,roundpts(n,0,r*k,0)[:,[0,2]],key)
   edge=row;uv=roundpts(n,0,r*k,0)[:,[0,2]]
  c=glass.row([(0,a+s*1.65,150)])[0]
  for i in range(n):glass.face([edge[i-1],edge[i],c],[uv[i-1],uv[i],(0,0)],key)
 for ax,nm in [('x','windage'),('z','elevation')]:
  d=Part(nm);N=[200,60,16][L]
  def seat(pts,a,r):
   if a==17:
    v=abs(pts[:,2]-150 if ax=='x' else pts[:,0])
    pts[:,0 if ax=='x' else 2]=20*(1-(v/20)**(2/.74))**(.74/2)-.2+(0 if ax=='x' else 150)
   if 29.9<a<40.6 and L<2:
    dr=(1+np.cos(circle(N)*20))*.62
    if ax=='x':pts[:,1:]=[87,150]+(pts[:,1:]-[87,150])*(1-dr/r)[:,None]
    else:pts[:,:2]=[0,87]+(pts[:,:2]-[0,87])*(1-dr/r)[:,None]
   return pts
  _,row=revolve(d,turret,[0,4,6,7,10,12],N,6.65,103,nm,axis=ax,func=seat)
  disk(row,d,nm+'-top',8.7,8,nm+'-top')
 for pos in [17.5,150.5]:
  nm='saddle-'+str(int(pos));ob=Part(nm)
  key=chart(nm,6.3,kind='foot')
  seq=[(109,15,14.7),(110,16.5,15.5),(119,16.5,15.5),(120.5,14.5,15),(122.5,11,11),(124,11,11),(125.5,12,11),(130,12,11)]
  for j,i in enumerate(range(8) if L<2 else [0,2,4,7]):
   z,w,h=seq[i];a=rndrect(0,0,w,h,3.4,[6,2,1][L])
   pts=[(x,pos+y,150-sqrt(21**2-x*x)+.3 if i==7 else z-max(0,abs(x)-9)*.65*(i==0)) for x,y in a]
   row=ob.row(pts)
   u=np.column_stack([lengths(list(a)+[a[0]])*120/lengths(list(a)+[a[0]])[-1],np.full(len(a)+1,z)])
   skip=[]
   if i==2 and L<2:
    for side,idx in [(-1,len(row)//2-1),(1,len(row)-1)]:
     skip.append(idx)
     face=[last[idx],last[(idx+1)%len(row)],row[(idx+1)%len(row)],row[idx]]
     coords=[prev[idx],prev[idx+1],u[idx+1],u[idx]]
     cen=np.mean(coords,axis=0)
     # The shoe and the recess share vertices all around the seat.
     n=32 if L==1 else 96;t=circle(n)
     for k,(xx,rr) in enumerate([(16.5,4.28),(15.85,3.94),(16.7,3.57),(19.4,3.31),(19.9,2.79),(19.9,1.84),(18.25,1.54)]):
      surface=ob.row([(side*xx,pos+side*rr*cos(a),114.5+rr*sin(a)) for a in t])
      coord=cen+rr*np.stack((np.cos(t),np.sin(t)),1)
      if k:ob.link(pp,surface,tu,coord,key)
      else:
       ids=face+surface;uv=coords+list(coord)
       for tri in geometry.tessellate_polygon([[Vector(v) for v in coords],[Vector(v) for v in coord]]):
        ob.face([ids[h] for h in tri],[uv[h] for h in tri],key)
      pp=surface;tu=coord
     ob.face(surface,coord,key)
   if j:ob.link(last,row,prev,u,key,skip)
   last=row;prev=u
def receiver():
 ob=Part('action');n=[144,40,16][L]
 key=chart('action',6.15,kind='action')
 inside=chart('inside',2.4,kind='inside')
 # Edges of the ejection cut meet the bored channel. No cover across the opening.
 seq=[(-5,17),(-3,19),(4,19),(6,18.2),(9,19),(34,19),(36,19),(122,19),(124,19),(175,19),(179,17),(185,17),(188,18.6),(199,18.6),(202,17),(207,17)]
 p=round(n*.2);q=round(n*.45)
 def rim(a,r):
  pts=roundpts(n,a,r)
  # Give the receiver a shallow radius where it beds into the stock.
  pts[:,2]=np.minimum(109,np.maximum(pts[:,2],77+.013*pts[:,0]**2))
  return ob.row(pts)
 for k,i in enumerate(range(len(seq)) if L<2 else [0,1,6,7,9,10,12,15]):
  a,r=seq[i];row=rim(a,r)
  u=strip(a,117,n)
  if k:ob.link(prev,row,pu,u,key,range(p,q) if i==7 else ())
  else:first=row
  if i==7:edges=(prev,row)
  prev=row;pu=u
 last=row
 inner=[]
 for k,a in enumerate([-5,36,122,207]):
  row=ob.row(roundpts(n,a,13.95))
  u=strip(a,88,n)
  if k:ob.link(inner[-1],row,lastuv,u,inside,range(p,q) if k==2 else ())
  inner.append(row);lastuv=u
 for i,(row,back) in enumerate(zip([first,last],[inner[0],inner[-1]])):
  uv=lambda ids:np.array([ob.v[j] for j in ids])[:,[0,2]]-[0,93]
  ob.link(row,back,uv(row),uv(back),chart('action.end'+str(i),6 if not i else 3,kind='cap'))
 # Four individual milled returns
 for k,(out,ins) in enumerate(zip(edges,inner[1:3])):
  t=np.linspace(0,29,q-p+1)
  for j in range(p,q):
   s=j-p
   ob.face([out[j],out[j+1],ins[j+1],ins[j]],[(t[s],0),(t[s+1],0),(t[s+1],5),(t[s],5)],chart('jamb'+str(k),4,kind='inside'))
 for k,j in enumerate((p,q)):
  ob.face([edges[0][j],edges[1][j],inner[2][j],inner[1][j]],[(36,0),(122,0),(122,5),(36,5)],chart('sill'+str(k),5,kind='inside'))
 # Bolt head and tail piece, with an inset striker end.
 sh=Part('bolt',39)
 shaft=[(-47,5.5),(-49,6.75),(-49,10),(-47.5,11.8),(-44,11.8),(-42,13.4),(-38,13.4),(-36,12),(-33,12),(-31,14),(-27,14),(-25,14.25),(-8,14.25),(-6,13),(-4,12.45),(110,12.45),(112,11.5),(116.5,11.5),(118,10)]
 n=[144,44,16][L]
 back,front=revolve(sh,shaft,[0,2,5,8,10,12,14,15,18],n,6.5,87,'bolt')
 disk(back,sh,'striker',5.5,10,'striker');disk(front,sh,'face',10,3.5,'cap')
def barrel():
 ob=Part('barrel')
 pro=[(207,16),(216,16),(221,14.25),(425,14.25),(429,14.9),(435,14.9),(438,13.85),(444,13.85),(448,13.85),(453,13.85),(461,13.85),(762,13.38),(770,13.38),(775,13.38),(780,13.38),(795,13.38),(798,15),(806,15),(808,14.5),(814,14.5)]
 n=[240,96,48][L]
 def flutes(pts,y,r):
  d=np.interp(y,[444,448,453,461,762,770,775,780],[0,.8,1.8,2.35,2.35,1.8,.8,0],left=0,right=0)
  a=np.cos(8*circle(n)+pi)
  depth=d*np.clip((a+.34)*.82,0,1)**.76
  pts[:,[0,2]]=[0,93]+(pts[:,[0,2]]-[0,93])*(1-depth/r)[:,None]
  return pts
 revolve(ob,pro,[0,2,3,6,7,10,11,14,16,19],n,3.5,88,'barrel',func=flutes)
 ob=Part('compensator');n=[112,32,16][L]
 # Angled through-ports with separately unwrapped inside walls and a recessed crown.
 key=chart('brake',4.3,kind='brake')
 p=n//8;q=3*p
 for i,(y,r) in enumerate([(814,14.5),(817,18),(821,20),(832,20),(849,20),(856,20),(873,20),(880,20),(897,20),(905,20),(908,17)]):
  pts=roundpts(n,y,r,93,power=1 if i==0 else .76)
  if 832<=y<=897:pts[:,1]+=(pts[:,2]-93)*.22
  row=ob.row(pts);uv=strip(y,129,n)
  if i:
   win=i in [4,6,8]
   ob.link(prev,row,pu,uv,key,list(range(p,q))+list(range(n-q,n-p)) if win else ())
   if win:
    cut=chart('brake.'+str(i),3.35,kind='inside')
    for k,(edge,sgn) in enumerate([(prev,-1),(row,1)]):
     for j in range(p,q):
      face=[edge[j],edge[j+1],edge[-j-1],edge[-j]]
      ob.face(face,[(ob.v[t][0],sgn*(25+ob.v[t][2]-93)) for t in face],cut)
    for k,j in enumerate([p,q]):
     face=[prev[j],prev[-j],row[-j],row[j]]
     ob.face(face,[(ob.v[t][0],ob.v[t][1]) for t in face],chart('brake.%d.%d'%(i,j==q),3.35,kind='inside'))
  prev=row;pu=uv
 crown=chart('crown',5,kind='crown')
 prevUV=np.array([ob.v[i] for i in row])[:,[0,2]]-[0,93]
 for y,r,ru in [(908,8.5,8.5),(906,6.6,6.6),(900,6.6,4.5)]:
  a=ob.row(roundpts(n,y,r))
  u=roundpts(n,0,ru,0)[:,[0,2]]
  ob.link(row,a,prevUV,u,crown);row=a;prevUV=u
 ob.face(a,u,crown)
def handle():
 ob=Part('crank',39)
 n=[160,44,16][L]
 profiles=[(10,-16,96,9),(17,-16,96,9),(20,-16,96,8.9),(22,-16,95.5,8.3),(26,-17,93,7),(31,-19,86,5.8),(34,-20,81,5.8),(40,-22,70,5.6),(41,-22,68,6.7),(42,-23,66,6.7),(43,-23,64,6),(45,-24,61,7),(46,-24,59,10),(48,-25,56,13),(50,-25,53,14),(55,-26,46,15.5),(59,-27,40,14.2),(62,-28,36,10),(64,-28,34,7),(63,-28,35,5)]
 arc=lengths(profiles)
 key=chart('crank',6.75,kind='crank',arc=arc,w=94)
 for k,i in enumerate(range(len(profiles)) if L<2 else [0,2,4,5,7,9,11,13,15,17,18,19]):
  x,y,z,r=profiles[i];th=0 if i<2 else [.1,.31,.79][i-2] if i<=4 else 1.04
  t=circle(n)
  R=r-(.63*(1+np.cos(t*11)) if L<2 and 14<=i<=16 else 0)
  row=ob.row(np.column_stack([x+sin(th)*R*np.cos(t),y+np.sin(t)*R,z+cos(th)*R*np.cos(t)]))
  u=strip(arc[i],94,n)
  if k:ob.link(prev,row,pu,u,key)
  prev=row;pu=u
 disk(row,ob,'tip',5,8,'tip')
def magazine():
 ob=Part('magazine',40)
 # Drawn steel with pressed ribs flowing into a rolled foot.
 cut=[-35,-32,-30,-28,-24,-22,-19,-15,-13,-10,-6,-4,-1,3,5,8,12,14,17,21,23,26,30,32,34]
 if L==2:cut=[-35,-31,-26,-21,-17,-12,-8,-3,1,6,10,15,19,24,28,34]
 profile=[(10,-41),(13,-40),(15,-37)]+[(15,y) for y in cut]+[(15,36),(13,38.8),(10,40)]
 pts=np.array(profile+[(-x,y) for x,y in reversed(profile)])
 if L==0:
  pts=np.concatenate([np.linspace(p,q,4,endpoint=False) for p,q in zip(pts,np.roll(pts,-1,axis=0))])
 distances=lengths(list(pts)+[pts[0]])
 key=chart('magazine',5.85,kind='magazine',dist=distances,pts=pts)
 seq=[(-57,.97),(-55,1.06),(-50,1.06),(-48,1),(-46.5,.99),(-44,1),(-40,1),(-36,1),(-33,1),(-31,1),(9,1),(12,1),(15,1),(18,1),(20,1.02),(23,1.02),(25,1),(32,1),(36,.955)]
 for k,i in enumerate(range(len(seq)) if L<2 else [0,1,2,3,7,9,10,12,14,16,18]):
  z,w=seq[i];a=pts*w
  for j,(x,y) in enumerate(pts):
   if abs(x)<15:continue
   side=min(abs(y-t) for t in range(-26,29,9))
   a[j,0]-=np.sign(x)*2.2*np.clip((3.8-side)*.55,0,1)*np.interp(z,[-36,-33,-31,9,12,15],[0,.5,1,1,.6,0],left=0,right=0)
  row=ob.row([(x,113+y+(-z-5)*.054,z) for x,y in a])
  uv=np.column_stack([distances,distances*0+z])
  if k:ob.link(prev,row,pu,uv,key)
  else:bottom=row
  prev=row;pu=uv
 for nm,ring in [('floor',bottom),('feed',row)]:
  # Fan to a center point to preserve collinear perimeter samples.
  c=ob.row([np.mean([ob.v[i] for i in ring],axis=0)])[0]
  for j in range(len(ring)):
   ob.face([ring[j-1],ring[j],c],[pts[j-1],pts[j],(0,0)],chart(nm,5.8,kind=nm))
def case():
 ob=Part('case',45);n=[64,20][L]
 a,b=revolve(ob,[(119,6),(121,6),(122,5),(124,5),(125,6),(161,5.6),(166,4.15),(174,4.15),(174,3),(167,3)],[],n,3.4,37,'case')
 disk(a,ob,'primer',6,4,'primer');disk(b,ob,'casein',3,3,'inside')
def build(level):
 global L,parts
 L=level;parts=[]
 stock();optics();receiver();barrel();handle();magazine()
 if L!=2:case()
 print('triangles',sum(p.tris for p in parts),{p.name:p.tris for p in parts})
 return parts
