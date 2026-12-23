"""Geometry in survey coordinates X, depth toward the street, elevation."""
import numpy as np
from math import *
from collections import defaultdict, Counter
from paint import rect,uv,layout

A=lambda p: np.array(p,dtype=float)
def mix(a,b,t):return tuple(A(a)*(1-t)+A(b)*t)
def clean(p):return tuple(round(float(i),5) for i in p)
def dist(a,b):return np.linalg.norm(A(b)-a)
def loop(l):return zip(l,l[1:]+l[:1])
F=(0,1,0);B=(0,-1,0);Z=(0,0,1);D=(0,0,-1);R=(1,0,0);L=(-1,0,0)
def tile(k):
 return rect(k) if isinstance(k,str) else rect(*k) if isinstance(k,tuple) and isinstance(k[0],str) else k
class Form:
 def __init__(self,name):
  self.attachments=[];self.name=name;self.v=[];self.f=[];self.t=[];self.guess=[];self.lookup={}
 def vertex(self,p):
  p=clean(p)
  if p not in self.lookup:
   self.lookup[p]=len(self.v);self.v.append(p)
  return self.lookup[p]
 def face(self,p,tex,hint=None):
  p=[self.vertex(a) for a in p];tex=tile(tex)
  assert len(p)==len(tex),(self.name,p,tex)
  order=list(dict.fromkeys(p))
  if len(order)<3:return
  self.f.append(order);self.t.append([tex[p.index(i)] for i in order]);self.guess.append(hint)
 def project(self,p,k,axes=(0,2),box=None,hint=None,span=(0,0,1,1)):
  ab=A(p)[:,axes]
  x,z,X,H=box if box is not None else (*ab.min(0),*ab.max(0))
  u,v,U,V=span
  self.face(p,[uv(k,u+(a-x)/(X-x)*(U-u),v+(b-z)/(H-z)*(V-v)) for a,b in ab],hint)
 def band(self,a,b,k,hint=None,n=1):
  for i in range(n):
   j=i/n;t=(i+1)/n
   tex=tile(k)
   self.face([mix(a[0],a[1],j),mix(a[0],a[1],t),mix(b[0],b[1],t),mix(b[0],b[1],j)],tex,hint)
 def sew(self,a,b,k,closed=False,hint=None):
  assert len(a)==len(b)
  for i in range(len(a) if closed else len(a)-1):
   j=(i+1)%len(a)
   self.face([a[i],a[j],b[j],b[i]],k(i) if callable(k) else k,hint)
 def stats(self,debug=False):
  ed=defaultdict(list)
  for i,f in enumerate(self.f):
   for a,b in loop(f):ed[min(a,b),max(a,b)].append((i,a<b))
  graph=defaultdict(list)
  for e,l in ed.items():
   if len(l)>2: print(self.name,'non-manifold',self.v[e[0]],self.v[e[1]])
   if len(l)==2:
    (i,x),(j,y)=l;graph[i].append((j,x==y));graph[j].append((i,x==y))
  done=set();self.shells=0
  for st in range(len(self.f)):
   if st in done:continue
   self.shells+=1; sign={st:1};todo=[st];score=0
   while todo:
    i=todo.pop();done.add(i)
    if self.guess[i] is not None:
     coords=A([self.v[q] for q in self.f[i]])
     # permutation to Blender reverses handedness
     score-=sign[i]*np.dot(np.sum(np.cross(coords,np.roll(coords,-1,axis=0)),0),self.guess[i])
    for j,flip in graph[i]:
     v=sign[i]*(-1 if flip else 1)
     if j in sign:assert sign[j]==v,(i,j,sign[j],v,flip,sign[i],graph[i],graph[j])
     else:sign[j]=v;todo.append(j)
   if score==0: print(self.name,'orientation?',self.v[self.f[st][0]])
   for i,s in sign.items():
    if s*(1 if score>=0 else -1)<0:self.f[i].reverse();self.t[i].reverse()
  self.tris=sum(len(p)-2 for p in self.f)
  open_=[(self.v[a],self.v[b]) for (a,b),l in ed.items() if len(l)==1]
  if debug:
   for a,b in open_:
    if max(a[2],b[2])>-.05:print(a,b)
  print(self.name,self.tris,'tri',self.shells,'shells',len(open_),'boundary',np.round(np.min(self.v,0),3),np.round(np.max(self.v,0),3))
  return self
def segment(k,i,n,v=0,V=1):
 return (k,i/n,v,(i+1)/n,V)
lip=('frieze',0,.75,1,1)
roll=('frieze',0,0,1,.28)
leafband=('frieze',0,.27,1,.75)
brass=('bronze',0,.49,1,.73)
def floor():
 m=Form('floor')
 # Quadrants share the bevel seam. A half-turn preserves the checkerboard.
 for x in (-3,0):
  for y in (-3,0):
   p=[(x,y,0),(x+3,y,0),(x+3,y+3,0),(x,y+3,0)]
   m.face(p,rect('floor')[2:]+rect('floor')[:2] if x!=y else 'floor',Z)
 ring=[(-3,-3),(0,-3),(3,-3),(3,0),(3,3),(0,3),(-3,3),(-3,0)]
 m.sew([(x,y,-.45) for x,y in ring],[(x,y,0) for x,y in ring],('cap',0,.5,1,1),True)
 return m
def pillar():
 m=Form('pillar');n=10;last=None
 for z,r,k in [(-1,.71,None),(.26,.71,'foot'),(.44,.65,roll),(.54,.52,'lip'),(.68,.58,'cord'),(.79,.452,roll),(3.31,.413,'shaft'),(3.44,.565,'cord'),(3.6,.52,roll),(3.785,.666,leafband),(4.31,.75,'wings'),(4.4,.695,lip)]:
  ring=[(r*sin(2*pi*i/n),r*cos(2*pi*i/n),z) for i in range(n)]
  def pick(i):
   if k=='shaft':
    a=[.45,.23,.13,.2,.32,.33,.42,.7,.86,.69,.45]
    return ('column',a[i]-.105,0,a[i]+.105,1)
   if k=='lip':return lip
   if k=='wings':return segment(k,(i+2)%5,5,.05,.88)
   if k=='foot':return segment(k,i%5,5)
   if k=='cord':return segment(k,i%5,5)
   return segment(k[0],i%3,3,k[2],k[4]) if isinstance(k,tuple) else k
  if last:m.sew(last,ring,pick,True)
  last=ring
 m.project(last,'cap',(0,1),hint=Z)
 return m
