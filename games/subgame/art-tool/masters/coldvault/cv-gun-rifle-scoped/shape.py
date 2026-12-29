import bpy,mathutils,bmesh, numpy as np,math,collections
from math import pi,cos,sin,sqrt,atan2
from mathutils import Vector
V=lambda *v:np.array(v,float)
unit=lambda v:v/max(1e-9,np.linalg.norm(v))
def rect(a,b,c,d,r=0):return [(a,b,r),(c,b,r),(c,d,r),(a,d,r)]
class Form:
 def __init__(self,name,stock,kind,bone=38,rate=1):
  self.name=name;self.stock='gun-'+stock if stock!='lens' else stock;self.kind=kind;self.bone=bone;self.rate=rate*dict(shell=1.18,fore=1.32,yoke=1.19,optic=1.10,pad=.75,pressed=.78,baffle=.64,jacket=1.31).get(name,1)
  self.v=[];self.f=[];self.uv=[];self.chart=[];self.smooth=set()
  forms.append(self)
 def ring(self,x):
  n=len(self.v);self.v.extend(x)
  return list(range(n,len(self.v)))
 def face(self,f,uv,tag,scale=1):
  self.f.append(f);self.uv.append(uv);self.chart.append((self.name+str(tag),scale*self.rate))
 def check(self):
  es=collections.Counter(tuple(sorted((p,q))) for f in self.f for p,q in zip(f,f[1:]+f[:1]))
  if set(es.values())!={2}:print('topology issue',self.name,[(a,b) for a,b in es.items() if b!=2][:8])
 def seam(self,ring):
  self.smooth.update(tuple(sorted(e)) for e in zip(ring,ring[1:]+ring[:1]))
def area(seq):return sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(seq,seq[1:]+seq[:1]))*.5
def contour(seq,hole=False):
 seq=list(seq)
 if (area(seq)<0)!=hole:seq.reverse()
 out=[];limits=[]
 for i,p in enumerate(seq):
  x=V(*p[:2]);a=V(*seq[i-1][:2])-x;b=V(*seq[(i+1)%len(seq)][:2])-x
  u,v=unit(a),unit(b);ang=math.acos(np.clip(u@v,-.99999,.99999));r=p[2] if len(p)>2 else 0
  d=min(r/math.tan(ang/2),np.linalg.norm(a)*.495,np.linalg.norm(b)*.495)
  n=0 if d<.2 else max(1,round((pi-ang)*[min(2,d*.4),min(4.8,d*.96),min(11,3+d)][lod]))
  if n==0:out.append(x);limits.append(20);continue
  cen=x+unit(u+v)*d/math.cos(ang/2)
  s=x+u*d-cen;e=x+v*d-cen
  start=atan2(s[1],s[0]);sw=atan2(s[0]*e[1]-s[1]*e[0],s@e)
  for t in np.linspace(start,start+sw,n+1):
   out.append(cen+np.linalg.norm(s)*V(cos(t),sin(t)));limits.append(np.linalg.norm(s)*.91 if sw>0 else 20)
 return np.array(out),np.array(limits)
def stripdistance(x):
 return np.r_[0,np.cumsum(np.linalg.norm(np.roll(x,-1,axis=0)-x,axis=1))]
