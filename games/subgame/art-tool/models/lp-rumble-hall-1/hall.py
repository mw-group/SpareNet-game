"""The Polar Star, a single-lane ice house. Dimensions are in metres.
Work in (across, length down lane, elevation) and convert to Blender at mesh write."""
import os,sys,bpy,json,random,struct,subprocess,math
from math import sin,cos,sqrt,atan2,pi
from mathutils import Vector
from collections import Counter,defaultdict
P=pi*2
R=random.Random(34917)
D=R.uniform
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def interp(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def average(ps):return tuple(sum(u)/len(ps) for u in zip(*ps))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def uvrect(x=0,y=0,a=1,b=1):return [(x,y),(a,y),(a,b),(x,b)]
U=(0,0,1); DOWN=(0,0,-1); F=(0,-1,0); B=(0,1,0)
def east(x):return (x,0,0)
def key(p):return tuple(round(x,6) for x in p)
class Geometry:
 def __init__(self):
  self.tags=[];self.idx={};self.ps=[];self.polys=[];self.uv=[];self.smooth=[];self.tris=Counter()
 def index(self,p):
  p=key(p)
  if p not in self.idx:
   self.idx[p]=len(self.ps);self.ps.append((p[0],-p[1],p[2]))
  return self.idx[p]
 def face(self,ps,normal,mat='deep',uv=None,smooth=False):
  if uv is None:uv=uvrect()[:len(ps)]
  if callable(uv):uv=[uv(p) for p in ps]
  if len(uv)!=len(ps):raise ValueError((mat,ps,uv))
  a,b,c=map(Vector,ps[:3])
  n=(b-a).cross(c-a)
  if n.dot(Vector(normal))>0:ps=ps[::-1];uv=uv[::-1]
  x,y,w,h=rect[mat]
  self.polys.append([self.index(p) for p in ps])
  self.uv.extend([((x+w*max(0,min(1,u)))/2048,1-(y+h*max(0,min(1,v)))/2048) for u,v in uv])
  self.smooth.append(smooth)
  self.tags.extend([part]*(len(ps)-2))
  self.tris[part]+=len(ps)-2
 def mesh(self,label,name,mat,im):
  me=bpy.data.meshes.new(name)
  me.from_pydata(self.ps,[],self.polys)
  me.update(calc_edges=True)
  if me.validate(verbose=True):raise RuntimeError('invalid mesh')
  tex=me.uv_layers.new(name='UVMap')
  for l,uv in zip(tex.data,self.uv):l.uv=uv
  for p,s in zip(me.polygons,self.smooth):p.use_smooth=s
  ob=bpy.data.objects.new(label,me);bpy.context.scene.collection.objects.link(ob)
  m=bpy.data.materials.new(mat);m.use_nodes=True;m.use_backface_culling=False
  tree=m.node_tree
  n=tree.nodes.new('ShaderNodeTexImage');n.image=im
  tree.nodes.active=n;n.select=True
  tree.links.new(n.outputs[0],tree.nodes.get('Principled BSDF').inputs['Base Color'])
  me.materials.append(m)
  print(label, len(self.ps),sum(self.tris.values()),self.tris)
  return ob
solid=Geometry();lit=Geometry()
face=solid.face
def region(name):
 global part
 part=name
def plan(x0,x1,s0,s1,z=0):return [(x0,s0,z),(x1,s0,z),(x1,s1,z),(x0,s1,z)]
def across(x0,x1,s,z0,z1):return [(x0,s,z1),(x1,s,z1),(x1,s,z0),(x0,s,z0)]
def side(x,s0,s1,z0,z1):return [(x,s0,z1),(x,s1,z1),(x,s1,z0),(x,s0,z0)]
def circuit(ps):
 for i,a in enumerate(ps):yield i,a,ps[(i+1)%len(ps)]
def band(a,b,center,mat='brass',y0=0,y1=1,cyclic=False,shade=False):
 for i,p,q in circuit(a):
  j=(i+1)%len(a)
  ps=[p,q,b[j],b[i]]
  mid=average(ps); target=sub(mid,center)
  if not cyclic:target=(target[0],target[1],0)
  face(ps,target,mat,uvrect(i/len(a),y0,(i+1)/len(a),y1),shade)
def apronUV(p):return (.5+p[0]/9.192,(-.065-p[1])/8.93)
def ground():
 region('foundation')
 # reserve a hole for the machine plinth
 for a,b in [(-4.596,1.14),(1.56,4.596)]:
  for s,t in zip([-8.995,-2.35,-.85],[-2.35,-.85,-.065]):
   face(plan(a,b,s,t),U,'approach',apronUV)
 for s,t in [(-8.995,-2.35),(-.85,-.065)]:
  face(plan(1.14,1.56,s,t),U,'approach',apronUV)
 face(across(-4.596,4.596,-8.995,-.1,0),F,'deep')
 face(across(-4.596,4.596,-.065,-.1,0),B,'deep')
 for k in (-1,1):
  face(side(k*4.596,-8.995,-.065,-.1,0),east(k),'deep')
 # solid foul-line strip, .005 above floor
 face(plan(-4.6,4.6,-.055,-.005,.005),U,'maple')
 face(across(-4.6,4.6,-.055,-.095,.005),F,'maple')
 face(across(-.864,.864,-.005,-.095,.005),B,'maple')
 for k in (-1,1):
  face(side(k*4.6,-.055,-.005,-.095,.005),east(k),'maple')
  face(across(k*.864,k*4.6,-.005,0,.005),B,'brass')
  face(across(k*.864,k*4.596,23.495,-.1,0),B,'deep')
  face(side(k*4.596,-.005,23.495,-.1,0),east(k),'deep')
  for a,b in [(-.005,17.43),(17.57,17.6),(20.55,23.495)]:
   face(side(k*.864,a,b,-.1,0),east(-k),'deep')
def walks(k):
 region('boardwalk')
 def floor(x0,x1,s,t):
  face(plan(k*x0,k*x1,s,t),U,'walk',uv)
 def area(a,b,x):
  # notch around each gate jamb / kickback 
  intervals=[(a,b,.864)]
  for s,t,edge in [(17.43,17.57,.96),(17.6,20.55,.90)]:
   items=[]
   for p,q,u in intervals:
    if p>=t or q<=s:items.append((p,q,u));continue
    if p<s:items.append((p,s,u))
    items.append((max(p,s),min(t,q),edge))
    if q>t:items.append((t,q,u))
   intervals=items
  for p,q,u in intervals:floor(u,x,p,q)
 for r in range(3):
  def uv(p):return (abs(p[0])-.864)/1.536,1-(p[1]-7.8*r+.005)/7.8
  area(7.8*r-.005,(r+1)*7.8-.005,2.042)
  for j in range(4):
   i=r*4+j; s=1+1.95*i
   a=s-1.005;b=s+.945
   floor(2.042,2.4,a,s-.295);floor(2.042,2.4,s+.295,b)
   for delta,rad,ht,fwd,lim in [(0,.105,D(.35,.487),0,(-.118,.118)),(-.191,.059,D(.121,.234),-.055,(-.295,-.118)),(.188,.061,D(.17,.266),.05,(.118,.295))]:
    center=2.207+D(-.052,.052)
    if not delta:
     center=2.211+D(-.022,.022)
     if k==1 and i==7:center=2.265395
     if k==-1 and i==11:center=2.264
    incline=(k<0 and i==11 and not delta)
    wing=(i==0 and delta<0) or (i==11 and delta>0)
    # 5-sided amethysts, each let into a cut socket
    lo,hi=s+lim[0],s+lim[1]
    outer=[(2.042,lo),(2.4,lo),(2.4,(lo+hi)*.5),(2.4,hi),(2.042,hi)]
    base=[];head=[]
    for n,(x,y) in enumerate(outer):
     ang=[-2.18,-.98,0,.98,2.18][n]
     X=center+rad*cos(ang);Y=s+delta+rad*sin(ang)
     if i==0 and not delta:Y=max(.917089,Y)
     if i==11 and not delta:Y=s+.093371*sin(ang)/sin(.98)
     base.append((X*k,Y,-.025925 if not delta else 0))
     head.append(((X+(.091415 if incline else -.046))*k,Y+fwd,ht*D(.563,.81)))
    if wing:
     floor(2.042,2.4,lo,hi)
     continue
    tip=((center+(.155 if incline else -.073))*k,s+delta+fwd*1.06,ht)
    for n,p,q in circuit(base):
     nn=(n+1)%5
     ps=[(*outer[n],0),(*outer[nn],0)]
     ps=[(x*k,y,z) for x,y,z in ps]+[q,p]
     face(ps,U,'walk',uv)
     m='gem%d%d'%(j%2,[1,2,1,2,0][n])
     vec=sub(average([p,q]),(k*center,s+delta,0))
     lit.face([p,q,head[nn],head[n]],vec,m,uvrect(0,1,1,.25))
     lit.face([head[n],head[nn],tip],add(vec,(0,0,.08)),m,[(0,.25),(1,.25),(.5,0)])
 def uv(p):return (abs(p[0])-.864)/1.536,1-(p[1]-23.395)/7.8
 floor(.864,2.4,23.395,23.495)
def stacks(k):
 region('seracs')
 # Two ridges rise out of a shared seam of wind-scoured snow.
 bounds=[-.005]+[1.65+1.3*i+D(-.1,.1) for i in range(17)]+[23.495]
 for rear in (False,True):
  for i,(s0,s1) in enumerate(zip(bounds,bounds[1:])):
   fixed=not rear and i%2==0 and i<=14
   s=1+1.3*i if fixed else (s0+s1)*.5+D(-.08,.08)
   H=(D(3.956,4.39) if fixed else D(1.32,3.4)) if not rear else D(2.6,4.48)
   if i==0 and k==1 and rear:H=4.494514
   x=3.68 if rear else 2.835
   edge=3.26 if rear else 2.4;outer=4.085 if rear else 3.26
   L=edge+D(.087,.184);M=outer-D(.06,.147)
   z=D(.095,.218)
   # clockwise footprint in plan; diagonal returns at both ends 
   low=[(x,s0+.061),(M,s+.52*(s0-s)),(M,s+.62*(s1-s)),(x,s1-.061),(L,s+.51*(s1-s)),(L,s+.53*(s0-s))]
   base=[(a*k,b,z*D(.65,1.24)) for a,b in low]
   # a shared central snow line, outer snow apron and contact occlusion
   rim=[(x,s0),(outer,s0),(outer,s1),(x,s1),(edge,s1),(edge,s0)]
   rim=[(k*a,b,0) for a,b in rim]
   # undulating snow lip turns up against each prism
   lip={t: add(interp(rim[t],base[t],.53),(0,0,.097+.048*sin(i*4+t))) for t in [0,3,4,5]}
   for n,p,q in circuit(base):
    j=(n+1)%6
    if not rear and n in (3,4,5):
     high=[lip[n],lip[j],q,p]
     lowrim=[rim[n],rim[j],lip[j],lip[n]]
     face(lowrim,U,'snow',uvrect(.03,.98,.93,.55))
     face(high,U,'snow',uvrect(.03,.55,.93,.035))
    elif not rear and n in (0,2):
     # end triangular fan at the edge of the bank
     v=[rim[n],rim[j],q,p]
     if n==0:v=[rim[j],q,p,lip[0],rim[n]]
     if n==2:v=[rim[n],p,q,lip[3],rim[j]]
     for t in range(1,4):face([v[0],v[t],v[t+1]],U,'snow',[(.03,.68),(.89,.09*t),(.68,.175*t)])
    else:face([rim[n],rim[j],q,p],U,'snow',uvrect(.03,.63,.9,.045))
   # hand-cut off-axis growth and angled summit
   a=D(-.30,.265);b=D(-.385,.385);scale=D(.6,.935)
   height=H*D(.65,.805)
   if fixed:a=.026;b=D(-.09,.09);height=3.612
   slope=D(-.62,.56);slopeY=D(-.56,.56)
   mid=[];top=[]
   for n,(xx,yy) in enumerate(low):
    shift=scale*(1 if n%2 else .944)
    u=x+a+shift*(xx-x); v=s+b+shift*(yy-s)
    dz=height+(xx-x)*slope+(yy-s)*slopeY+D(-.132,.132)
    dz=min(H-.188,dz)
    h=H*(.23+.105*(n%2))
    w=x+(xx-x)*.922+a*.38;t=s+(yy-s)*.93+b*.44
    if fixed and n in (4,5):w=u=L;v=t=yy;dz=3.627
    if fixed and n in (0,3):w=x;u=x+.05
    u=min(outer-.025,max(edge+.025,u)); w=min(outer-.024,max(edge+.024,w))
    t=min(s1-.048,max(s0+.048,t)); v=min(s1-.055,max(s0+.055,v))
    mid.append((k*w,t,h));top.append((k*u,v,dz))
   apex=(max(edge+.032,min(outer-.044,x+a+D(-.325,.31)))*k,min(s1-.03,max(s0+.032,s+b+D(-.294,.33))),H)
   shift=R.randrange(3)
   for n,p,q in circuit(base):
    j=(n+1)%6
    m='ice'+str(R.choice([[1,7,5],[4,6,3],[2,0,4],[1,7,5],[0,4,6,3],[2,0,6]][(n+shift)%6]))
    norm=sub(average((p,q)),(k*x,s,z))
    face([p,q,mid[j],mid[n]],norm,m,uvrect(0,1,1,.668))
    if fixed and n==4:
     # recesses cut out of the front facet for each cable splice
     z1=2.80+.5796875*(L/2.6)**2
     cuts=[(s-.083,s+.083,z1-.083,z1+.083)]
     if i//2 in (0,1,3,4,6,7):
      z2=3.417+.105*(L/2.6)**2
      cuts.insert(0,(s-.22,s-.10,z2-.06,z2+.06))
     def tex(p):
      u=(p[1]-mid[n][1])/(mid[j][1]-mid[n][1]);lowh=mid[n][2]*(1-u)+mid[j][2]*u
      return (u,.235+.433*(3.627-p[2])/(3.627-lowh))
     def bottom(a):return mid[n][2]+(mid[j][2]-mid[n][2])*(a-mid[n][1])/(mid[j][1]-mid[n][1])
     def rectface(a,b,lo=None,hi=3.627):
      pts=side(L*k,a,b,lo or 0,hi)
      if not lo:pts[2]=(L*k,b,bottom(b));pts[3]=(L*k,a,bottom(a))
      face(pts,norm,m,tex)
     prev=mid[j][1]
     for a0,b0,l,h in cuts:
      rectface(prev,a0);rectface(a0,b0,hi=l);rectface(a0,b0,h);prev=b0
     rectface(prev,mid[n][1])
    else:face([mid[n],mid[j],top[j],top[n]],norm,m,uvrect(0,.668,1,.235))
    face([top[n],top[j],apex],add(norm,(0,0,.41)),m,[(0,.235),(1,.235),(.5,.008)])
   if fixed:mounts[i//2][k]=L
 for a,b in zip(bounds,bounds[1:]):
  face(plan(k*4.085,k*4.596,a,b),U,'walk',uvrect(.666,.9,.332,.7))
mounts=[{} for i in range(8)]
def cabinet():
 region('return')
 x,s=1.35,-1.6
 def ring(rx,ds,r,h):
  a=[]
  for l,b,c in [(1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,1.5*pi)]:
   for i in range(5):
    t=c+i*pi/8
    a.append((x+(rx-r)*l+r*cos(t),s+(ds-r)*b+r*sin(t),h))
  return a
 rings=[]
 # deep indigo cast pedestal, plated feet, gently flared enamel shell
 for h,rad,l,r,v in [(0,.21,.75,.083,0),(.024,.21,.75,.083,.05),(.051,.204,.74,.08,.1),(.082,.186,.712,.068,.164),(.114,.19,.723,.074,.227),(.238,.203,.738,.084,.475),(.402,.21,.75,.092,.804),(.473,.206,.746,.087,.946),(.499,.196,.738,.077,.998)]:
  a=ring(rad,l,r,h)
  if not rings:
   for i,(u,t) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
    for j in range(i*5,i*5+4):
     face([(x+u*.21,s+t*.75,0),a[j],a[j+1]],U,'approach',apronUV)
  else:
   for i,p,q in circuit(rings[-1]):
    j=(i+1)%len(a)
    ps=[p,q,a[j],a[i]]
    norm=sub(average(ps),(x,s,h));norm=(*norm[:2],0)
    if i in [4,14]:
     face(ps,norm,'nose',uvrect(.8 if i==4 else .2,1-p[2]/.611,.2 if i==4 else .8,1-h/.611),True)
    elif i in [9,19]:face(ps,norm,'cab',uvrect(1 if i==9 else 0,1-p[2]/.611,0 if i==9 else 1,1-h/.611),True)
    else:
     j=i%5
     u,v={0:(1,.8),1:(.2,0),2:(0,.2),3:(.8,1)}[i//5]
     face(ps,norm,'nose',uvrect(u+(v-u)*j/4,1-p[2]/.611,u+(v-u)*(j+1)/4,1-h/.611),True)
  rings.append(a)
 # walnut gunwale, double brass and ivory rim. Top folds into a trough.
 for h,rad,l,r,mat,v,w in [
 (.509,.2,.742,.079,'brass',.6,.22),(.52,.199,.74,.077,'brass',.24,.57),
 (.544,.196,.737,.075,'maple',.89,.15),(.557,.188,.733,.071,'maple',.17,.08),
 (.567,.182,.727,.067,'brass',.52,.27),(.581,.178,.72,.063,'snow',.093,.48),
 (.595,.165,.71,.062,'snow',.47,.6),(.595,.132,.68,.055,'snow',.61,.34),
 (.621,.106,.665,.05,'maple',.84,.22),(.639,.090,.65,.038,'brass',.52,.23),
 (.624,.078,.638,.036,'brass',.245,.63),(.6,.073,.634,.036,'deep',.3,.75)]:
  b=ring(rad,l,r,h)
  for i,p,q in circuit(a):
   j=(i+1)%len(a)
   ps=[p,q,b[j],b[i]];m=average(ps)
   tang=Vector(sub(q,p));d=Vector(sub(b[i],p))
   norm=tang.cross(d)
   face(ps,norm,mat,uvrect(i/20,v,(i+1)/20,w),True)
  a=b
 center=(x,s,.600)
 for i,p,q in circuit(a):
  face([center,p,q],U,'bed',lambda v:((v[1]+2.30)/1.4,.5+(v[0]-x)/.146))
 # seam placed away from the near left viewing position
 region('three resin balls')
 for j in range(3):
  pos=(x,-2.10+.35*j,.7085)
  heading=[-2.26,-2.57,-2.33][j]
  n=20;m=12
  def point(i,k):
   a=heading+(i/n-.5)*P;t=pi*k/m
   return add(pos,(.1085*cos(a)*sin(t),.1085*sin(a)*sin(t),.1085*cos(t)))
  for k in range(m):
   for i in range(n):
    ns=[(i,k),(i+1,k),(i+1,k+1),(i,k+1)]
    if k==0:ns.pop(1)
    if k==m-1:ns.pop()
    ps=[point(*ij) for ij in ns]
    face(ps,sub(average(ps),pos),'ball'+str(j),[((i+.5 if b in [0,m] else a)/n,b/m) for a,b in ns],True)
def gutter(k):
 region('gutter caps')
 for i in range(6):
  # exact .012 chamfer of the struck face
  a=i*3+.01;b=min(i*3+2.99,17.43)
  path=[(.765,.043,.48),(.777,.055,.33),(.843,.055,.177),(.855,.043,.072),(.855,-.043,.01),(.843,-.055,.98),(.777,-.055,.85),(.765,-.043,.76)]
  def line(s,f):
   return [((x+(max(.777,min(.843,x))-x)*f)*k,s,z+(max(-.043,min(.043,z))-z)*f) for x,z,_ in path]
  la,lb,lc,ld=line(a,1),line(a+.012,0),line(b-.012,0),line(b,1)
  for n,p,q in circuit(lb):
   j=(n+1)%8
   d=sub(average([p,q]),(.81*k,a+.012,0))
   face([p,lc[n],lc[j],q],d,'rail',uvrect(0,path[n][2],1,path[j][2] if n!=4 else 0))
   for A,C,sgn in [(lb,la,-1),(lc,ld,1)]:
    ps=[A[n],A[j],C[j]]+([] if C[n]==C[j] else [C[n]])
    face(ps,add(d,(0,sgn,0)),'brass',uvrect(.34,.36,.61,.66)[:len(ps)])
  for v,h in ([(la,F)] if i==5 else [(la,F),(ld,B)]):face([v[i] for i in [0,2,4,6]],h,'deep')
def gate():
 region('pinsetter')
 # crown and facade as one arched piece. Split returns fit the flat approach
 def uv(p):return .5+p[0]/2.26,(1.695-p[2])/1.825
 def crown(u):return 1.695-.038*u*u-.39*max(0,(u-.6)/.53)**2.6
 for k in [-1,1]:
  path=[(0,.9975),(.76,.9975),(.76,-.13),(.864,-.13),(.864,0),(.96,0),(.96,.9975),(1.03,1.021),(1.092,1.069),(1.124,1.141),(1.13,crown(1.13))]
  path+=[(u,crown(u)) for u in (1.10,1.05,1.0,.94,.88,.8,.71,.6,.47,.32,.16,0)]
  def mk(depth):return [(x*k,depth,h-(.076 if idx>=10 else 0)) for idx,(x,h) in enumerate(path)]
  a,b=mk(17.43),mk(17.57)
  for v,normal in [(a,F),(b,B)]:
   # triangle strip across the header
   top=list(range(len(v)-1,9,-1))
   idx=1
   for ii,j in zip(top,top[1:]):
    if ii==len(v)-1: face([v[0],v[1],v[ii]],normal,'showcard',uv)
    if path[ii][0]>=.94 and idx==1:
     face([v[1],v[6],v[ii]],normal,'showcard',uv);idx=6
    if path[ii][0]>=1.05 and idx==6:
     face([v[6],v[7],v[ii]],normal,'showcard',uv);idx=7
    face([v[idx],v[ii],v[j]],normal,'showcard',uv)
   face([v[7],v[8],v[10]],normal,'showcard',uv)
   face([v[8],v[9],v[10]],normal,'showcard',uv)
   if normal==F:
    # butt joint with the chamfered end of the last cap
    for x0,x1,lo,hi in [(.76,.777,-.13,.055),(.843,.864,-.13,.055),(.777,.843,-.13,-.043),(.777,.843,.043,.055),(.864,.96,0,.055),(.76,.96,.055,.9975)]:
     face(across(k*x0,k*x1,17.43,lo,hi),normal,'showcard',uv)
   else:
    for f in [(1,2,3),(1,3,4),(1,4,5,6)]:
     face([v[t] for t in f],normal,'showcard',uv)
  # rolled snowy roof over the header, with a small overhang at each edge
  prev=None
  for i in range(10,len(path)):
   x,z=path[i]
   cap=[a[i],(k*x,17.399,z-.051),(k*x,17.404,z-.026),(k*x,17.443,z),(k*x,17.566,z),(k*x,17.604,z-.033),b[i]]
   if prev:
    for n,(y0,y1) in enumerate(zip([.01,.198,.356,.5,.63,.78],[.198,.356,.5,.63,.78,.98])):
     target=(k*x*.4,(-1 if n<3 else 1 if n>3 else 0),(-.46 if n in (0,5) else .5))
     face([prev[n],cap[n],cap[n+1],prev[n+1]],target,'snow',uvrect(abs(prev[0][0])*.86,y0,x*.86,y1),True)
   else:
    for t in [(0,1,2),(0,2,3),(0,3,4),(0,4,6),(6,4,5)]:face([cap[q] for q in t],east(k),'snow',lambda p:((p[1]-17.396)/.22,.66-(z-p[2])*8))
   prev=cap
  for i in range(10):
   if i==4:continue
   (x,z),(u,h)=path[i:i+2]
   normal=((h-z)*k,0,x-u)
   material='brass' if i in [0,1,6,7,8,9] else 'deep'
   face([a[i],a[i+1],b[i+1],b[i]],normal,material,uvrect(.01,.28,.92,.73))
  # kickback linings, cap and dark blue side returns
  for l,r in [(17.6,20.4),(20.5,20.55)]:
   face(side(k*.78,l,r,-.15,1.15),east(-k),'deep')
  face(side(k*.90,17.6,20.55,0,1.15),east(k),'deep')
  face(plan(k*.78,k*.90,17.6,20.55,1.15),U,'rail')
  face(across(k*.78,k*.9,17.6,0,1.15),F,'rail')
  face(across(k*.78,k*.864,17.6,-.15,0),F,'deep')
  face(across(k*.78,k*.9,20.55,0,1.15),B,'deep')
  face(across(k*.78,k*.864,20.55,-.15,0),B,'deep')
  face(plan(k*.78,k*.864,17.6,20.55,-.15),DOWN,'deep')
  face(side(k*.864,17.6,20.55,-.15,-.1),east(k),'deep')
 # ball cushion and pit
 for a,b in [(-.25,.15),(.25,1.15)]:face(across(-.78,.78,20.4,a,b),F,'stop')
 face(across(-.78,.78,20.36,.15,.25),F,'maple')
 for h,n in [(.15,DOWN),(.25,U)]:face(plan(-.78,.78,20.36,20.4,h),n,'stop')
 face(across(-.78,.78,20.5,-.25,1.15),B,'stop')
 face(plan(-.78,.78,20.4,20.5,1.15),U,'maple')
 face(plan(-.78,.78,20.4,20.5,-.25),DOWN,'stop')
 for k in (-1,1):face(side(.78*k,20.4,20.5,-.25,-.15),east(k),'stop')
 face(plan(-.8,.8,19.3,20.6,-.281),U,'stop')
 face(plan(-.8,.8,19.3,20.6,-.331),DOWN,'stop')
 for x in (-.8,.8):face(side(x,19.3,20.6,-.331,-.281),east(x),'maple')
 for s,n in [(19.3,F),(20.6,B)]:face(across(-.8,.8,s,-.331,-.281),n,'maple')
def canopy(i):
 def string(upper=False):
  region('festoon')
  s=1+2.6*i-(.16 if upper else 0.)
  # horizontal seat of each brass ferrule is also a splice in the cable
  a,b=-mounts[i][-1],mounts[i][1]
  def z(x):return (3.417+.105*(x/2.6)**2) if upper else 2.80+.5796875*(x/2.6)**2
  seats=[-1.51,1.51] if upper else [-2.08,-1.04,0,1.04,2.08]
  def cable(x,h,r):return [(x,s-r,h-r),(x,s+r,h-r),(x,s+r,h+r),(x,s-r,h+r)]
  rad=.011 if upper else .015
  def connect(A,C,m,y1=.02,y2=.99):
   for n,p,q in circuit(A):
    j=(n+1)%len(A)
    ps=[p,q,C[j],C[n]];mid=average(ps)
    nh=sub(mid,average(A+C))
    face(ps,nh,m,uvrect(.0,y1,1,y2) if m=='rope' else uvrect(.01,n/len(A),.99,(n+1)/len(A)))
  stations=[]
  for x,dx in [(a,1),(b,-1)]:
   for off,r in [(0,.06 if upper else .083),(.043,.052 if upper else .072),(.071,.031),(.111,rad)]:
    C=cable(x+dx*off,z(x),r)
    if off:connect(stations[-1],C,'brass')
    stations.append(C)
  start,end=stations[3],stations[-1]
  for j,x in enumerate(seats+[None]):
   target=cable(x-.018,z(x),rad) if x!=None else end
   left=start[0][0];right=target[0][0]
   n=max(1,round((right-left)/.55))
   for k in range(1,n+1):
    xx=left+(right-left)*k/n
    C=target if k==n else cable(xx,z(xx),rad)
    connect(start,C,'rope');start=C
   if x is None:break
   start=cable(x+.018,z(x),rad)
   for m in range(1,4):
    l=(m+1)%4
    face([target[m],target[l],start[l],start[m]],sub(target[m],(target[m][0],s,z(x))),'brass')
   foot=[target[0],start[0],start[1],target[1]]
   # circular lantern tied into rectangular wire opening
   def ring(radius,h,n=8):
    return [(x+radius*cos(P*t/n-3*pi/4),s+radius*sin(P*t/n-3*pi/4),h) for t in range(n)]
   h=z(x)-rad
   ringA=ring(.083 if upper else .042,h-(.079 if upper else .036))
   for m,p,q in circuit(foot):
    for ps in [[p,q,ringA[2*m+1]],[p,ringA[2*m+1],ringA[2*m]],[q,ringA[(2*m+2)%8],ringA[2*m+1]]]:
     norm=sub(average(ps),(x,s,h-.034))
     face(ps,norm,'brass',lambda v: ((v[0]-x)*4.8+(v[1]-s)*2.5+.5,(h-v[2])/(.08 if upper else .036)))
   if upper:
    # pendant cut from the matching glacial facets 
    head=ring(.128,h-.16)
    tip=(x+D(-.06,.06),s+D(-.018,.007),h-D(.403,.625))
    for n,p,q in circuit(ringA):
     l=(n+1)%8
     vec=sub(average([p,q]),(x,s,h-.079))
     m='ice'+str([2,0,4,3,6,2,0,6][n])
     face([p,q,head[l],head[n]],vec,m,uvrect(0,.42,1,.236))
     face([head[n],head[l],tip],add(vec,(0,0,-.048)),m,[(0,.236),(1,.236),(.5,.01)])
   else:
    base=ring(.045,h-.054)
    band(ringA,base,(x,s,h),'brass',.14,.82)
    A=base
    for radB,dh,y0,y1 in [(.062,.085,.02,.3),(.068,.122,.3,.53),(.048,.163,.53,.79),(0,.182,.79,.995)]:
     C=ring(radB,h-dh)
     for m,p,q in circuit(A):
      ps=[p,q,C[(m+1)%8]]+([C[m]] if radB else [])
      lit.face(ps,sub(average(ps),(x,s,h-.122)),'lamp'+str([0,1,2,0,1][j]),uvrect(m/8,y0,(m+1)/8,y1)[:len(ps)],True)
     A=C
 string()
 if i in (0,1,3,4,6,7):string(True)
def build():
 global rect
 if 'reuse' not in sys.argv:
  subprocess.run(['python3','paint.py'],check=True)
 rect=json.load(open('tmp/rect.json'))
 im=bpy.data.images.load(os.path.abspath('tmp/Aurora.jpg'))
 ground()
 for k in (-1,1):
  walks(k);stacks(k);gutter(k)
 cabinet()
 gate()
 for i in range(8):canopy(i)
 main=solid.mesh('hard','hard','solid',im)
 lamps=lit.mesh('hard-light','hard.001','lit_shine',im)
 print('total',sum(solid.tris.values())+sum(lit.tris.values()))
