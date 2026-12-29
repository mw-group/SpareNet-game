from math import *
from mathutils import Vector as V,Matrix as M
import numpy as np
import bpy
names=['blast','smoke','stun','fire']
H=[76,99,91,173]
grip=[36,54,48,80]
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def xy(t):return V((cos(t),sin(t),0))
charts=[]
class Form:
 def __init__(self,k):
  self.k=k;self.v=[];self.f=[];self.uv=[];self.c=[];self.b=[];self.lut={};self.mat=[]
 def point(self,p,bone):
  key=(*[round(x,4) for x in p],bone)
  if key in self.lut:return self.lut[key]
  self.lut[key]=len(self.v);self.b.append(bone);self.v.append(tuple(p));return len(self.v)-1
 def panel(self,w,h,d=1):
  charts.append([max(w*d,2),max(h*d,2)])
  return len(charts)-1
 def face(self,pp,uv,c,mat,b='gun'):
  self.f.append([self.point(p,b) for p in pp])
  self.c.append(c);self.mat.append(mat);self.uv.append(uv)
 def cap(self,P,mat,b,rev,d):
  # use two orthogonal axes for planar ends
  r=sum(P,V())/len(P);u=(P[0]-r).normalized()
  v=(P[len(P)//4]-r);v=(v-u*v.dot(u)).normalized()
  q=[((p-r).dot(u),(p-r).dot(v)) for p in P]
  mn=np.min(q,0);wh=np.maximum(np.ptp(q,0),.1)
  uv=(np.array(q)-mn)/wh
  i=self.panel(*wh,d)
  self.face(P[::-1] if rev else P,uv[::-1] if rev else uv,i,mat,b)
 def loft(self,rows,mat,b='gun',bottom=True,top=True,d=1,wrap=False,us=None):
  n=len(rows[0])
  if wrap:rows=rows+[rows[0]]
  if type(mat)==int:mat=[mat]*(len(rows)-1)
  lens=np.array([[(r[i]-r[i-1]).length for i in range(1,n)]+[(r[0]-r[-1]).length] for r in rows])
  eu=lens.mean(0) if us is None else np.array(us)
  ds=[sum((p-q).length for p,q in zip(r,s))/n for r,s in zip(rows,rows[1:])]
  w=eu.sum();h=sum(ds)
  c=self.panel(w,h,d)
  U=np.cumsum([0,*eu])/w;T=np.cumsum([0,*ds])/h
  for j,(r,s) in enumerate(zip(rows,rows[1:])):
   for i in range(n):
    a=(i+1)%n
    self.face([r[i],r[a],s[a],s[i]],[(U[i],T[j]),(U[i+1],T[j]),(U[i+1],T[j+1]),(U[i],T[j+1])],c,mat[j],b)
  if bottom and not wrap:self.cap(rows[0],mat[0],b,True,d*.8)
  if top and not wrap:self.cap(rows[-1],mat[-1],b,False,d*.8)
 def lathe(self,profile,n,mat,mod=None,p=V(),basis=(X,Y,Z),phase=pi/2,**kw):
  a,e,z=basis;rows=[];ms=[]
  for j,row in enumerate(profile):
   r,h=row[:2]
   if j:ms.append(row[2] if len(row)>2 else mat)
   ring=[]
   for i in range(n):
    t=phase+tau*i/n
    v=r*xy(t)+Z*h
    if mod:v=mod(v,j,i,t)
    ring.append(p+v.x*a+v.y*e+v.z*z)
   rows.append(ring)
  self.loft(rows,ms+([mat] if kw.get("wrap") else []),**kw)
 def pipe(self,path,r,n,axis,mat,b='gun',wrap=False,d=1,**kw):
  rows=[]
  for i,p in enumerate(path):
   t=(path[(i+1)%len(path) if wrap else min(i+1,len(path)-1)]-path[i-1 if i or wrap else i]).normalized()
   v=t.cross(axis).normalized();u=v.cross(t)
   rows.append([p+(u*cos(j*tau/n)+v*sin(j*tau/n))*(r if type(r)!=list else r[i]) for j in range(n)])
  self.loft(rows,mat,b,d=d,wrap=wrap,**kw)
 def head(self,h):
  # continuous turned neck, six flats, then a die-cast rounded oblong yoke
  def profile(v,j,i,t):
   if j in [2,3]:
    return v+xy(t)*(0.85 if i%4==0 else -.5 if i%4==2 else -.18)
   if j>=6:
    u=xy(t);r=v.xy.length
    return V((copysign(abs(u.x)**.57,u.x)*r-1.8,copysign(abs(u.y)**.57,u.y)*r*.714,v.z))
   return v
  self.lathe([(12,h),(13.2,h+1.4,4),(13.2,h+2,4),(13.2,h+5.2,4),(12,h+6,4),(10,h+7,2),(11.3,h+7.4,3),(11.7,h+8.3),(11.7,h+16),(10.8,h+17.7),],24,2,profile,bottom=False,d=1.2)
  # recessed pivot bushings
  for f in [-1,1]:
   bas=(X,-f*Z,Y*f)
   self.lathe([(3.55,7.5),(3.6,8.7),(3.05,9.25),(2.0,9.25),(1.55,8.75,2)],12,3,p=V((-8,0,h+12.3)),basis=bas,bottom=False,d=1.35)
  self.lathe([(1.4,-10.8),(1.98,-10),(1.98,9),(2.1,11),(3.1,12),(3.15,14.2),(2.6,15)],12,4,p=V((4,0,h+12)),basis=(X,Z,-Y),b='part1',d=1.2)
  # lanyard split ring. tips wind across one another at the crimp
  center=V((-2,-22,h-1.35))
  u=V((1,0,0));v=V((0,.53,.848))
  path=[]
  for i in range(37):
   t=1.02+tau*1.075*i/36
   pt=center+15.65*(cos(t)*u+sin(t)*v)
   drop=max(0,min(1,(h+11-pt.z)/13))
   path.append(pt-Y*drop*([6,11,7][self.k])+u.cross(v)*3.48*(i/36-.49))
  self.pipe(path,1.16,6,u.cross(v),3,'part1',d=1.3)
  self.spoon(h)
 def spoon(self,h):
  # formed channel with reinforcing flanges and narrowed rounded tip
  k=self.k;reach=[37.6,34,30.5][k];end=[22,27,25][k]
  spine=[(-15,h+19,4),(-14.2,h+19,6.2),(-12.2,h+19,8),(5,h+19,8),(8.5,h+18.5,8),(11,h+17.5,8),
    (reach-4,h+(0 if k==0 else 2.3),7.65),(reach-1.7,h-(3 if k==0 else .8),7.65),(reach-.9,h-7,7.65),
    (reach+1.9,end+3,8.35),(reach+1.8,end+.8,6),(reach+1.72,end,4)]
  rows=[]
  for i,(x,z,w) in enumerate(spine):
   a=spine[max(0,i-1)];e=spine[min(len(spine)-1,i+1)]
   t=V((e[0]-a[0],0,e[1]-a[1])).normalized();q=t.cross(Y)
   pts=[(-w+.6,-1.35),(w-.6,-1.35),(w,-.7),(w,.7),(w-.6,1.2),(.62*w,1.2),(.46*w,2.05),(-.46*w,2.05),(-.62*w,1.2),(-w+.6,1.2),(-w,.7),(-w,-.7)]
   rows.append([X*x+Z*z+Y*m+q*n for m,n in pts])
  self.loft(rows,7,'lever',d=1.18)
 def blast(self):
  prof=[(11,1.8),(14,1.8),(16,.2),(18,0),(19,.7),(19.3,2),(22,3.6),(26,7),(30,13),(32.7,21),(34.1,27),(34.6,32),(34.5,33.3),(35,34.1),(35,36.5),(34.4,37.3),(34.4,38.5),(34.2,42),(33.3,48),(31.5,54),(29,59.5),(26.7,63.1),(24,66.1),(20,69.2),(16.6,71.5),(16.6,74),(16,75.3),(14.5,76)]
  def ribs(v,j,i,t):
   fac=min(1,max(0,(v.z-1)/8),max(0,(67-v.z)/9),max(0,(abs(v.z-35.2)-2.4)/4))
   return v-xy(t)*fac*[2.88,.96,.05,0,.05,.96][i%6]
  self.lathe(prof,60,0,ribs,d=1.08,top=False)
  self.bridge(14.5,76,60,12,76,24,2)
 def bridge(self,r,h,n,R,H,N,ma):
  # flat machined annulus, unequal loop counts
  c=self.panel(2*r,2*r)
  def pt(i,s,l,z):return xy(pi/2+i*tau/l)*s+Z*z
  i=j=0
  while i<n or j<N:
   a=pt(i,r,n,h);b=pt(j,R,N,H)
   if (i+1)*N<=(j+1)*n:i+=1;ps=[a,pt(i,r,n,h),b]
   else:j+=1;ps=[a,pt(j,R,N,H),b]
   self.face(ps,[(.5+.5*p.x/r,.5+.5*p.y/r) for p in ps],c,ma)
 def smoke(self):
  self.lathe([(13,2.1),(16,2.1),(17,2.6),(24,2.6),(25.6,1.9),(26,0.6),(27.1,0),(29,0),(30,.65),(30.4,1.8),(30.3,3),(29.4,3.9),(28.55,4),(28.4,6),(28.4,14),(28,15.4),(27.2,16.4),(27.2,18.2),(28.4,20),(28.4,36),(28,37.3),(27.2,38.3),(27.2,40.2),(28.4,41.7),(28.4,84),(28.65,86),(29.65,87.3),(29.7,89.2),(28.5,90.4),(28.5,92),(30,92.6),(30.45,93.5),(30.45,95),(29.8,96),(28.5,96.4),(27.6,96.1),(26.8,95.4),(26.2,94.4),(22,94.5),(21,95.4),(19,96.5),(17,98.4),(15.5,99)],36,1,top=False,d=.98)
  self.bridge(15.5,99,36,12,99,24,2)
 def stun(self):
  # cylindrical retopology around 24 countersunk apertures
  n=8;N=n*3;dz=20;lo=15;hi=75;R=24
  ca=self.panel(tau*24,60,1.1);ci=self.panel(tau*20.8,60,.64)
  for x in range(n):
   for y in range(3):
    def pos(u,v,r):return xy(pi/2+(x+u)*tau/n)*r+Z*(lo+dz*(y+v))
    L=[(i/3,0) for i in range(3)]+[(1,i/3) for i in range(3)]+[(1-i/3,1) for i in range(3)]+[(0,1-i/3) for i in range(3)]
    def circ(rad):return [(.5+rad*cos(tau*i/12-pi*.75)*n/(tau*24),.5+rad*sin(tau*i/12-pi*.75)/dz) for i in range(12)]
    rings=[L,circ(7.8),circ(6.65),circ(6.65),L]
    rs=[24,24,23,20.8,20.8]
    cw=self.panel(42,2.2,.76)
    for f in range(4):
     for i in range(12):
      a=(i+1)%12
      pp=[(f,i),(f,a),(f+1,a),(f+1,i)]
      p=[pos(*rings[t][k],rs[t]) for t,k in pp]
      uv=[((x+rings[t][k][0])/n,(y+rings[t][k][1])/3) for t,k in pp]
      if f==2:uv=[(i/12,0),((i+1)/12,0),((i+1)/12,1),(i/12,1)]
      self.face(p,uv,[ca,ca,cw,ci][f],[8,3,2,2][f])
  self.lathe([(12,2),(18,.6),(19,0),(24,0),(26,1.8),(26,5),(25,6),(25,8),(26,8.7),(26,12),(24,13.5),(24,15)],N,9,top=False)
  self.lathe([(24,75),(24,76),(26,77),(26,81),(25,83),(26,84.7),(26,88),(24,90),(17,91),(12,91)],N,9,bottom=False,top=False)
  self.lathe([(20.8,15),(17.5,12.5)],N,2,bottom=False,d=.5)
  self.lathe([(17,78),(20.8,75)],N,2,top=False,d=.5)
 def fire(self):
  self.lathe([(11,5),(19,4.9),(22,3.5),(23,1.2),(24,.3),(26,0),(27.5,.7),(28.5,2.3),(29,5.5),(29,9),(28.5,12),(28.5,105),(28.8,108),(28.6,112),(27.8,116),(26,120),(22,124),(17,128),(14,132),(12.4,136),(12,140),(12,147),(12.6,149),(12.6,151),(12,152),(12,155),(14,156),(14.6,157.5),(14.6,162),(14,163.5),(12.3,164),(10,164),(9.6,162)],38,5,top=False,d=.99)
  # wire ribs cradling glass heel and shoulder, welded to hoops
  for i in range(8):
   t=tau*(i+.5)/8
   pts=[(30.5,5),(30.35,15),(30.6,109),(30,115),(28,120),(24,124.7),(19,129),(15.5,133.7),(13.85,138),(13.65,143)]
   path=[xy(t+.035*sin(pi*z/145))*r+Z*z for r,z in pts]
   self.pipe(path,1.47,7,xy(t+pi/2),10,bottom=False,top=False,d=.82)
  for z,r,w in [(6,30.4,4.9),(37,32.35,3.4),(106,32.35,4.1),(142,13.7,4.8)]:
   self.lathe([(r-1.2,z-w/2+.5),(r-.6,z-w/2),(r+1,z-w/2),(r+1.55,z-w/2+.65),(r+1.55,z+w/2-.65),(r+1,z+w/2),(r-.5,z+w/2),(r-1.2,z+w/2-.4)],28,10,wrap=True,d=.93)
  # bound rag, twisting fold cross-sections
  for j in range(2):
   self.lathe([(11.95,148+j*3.4),(13.6,148.25+j*3.4),(14,149.5+j*3.4),(13.7,150.8+j*3.4),(12,151.1+j*3.4)],22,11,bottom=False,top=False,d=1)
  path=[(0,0,160,9),(0,0,164,10),(0,0,166,13),(0,0,170,14.8),(-2,0,173,14),(-4,1,176,11),(-4,1,179,10),(-3,0,183,10),(1,-1,188,11),(6,-1,192,12),(9,1,196,13),(10,2,201,13.5),(10,3,205,13)]
  rows=[]
  for j,(x,y,z,w) in enumerate(path):
   a=j*.135+.4*sin(.63*j)
   rows.append([V((x,y,z))+xy(a)*cos(t)*w+xy(a+pi/2)*(sin(t)*w*(.84-.036*j)+1.45*cos(3*t+j*.4)+.86*cos(5*t-j*.3))+Z*((1 if j<12 else 3)*sin(5*t+.4*j)) for t in [tau*i/24 for i in range(24)]])
  self.loft(rows,6,bottom=False,d=1.28)
  for i in range(3):
   self.pipe([V(p) for p in [[-6+i*5,-6,171],[-11+i*6,-8,180],[-7+i*6,-9,186],[-2+i*7,-8,193],[i*7,-6,196+i*3]]],[2.9,2.7,2.3,1.9,1.25],6,Y,6,bottom=False,d=1.14)
 def build(self):
  getattr(self,names[self.k])()
  if self.k!=3:self.head(H[self.k])
  print(names[self.k],sum(len(f)-2 for f in self.f),len(self.v),'verts')