def hand():
 m=Form('hand')
 # two ridged faces, feather tip and a broad round counterweight
 xy=[(-.056,-.18),(-.099,-.09),(-.046,.07),(-.1,.43),(-.062,.71),(.071,.9),(.1,.53),(.062,.285),(.038,.067),(.095,-.09),(.04,-.18)]
 a=[(x,.025,z) for x,z in xy];b=[(x,-.025,z) for x,z in xy]
 for p,H in [(a,F),(b,B)]:
  m.project(p,'jamb',(0,2),hint=H)
 m.sew(a,b,('bronze',0,.72,.4,.87),True)
 return m
def stairs():
 m=Form('stairs')
 xs=[-1.5,-.85,.85,1.5]
 paths=[(2,-1.2)]; kinds=[]
 for i in range(10):
  y=2-i*.4;z=(i+1)*.34
  if i in (0,3,6,9):
   paths.extend([(y,z),(y-.4,z)]); kinds.extend(['riser','cap']);continue
  paths.extend([(y,z-.065),(y-.054,z),(y-.4,z)])
  kinds.extend(['riser','cord','cap'])
 for i,((y,z),(Y,H)) in enumerate(zip(paths,paths[1:])):
  for j,(x,X) in enumerate(zip(xs,xs[1:])):
   if j==1:
    k=[('velvet',0,0,1,.413),('cord',0,.4,1,1),('velvet',0,.52,1,1)][['riser','cord','cap'].index(kinds[i])]
   else:
    k=[('riser',.08,0,.48,1),('frieze',.13,.91,.54,1),('cap',.03,.515,.325,.98)][['riser','cord','cap'].index(kinds[i])]
   if i==0:k=('shadow',0,0,.62,1)
   m.face([(x,y,z),(X,y,z),(X,Y,H),(x,Y,H)],k,Z if kinds[i]!='riser' else F)
 for x,X in zip(xs,xs[1:]):
  m.face([(x,-2,-1.2),(X,-2,-1.2),(X,-2,3.4),(x,-2,3.4)],'old',B)
 for s in [-1,1]:
  x=1.5*s;t=1.74*s
  outer=[(2.2,-1.2),(2.2,.42),(2.11,.57),(-1.64,3.84),(-1.76,3.9),(-2,3.9),(-2,3.4),(-2,-1.2)]
  inner=outer[:7]+paths[-2::-1]
  cut=inner.index((0.,1.7)) if (0.,1.7) in inner else min(range(7,len(inner)),key=lambda i:abs(inner[i][0])+.1*abs(inner[i][1]-1.7))
  mid=mix((x,*outer[2]),(x,*outer[3]),.5)
  for pts in (inner[:3]+[mid[1:]]+inner[cut:], [mid[1:]]+inner[3:cut+1]):
   m.project([(x,y,z) for y,z in pts],'old',(1,2),hint=(-s,0,0))
  # Faceted outer cheek with a moulded top edge
  border=[(2.2,.24),(2.02,.36),(-1.71,3.62),(-1.81,3.68),(-2,3.68)]
  lo=[(t,y,z) for y,z in border];hi=[(t,y,z) for y,z in outer[1:6]]
  lo.insert(2,mix(lo[1],lo[2],.5));hi.insert(2,mix(hi[1],hi[2],.5))
  m.sew(lo,hi,roll)
  toe=(t,.18,-1.2)
  for p in [[(t,*outer[0])]+lo[:3]+[toe],[toe]+lo[2:]+[(t,y,z) for y,z in outer[6:]]]:
   m.project(p,'sun' if s<0 else 'old',(1,2),hint=(s,0,0))
  for i in range(len(outer)-1):
   y,z=outer[i];Y,H=outer[i+1]
   # matching split at the ends
   p=[(x,y,z),(x,Y,H),(t,Y,H),(t,y,z)]
   if i==0:p.insert(3,(t,2.2,.24))
   if i==5:p.insert(3,(t,-2,3.68))
   if i==2:
    m.sew([p[0],mid,p[1]],[p[3],hi[2],p[2]],('frieze',.06,.78,.94,.98))
   elif i in (0,5,6): m.project(p,'column' if i!=6 else 'old',(0,2))
   else:m.face(p,('frieze',0,.735,1,1))
 return m
def gallery():
 m=Form('gallery')
 xy=[(0,3.4),(2.22,3.4),(2.22,3.1),(1.98,3.0),(1.91,3.24),(0,3.24)]
 for i,((y,z),(Y,H)) in enumerate(loop(xy)):
  for j in [-3,0]:
   k=['oak',('beam',0,.31,1,.683),brass,'beam','oak',('beam',0,.05,1,.34)][i]
   if i==4:k=('oak',1,0,0,1)
   t=tile(k)
   if j==0:t=[t[1],t[0],t[3],t[2]]
   m.face([(j,y,z),(j+3,y,z),(j+3,Y,H),(j,Y,H)],t,Z if i==0 else None)
 for s in [-1,1]:m.project([(s*3,y,z) for y,z in xy],'beam',(1,2),hint=(s,0,0))
 # One continuous brass handrail, flat underside seats the spindles.
 section=[(2.034,4.255),(2.206,4.255),(2.22,4.33),(2.12,4.39),(2.02,4.33)]
 a,b=[[(x,y,z) for y,z in section] for x in (-3,3)]
 m.sew(a,b,lambda i:('bronze',0,[.69,.39,.73,.73,.82][i],1,[.995,.55,.956,.966,.99][i]),True)
 m.project(a,'bronze',(1,2),hint=L);m.project(b,'bronze',(1,2),hint=R)
 for j in range(9):
  def turned(z,r):
   return [((j-4)*.725+r*sin(i*tau/5),2.12+r*cos(i*tau/5),z) for i in range(5)]
  a=turned(3.4,.084);b=turned(3.96,.042);c=turned(4.255,.082)
  m.sew(a,b,lambda i:segment('bronze',i,5,.01,.44),True,Z)
  m.sew(b,c,lambda i:segment('bronze',i,5,.44,1),True)
 # brackets tenoned into board bottoms. Heel bears on the supporting wall.
 for x in [-2.84,0,2.84]:
  def strut(y,z,r,tilt):
   return [(x+r*sin(i*tau/5),y+r*cos(i*tau/5)*sin(tilt),z-r*cos(i*tau/5)*cos(tilt)) for i in range(5)]
  a=strut(0,1.78,.143,0);b=strut(.935,2.785,.105,.84);c=strut(1.75,3.24,.141,pi/2)
  m.sew(a,b,lambda i:('beam',i/5,0,(i+1)/5,.64),True)
  m.sew(b,c,lambda i:('beam',i/5,.64,(i+1)/5,1),True)
  m.project(a,'beam',(0,2),hint=B,span=(.1,.02,.44,.315))
 return m
