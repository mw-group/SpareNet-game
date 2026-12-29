"""Surface definitions in the grip frame. Axes are right, downrange and up."""
import math, numpy as np
from math import pi,sin,cos,sqrt,hypot,atan2,radians
from collections import Counter,defaultdict
from itertools import pairwise
DENS={}
PARTS={}
def res(a,b,c):return (a,b,c)[level]
def arc(n):return res(1,n,2*n+1)
def loop(p):return zip(p,p[1:]+p[:1])
def lens(p,closed=False):
 a=np.array(p+[p[0]] if closed else p)
 return np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
def circle(r,n,offset=(0,0),shift=0):
 return [(offset[0]+r*cos(2*pi*i/n+shift),offset[1]+r*sin(2*pi*i/n+shift)) for i in range(n)]
def rect(a,b,r,n=2,x=0,y=0):
 R=[r]*4 if type(r) in (int,float) else r
 return [(x+u*(a-r)+r*cos(pi/2*(i+k/n)),y+v*(b-r)+r*sin(pi/2*(i+k/n))) for i,((u,v),r) in enumerate(zip([(1,1),(-1,1),(-1,-1),(1,-1)],R)) for k in range(n+1)]
def rnd(poly,r,n):
 out=[]
 for i,p in enumerate(poly):
  a,b=poly[i-1],poly[(i+1)%len(poly)]
  l=r if type(r) in (float,int) else r[i]
  u=min(l/math.dist(p,a),.48);v=min(l/math.dist(p,b),.48)
  for j in range(n+1):
   t=j/n
   out.append(tuple(p[k]+(a[k]-p[k])*u*(1-t)**2+(b[k]-p[k])*v*t**2 for k in range(2)))
 return out
def along(axis,d,x,y):
 return ((d,x,y),(x,d,y),(x,y,d))[axis]
def new(name,den=4.6,joint=38):
 global part
 part=name;PARTS[name]={'fs':[],'joint':joint,'den':den}
def face(pts,uv,chart='wrap',density=1):
 key=part+'_'+str(chart)
 DENS[key]=PARTS[part]['den']*density
 PARTS[part]['fs'].append((pts,list(uv),key))
def cap(p,axis,c,d=1):
 face(p,[(q[(axis+1)%3],q[(axis+2)%3]) for q in p],c,d)
def join(a,b,u,v,c='wrap',den=1,ts=None,closed=True,skip=()):
 if ts is None:ts=lens(a,closed)
 for i in range(len(a)-int(not closed)):
  if i in skip:continue
  k=(i+1)%len(a)
  face([a[i],b[i],b[k],a[k]],[(u,ts[i]),(v,ts[i]),(v,ts[i+1]),(u,ts[i+1])],c,den)
