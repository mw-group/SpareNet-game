import bpy,bmesh,math,os
from math import pi,sin,cos,sqrt,exp,atan2,acos
from mathutils import Vector,Matrix,Quaternion
import numpy as np
tau=2*pi
HIGH=True

def sp(x,e):return math.copysign(abs(x)**e,x)
def sat(x):return max(0,min(1,x))
def smooth(x):
 t=sat(x);return t*t*(3-2*t)
def interp(x,pts):
 for (a,b),(c,d) in zip(pts,pts[1:]):
  if x<=c:return b+(d-b)*smooth((x-a)/(c-a))
 return pts[-1][1]

# Surface charts in mm. Closed sweeps split only on their underside.
class Form:
 def __init__(self,who):
  self.who=who
  self.v=[];self.f=[];self.chart=[];self.uv=[];self.mat=[];self.bone=[];self.part=38
 def pt(self,*p):
  self.v.append(p);self.bone.append(self.part);return len(self.v)-1
 def face(self,f,m,c,uv=None):
  if uv is None:
   axes={'x':(1,2),'y':(0,2),'z':(0,1)}[c[0]]
   uv=[tuple(self.v[i][k] for k in axes) for i in f]
  self.f.append(list(f));self.mat.append(m);self.chart.append(self.who+c);self.uv.append(uv)
 def bridge(self,a,b,m,c,u=None,v=None,w=None,closed=True):
  n=len(a)
  for i in range(n if closed else n-1):
   j=(i+1)%n
   uv=None if u is None else [(u,v[i]),(u,v[i+1]),(w,v[i+1]),(w,v[i])]
   self.face([a[i],a[j],b[j],b[i]],m,c,uv)
 def end(self,ring,m,c):
  center=self.pt(*np.mean([self.v[i] for i in ring],0))
  for i,k in enumerate(ring):self.face([ring[i-1],k,center],m,c)
 def obj(self):
  used=sorted(set(i for f in self.f for i in f));ids={i:j for j,i in enumerate(used)}
  self.v=[self.v[i] for i in used];self.bone=[self.bone[i] for i in used]
  self.f=[[ids[i] for i in f] for f in self.f]
  me=bpy.data.meshes.new(self.who)
  me.from_pydata(self.v,[],self.f)
  uv=me.uv_layers.new(name='Atlas')
  uv.data.foreach_set('uv',np.array([x for f in self.uv for x in f],np.float32).ravel())
  attr=me.attributes.new('region','INT','FACE')
  self.keys=sorted(set(self.mat))
  attr.data.foreach_set('value',np.array([self.keys.index(m) for m in self.mat],np.int32))
  me.attributes.new('joint','INT','POINT').data.foreach_set('value',np.int32(self.bone))
  bm=bmesh.new();bm.from_mesh(me)
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  print(self.who,'open',sum(not e.is_manifold for e in bm.edges),'tris',sum(len(f.verts)-2 for f in bm.faces),'volume',bm.calc_volume(signed=True))
  for e in bm.edges:
   e.smooth=e.calc_face_angle(0)<.79
  for f in bm.faces:f.smooth=True
  bm.to_mesh(me);bm.free();me.update()
  ob=bpy.data.objects.new(self.who,me);bpy.context.collection.objects.link(ob)
  self.ob=ob
  return ob