def wall(kind):
 m=Form('wall-'+kind);high=kind=='high';low=kind=='low';end=kind=='end'
 w=1.6 if end else 2.5 if low else 3
 z=4.61 if end else 1.51 if low else 3.41
 def line(h,d,r=0,j=0):
  xs=[-w,-w+.4,-w+.53,.0,w-.53,w-.4,w]
  def worn(i,x):
   grade=h+j*[0,.37,-.52,.32,1,.64,0][i]
   depth=d+(r if i in [0,1,5,6] else 0)
   if not high and z-.32<=h<=z and i in [1,2,3,4,5]:
    depth-=[0,.025,.083,.012,.035,.063,0][i]*(1 if end else .67)
    if abs(h-(z-.054))<.002:grade-=[0,.038,.103,.014,.082,.034,0][i]
   return (x,depth,grade)
  return [worn(i,x) for i,x in enumerate(xs)]
 def side(a,s):return [(x,s*d,h) for x,d,h in a]
 def across(a,b,k):
  for s in [-1,1]:
   def mat(i):
    if k in ['sun','old','thorn','wall']:
     if i in (0,5):return ('sun',.67,.04,.994,.99) if end else ('column',0,.04,.89,1)
     if i in (1,4):return ('vault',0,.04,.24,1)
     if end:return ('thorn' if s>0 else 'old',.5*(i-2),0,.5*(i-1),1)
     t=('thorn' if (i==2 if s==1 else i==3) and kind!='high' else ('old' if s<0 else 'sun'))
     return (t,1 if s<0 else 0,0,0 if s<0 else 1,1)
    if k=='shadow':
     x,y=[(p[0]+w)/(2*w) for p in a[i:i+2]]
     return ('foot',x,.07,y,.99)
    if k=='foot':
     x,y=[(p[0]+w)/(2*w) for p in a[i:i+2]]
     return ('foot',x,0,y,1)
    if k=='cap':
     return ('cap',.01,.03,.97,.49) if i in (2,3) else ('cap',.04,.51,.32,1)
    if k=='ledge':
     return leafband if i in (2,3) else brass
    if isinstance(k,tuple):
     return (k[0],0,k[2],1 if i in (2,3) else .22,k[4])
    return k
   m.sew(side(a,s),side(b,s),mat,False,(0,s,0))
  for i in (0,-1):
   k0=mat(2)
   if k in ('foot','shadow'):k0=('foot',0,0,.29,1)
   if k=='wall':k0='old'
   p=[side(a,-1)[i],side(a,1)[i],side(b,1)[i],side(b,-1)[i]]
   if high and a[i][2]==b[i][2]:continue
   if high and b[i][2]==z:
    m.project(p[:3]+[(b[i][0],.42,z),(b[i][0],-.42,z)]+p[3:],'frieze',(1,2),span=(.12,.74,.84,1))
   else:m.face(p,k0)
 def top(a):
  for i in range(6):
   p=[side(a,1)[i],side(a,1)[i+1],side(a,-1)[i+1],side(a,-1)[i]]
   m.project(p,'cap',(0,1),hint=Z,span=(0,0,1 if i in (2,3) else .2,1))
 a=line(-1.005,.58)
 seq=[(-.12,.593,0,0,'shadow'),(1.05,.593,0,.026,'foot'),(1.12,.651,0,.02,roll),(1.19,.613,0,0,lip)]
 if not low:
  seq.extend([(1.27,.515,.13,.028,roll),(z-.43,.515,.135,.032,'wall'),(z-.31,.609,.052,0,'ledge')])
 seq.extend([(z-.24,.70,0,.03,roll),(z-.054,.7,0,.035,'cap'),(z,.644,0,0,lip)])
 seq.pop(2)
 for h,d,r,j,k in seq:
  b=line(h,d,r,j);across(a,b,k);a=b
 if high:
  # horizontal ledge and upper gallery wall
  b=line(z,.42);across(a,b,lip);a=b
  topz=6.78
  b=line(topz,.42)
  for s in [-1,1]:
   l=side(a,s);u=side(b,s)
   # map a regular 16 sided rosette to an irregular masonry field
   for i in (0,1,4,5):
    m.face([l[i],l[i+1],u[i+1],u[i]],('sun',.665,0,.997,1) if i in (0,5) else ('old',.12,0,.25,1))
   # four corners with one point at each edge midpoint (eight more by triangular fans)
   corners=[l[2],l[3],l[4],u[4],u[3],u[2]]
   control=[0,2,4,8,10,12,16]
   angles=[-3*pi/4+t*tau/16 for t in range(16)]
   radius=1.16
   ring=[(radius*cos(t),s*.464,5.1+radius*sin(t)) for t in angles]
   for i,p in enumerate(corners):
    q=corners[(i+1)%6];j=control[i];e=control[i+1]
    # two courses sharing a center seam
    left=i in (0,4,5)
    def field(points):
     m.project(points,'old' if s<0 else 'sun',(0,2),(-2.47 if left else 0,3.41,0 if left else 2.47,6.78),(0,s,0))
    midj=(j+e)//2
    field([p,q,ring[midj]])
    for t in range(j,e):
     field([p if t<midj else q,ring[t%16],ring[(t+1)%16]])
   prev=ring
   for f,d in [(.865,.59)]:
    nxt=[(radius*f*cos(t),s*d,5.1+radius*f*sin(t)) for t in angles]
    for i in range(16):
     j=(i+1)%16
     m.project([prev[i],prev[j],nxt[j],nxt[i]],'rose',(0,2),(-radius,5.1-radius,radius,5.1+radius))
    prev=nxt
   m.project(prev,'rose',(0,2),(-radius,5.1-radius,radius,5.1+radius))
  for i in [0,-1]:
   m.face([side(a,-1)[i],side(a,1)[i],side(b,1)[i],side(b,-1)[i]],'old')
  a=b
  for h,d,k in [(6.87,.65,roll),(7.1,.61,'cap')]:
   b=line(h,d,0,0);across(a,b,k);a=b
 top(a)
 if kind in ['end','long']:
  # Split the rolled stone along a few shell fractures. Leave the level path through its center.
  for col,t,span in [(2,.39,.26),(3,.62,.23)]:
   for f in [1,-1]:
    p=side(a,f)
    i,j=[m.lookup[clean(p[u])] for u in (col,col+1)]
    ids=[]
    for u,dent in [(t-span/2,.0),(t,.134),(t+span/2,.027)]:
     x,d,h=mix(m.v[i],m.v[j],u)
     ids.append((m.vertex((x,d-f*dent,h)),u))
    for q,face in enumerate(m.f):
     if i in face and j in face:
      ix=face.index(i);jx=face.index(j)
      st,en=(ix,jx) if (ix+1)%len(face)==jx else (jx,ix)
      row=ids if st==ix else ids[::-1]
      olduv=m.t[q]
      tc=[mix(olduv[ix],olduv[jx],u) for ind,u in row]
      if m.guess[q]==Z:
       def texture(ind,u):
        xx,dd,zz=m.v[ind]
        depth=mix(m.v[i],m.v[j],u)[1]
        u0,v0=mix(olduv[ix],olduv[jx],u)
        return (u0,v0+(dd-depth)*.097)
       tc=[texture(ind,u) for ind,u in row]
      else:
       tc=[(x,y-.016 if k==1 else y) for k,(x,y) in enumerate(tc)]
      m.f[q][st+1:st+1]=[idx for idx,u in row]
      m.t[q][st+1:st+1]=tc
 return m