def loft(rings,axis=1,ends=True,cycle=False,us=None,ts=None,c='wrap',den=1):
 if us is None:us=lens([np.mean(r,0) for r in rings],cycle)
 if ts is None:ts=lens(rings[len(rings)//2],True)
 for i in range(len(rings)-1+cycle):
  join(rings[i],rings[(i+1)%len(rings)],us[i],us[i+1],c,den,ts)
 if ends:
  for i in [0,-1]:cap(rings[i],axis,c+str(i),.72)
def sweep(profiles,axis=1,*args,**kw):
 loft([[along(axis,d,*p) for p in poly] for d,poly in profiles],axis,*args,**kw)
def turn(name,points,offset,n,axis=1,density=4.7,joint=38,closed=False,flute=0):
 new(name,density,joint)
 def path(r):
  return [(x+offset[0],y+offset[1]) for i,(x,y) in enumerate(circle(r,n))] if not flute or r<flute else [(offset[0]+cos(i*2*pi/n)*(r-.52*(i%2)),offset[1]+sin(i*2*pi/n)*(r-.52*(i%2))) for i in range(n)]
 sweep([(d,path(r)) for d,r in points],axis,not closed,closed,lens(points,closed),np.linspace(0,2*pi*max(r for d,r in points),n+1))
def extr(name,poly,d0,d1,bevel=0,axis=0,density=4.6,joint=38):
 new(name,density,joint)
 bevel=min(bevel,.45*(d1-d0))
 def inset(b):
  p=[]
  for i,(a,c) in enumerate(loop(poly)):
   a=np.array(a);t=a-poly[i-1];s=np.array(c)-a
   s=s/np.linalg.norm(s);t=t/np.linalg.norm(t)
   norm=np.array([-(t[1]+s[1]),t[0]+s[0]])/max(1+t@s,.4)
   p.append(a+b*norm)
  return p
 if sum(a[0]*b[1]-b[0]*a[1] for a,b in loop(poly))<0:poly=poly[::-1]
 dp=[(d0,0),(d1,0)]
 if bevel and level:dp=[(d0+bevel*(1-cos(t)),bevel*(1-sin(t))) for t in np.linspace(0,pi/2,arc(1)+1)];dp+= [(d1-d+d0,k) for d,k in dp[::-1]]
 sweep([(d,inset(k)) for d,k in dp],axis,us=lens(dp),ts=lens(poly,True))
def build(l):
 global level
 level=l;DENS.clear();PARTS.clear()
 body();heat();furniture();controls();sights()
 from layout import remap
 remap(PARTS,DENS)
 return PARTS
def panel(f,box,slot,n,depth,bev,key,outer,inside=None):
 # A single perforated panel in the developed (unrolled) surface
 a,b,h,k=box;u,v,w,e,r=slot
 corners=[(b,k),(a,k),(a,h),(b,h)]
 def path(q):return rect(w+q,e+q,r+q,n,u,v)
 steps=[(0,bev),(bev,0),(depth,0)] if level else [(0,0),(depth,0)]
 if level==2:steps.insert(1,(bev*.293,bev*.293))
 def annulus(z,q,g):
  ed=path(q)
  for j,p in enumerate(corners):
   ix=j*(n+1)
   os=ed[ix:ix+n+1]
   for x,y in pairwise(os):g([p,x,y])
   g([p,corners[(j+1)%4],ed[(ix+n+1)%len(ed)],os[-1]])
 annulus(0,steps[0][1],outer)
 if inside:annulus(depth,0,inside)
 else:face([f(*p,depth) for p in path(0)],path(0),key+'base',.55)
 ts=lens(path(0),True);us=lens(steps)
 for j,(z,q) in enumerate(steps[:-1]):
  z1,q1=steps[j+1]
  join([f(*p,z) for p in path(q)],[f(*p,z1) for p in path(q1)],us[j],us[j+1],key,.7,ts)
def body():
 new('receiver',6.8)
 def crown(w,base,top):
  h=top-15
  rhs=[(w,94)]+[(w-15+15*cos(t),h+15*sin(t)) for t in np.linspace(0,pi/2,res(4,10,22))]
  rhs+=[(w-16,top),(w-17,top-.9)]
  out=rhs+[(-x,z) for x,z in rhs[::-1]]+[(-w,70),(-w,base+4),(-w+3,base),(w-3,base),(w,base+4),(w,70)]
  return out
 sections=[(-72,19,61,110),(-69,22,58,113),(-65,22,58,113)]
 sections+=[(-64,20.7,59,112),(-62,20.7,59,112),(-61,22,58,113)]
 sections+=[(-55,22,58,113),(153,22,58,113),(159,22,58,113)]
 sections+=[(161,20.8,59,112),(163,20.8,59,112),(164,22,58,113)]
 sections+=[(173,22,58,113),(176,20,60,111)]
 rings=[[(x,d,z) for x,z in crown(w,base,t)] for d,w,base,t in sections]
 T=lens(rings[1],True);T*=156/T[-1]
 for ((d,*_),a),((e,*_),b) in pairwise(list(zip(sections,rings))):
  if d!=-55:join(a,b,d,e,ts=T);continue
  cuts=[i for i,(p,q) in enumerate(loop(a)) if abs(p[2]-q[2])==24]
  join(a,b,d,e,ts=T,skip=cuts)
  for i in cuts:
   s=1 if a[i][0]>0 else -1
   f=lambda y,z,l:(s*(22-l),y,z)
   def outer(P):
    face([f(*q,0) for q in P],[(y,T[i]+(z-a[i][2])*(T[i+1]-T[i])/(a[(i+1)%len(a)][2]-a[i][2])) for y,z in P])
   panel(f,(d,e,70,94),(54,82,89,10.4,6) if s>0 else (42,82,63,7.4,7),res(3,7,15),8,1.25,'window'+str(s>0),outer)
 for i in [0,-1]:cap(rings[i],1,'end'+str(i))
 # backbone and sunken reciprocating parts
 extr('carrier',rect(48,9.55,5.9,arc(4),94,82),14.3,20,1.3,density=5.8,joint=39)
 extr('race',rect(62.3,6.85,6.45,arc(5),42,82),-19.7,-14.3,1,density=6.2)
 turn('handle',[(-46,7),(-45,8.3),(-42,8.3),(-40,7),(-33,7),(-31,8.5),(-29,8.5),(-27,5.6),(-21,5.6),(-19.85,5)] if level else [(-46,8),(-31,8),(-27,5.6),(-19.85,5)],(71,82),res(10,32,68),0,6.7,44,flute=7 if level else 0)
 # lower housing, integral trigger bow, and hollow magazine socket
 new('chassis',5.2)
 # path on each side. the ring around the guard continues into the mag well.
 out=[(161,57.8),(-51,57.8),(-51,49),(-42,42),(-25,38),(5,12),(16,9),(47,9),(58,5.4),(68,4),(158,4),(162,12),(163,42)]
 inn=[(60,42),(31,42),(21,41),(18,38),(17,34),(18,22),(22,17),(28,16),(43,16),(54,16),(59,17),(62,21),(63,37)]
 # transverse walls
 def shrink(P,d):
  Q=[]
  for j,(a,b) in enumerate(loop(P)):
   v=np.subtract(b,a)/math.dist(b,a);u=np.subtract(a,P[j-1])/math.dist(a,P[j-1])
   Q.append(np.array(a)+d*np.array([-(u[1]+v[1]),u[0]+v[0]])/max(.4,1+u@v))
  return Q
 def wall(p,c,om=-1):
  ts=lens(p,True)
  join([(-17.8,*q) for q in p],[(17.8,*q) for q in p],-17.8,17.8,c,.81,ts,skip=[om])
  for s in [-1,1]:
   join([(s*17.8,*q) for q in p],[(s*19,*q) for q in shrink(p,1.2 if om==9 else -1.2)],s*17.8,s*19.5,c,.81,ts)
 wall(out,'belly',9);wall(inn,'bow');out=shrink(out,1.2);inn=shrink(inn,-1.2)
 for s in [-1,1]:
  for i in range(len(out)):
   j=(i+1)%len(out);P=[out[i],out[j],inn[j],inn[i]]
   face([(s*19,*p) for p in P],P,'side'+str(s))
 f=lambda x,y,h:(x,y,4+h)
 def lip(P):face([f(*p,0) for p in P],P,'lip')
 panel(f,(-17.8,17.8,68,158),(0,113,16.4,42.4,5),arc(3),46,1.05,'mouth',lip)
 extr('trigger',rnd([(35,41.2),(45,41.7),(40,34),(40,30),(44,24),(49,22),(47,20),(40,22),(35,26),(34,32)],1.4,arc(3)),-4.8,4.8,.34,density=4,joint=42)
def heat():
 new('jacket',6.55)
 # folded stainless sheet, concentric arch with rolled corners
 R=13;U=23; L=math.pi*R/2; M=U+L;V=M+18; W=V+L; Z=W+U
 def arch(y,t,d):
  if t<=U:return (-22+d,y,71+t)
  if t<M:
   a=(t-U)/R;return (-9-(R-d)*cos(a),y,94+(R-d)*sin(a))
  if t<=V:return (-9+t-M,y,107-d)
  if t<W:
   a=(t-V)/R;return (9+(R-d)*sin(a),y,94+(R-d)*cos(a))
  return (22-d,y,94-t+W)
 thick=3.2
 rows=[0,*np.linspace(U,M,res(5,11,22)),*np.linspace(V,W,res(5,11,22)),Z]
 def strip(P,d=0):face([arch(*p,d) for p in P],P,'in' if d else 'out',.5 if d else 1)
 for i,(a,b) in enumerate(pairwise(rows)):
  special=i in (0,len(rows)-2) or (a==M and b==V)
  divs=[176.25,193]+[193+28*j for j in range(1,9)]+[435]
  for j,(y,z) in enumerate(pairwise(divs)):
   if special and j>0 and j<9:
    sz=6.4 if a==M else 6.8
    panel(arch,(y,z,a,b),((y+z)/2,(a+b)*.5,10.6,sz,sz-.3),res(2,5,12),thick,1,'vent'+str(round(a))+'_'+str(j),strip,lambda P:strip(P,thick))
   else:
    for h in (0,thick):strip([(y,a),(z,a),(z,b),(y,b)],h)
   if i==0 or i==len(rows)-2:
    u=0 if i==0 else Z
    face([arch(y,u,0),arch(z,u,0),arch(z,u,thick),arch(y,u,thick)],[(y,0),(z,0),(z,thick),(y,thick)],'flange'+str(u>0),.65)
  for d in (176.25,435):
   face([arch(d,a,0),arch(d,b,0),arch(d,b,thick),arch(d,a,thick)],[(a,0),(b,0),(b,thick),(a,thick)],'rim'+str(d))
 # continuous turned barrel and bore
 barrel=[(176.2,15.05),(196,15.05),(200,14.8),(435,14.8),(443,15.8),(448,15.8),(450,14.5),(475,14.5),(477,13.9),(560,13.9),(562,15.8),(569,15.8)]
 for y in (570,576,582):barrel.extend([(y,14.5),(y+2,14.5),(y+3,15.8),(y+5,15.8)])
 barrel.extend([(600,15.8),(601,14.7),(604,14.7)])
 barrel.extend([(608,14.7),(610,13.2),(610,11),(608,10.15),(525,10.15),(525,5),(525,2.5)])
 if not level:barrel=[(176.2,14.8)]+barrel[3:]
 # bore closes with a cap
 turn('barrel',barrel,(0,86),res(20,40,96),density=3.35)
 turn('cap',[(435,14),(437,12.8),(445,12.8),(446,11),(449,11),(451,13),(460,13),(462,11.5),(462,8),(460,7)] if level else [(435,14),(437,12),(460,13),(462,11)],(0,55.5),res(12,32,72),density=3.8)
def furniture():
 # return spring housing under the heat shield
 new('bridge',4.3)
 sweep([(y,rect(w,(t-b)/2,(2,2,10,10),arc(3),0,(t+b)/2)) for y,w,t,b in [(421,19,70.8,43),(424,21.5,70.8,42),(432,21.5,70.8,42),(434.8,19,70.8,43)]])
 # compression molded fore-end. Ring stations form the palm swell and the end stops.
 new('fore',5.7)
 rows=[(176.4,19,48),(179,22,44),(191,23,43),(199,23,43),(203,22,45),(212,21,53),(218,21,54)]
 if level:
  for i in range(15):
   y=221+i*11
   h=54-4*max(0,(y-329)/62)
   rows+=[(y,21,h),(y+1.6,22.4,h-1.6),(y+5,22.4,h-1.6),(y+6.5,21,h)]
 rows+=[(385,21,50),(392,22,47),(398,23,41),(409,23,40),(418,21,43),(420.8,19,45)]
 def cross(w,b):
  r=(2.5,2.5,min(10,70-b-3),min(10,70-b-3))
  return rect(w,(70.7-b)/2,r,arc(2),0,(70.7+b)/2)
 sweep([(y,cross(w,b)) for y,w,b in rows],us=[r[0] for r in rows],ts=lens(cross(21,53),True))
 # grip with front strap shaped for three fingers
 new('grip',4.5)
 st=[(-67,-23,18,13),(-65,-23,22,16),(-60,-23,23,17),(-57,-22,23,17),(-54,-22,21,15),(-45,-19,22,15),(-37,-16,22,15),(-32,-14,24,16),(-28,-14,23,16),(-21,-11,22,16),(-13,-9,23,16),(-9,-8,24,16),(-4,-6,22,15),(2,-6,21,15),(14,-6,20,15.7),(15,-8,17.6,16.5),(16,-9,16,16.3)]
 if not level:st=[st[i] for i in (0,2,4,6,9,13,15,16)]
 def griprow(h,y,b,w):
  def top(d):
   if h<10:return h
   return 16.03-.866667*d-(16-h)*.96
  return [(x,d,top(d)) for x,d in rect(w,b,(7,7,11,11),arc(4),0,y)]
 loft([griprow(*v) for v in st],axis=2,us=[h if h<10 else 22+(h-16)*2 for h,*_ in st],ts=lens(rect(16,22,(7,7,11,11),arc(4)),True))
 # stock tapers into a saddle; canted recoil pad
 def section(w,b,t):
  pts=rect(w,(t-b)/2,(min(w*.77,(t-b)*.38),)*2+(min(w*.59,(t-b)*.31),)*2,arc(5),0,(b+t)/2)
  return pts
 stocks=[(-311,23,-21,90),(-307,23,-20,70.65),(-289,22,-19,70.7),(-278,21,-14,70.7),(-264,20,0,71.33),(-252,19,11,71.88),(-234,18,23,72.7),(-203,18,32,73.7),(-173,18,40,74.7),(-159,18.8,45,76.7),(-150,19,47,79.7),(-144,19,50,83.7),(-141,19,51,86.7),(-131,19,51,96),(-124,19,51,96),(-116,18,53,95),(-98,17,55,95),(-92,17,55,96),(-87,18,54,99),(-82,19,54,102),(-79,20,55,103),(-73,20,57,103),(-72.25,19,58,102)]
 new('stock',3.75)
 if not level:stocks=[stocks[i] for i in (0,1,3,5,6,7,8,9,10,11,12,15,17,20,22)]
 def shell(rows):
  profs=[]
  for y,w,b,t in rows:
   edge=section(w,b,t)
   if part=='stock' and -307<=y<=-141:edge=rect(w,(t-b)/2,(3,3,10,10),arc(5),0,(b+t)/2)
   profs.append([(x,y+(.065*(z-42) if y<=-311 else 0),z) for x,z in edge])
  loft(profs,us=[q[0] for q in rows],ts=lens(section(20,-10,104),True))
 shell(stocks)
 # padded comb moulded around the crown
 new('comb',4)
 path=[(-305,21,98,71),(-302,24.7,105,71),(-296,25,107,71),(-278,24.4,107,71),(-234,22.4,107,73),(-173,22,107,75),(-159,22,106,77),(-150,22,103,80),(-144,21,99,84),(-141,20,95,87)]
 if not level:path=[path[i] for i in (0,1,3,4,5,6,7,8,9)]
 def comb(w,t,b):
  r=min(14,(t-b)*.58)
  return rect(w,(t-b)/2,(r,r,2,2),arc(4),0,(b+t)/2)
 sweep([(y,comb(w,t,b)) for y,w,t,b in path],us=[v[0] for v in path],ts=lens(comb(23,107,73),True))
 new('pad',3.1)
 shell([(-331,18,-16,87),(-328,22,-20,90),(-325,23,-21,91),(-316,23,-21,91),(-314,21,-19,89),(-311.35,22,-20,90)] if level else [(-331,19,-17,88),(-326,23,-21,91),(-311.35,23,-21,90)])
 # stamped magazine, deep channels fade out into a thick rolled floor plate
 new('magazine',4.9,40)
 def mag(w,b,g):
  rr=rect(w,b,5,arc(3));P=[]
  for j,((x,y),(X,Y)) in enumerate(loop(rr)):
   P.append((x,y))
   if abs(y-Y)>30:
    for c in (21,0,-21):
     for k,d in ([(-7,0),(-5,.4),(-4,1),(4,1),(5,.4),(7,0)] if level else [(-6,0),(-4,1),(4,1),(6,0)]):
      P.append(((w-g*d)*(1 if x>0 else -1),(c-k)*(1 if x<0 else -1)))
  return P
 mags=[(-161,14.7,40,0),(-159,17,43,0),(-153,17,43,0),(-151,16,42,0),(-150,14.5,39,0),(-143,14.5,39,0),(-139,14.5,39,1.65),(-122,14.5,39,1.65),(-96,14.5,39,1.65),(-64,14.5,39,1.65),(-37,14.5,39,1.65),(-19,14.5,39,1.65),(-15,14.5,39,0),(19,14.5,39,0),(23,13,37,0),(26.25,11,36,0)]
 if not level:mags=[mags[i] for i in (0,1,3,5,6,8,9,11,12,15)]
 def bend(x,d,h):
  t=min(0,h)/425
  return x,113+d*cos(t)+425*(1-cos(t)),max(h,0)+(425-d)*sin(t)
 loft([[bend(x,y,h) for x,y in mag(w,b,g)] for h,w,b,g in mags],2,us=[h for h,*_ in mags],ts=lens(mag(14.5,39,1.65),True))
 turn('follower',[(79,7.5),(80,9.6),(83,9.6),(84,9),(94,9),(95,8.6),(145,8.6),(147,7.5)],(0,36),res(8,20,40),density=3.3,joint=41)
def controls():
 for s in (-1,1):
  for i,(y,h,r,x) in enumerate([(-42,81,6,22),(145,64,4.5,22),(19,50,5,19),(80,44,6,19),(-28,50,5,19)]):

   points=[(x+.12,r-.6),(x+1,r),(x+2,r),(x+2.75,r-1),(x+2.75,r-2),(x+2.4,r-2.4)] if level else [(x+.12,r),(x+2.7,r-.5)]
   turn('pin'+str(s)+'_'+str(i),[(s*d,v) for d,v in points],(y,h),res(8,18,40),0,5.8)
 for s in (-1,1):
  a,b=sorted([s*19.2,s*23.1])
  extr('safety'+str(s),rnd([(-23,47),(-22,54),(-15,56),(4,51),(5,46),(0,43)],3,arc(2)),a,b,.49,0,6)
def sights():
 # anti-glare rib, radiused at both ends
 new('rib',7.1)
 rib=[(-21,8,1.3),(-18,8,2.4)]
 if level:
  for j in range(42):
   u=3.65*j-15
   for d,h in ([(0,2.4),(.68,1.87),(1.95,1.87),(2.56,2.4)] if level==1 else [(0,2.4),(.35,2.17),(.57,1.93),(.78,1.87),(1.85,1.87),(2,1.93),(2.32,2.3),(2.56,2.4)]):
    rib.append((u+d,8-(u+d+18)/158,h))
 rib.extend([(140,7,2.4),(146,7,1.45),(149,6,1.3)])
 sweep([(y,rect(w,h,1.1,arc(2),0,113.16+h)) for y,w,h in rib],us=[y for y,w,h in rib],ts=lens(rect(7.5,2.25,1.1,arc(2)),True))
 # aperture, tangent cheeks and indexed windage drum
 new('iris',7)
 n=res(20,48,108)
 steps=[(-42,8),(-42,11.6),(-41,12.6),(-29,12.6),(-28,11.6),(-28,8),(-29,7),(-38,7),(-40,7.4)]
 if not level:steps=[(-42,7),(-42,12.6),(-28,12.6),(-28,7)]
 sweep([(d,[(x,max(z,125.22)) for x,z in circle(r,n,(0,136.1))]) for d,r in steps],ends=False,cycle=True,us=lens(steps,True),ts=np.linspace(0,68,n+1))
 extr('saddle',rnd([(-20,109.4),(-14,112.35),(-9,113.25),(9,113.25),(14,112.35),(20,109.4),(20,121),(14,124),(9,125),(-9,125),(-14,124),(-20,121)],1.6,arc(2)),-46,-23,.52,1,7)
 for s in (-1,1):
  turn('wind'+str(s),[(s*x,r) for x,r in ([(20.16,5),(21,5),(22,7.9),(28,7.9),(29.2,6.9),(29.2,5.5),(28.6,4.9)] if level else [(20.16,5),(22,7.9),(29.2,7.9)])],(-35,118.8),res(10,44,96),0,6.75,flute=7.8 if level else 0)
 turn('band',[(510,14.1),(510,16),(512,17.8),(538,17.8),(540,16),(540,14.1)] if level else [(510,14.1),(510,17.8),(540,17.8),(540,14.1)],(0,86),res(20,40,96),closed=True)
 extr('ramp',rnd([(511,104),(538,104),(534,107),(531,124),(517,124),(515,108)],2.8,arc(3)),-8,8,.25)
 # curved protective ears where silhouette matters
 for s in (-1,1):
  new('wing'+str(s),6)
  st=[(124.16,5.85,6),(126,8.4,6.5),(130,12.4,7.8),(135,13,7),(140,12.6,6),(144,11.4,5.7),(146,10.4,5)]
  if not level:st=st[::2]
  sweep([(z,rect(1.85,w,1.2,arc(2),s*x,524)) for z,x,w in st],2)
 extr('bead',[(521,124.2),(527,124.2),(526,136.1),(522,136.1)],-1.85,1.85,.55,0,7)
if __name__=='__main__':
 for i in (2,1,0):
  p=build(i)
  counts={n:sum(len(v)-2 for v,_,_ in m['fs']) for n,m in p.items()}
  print(i,sum(counts.values()),counts)
  for n,m in p.items():
   c=Counter(tuple(sorted((tuple(np.round(a,4)),tuple(np.round(b,4))))) for v,_,_ in m['fs'] for a,b in loop(v))
   bad=[k for k,v in c.items() if v!=2 or k[0]==k[1]]
   if bad:print(n,len(bad),bad[:1])