# Longitudinal cross-sections: separate swedge, primary hollow grind, edge land, and concave fuller.
def blade(b,folder=False):
 b.part=45 if folder else 38
 if not folder:
  seq=[(x,17) for x in (0,2,5,8,10,11,12,12.5,13,13.6,14.6,16,17,18,19,20)]
  for j in range(10):
   a=20+j*8
   seq.extend((a+x,h) for x,h in [(1,17),(1.65,14.5),(2.25,13.95),(3.4,13.9),(6.9,16.94),(7.7,17)])
  seq+= [(x,17) for x in (101,102,103,104,104.5,105,106,107)]
  seq+= [(x,17-9*(1-((163-x)/56)**1.58)) for x in (110,115,121,127,133,139,144,149,153,156,159,161,162.5,163)]
 else:
  seq=[(x,sqrt(max(0,9**2-x*x))) for x in (-8.9,-8.6,-8,-7,-6,-5,-3,-1,0)]
  seq+=[(x,9+3.4*smooth(x/25)-1.3*smooth((x-35)/41)-6.6*smooth((x-64)/37)+.7*smooth((x-95)/8)) for x in [2,4,6,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,24,26,29,33,37,40,43,46,49,52,52.25,52.6,53,54,55,56,57,58,60,62,65,68,71,74,77,80,82,83,84,85,85.45,85.8,86,87,89,91,93,95,97,99,100.5,102,103,103.5]]
 if not HIGH:
  if folder:
   seq=[t for t in seq if t[0] in (-8.9,-8,-6,-3,0,4,9,12,14,16,18,21,25,29,37,46,52,52.25,52.6,53,54,58,65,71,77,80,83,84,85,85.45,85.8,86,89,93,97,100.5,102,103.5)]
  else:
   seq=[t for t in seq if (20<t[0]<100 and round((t[0]-20)%8,2) in (1,1.65,3.4,6.9)) or t[0] in (0,2,5,8,10,11,12,12.5,13,14.6,16,101,103,104,104.5,105,107,115,121,127,133,139,144,149,153,156,159,161,163)]
 length=103.5 if folder else 163
 prev=None;dtop=dbot=0
 for ix,(x,top) in enumerate(seq):
  if folder:
   bot= -top if x<0 else -9+1.3*sin(x*.066)-3.4*smooth((x-9)/5)+2.2*smooth((x-14)/5)+14.6*(max(0,(x-65)/38.5)**2.8)
   bot=min(top-1.05,bot)
   if x>65:bot=-11.8+(seq[-1][1]+11.8-2.06)*((x-65)/38.5)**2.8
   width=2.02-(.98*smooth((x-59)/47))
   sharp=smooth((x-14)/4)
   a=54;z=84;R=1.85
  else:
   bot=-17+4.3*(1-sat((x-6)**2/36))**.5+22.94*max(0,(x-91)/72)**2.67
   width=2.75-1.71*smooth((x-96)/72)
   sharp=smooth((x-10)/5)
   a=16;z=101;R=3.65
  H=top-bot
  w=width
  span=max(a-x,x-z,0)
  R1=sqrt(max(0,R*R-span**2)) if span<R else 0
  cut=sat(R1/(R*.58))
  ca=8.35 if folder else 6.75
  if folder:ca-=4.5*smooth((x-64)/37)
  # Cross section remains ordered as the tip narrows
  cen=min(top-.174*H,max(bot+.57*H,ca))
  rad=min(cen-bot-.38*H,top-cen-.054*H,max(R1,.65))
  if not folder and 12<=x<=106:
   cen=6.75;rad=max(R1,1.1)
  floor=cen-rad
  ceil=cen+rad
  shoulder=min(floor-.04*H,bot+min(13 if not folder else 9,.55*H))
  lip=min(top-.028*H,ceil+min(1.35,(top-ceil)*.56))
  if x>z+R:lip=top-min((top-ceil)*.7,(4.65 if not folder else 2.5))
  sets=[]
  for s in (1,-1):
   gouge=(.83 if not folder else .86 if s==1 else 0)*cut
   v=[(1.01*sharp+max(1.01,w*.88)*(1-sharp),bot),
      (1.01+(w-1.01)*(.29*sharp+.98*(1-sharp)),bot+min(3.55 if not folder else 2.15,.26*(shoulder-bot))),
      (1.01+(w-1.01)*(.57*sharp+1-sharp),bot+.63*(shoulder-bot)),
      (w,shoulder),(w,floor),(w-gouge*.70,cen-rad*.72),
      (w-gouge,cen-rad*.32),(w-gouge,cen+rad*.32),
      (w-gouge*.70,cen+rad*.72),(w,ceil),(w,lip),
      (1.01+(w-1.01)*(.84-.63*smooth((x-z-2)/10)),top)]
   if not folder and x<=11:v=[(w*.87 if i in (0,11) else w,h) for i,(wi,h) in enumerate(v)]
   sets.append([b.pt(x,s*max(1.01,wi),h) for wi,h in v])
  if prev:
   mid=(x+px)/2; m='steel' if folder else 'oxide'
   for k,(q,t) in enumerate(zip(prev,sets)):
    for j in range(len(q)-1):
     mat=m
     if j==0 and sharp>.4:mat='hone'
     if j in (1,2) and sharp>.4:mat='grind' if folder else 'slope'
     if j==10 and mid>z+3:mat='swedge' if not folder else 'grind'
     if j in range(4,9) and cut>0 and (not folder or k==0):mat='fuller' if not folder else 'nick'
     b.face([q[j],q[j+1],t[j+1],t[j]],mat,'yblade'+str(k))
   for j,h,old,d,n in [(0,bot,pbot,dbot,'edge'),(-1,top,ptop,dtop,'saw')]:
    u=d+math.hypot(h-old,x-px)
    inds=[prev[0][j],prev[1][j],sets[1][j],sets[0][j]]
    b.face(inds,'hone' if j==0 and sharp>.4 else m,n,[(uu,b.v[i][1]) for uu,i in zip([d,d,u,u],inds)])
    if j==0:dbot=u
    else:dtop=u
  else:
   start=sets[0]+sets[1][::-1]
  prev=sets;px=x;pbot=bot;ptop=top
 for j in range(len(sets[0])-1):
  for end,name in [(sets,'xtip')]+([] if not folder else [([start[:12],start[12:][::-1]],'xtang')]):
   b.face([end[0][j],end[0][j+1],end[1][j+1],end[1][j]],m,name)
 b.part=38
 return start