def slab(name,stock,kind,seq,half,bvl=1.5,holes=[],center=0,bone=38,rate=1,axis=0,steps=2,warp=None,pockets=[],depth=2.6):
 f=Form(name,stock,kind,bone,rate);caps=[[],[]];indices=[[],[]]
 for j,profile in enumerate([seq]+holes+pockets):
  x,limit=contour(profile,j>0);n=len(x);d=stripdistance(x)
  # The direction into the solid is to the left for the external ring and each window.
  t=np.roll(x,-1,axis=0)-x;t/=np.maximum(1.e-5,np.linalg.norm(t,axis=1))[:,None];tt=np.roll(t,1,axis=0)
  dn=(t+tt)[:,::-1]*[-1,1]/np.maximum(.25,(1+(t*tt).sum(1)))[:,None]
  r=bvl if not callable(bvl) else bvl(x,j)
  pocket=j>len(holes)
  r=np.minimum(np.minimum(half*.95,limit),r*np.ones(n) if not pocket else min(1.1,depth*.46))
  K=[0,1,4][lod] if pocket else [1 if steps>=3 else 0,steps,6][lod]
  if K==0:
   if not pocket:r*=0
  angles=np.linspace(0,pi/2,K+1) if K else [0]
  rings=[]
  for sign in [-1,1]:
   seg=[]
   for a in angles:
    pos=x+dn*(r*(1-sin(a)))[:,None]
    ax=center+sign*(half-r*(1-cos(a)))
    vert=np.roll(np.column_stack((ax,pos)),axis,axis=1)
    if warp is not None:vert=warp(vert)
    layer=f.ring(vert)
    if a==0:
     caps[sign>0].append([Vector((y,z,0)) for y,z in pos]);indices[sign>0].extend(layer)
    if K==0:f.seam(layer)
    seg.append((layer,sign*(half+r*(pi/2-1-a))))
   if pocket:
    inner=np.roll(np.column_stack((np.full(n,center+sign*(half-depth)),x)),axis,axis=1)
    if warp is not None:inner=warp(inner)
    row=f.ring(inner);f.seam(row)
    seg.append((row,np.full(n,sign*(half-depth))))
    for k in range(1,n-1):
     idx=[0,k,k+1] if sign<0 else [0,k+1,k]
     f.face([row[l] for l in idx],x[idx].tolist(),'side'+str(int(sign>0)),.64 if sign>0 else 1)
   rings.extend(seg if sign<0 else seg[::-1])
  # split long strips at corners to preserve resolution
  target=min(4,int(d[-1]/440)+1);cuts=np.unique(np.r_[0,np.searchsorted(d,np.linspace(0,d[-1],target+1)[1:-1]),n])
  for ck,(start,end) in enumerate(zip(cuts,cuts[1:])):
   for (row,h),(row2,h2) in zip(rings,rings[1:]):
    if pocket and h[0]*h2[0]<0:continue
    for i in range(start,end):
     k=(i+1)%n;v0,v1=d[i:i+2]-d[start]
     if pocket:
      ss=1 if h[0]>0 else -1
      def pc(ii,q):
       return x[ii]+dn[ii]*max(0,(abs(q[ii])-(half-depth))/(depth+r[ii]*(pi/2-1))*r[ii])
      f.face([row[i],row[k],row2[k],row2[i]],[pc(i,h),pc(k,h),pc(k,h2),pc(i,h2)],'side'+str(int(ss>0)),.64 if ss>0 else 1)
     else:f.face([row[i],row[k],row2[k],row2[i]],[[v0,h[i]],[v1,h[k]],[v1,h2[k]],[v0,h2[i]]],f'edge{j}.{ck}',.79 if not j else .58)
 for side in [0,1]:
  loops=caps[side];vid=indices[side];flat=[v[:2] for loop in loops for v in loop]
  # Constrained triangles keep even the long rows of collinear vent edges manifold.
  L=[];start=0
  for loop in loops:L.append(list(range(start,start+len(loop))));start+=len(loop)
  points,ed,tris,source,_,_=mathutils.geometry.delaunay_2d_cdt([Vector(x) for x in flat],[],L,5,1.e-5)
  tri=[tuple(source[i][0] for i in t) for t in tris]
  if any(len(t)!=3 for t in tri) or len(tri)!=len(vid)+2*len(loops)-4:
   points,ed,tris,source,_,_=mathutils.geometry.delaunay_2d_cdt([Vector(x) for x in flat],[],L,3,1.e-5)
   tri=[tuple(source[i][0] for i in t) for t in tris]
  for ix in tri:
   ix=list(ix)
   if (area([flat[i] for i in ix])<0)==bool(side):ix.reverse()
   f.face([vid[i] for i in ix],[flat[i] for i in ix],'side'+str(side),.64 if side else 1)
 return f