def gate(big=False):
 m=Form('front' if big else 'arch')
 a,b,d,S,H,peak=(2,3.5,2.3,5,7.91,7.36) if big else (1.5,3,.715,2.6,4.78,4.15)
 rows=[(-1.005,d,'shadow')]
 if big:
  rows.extend([(-.11,d,'foot'),(.48,d,'foot'),(1.05,d+.085,'foot'),(1.22,d+.12,roll),(1.36,d,lip),(3.18,d,'sun'),(4.69,d,'old'),(4.78,d+.13,roll),(4.97,d+.14,leafband),(5,d,lip)])
 else:
  rows.extend([(.89,.768,'foot'),(1.04,.81,roll),(1.16,d,lip),(2.34,d,'sun'),(2.56,.804,leafband),(S,d,lip)])
 joins=[]
 for hand in (1,-1):
  prev=None
  for n,(h,y,k) in enumerate(rows):
   seq=[(a,y-.10),(a+.10,y),(a+.535,y),(b-.12,y),(b,y-.1)]
   now=[(hand*x,s*u,h) for s in [1,-1] for x,u in (seq if s==1 else seq[::-1])]
   if hand==1 and big:joins.append((h,y-.1))
   if prev:
    for i in range(10):
     j=(i+1)%10
     if big and (i==4 or i==9 and h<=.48):continue
     face=[prev[i],prev[j],now[j],now[i]]
     if i in (4,9):
      if k in ['sun','old','foot','shadow']:tex='vault' if i==9 else 'old'
      else:tex=k
      if big:
       for l in range(2):
        z=mix(prev[i],prev[j],.5);Z0=mix(now[i],now[j],.5)
        if l==0:m.face([prev[i],z,Z0,now[i]],tex)
        else:m.face([z,prev[j],now[j],Z0],tex)
      else:m.face(face,tex)
      continue
     t=i if i<4 else 8-i
     if k in ('sun','old'):
      tex=[('vault',.04,0,.17,1),('column',.06,0,.84,1),(k,0,0,.55,1),('column',.74,0,.94,1)][t]
     elif k=='foot':
      u,U=[(x-a)/(5.7 if big else 3.22) for x,v in seq[t:t+2]]
      tex=('foot',u,0,U,1)
     elif isinstance(k,tuple):tex=(k[0],0,k[2],[.12,.34,.72,.12][t],k[4])
     else:tex=k
     m.face(face,tex,(0,1 if i<4 else -1,0))
   prev=now
 # arch barrel, broken-point ogee
 N=12 if big else 8
 def curve(i,offset=0):
  q=2*i/N-1
  u=sin(pi*q/2)
  return ((a+offset)*u,S+(peak-S)*(max(0,1-abs(u)**1.44))**.613+offset*.76*cos(pi*q/2))
 edge=[curve(i) for i in range(N+1)]
 for i in range(N):
  v,V=edge[i:i+2]
  for j in range(2 if big else 1):
   y,Y=(-d+.10,0) if big and j==0 else ((0,d-.10) if big else (-d+.10,d-.10))
   m.face([(v[0],y,v[1]),(v[0],Y,v[1]),(V[0],Y,V[1]),(V[0],y,V[1])],('vault',0,(i%4)/4,1,(i%4+1)/4),D)
 if big:joins.extend([(5.58,d-.10),(5.84,d-.10),(6.58,d-.10),(6.76,d-.10),(6.88,d-.10)])
 for s in (1,-1):
  prev=None
  for offset,proud in [(0,-.10),(.1,0),(.535,0)]:
   ring=[]
   for i in range(N+1):
    x,h=curve(i,offset)
    ring.append((x,(d+proud+(.082*sin(i*pi/N) if offset>0 else 0))*s,h))
   if prev:
    for i in range(N):
     if offset<.3:k=('frieze',.04,.05,.63,.22)
     else:k=('cap',.02,.51,.335,.985) if i%3!=1 else ('cap',.34,.016,.635,.475)
     m.face([prev[i],prev[i+1],ring[i+1],ring[i]],k,(0,s,0))
   prev=ring
  # bowed arch moulding and apex with two spandrels
  for sign in (-1,1):
   arc=ring[N//2:] if sign>0 else list(reversed(ring[:N//2+1]))
   high=[(sign*(b-.12)*i/(N//2),d*s,H) for i in range(N//2+1)]
   for i in range(N//2):
    m.project([arc[i],arc[i+1],high[i+1],high[i]],'sun' if s>0 else 'old',(0,2),(0,S,sign*(b-.12),H),(0,s,0))
   breaks=[S]+([x for x,y in joins if x>S] if big else [])+[H]
   inn=[(sign*(b-.12),d*s,h) for h in breaks]
   out=[(sign*b,(d-.1)*s,h) for h in breaks]
   m.sew(inn,out,('column',.3,0,.59,1))
   m.project([arc[-1]]+inn,'sun' if s>0 else 'old',(0,2),(0,S,sign*(b-.12),H),(0,s,0))
   if s==1:
    if big:
     m.face([(sign*b,(d-.1)*t,h) for h,t in [(6.88,1),(6.88,-1),(H,-1),(H,1)]],'old')
    else:m.face([(sign*b,(d-.1)*t,h) for h,t in [(S,1),(S,-1),(H,-1),(H,1)]],'old')
 def rim(h,W,Y,r=.12,c=.1):
  return [(-W,Y-c,h)]+[((W-r)*(2*i/N-1),Y,h) for i in range(N+1)]+[(W,Y-c,h)]
 crown=rim(H,b,d)
 for h,W,Y,k in ([(7.985,3.803,2.6,roll),(8.105,3.775,2.57,lip),(8.105,3.24,2.12,'cap')] if big else [(4.9,3.203,.9,roll),(5.1,3.13,.825,leafband)]):
  new=rim(h,W,Y)
  surround(m,crown,new,k)
  crown=new
 if not big:
  # top and postal medallion
  lid(m,crown)
  badge(m,0,4.445,d+.098,1.42,.68)
 else:
  for side in [-1,1]:wing(m,joins,side)
  tower(m,crown)
  threshold(m)
  decorate(m)
 return m

def flip(r):return [(x,-y,h) for x,y,h in r]
def surround(m,a,b,k):
 for s in [1,-1]:
  def tex(i):
   if k in ['sun','old','roof','velvet','cap','shadow']:
    return segment(k,i%5,5)
   if isinstance(k,tuple):return segment(k[0],i%2,2,k[2],k[4])
   return k
  m.sew(a if s==1 else flip(a),b if s==1 else flip(b),tex,False,(0,s,0))
 for i in (0,-1):
  m.face([a[i],flip(a)[i],flip(b)[i],b[i]],k if not isinstance(k,tuple) else ('frieze',0,.595,1,1))
def lid(m,a):
 m.sew(a,flip(a),lambda i:segment('cap',i%4,4),hint=Z)
def badge(m,x,h,y,w,H):
 # silhouette follows individual flight feathers
 shape=[(.004,.69),(.016,.537),(.069,.515),(.03,.42),(.03,.29),(.07,.335),(.062,.154),(.098,.038),(.16,.225),(.25,.276),(.32,.398),(.68,.398),(.75,.276),(.84,.225),(.902,.038),(.938,.154),(.93,.335),(.97,.29),(.97,.42),(.931,.515),(.984,.537),(.996,.69),(.96,.65),(.959,.657),(.916,.679),(.87,.717),(.91,.85),(.808,.766),(.795,.937),(.718,.974),(.684,.978),(.683,.85),(.317,.85),(.316,.978),(.282,.974),(.205,.937),(.192,.766),(.09,.85),(.099,.79),(.084,.679),(.041,.657),(.04,.65)]
 # compress fine serrations into the painted feather group
 shape=[shape[i] for i in [0,3,4,7,8,10,11,13,14,17,18,21,24,27,30,31,32,33,36,39]]
 if w<2:shape=[shape[i] for i in (0,2,3,5,6,8,9,11,14,15,16,17)]
 def cut(t):return [(x+(u-.5)*w,y+t,h+(.5-v)*H) for u,v in shape]
 start=len(m.v)
 a=cut(0);b=cut(.115)
 m.face(a,[uv("wings",u,1-v) for u,v in shape],B)
 m.face(b,[uv('wings',u,1-v) for u,v in shape],F)
 m.sew(a,b,('bronze',0,.79,.28,.92),True)
 m.attachments.append((start,len(m.v)))
def wing(m,joins,sign):
 # One continuous skin with the piers. The window and hood replace a panel of the wall.
 last=None;skip=[]
 for i,(h,y) in enumerate(joins):
  if h in [.48,4.78,4.97,5]:skip.append((sign*3.5,y,h));continue
  ox=0;d=2.016;bulge=.18;shift=0
  if h<=1.05:d=2.11;ox=.1;bulge=.028
  if h==1.22:d=2.17;ox=.175;bulge=.056
  if h in (4.78,4.97):bulge=.245
  if h==5.58:d=2.22;ox=.24;bulge=.07;shift=.31
  if h==5.84:d=2.42;ox=.5;bulge=0;shift=.365
  if h==6.58:d=2.25;ox=.31;bulge=.0;shift=.128
  if h==6.76:d=2.265;ox=.33;bulge=.0;shift=.074
  if h==6.88:d=2.19;ox=.25;bulge=.0
  outline=[(3.5,y),(3.78,d+bulge),(4.38,d+bulge),(4.58,d),(5,d),(7,d),(7.52,d),(7.68,d+bulge),(8.44+ox,d+bulge),(8.7+ox,d-.14)]
  now=[(sign*x,u,h+shift*[0,.42,-.21,-.38,-.61,-.67,-.29,.08,.7,1][j]) for j,(x,u) in enumerate(outline)]
  if last:
   def texture(j):
    if h<.0:return ('foot',(outline[j][0]-3.5)/5.7,0,(outline[j+1][0]-3.5)/5.7,1)
    if h<=1.05:
     u,U=[(x-3.5)/5.7 for x,t in outline[j:j+2]]
     return ('foot',u,0,U,1)
    if h==6.58:return segment('roof',j%4,4) if j!=4 else 'roof'
    if h in (5.84,6.76):return segment('frieze',j%2,2,.02,.25)
    if h in (1.22,4.78,6.88):return segment('frieze',j%3,3,.8,1)
    if h in (1.36,4.97):return segment('frieze',j%3,3,.29,.74)
    if h==5.58:return segment('shadow',j%3,3)
    if j in [1,7]:return ('column',0,0,.98,1)
    if j in [0,2,6,8]:return ('vault',0,0,.22,.67)
    return ('old' if sign>0 else 'sun',.33,0,.662,.5)
   for s in [1,-1]:
    low=last if s==1 else flip(last);high=now if s==1 else flip(now)
    for j in range(len(low)-1):
     p=[low[j],low[j+1],high[j+1],high[j]]
     if j==4 and h in [3.18,4.69]:
      v=(last[4][2]-1.36)/3.33;V=(h-1.36)/3.33
      m.face(p,('lancet',0,v,1,V),(0,s,0));continue
     k=texture(j)
     if j==4 and h==5.58:k='shadow'
     if j==0 and skip:
      q=tile(k);t=skip if s==1 else flip(skip)
      extra=[mix(q[0],q[3],(v[2]-low[0][2])/(high[0][2]-low[0][2])) for v in t]
      if len(t)>1:
       # Fan toward the next buttress so the folded corner consumes real UV area.
       edge=[low[0]]+t+[high[0]];u=[q[0]]+extra+[q[3]]
       for idx in range(len(edge)-1):
        m.face([edge[idx],edge[idx+1],low[1]],[u[idx],u[idx+1],q[1]],(0,s,0))
       m.face([high[0],high[1],low[1]],[q[3],q[2],q[1]],(0,s,0))
      else:m.face(p+t[::-1],q+extra[::-1],(0,s,0))
     else:m.face(p,k,(0,s,0))
   skip=[]
   x,Y,z=last[-1];X,U,Z0=now[-1]
   for v in [-1,1]:
    k='old' if sign>0 else 'sun'
    if h==6.58:k='roof'
    elif h<=1.05:k=('foot',0,0,.412,1)
    elif h in [1.22,4.78,6.88,5.84,6.76,1.36,4.97,5.58]:
     t=texture(3);k=(t[0],0,t[2],1,t[4])
    m.face([(x,v*Y,z),(x,0,z),(X,0,Z0),(X,v*U,Z0)],k)
  last=now
 for j in range(len(last)-1):
  a,b=last[j:j+2];c,e=flip(last[j:j+2])
  if j==0:m.face([a,b,e,c],'cap',Z)
  elif j==1 or j==len(last)-2:
   mid=mix(a,c,.5);mid2=mix(b,e,.5)
   if j==1:m.project([a,b,mid2,e,c],'cap',(0,1),hint=Z);continue
   m.face([a,b,mid2,mid],'cap',Z);m.face([mid,mid2,e,c],'cap',Z)
  else:
   m.face([a,b,mix(b,e,.5),mix(a,c,.5)],'cap',Z)
   m.face([mix(a,c,.5),mix(b,e,.5),e,c],'cap',Z)
def threshold(m):
 # passing through the full depth of the gateway
 for y,Y in [(-2.2,0),(0,2.2)]:
  m.face([(-2,y,.48),(2,y,.48),(2,Y,.48),(-2,Y,.48)],'old' if y<0 else 'sun',Z)
 m.project([(x,-2.2,z) for x,z in [(-2,-1.005),(2,-1.005),(2,-.11),(2,.48),(-2,.48),(-2,-.11)]],'old',hint=B)
 # landing, two broad cheek returns and battered nosings
 path=[(2.2,.48),(2.94,.48),(3,.415),(3,.18),(3.43,.18),(3.5,.11),(3.5,-.12),(4,-.12),(4,-.44)]
 widths=[2,2.20,2.2,2.2,2.60,2.60,2.60,3,3]
 for i,((d,h),(D0,H)) in enumerate(zip(path,path[1:])):
  w,W=widths[i:i+2]
  k=['cap',lip,'riser','cap',lip,'riser','cap','foot'][i]
  m.face([(-w,d,h),(w,d,h),(W,D0,H),(-W,D0,H)],k,Z if h==H else F)
  for s in [1,-1]:
   if i<7:
    p=[(s*w,d,h),(s*W,D0,H),(s*W,D0,-.44),(s*w,d,-.44)]
    if d!=D0:
     if i==0:p[-1]=(s*2,2.2,-1.005);p.append((s*2,2.2,-.11))
     if i in [1,4]:p.insert(2,(s*W,D0,path[i+2][1]))
     m.project(p,'cap',(1,2),hint=(s,0,0))
def tower(m,a):
 h=11.19
 # reduce course count up the tower
 b=[(x,y,h) for i,(x,y,z) in enumerate(a) if i in [0,1,2,4,7,10,12,13,14]]
 for sign in [1,-1]:
  l=a if sign==1 else flip(a);t=b if sign==1 else flip(b)
  ids=[0,1,2,4,7,10,12,13,14]
  for j in (0,1,6,7):
   i=ids[j];p=[l[i],l[i+1],t[j+1],t[j]]
   if sign==1 and j==1:p[2:2]=[mix(p[1],p[2],q/5) for q in range(1,5)]
   if sign==1 and j==6:p+=[mix(p[3],p[0],q/5) for q in range(1,5)]
   m.project(p,'column',(0,2),span=(.1,0,.74,1))
  if sign==1:
   border=l[2:13]+[mix(l[12],t[6],q/5) for q in range(1,5)]+t[2:7][::-1]+[mix(t[2],l[2],q/5) for q in range(1,5)]
   # sample the outer perimeter at matching clock angles
   angles=[atan2(z-9.6,x) for x,y,z in border]
   angles[15:20]=[pi*q/180 for q in [38,63,90,117,142]]
   ring=[(1.36*cos(q),2.193,9.6+1.36*sin(q)) for q in angles]
   for i in range(len(border)):
    j=(i+1)%len(border)
    p=[border[i],border[j],ring[j],ring[i]]
    left=sum(q[0] for q in p)<0
    m.project(p,'sun' if left else 'old',(0,2),(-2.6 if left else 0,8.105,0 if left else 2.6,11.19),F)
   for f,Y in [(.936,2.369),(.792,2.348)]:
    nxt=[(1.36*f*cos(q),Y,9.6+1.36*f*sin(q)) for q in angles]
    for i in range(len(ring)):
     j=(i+1)%len(ring)
     if f>.9:m.face([ring[i],ring[j],nxt[j],nxt[i]],('cord',.05,.03,.41,.97),F);continue
     m.project([ring[i],ring[j],nxt[j],nxt[i]],'dial',(0,2),(-1.36,8.24,1.36,10.96),F)
    ring=nxt
   m.project(ring,'dial',(0,2),(-1.36,8.24,1.36,10.96),F)
  else:
   for j in [2,3,4,5]:
    m.project(l[ids[j]:ids[j+1]+1]+[t[j+1],t[j]],'old' if j in [2,4] else 'sun',(0,2),hint=B,span=(0,0,.61,1))
 for i in [0,-1]:m.face([a[i],flip(a)[i],flip(b)[i],b[i]],'old')
 prev=b
 for h,W,d,k in [(11.36,3.697,2.59,roll),(11.6,3.65,2.54,leafband),(11.67,3.48,2.205,lip),(12.92,3.51,2.205,'velvet'),(13.1,3.6,2.31,roll),(13.285,3.55,2.24,'cap')]:
  new=[(W*x/3.24,d-(2.12-y),h) for x,y,z in b]
  if h in [12.92,13.1]:
   new=[(x,y,z+[0,-.04,-.26,-.04,.035,-.13,-.33,-.05,0][i]-(.085 if h==13.1 else 0)) for i,(x,y,z) in enumerate(new)]
  if h==13.285:
   new=[(copysign([3.55,3.37,2.14,2.,0,2.,2.14,3.37,3.55][i],x),y,13.32 if 3<=i<=5 else 13.10) for i,(x,y,z) in enumerate(new)]
  if k=='velvet':
   for s in [1,-1]:
    m.sew(prev if s==1 else flip(prev),new if s==1 else flip(new),lambda i:'column' if i in [0,1,6,7] else ('velvet',.14,.03,.86,.99))
   for i in [0,-1]:m.face([prev[i],flip(prev)[i],flip(new)[i],new[i]],'old')
  else:surround(m,prev,new,k)
  prev=new
 for i in range(len(prev)-1):
  a,b=prev[i:i+2];c,d=flip(prev[i:i+2])
  if i==0:m.project([a,b,mix(b,d,.5),d,c],'sun',(0,1),hint=Z)
  elif i==len(prev)-2:m.project([a,b,d,c,mix(a,c,.5)],'old',(0,1),hint=Z)
  else:
   m.face([a,b,mix(b,d,.5),mix(a,c,.5)],('old',0,0,.64,.81),Z)
   m.face([mix(a,c,.5),mix(b,d,.5),d,c],('sun',0,0,.64,.81),Z)
 badge(m,0,12.31,2.242,3.68,1.22)
def front():return gate(True)
def banner(m,x,left):
 # cloth hem is torn on the bias and curls clear of the wall
 y=2.514
 decl=[.21,.39,.24,.30,.0,.114,.36,.19] if left else [.12,.2,.03,.165,.31,.255,.47,.36]
 def rail(X):
  return [(X,y+.098*sin(i*tau/6),5.273+.091*cos(i*tau/6)) for i in range(6)]
 l=rail(x-.795);r=rail(x+.795)
 m.sew(l,r,lambda i:('bronze',0,[.69,.39,.73,.73,.82,.29][i],1,[.995,.55,.956,.966,.99,.445][i]),True)
 m.project(l,'bronze',(1,2),hint=L);m.project(r,'bronze',(1,2),hint=R)
 # the two sockets run from the pier to the rear flat of the rod
 for u in (-.516,.516):
  rings=[[(x+u+.066*sin(i*tau/5),Y,5.273+.05*cos(i*tau/5)) for i in range(5)] for Y in (2.3,2.42910)]
  m.sew(*rings,lambda i:segment('bronze',i,5,.34,.62),True)
  m.guess[-5]=Z
 # loop over the suspension rail
 outline=[(0,1),(.48,1),(1,1)]+[(i/7,decl[i]*.67) for i in reversed(range(8))]
 def cloth(t):
  pts=[]
  for u,v in outline:
   edge=sin(3*pi*u+.15)
   pts.append((x+(u-.5)*.912+(1-v)*(.1 if left else -.083),y-.029+t+(.083*edge+.125)*(1-v),2.208+v*2.973))
  return pts
 a=cloth(.064);b=cloth(0)
 for sheet,s in [(a,1),(b,-1)]:
  # Fan to a broad fold, avoid triangles crossing the notches.
  for i in range(3,len(outline)-1):
   ids=[1,i,i+1]
   m.face([sheet[j] for j in ids],[uv('silk',*outline[j]) for j in ids],(0,s,0))
  for ids in [(1,2,3),(0,1,10)]:
   m.face([sheet[j] for j in ids],[uv('silk',*outline[j]) for j in ids],(0,s,0))
 m.sew(a,b,('velvet',.25,.1,.68,.8),True)
def mail(m,x,y,z,w,t):
 start=len(m.v)
 h=w*.64
 def paper(q):
  return [(x+w*(u-.5)*cos(t)-h*(v-.5)*sin(t),y+q-(v-.5)*.118,z+w*(u-.5)*sin(t)+h*(v-.5)*cos(t)) for u,v in [(0,0),(1,0),(1,1),(0,1)]]
 a=paper(0);b=paper(.072)
 m.face(b,'letter',F);m.face(a,'column',B)
 m.sew(a,b,('cap',.08,.6,.22,.79),True)
 m.attachments.append((start,len(m.v)))
def sprig(m,p,angle,size):
 start=len(m.v)
 tangent=A([cos(angle),0,sin(angle)]);cross=A([-sin(angle),0,cos(angle)])
 base=A(p)
 pts=[base,base+size*(.414*tangent+.215*cross),base+size*tangent,base+size*(.416*tangent-.204*cross)]
 mid=base+size*.437*tangent+(0,.116,0)
 tc=[(.045,.086),(.24,.598),(.95,.951),(.643,.299)]
 for i in range(4):
  j=(i+1)%4
  m.face([pts[i],pts[j],mid],[uv('leaf',*tc[i]),uv('leaf',*tc[j]),uv('leaf',.476,.484)],F)
 m.face(pts,[uv('leaf',*p) for p in tc],B)
 m.attachments.append((start,len(m.v)))
def vine(m,path):
 prev=None
 smooth=[]
 for i,v in enumerate(path):
  if (len(path)>10 and i in [4,7,10,13,17,18]) or (len(path)<11 and i in [2,7]):
   smooth.extend([mix(v,path[i-1],.22),mix(v,path[i+1],.22)])
  else:smooth.append(v)
 path=smooth
 for idx,(x,y,z,r) in enumerate(path):
  a=path[max(0,idx-1)];b=path[min(len(path)-1,idx+1)]
  angle=atan2(b[2]-a[2],b[0]-a[0])
  normal=A([-sin(angle),0,cos(angle)])
  new=[A([x,y,z])+r*(normal*sin(tau*(i-.5)/5)+A(F)*cos(tau*(i-.5)/5)) for i in range(5)]
  if prev is not None:
   for i in range(5):
    j=(i+1)%5
    lo,hi=[(.36,.65),(.65,.96),(.96,.72),(.21,.015),(.04,.36)][i]
    row=[prev[i],prev[j],new[j],new[i]]
    tex=[uv('bark',0,lo),uv('bark',0,hi),uv('bark',1,hi),uv('bark',1,lo)]
    if len(path)>20 and ((idx in [3,9,13,19] and i==1) or (idx in [7,11,15,23] and i==4)):
     tip=np.mean(row,0)+normal*(.251 if i==1 else -.222)+A([-.077,.08,.132])
     for k in range(4):
      n=(k+1)%4
      m.face([row[k],row[n],tip],[uv('bark',.05,.14),uv('bark',.86,.14),uv('bark',.48,.88)])
    else:m.face(row,tex,F if i==0 else None)
  prev=new
 m.face(prev,[uv('bark',.5+.35*sin(i*tau/5),.5+.35*cos(i*tau/5)) for i in range(5)])
def decorate(m):
 for s in (-1,1):banner(m,s*2.785,s<0)
 path=[(5.57,2.4,-.23,.212),(5.33,2.47,.405,.199),(4.81,2.51,.695,.184),(4.14,2.58,.72,.164),(3.67,2.57,1.11,.175),(3.736,2.518,1.69,.157),(4.263,2.478,2.16,.143),(4.65,2.433,2.89,.16),(4.6,2.435,3.62,.149),(4.08,2.50,4.32,.139),(3.766,2.58,5,.13),(3.98,2.65,5.564,.14),(4.484,2.64,6.205,.13),(4.5,2.586,6.88,.126),(4.02,2.56,7.38,.12),(3.34,2.783,7.73,.118),(2.785,2.8,8.326,.123),(2.344,2.52,9.135,.116),(2.372,2.368,9.736,.107),(2.8,2.343,10.04,.105),(3.31,2.35,10.22,.082),(3.68,2.343,10.785,.055)]
 vine(m,path)
 vine(m,[(-8.83,2.36,-.25,.192),(-8.432,2.36,.432,.162),(-7.845,2.39,.683,.15),(-7.235,2.445,.606,.15),(-6.39,2.48,.293,.139),(-5.567,2.472,.35,.127),(-4.73,2.453,.836,.137),(-4.44,2.42,1.43,.109),(-4.66,2.419,2.14,.101),(-4.55,2.39,2.696,.069)])
 for i,ang,length in [(2,.32,.52),(4,2.27,.51),(5,.19,.57),(6,1.67,.53),(7,-.26,.51),(8,2.72,.535),(10,.68,.46),(11,2.0,.51),(13,-.43,.45),(13,1.09,.615),(16,-.25,.48),(17,2.95,.493),(18,1.66,.53),(19,-.52,.45),(21,2.46,.504)]:
  x,y,z,r=path[i];sprig(m,[x+(.044 if ang==1.09 else 0),y+r*.78,z],ang,length*1.17)
  if i in [4,6,8,10,11,16,18,19]:sprig(m,[x+.046,y+r*.849,z-.075],ang-1.48,length*.934)
 for x,z,t in [(-8.34,.429,1.44),(-7.65,.686,.74),(-5,.656,2.86),(-4.52,1.426,-.33),(-4.55,2.58,2.32)]:
  sprig(m,[x,2.552,z],t,.51)
 for args in [(3.477,2.842,.353,.765,.37),(4.376,2.758,.313,.875,-.166),(5.135,2.812,.197,.56,.167),(4.837,2.798,1.027,.594,-.335),(-4.618,2.741,.44,.806,.27),(-5.739,2.707,.31,.624,-.211),(-7.447,2.7,.303,.846,-.212),(-8.342,2.682,.159,.526,.319)]:
  x,y,z,w,r=args;mail(m,x,y-.105,z,w,r)