def distances(b,ring):
 d=[0]
 for i,k in enumerate(ring):
  d.append(d[-1]+math.dist(b.v[k],b.v[ring[(i+1)%len(ring)]]))
 return d

# Double flared guard flowing straight into the blade and ferrules
def fixed():
 b=Form('P');base=blade(b)
 N=24
 ang=[(i-5.5)*tau/N for i in range(N)]
 def oval(x,ry,rz,e=.82):
  return [b.pt(x,ry*sp(cos(t),e),rz*sp(sin(t),e)) for t in ang]
 def guard(dx,scale):
  r=[]
  for t in ang:
   z=30.8*sp(sin(t),1.24)*scale
   y=14.4*sp(cos(t),.92)*scale*(1-.25*(z/31)**2)
   r.append(b.pt(dx+7.7*(abs(z)/31)**4,y,z))
  return r
 # fan front annulus matches the blade cross section to guard edge
 a=base
 for i,(x,s) in enumerate([(.0,.87),(-.2,.946),(-.84,.986),(-1.9,1),(-3.55,1),(-4.75,.979),(-5.44,.936),(-5.6,.9)]):
  r=guard(x,s)
  if not i:b.bridge(a,r,'guard','xguard')
  else:
   u=[0,2.2,3.52,4.8,6.5,8,9.1,10.1]
   b.bridge(a,r,'guard','guardedge',u[i-1],distances(b,guardref),u[i])
  if not i:guardref=r
  a=r
 r=oval(-5.6,12,16.3)
 b.bridge(a,r,'guard','xback')
 a=r
 ref=distances(b,r)
 steps=[(-6,12.24,16.55,'guard'),(-6.4,12.3,16.6,'ochre'),(-9.1,12.3,16.6,'ochre'),(-9.6,12,16.2,'ochre'),(-10,12.45,16.8,'rubber'),(-12.3,12.52,16.86,'rubber'),(-12.85,12,16.3,'rubber')]
 last=5.6
 for x,y,z,m in steps:
  r=oval(x,y,z);b.bridge(a,r,m,'band',last,ref,-x);last=-x;a=r
 # six broad diagonal grip flutes
 for j in range(6):
  for offset,delta,m in [(0,0,'check'),(4,0,'check'),(4.8,-.28,'rubber'),(5.6,-1.15,'rubber'),(9.0,-1.15,'rubber'),(9.8,-.25,'rubber'),(10.5,0,'rubber')]:
   if not HIGH and offset==4.8:continue
   u=14+j*16+offset
   r=[]
   for t in ang:
    x=u-5.6*sin(t)*min(1,(u-14)/9,(110-u)/10)
    k=sin(pi*(x-12)/98)**2
    flare=smooth((x-95)/15)
    r.append(b.pt(-x,(12+2.35*k+.88*flare+delta)*sp(cos(t),.82),(16.25+3.65*k+1.2*flare+delta)*sp(sin(t),.82)))
   b.bridge(a,r,m,'grip',last,np.arange(25)*tau*15/24,u)
   last=u;a=r
 for u,y,z,m in [(109.5,13,17.65,'check'),(110,12.8,17.5,'rubber'),(110.5,13.24,17.9,'rubber'),(113,13.24,17.9,'rubber'),(113.6,12.6,17.3,'rubber'),(114,12.83,17.45,'cap')]:
  r=oval(-u,y,z);b.bridge(a,r,m,'grip',last,np.arange(25)*tau*15/24,u);last=u;a=r
 pommel(b,a)
 return b