def turn(name,stock,kind,axis,origin,profile,n=24,bone=38,rate=1,teeth=None,loop=False,world=None,phase=0):
 f=Form(name,stock,kind,bone,rate)
 N=[world or max(8,int(n*.42)//2*2),n,max(n*3,80)][lod]
 a=np.arange(N)*2*pi/N+phase
 seg=[];per=0;last=None
 for j,(y,r,*extras) in enumerate(profile):
  radii=r
  if teeth and extras:
   radii=r+extras[0]*teeth(a)
  x=np.column_stack([np.full(N,y),np.cos(a)*radii,np.sin(a)*radii])
  x=np.roll(x,axis,axis=1)+origin
  row=f.ring(x)
  if j:
   if j<len(profile)-1:
    vec=unit(V(y,r)-last);vec2=unit(V(*profile[j+1][:2])-V(y,r))
    if vec@vec2<.39:f.seam(row)
  if last is not None:per+=np.linalg.norm(V(y,r)-last)
  seg.append((row,per))
  last=V(y,r)
  if not loop and j in [0,len(profile)-1]:
   f.seam(row)
   vv=row[:] if j else row[::-1];uvv=np.delete(x-origin,axis,1)[::1 if j else -1].tolist()
   for k in range(1,N-1): f.face([vv[0],vv[k],vv[k+1]],[uvv[0],uvv[k],uvv[k+1]],'cap'+str(bool(j)),.92)
 if loop:seg.append((seg[0][0],per+np.linalg.norm(V(*profile[0][:2])-last)))
 arc=np.arange(N+1)*(2*pi*max(t[1] for t in profile)/N)
 for j,((row,h),(row2,h2)) in enumerate(zip(seg,seg[1:])):
  for i in range(N):
   k=(i+1)%N
   f.face([row[i],row[k],row2[k],row2[i]],[(h,arc[i]),(h,arc[i+1]),(h2,arc[i+1]),(h2,arc[i])],'wrap')
 return f
def mag():
 # transverse pressing, swept along a shallow circular spine
 f=Form('pressed','magazine','mag',40,1.08)
 path=[(-36,-11,2),(36,-11,2),(36,11,2),(-36,11,2)]
 if lod:
  path=[(-36,-9),(-35,-12)]
  for x in [-24,-12,0,12,24]:
   path.extend([(x-4,-12),(x-3,-11.7),(x-2,-10),(x+2,-10),(x+3,-11.7),(x+4,-12)])
  path+=[(35,-12),(36,-9)];path+= [(-x,-y) for x,y in path]
 p,_=contour(path)
 a=p[:,0];b=p[:,1]
 prev=None;R=444
 arc=stripdistance(p)
 for i,depth in enumerate(np.linspace(0,157,[6,13,33][lod])):
  t=depth/R
  pos=np.stack([-b,-146+R+(a-R)*cos(t),3+(a-R)*sin(t)],axis=1)
  row=f.ring(pos)
  if prev is not None:
   for j in range(len(p)):
    n=(j+1)%len(p)
    f.face([prev[j],prev[n],row[n],row[j]],[(arc[j],last),(arc[j+1],last),(arc[j+1],depth),(arc[j],depth)],'press')
  if i==0 or depth==157:
   f.seam(row)
   for ix in mathutils.geometry.tessellate_polygon([[Vector((x,y,0)) for x,y in p]]):
    ix=list(ix)
    if (area([p[j] for j in ix])<0)==(i==0):ix.reverse()
    f.face([row[j] for j in ix],[p[j] for j in ix],str(i==0),.6)
  prev=row;last=depth
 def bend(v):
  t=157/R;x,y,z=v.T
  return np.column_stack([x,-146+R+(y-R)*cos(t)-z*sin(t),3+(y-R)*sin(t)+z*cos(t)])
 slab('toe','magazine','shoe',rect(-15,-39,15,39,3),5,1.3,center=-5.05,axis=2,bone=40,warp=bend)
def build(level):
 global forms,lod
 forms=[];lod=level
 def scale(body,j):
  y,z=body.T
  return np.where(z<14, np.where(y>21,3.3,6.5), np.where(z>92,6,4.2)) if not j else (2.5 if j==1 else 1.7)
 shell=[(-270,-24,4),(-251,-21,6),(-218,-2,24),(-198,2,5),(-189,3),(-102,3),(-96,13,4),(-85,18,4),(-61,38,29),(-29,42,13),(-14,32,11),(-15,11,10),(-32,-46,18),(-36,-62,4),(-31,-69,6),(23,-69,9),(44,-61,11),(88,4,26),(94,35,12),(124,52,12),(134,54,2),(134,88,2),(-94,88,2),(-96,106,3),(-117,111,6),(-250,111,6),(-270,105,3)]
 guard=[(9,43,9),(71,43,9),(80,34,9),(74,4,16),(38,-46,15),(17,-54,8),(10,-43,7),(22,1,16),(20,17,10)]
 window=rect(-225,70,-124,92,8)
 sling=rect(-254,2,-243,39,5)
 def slim(v):
  x,y,z=v.T
  m=np.clip((y-18)/40,0,1)*np.clip((50-z)/20,0,1)+.10*np.clip((5-z)/18,0,1)*np.clip((y+76)/40,0,1)
  return np.column_stack([x*(1-.5*m),y,z])
 recesses=[[(-227,48,4),(-192,21,6),(-134,21,4),(-115,48,5),(-129,54,4),(-218,54,4)],[(-212,99,2.3),(-126,99,2.3),(-126,104,2.3),(-212,104,2.3)]]
 slab('shell','housing','sage',shell,17.7,scale,[guard,window,sling],steps=4,warp=slim,pockets=recesses,rate=1.17)
 slab('pad','heel','rubber',[(-293,-24,5),(-272,-25,2),(-270.08,-21),(-270.08,104),(-274,106),(-292,103,4),(-295,82,7),(-291,29,20)],19,3.9,steps=3,rate=.86)
 slab('latch','catch','oxide',[(-112,9,3),(-93,10,2),(-84,2,3),(-88,-7,3),(-101,-6,3)],10,2,bone=43)
 slab('tongue','trigger','blue',[(34,46,1),(45,46,2),(39,32,5),(39,27,2),(45,20,2),(38,21,2),(33,26,4),(32,35,4)],4.4,1.3,bone=42)
 slab('shutter','plate','green',rect(-224,71,-125,91,7),3,1.3,center=-14)
 slab('bolt','slide','bright',rect(-224,71,-125,91,7),3,1.4,center=12,bone=39)
 slab('baffle','well','black',rect(-224.8,70.2,-124.2,91.8,7.5),4,1)
 # cast upper and optical bridge with a full opening
 bridge=[(-94,88,2),(149,88,2),(149,107,4),(136,114,4),(99,145,10),(86,149,3),(-55,149,4),(-69,140,6),(-93,111,7)]
 channel=[(-52,110,4),(97,110,5),(81,130,5),(66,133,7),(-29,133,7),(-44,128,5)]
 slab('yoke','bridge','blue',bridge,15.7,2.4,[channel],steps=3,rate=1.2)
 # broached path and pull
 slab('race','rail','black',rect(-54,92,136,105,6),1.55,.85,center=-16.85)
 slab('runner','rail','oxide',rect(-49,95,132,102,3),1.3,.7,center=-18.8)
 turn('spigot','handle','blue',0,V(0,74,99),[(-33,5),(-32,6),(-21,6),(-19.9,5)],16,bone=44)
 slab('paddle','handle','oxide',[(61,96,3),(61,105,4),(67,109,3),(85,108,4),(97,99,4),(94,92,3),(71,90,4)],6,2,center=-38,bone=44)
 # undertray of grooved handpiece
 hand=[(134,54,3),(151,50,8),(288,50,5),(311,56,4),(316,70,5),(316,88,3),(134,88,2)]
 grates=[[(y,58,2.3),(y+6,58,2.5),(y+12,80,2.5),(y+6,80,2.5)] for y in range(151,291,14)]
 slab('fore','forestock','fore',hand,21,5,pockets=grates,steps=3,rate=1)
 windows=[rect(y,94,y+17,104,4.9) for y in range(159,308,22)]
 slab('jacket','vent','vent',rect(149,88,316,110,2),19,1.45,windows,steps=1)
 # stepped barrel & fluted crown
 def long(name,stock,kind,z,points,n=32,**kw):
  return turn(name,stock,kind,1,V(0,0,z),points,n,**kw)
 long('stem','barrel','blue',82,[(315.8,14),(320,16),(325,16),(326,14),(326,12),(331,12),(332,10.3),(387,10.3),(388,11.5),(395,11.5),(397,10),(404,10),(405,13),(411,13),(411.95,10.8)],28,rate=.93)
 long('crown','muzzle','oxide',82,[(412,11),(416,15),(419,15),(421,15,-2.8),(455,15,-2.8),(457,15),(461,15),(464,13),(464,9),(462,7),(424,7),(421,4.8)],40,teeth=lambda a:np.clip(.6+np.cos(8*a),0,1),world=16)
 mag()
 # Replaceable magwell lip surrounds a full opening. The magazine travels through the lip.
 slab('collar','retainer','green',rect(-17.5,-188,17.5,-104,4.4),5,1.25,[rect(-12.8,-183.5,12.8,-108.5,2)],axis=2,center=-2,steps=1,rate=.92)
 # optic
 ocular=[(-114,22.5),(-112,24),(-106,24),(-103,23.5,1.6),(-94,23.5,1.6),(-92,23),(-82,23),(-80,21),(-76,21),(-75,19.7),(-70,19.7),(-68,21),(-59,21),(-57,19),(-53,19),(-42,16),(68,16),(90,20),(99,20),(100,21),(110,21),(112,20),(137,20),(139,21),(145,21),(147,19),(147,16),(144,15),(125,15),(121,13),(-78,13),(-94,15.5),(-110,17),(-114,18)]
 if lod==0:ocular=[ocular[i] for i in [0,1,2,3,5,6,9,11,12,15,16,17,22,23,24,25,26,29,30,32,33]]
 if lod:
  ocular[12:13]=[(-58,21),(-57,20)]
  ocular[17:17]=[(-34,16),(-33,17.5),(-26,17.5),(-25,16),(51,16),(52,17.5),(59,17.5),(60,16)]
 long('optic','scope','optic',160,ocular,72,teeth=lambda a:.5+.5*np.cos(36*a),loop=True,world=20,rate=1.25)
 long('coating','lens','glass',160,[(-99,15.6),(-96,15.6)],56,world=24,rate=2.1)
 long('objective','lens','glass',160,[(128,15),(131,15)],48,world=20,rate=1.55)
 # turrets, with knurl and machined screw
 for i in [0,2]:
  o=V(0,19,160);o[i]=0;sg=-1 if i==0 else 1;offset=0 if i==0 else 160
  profile=[(11.28,11),(16,14),(19,14),(20,11.7),(22,11.7),(23,13,1.3),(31,13,1.3),(32,12.5),(32,9),(33,8),(33,5)]
  if not lod:profile=[profile[j] for j in [0,2,4,5,6,7,8]]
  turn('drum'+str(i),'scope','turret',i,o,[(offset+sg*a,b,*e) for a,b,*e in profile[::sg]],48,world=12,rate=1.25,teeth=lambda a:.5+.5*np.cos(24*a))
  # split coin slot in the calibration dial
  z=34.4*sg+offset
  slab('dial'+str(i),'scope','dial',rect(-8.7,-8.7,8.7,8.7,8.6),1.65,.55,center=z,axis=i,steps=1,warp=lambda v:v+o,pockets=[rect(-1.25,-6.8,1.25,6.8,.8)],depth=1.1)
 # sunk hardware
 for i,(y,z,radius,thick) in enumerate([(-253,54,6,17.7),(-111,25,6,17.7),(-70,66,5,17.7),(89,60,5,17.7),(116,99,5.4,15.7),(-76,99,5.4,15.7),(-23,63,8,17.7),(310,70,3.7,21)]):
  for sign in [-1,1]:
   if (i==4 and sign==-1):continue
   if not lod and i not in (6,0,1,4,5,7):continue
   spec=[(-.12,1),(1.3,1),(2.6,.81),(2.7,.73),(2.7,.39),(1.35,.34)] if lod else [(-.12,1),(2,.84)]
   turn(f'cap{i}_{sign}','pins','pin',0,V(0,y,z),[(sign*(thick+q),radius*r) for q,r in spec[::sign]],16,world=8,rate=1.1)
 slab('clamp','bridge','oxide',[(-87,111,1),(-72,128,3),(-63,128,3),(-57,111,2)],1.6,1.1,center=-16.8)
 turn('lock','bridge','pin',0,V(0,-69,118),[(-21.1,2.2),(-21.1,3.6),(-20.1,4.3),(-18.35,4.3)],18,world=8)
# Pin at the back of the carry arch
 turn('axle','bridge','oxide',1,V(0,0,113),[(-95,4.1),(-94.4,5.2),(-92,5.2),(-87,4.7)],24,world=10,rate=1.41)
 slab('safe','lever','blue',[(-25,66,4),(-22,67,2),(-4,58,3),(2,51,2),(-7,50,2),(-25,59,3)],1.65,1,center=-21.8,bone=46)
 for f in forms:f.check()
 return forms