def pommel(b,a):
 ang=[(i-5.5)*tau/24 for i in range(24)]
 loops=[a]
 for u,y,z in [(115,13,17.52),(117,13.15,17.6),(120,13.2,17.65),(123,13.18,17.63),(126,13,17.4),(128,12.75,17),(129.6,12.3,16.55),(131,11.5,15.8),(132.2,10.4,14.6),(133,8.7,12.7),(133.6,6.2,10),(134,3.4,6)]:
  r=[b.pt(-u,y*sp(cos(t),.82),z*sp(sin(t),.82)) for t in ang]
  loops.append(r)
 for j,(q,r) in enumerate(zip(loops,loops[1:])):
  for i in range(24):
   if 1<=j<8 and (2<=i<6 or 17<=i<21):continue
   f=[q[i],q[(i+1)%24],r[(i+1)%24],r[i]]
   b.face(f,'cap','pommel',[(uu,tt*4.2) for uu,tt in [(j*2.1,i),(j*2.1,i+1),((j+1)*2.1,i+1),((j+1)*2.1,i)]])
 b.end(loops[-1],'cap','xend')
 inner=[]
 for side in (1,-1):
  border=[(j,2) for j in range(1,8)]+[(8,i) for i in range(2,6)]+[(j,6) for j in range(8,1,-1)]+[(1,i) for i in range(6,2,-1)]
  a=[loops[j][i if side==1 else 23-i] for j,i in border]
  angles=[atan2(b.v[k][2]+5,b.v[k][0]+123) for k in a]
  for radius,dep,m in [(5.7,.05,'cap'),(5.28,.35,'cap'),(4.14,1.73,'guard'),(4.02,2.15,'oxide')]:
   r=[]
   for t in angles:
    x=-123+radius*cos(t);z=-5+radius*sin(t)
    y=13.18*max(0,1-(abs(z)/17.62)**(2/.82))**(.82/2)-dep-.021*(x+123)**2
    r.append(b.pt(x,side*y,z))
   b.bridge(a,r,m,'yeye'+str(side));a=r
  inner.append(a)
 b.bridge(*inner,'oxide','eye',0,np.arange(len(a)+1)*1.16,21)

# Lockback, tapered scale outlines with continuous brass liners, open lower well
def stitch(b,k,verts):
 f=b.f[k];uv=b.uv[k]
 if (f.index(verts[0])+1)%4!=f.index(verts[-1]):verts=verts[::-1]
 i=f.index(verts[0]);f=f[i:]+f[:i];uv=uv[i:]+uv[:i]
 frac=[(b.v[j][2]-b.v[verts[0]][2])/(b.v[verts[-1]][2]-b.v[verts[0]][2]) for j in verts]
 us=[np.array(uv[0])*(1-w)+np.array(uv[1])*w for w in frac]
 b.f[k]=f[1:];b.uv[k]=uv[1:]
 for a,d,u,v in zip(verts,verts[1:],us,us[1:]):b.face([a,d,f[3]],b.mat[k],b.chart[k][1:],[u,v,uv[3]])

def folding():
 b=Form('R');blade(b,True)
 def profile(x):
  if x>0:
   k=sqrt(max(.02,1-(x/11.6)**2))
   return 13.2*k,-12.8*k
  if x<-105:
   k=sqrt(max(.02,1-((x+105)/12.75)**2))
   return -.9+14*k,-.9-14*k
  d=-x
  blend=smooth((d-89)/16)
  return ((13.2+1.2*sin(d/15)-1.2*sin(d/38))*(1-blend)+13.1*blend,(-12.8+(2.7*sin(d/23)+.75*sin((d-8)/8))*smooth(d/9))*(1-blend)-14.9*blend)
 # same edge indexes on each side of the brass channel
 xs=[-117.6,-117,-116,-114.5,-112.5,-110,-107,-105,-103,-101,-100,-99.4,-99,-98.6,-98,-97,-95,-91,-86,-81,-76,-71,-66,-61,-56,-51,-46,-41,-36,-31,-26,-21,-17,-15,-14,-13.4,-13,-12.6,-12,-11,-9,-7,-5,-3,0,2,4,6,7.5,9,10,10.8,11.3,11.5]
 if not HIGH:xs=[x for x in xs if x not in (-117,-110,-101,-99.4,-98.6,-97,-76,-66,-56,-46,-17,-15,-13.4,-12.6,6,10.8)]
 p=[(x,profile(x)[0]) for x in xs]+[(x,profile(x)[1]) for x in xs[::-1]]
 n=len(xs);sides=[]
 for s in (1,-1):
  edge=[b.pt(x,s*2.58,z) for x,z in p];a=edge
  d=distances(b,a)
  # slightly radiused lips, narrow shadow seam separating scales from liners
  for u,v,inset,m in [(1.76,4.34,0,'brass'),(2.26,4.7,.27,'brass'),(2.8,4.76,.8,'dark'),(3.24,5.24,.68,'brass'),(4.3,6.2,.66,'brass'),(5.8,7.68,1.04,'brass'),(7.3,8.85,1.93,'brass'),(8.35,9.44,2.84,'brass')]:
   if not HIGH and u==4.3:continue
   r=[]
   for i,(x,z) in enumerate(p):
    fac=1-inset/13.15
    dx=(max(0,x) +min(0,x+105))
    zz=(z+.9)*fac-.9 if x<-105 else z*fac
    seam=sat(1-min(abs(x+99),abs(x+13))/1.1)
    r.append(b.pt(x+dx*(fac-1),s*(v-.64*seam*smooth((u-3.2)/3)),zz))
   for i in range(len(a)):
    j=(i+1)%len(a);mid=(p[i][0]+p[j][0])/2
    mat='horn' if u>3.24 and -99<mid<-13 else m
    b.face([a[i],a[j],r[j],r[i]],mat,'liner'+str(s),[(last if a!=edge else 0,d[i]),(last if a!=edge else 0,d[i+1]),(u,d[i+1]),(u,d[i])])
   a=r;last=u
  # Swept palm crown, three machined sockets integrated in the surface
  face=[]
  for i,x in enumerate(xs):
   X,y,T=b.v[a[i]];B=b.v[a[-1-i]][2]
   row=[a[-1-i]]
   for frac in (.1,.21,.35,.5,.65,.79,.9):
    row.append(b.pt(X,y+s*(1.18*sin(frac*pi)*(T-B)/21),B+frac*(T-B)))
   row.append(a[i]);face.append(row)
  for j,ii in [(0,2*n-1),(-1,n-1)]:
   idx=next(k for k,ff in enumerate(b.f) if face[j][0] in ff and face[j][-1] in ff)
   stitch(b,idx,face[j])
  holes=[(xs.index(-95),xs.index(-81),2,6,2.46),(xs.index(-36),xs.index(-21),2,6,2.46),(xs.index(-9),xs.index(9),1,7,5.28)]
  for j in range(n-1):
   mid=(xs[j]+xs[j+1])*.5
   for i in range(8):
    if any(j0<=j<j1 and i0<=i<i1 for j0,j1,i0,i1,r in holes):continue
    b.face([face[j][i],face[j][i+1],face[j+1][i+1],face[j+1][i]],'horn' if -99<mid<-13 else 'brass','yscale'+str(s))
  for j0,j1,i0,i1,R in holes:
   border=[face[j][i0] for j in range(j0,j1)]+[face[j1][i] for i in range(i0,i1)]+[face[j][i1] for j in range(j1,j0,-1)]+[face[j0][i] for i in range(i1,i0,-1)]
   X=(xs[j0]+xs[j1])/2;Z=sum(profile(X))*.5
   pin(b,border,X,Z,s,R)
  sides.append(edge)
 # backspring spans both sides, terminates behind pivot tang
 stop=xs.index(-11)
 locks=[]
 for s,edge in zip((1,-1),sides):
  back=[]
  for i,x in enumerate(xs):
   t,bot=profile(x)
   h= min(2.95,(t-bot)*.35)
   k=b.pt(x,s*2.58,t-h);back.append(k)
   if i>0:
    f=[edge[-i],edge[-i-1],k,back[-2]]
    b.face(f,'well','yinside'+str(s))
    if i>stop:b.face([edge[i-1],edge[i],k,back[-2]],'well','yinside'+str(s))
  for j in (0,-1):
   f=[edge[j if j==0 else n-1],back[j],edge[-1 if j==0 else n]]
   idx=next(k for k,ff in enumerate(b.f) if f[0] in ff and f[-1] in ff)
   stitch(b,idx,f)
  locks.append(back)
 a,r=sides;c,e=locks
 for i in range(stop):
  b.face([a[i],a[i+1],r[i+1],r[i]],'brass','zspring')
  b.face([c[i],c[i+1],e[i+1],e[i]],'dark','zunderspring')
 for i in (0,stop):
  b.face([a[i],r[i],e[i],c[i]],'brass','xlock'+str(i))
 return b

def pin(b,ids,X,Z,s,R):
 big=R>4
 ang=[atan2(b.v[k][2]-Z,b.v[k][0]-X) for k in ids]
 ang=np.unwrap(ang)
 equal=np.arange(len(ids))*tau/len(ids)
 equal+=np.mean(ang-equal)
 ang=.16*ang+.84*equal if not big else .32*ang+.68*equal
 mat='guard' if big else 'brass'
 a=ids
 for f,h,m in [(1.18,10.48,'brass' if big else 'horn'),(1.03,10.51,'brass' if big else 'horn'),(.94,10.12,'dark'),(.876,10.23,'dark'),(.85,10.75,mat),(.79,11.14,mat),(.66,11.45,mat)]:
  r=[b.pt(X+R*f*cos(t),s*(h-(.25 if not big else 0)),Z+R*f*sin(t)) for t in ang]
  b.bridge(a,r,m,'yscale'+str(s));a=r
 if not big:b.end(a,'pin','yscale'+str(s));return
 # slotted pivot, cap bevels and inset slot
 theta=.63*s
 def pt(x,z,y):
  return b.pt(X+x*cos(theta)-z*sin(theta),s*y,Z+x*sin(theta)+z*cos(theta))
 # disk with a parallel-sided inset, subdivide boundary into two semicircles
 nn=len(a)//2
 start=min(range(len(a)),key=lambda i:abs((ang[i]-theta+pi)%tau-pi))
 a=a[start:]+a[:start]
 halves=[]
 for k in (1,-1):
  r=[pt(3.07*k*cos(.238+(pi-.476)*i/(nn-1)),3.07*k*sin(.238+(pi-.476)*i/(nn-1)),11.57) for i in range(nn)]
  halves.append(r)
 r=sum(halves,[])
 b.bridge(a,r,'guard','yscale'+str(s))
 for j,h in enumerate(halves):
  for i in range(1,len(h)-1):b.face([h[0],h[i],h[i+1]],'guard','yscale'+str(s))
 a=[r[0],r[nn-1],r[nn],r[-1]]
 r=[pt(x,z,10.64) for x,z in [(2.77,.49),(-2.77,.49),(-2.77,-.49),(2.77,-.49)]]
 b.bridge(a,r,'dark','yscale'+str(s));b.face(r,'well','yscale'+str(s))

# Rectangle packing uses physical chart extents, 24px gutters including dilation
def pack(forms):
 dims={}
 for b in forms:
  for c,u in zip(b.chart,b.uv):
   if c not in dims:dims[c]=[]
   dims[c].extend(u)
 bounds={c:(np.min(arr,axis=0),np.ptp(arr,axis=0)) for c,arr in dims.items()}
 def fit(scale):
  free=[(0,0,4096,4096)];placed={}
  for c,(lo,extent) in sorted(bounds.items(),key=lambda a:-max(a[1][1])):
   w,h=np.ceil(extent*scale).astype(int)+26
   choices=[]
   for x,y,W,H in free:
    for rot,i,j in [(0,w,h),(1,h,w)]:
     if i<=W and j<=H:choices.append((min(W-i,H-j),max(W-i,H-j),x,y,i,j,rot))
   if not choices:return
   _,_,X,Y,i,j,rot=min(choices);placed[c]=(X+13,Y+13,rot,lo)
   boxes=[]
   for x,y,W,H in free:
    if x>=X+i or x+W<=X or y>=Y+j or y+H<=Y:boxes.append((x,y,W,H));continue
    if X>x:boxes.append((x,y,X-x,H))
    if Y>y:boxes.append((x,y,W,Y-y))
    if X+i<x+W:boxes.append((X+i,y,x+W-X-i,H))
    if Y+j<y+H:boxes.append((x,Y+j,W,y+H-Y-j))
   free=[a for a in set(boxes) if not any(a!=b and a[0]>=b[0] and a[1]>=b[1] and a[0]+a[2]<=b[0]+b[2] and a[1]+a[3]<=b[1]+b[3] for b in boxes)]
  return placed
 for k in range(240,20,-1):
  placed=fit(k/10)
  if placed:break
 print('density',k/10,'pixels/mm, charts',len(placed))
 for b in forms:
  for j,(c,uv) in enumerate(zip(b.chart,b.uv)):
   x,y,r,lo=placed[c];uv=(np.array(uv)-lo)*k/10
   b.uv[j]=((uv[:,::-1] if r else uv)+[x,y])/4096
 return k/10
