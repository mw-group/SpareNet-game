"""Developable lofts, in the local art frame of the original asset.
All profile rings run from bottom, via port and crown, to bottom.
Lengths are mm until the Blender scene is built."""
import numpy as np
from math import sin,cos,pi
from collections import OrderedDict

def halfcurve(w,lo,hi,E,n=14):
 def p(a):return np.sign(a)*abs(a)**E if abs(a)>1e-9 else 0
 return [(w*p(sin(pi*i/n)),(lo+hi+(hi-lo)*p(cos(pi*i/n)))/2) for i in range(n+1)]
def roundrect(w,b,t,c):
 return [(0,t),(w-c,t),(w-.29*c,t-.29*c),(w,t-c),(w,b+c),(w-.29*c,b+.29*c),(w-c,b),(0,b)]
def oval(w,b,t,n=10):
 return halfcurve(w,b,t,1,n)
def axis(s,pr):
 return [(x,s,z) for x,z in pr]
def cumulative(d):return np.r_[0,np.cumsum(d)]

# Texels per mm. The front of the rear sight has its own chart.
dpi={'case':7.4,'wood':6.55,'stock':5.6,'mag':5.55,'grip':5.4,'barrel':5.35,
     'gas':5.5,'knob':8,'carrier':6,'notch':10,'leaf':8,'tower':7,'blade':9,'earL':7,'earR':7,
     'block':12,'block2':8,'shoe':10,'ridge':7,'heel':4,'pad':4.8,'grain':6.2,'breech':5.3}
def chart(key,w,h,**data):
 assert key not in charts,key
 a=dpi.get(key,5.1)
 charts[key]=dict(w=int(max(26,w*a)),h=int(max(26,h*a)),**data)
def pack(scale):
 # Best short-side-fit. Keep every chart's orientation for tangent maps.
 free=[(0,0,4096,4096)]; out={}
 for key in sorted(charts,key=lambda k:-charts[k]['h']*charts[k]['w']):
  item=charts[key];w=int(item['w']*scale+1)+20;h=int(item['h']*scale+1)+20
  fits=[(min(W-w,H-h),max(W-w,H-h),y,x) for x,y,W,H in free if w<=W and h<=H]
  if not fits:return None
  _,_,y,x=min(fits);out[key]=(x+10,y+10,w-21,h-21)
  block=[]
  for a,b,c,d in free:
   if a+c<=x or b+d<=y or a>=x+w or b>=y+h:block.append((a,b,c,d));continue
   if a<x:block.append((a,b,x-a,d))
   if b<y:block.append((a,b,c,y-b))
   if a+c>x+w:block.append((x+w,b,a+c-x-w,d))
   if b+d>y+h:block.append((a,y+h,c,b+d-y-h))
  free=[r for r in set(block) if not any(s!=r and r[0]>=s[0] and r[1]>=s[1] and r[0]+r[2]<=s[0]+s[2] and r[1]+r[3]<=s[1]+s[3] for s in block)]
 return out
class Part:
 def __init__(self,name,bone):
  self.name='gun-'+name;self.bone=bone;self.V=[];self.F=[];self.U=[];self.key=[]
 def face(self,ix,key,uvs):
  self.F.append(list(ix));self.U.append(uvs);self.key.append(key)
 def ntri(self):return sum(len(f)-2 for f in self.F)
 def skin(self,key,sections,keep,steps,cap1='steel',cap2='steel',mirror=0,capax=(0,2),metric=None,holes=()):
  S=np.array([s for s,pts in sections],float); H=np.array([pts for s,pts in sections],float);n=len(H[0])-1
  assert np.all(np.diff(S)>0),key
  L=H[:,1:, :][:,::-1].copy();L[:,:,mirror]=2*H[:,0:1,mirror]-L[:,:,mirror]
  P=np.concatenate([L,H],axis=1)
  # local developed arc length and height, keeping the hand's side unique
  T=np.array(metric) if metric is not None else cumulative(np.maximum(.28,np.linalg.norm(np.diff(H,axis=1),axis=2).mean(axis=0)))
  T=np.r_[-T[:0:-1],T]
  W=cumulative(np.maximum(np.diff(S),np.linalg.norm(np.diff(H,axis=0),axis=2).mean(axis=1)))
  # more density at the back slope and neck
  if key=='stock': W=cumulative(np.diff(W)*np.where(S[1:]>-146,1.40,.83))
  us=W/W[-1];vs=(T-T[0])/(T[-1]-T[0])
  chart(key,W[-1],T[-1]*2,S=S,T=T,us=us,vs=vs,P=P)
  Is=list(range(len(S))) if not low else [i for i,x in enumerate(S) if i==0 or i==len(S)-1 or x in keep]
  Ks=list(range(n+1)) if not low else ([0,*steps,n] if type(steps)==list else list(range(0,n,steps))+[n])
  K=[n-i for i in Ks[:0:-1]]+[n+i for i in Ks]
  rings={}
  for i in Is:
   if i==0 and cap1==None:r=self.last
   else:
    r=list(range(len(self.V),len(self.V)+len(K)-1));self.V.extend(P[i,K[:-1]])
   assert len(r)==len(K)-1
   rings[i]=dict(zip(K,r+r[:1]))
  self.last=r
  # Each vent is a through cutting, with a rolled edge on both sides.
  omit=set()
  for slot,(a,b,c,d) in enumerate(holes):
   ia=list(S).index(a);ib=list(S).index(b)
   loop=[]
   for side in (-1,1):
    lo,hi=sorted([n+side*c,n+side*d])
    I=[i for i in Is if ia<=i<=ib];J=[k for k in K if lo<=k<=hi]
    assert I[0]==ia and I[-1]==ib and J[0]==lo and J[-1]==hi
    for i in I[:-1]:
     for k in J[:-1]:omit.add((i,k))
    if side<0:J=J[::-1]
    R=[(i,J[0]) for i in I[:-1]]+[(ib,j) for j in J[:-1]]+[(i,J[-1]) for i in I[:0:-1]]+[(ia,j) for j in J[:0:-1]]
    loop.append([rings[i][k] for i,k in R])
   q=np.array(self.V)[loop[0]]
   dist=cumulative(np.linalg.norm(q-np.roll(q,-1,axis=0),axis=1))
   # matching loft on both levels for the wall of the aperture
   per=key+'-vent'+str(slot)
   chart(per,*((26,42) if key=='wood' else (15,13)),vent=True)
   L,R=loop
   prev=L;u=0
   for f in ([1] if low else [.06,.94,1]):
    if f==1:r=R
    else:
     points=np.array(self.V)[L]*(1-f)+np.array(self.V)[R]*f
     points[:,1:]=points[:,1:]*.91+.09*points[:,1:].mean(0)
     r=list(range(len(self.V),len(self.V)+len(points)));self.V.extend(points)
    for l in range(len(r)):
     j=(l+1)%len(r);v,t=dist[l:l+2]/dist[-1]
     self.face([prev[l],prev[j],r[j],r[l]],per,[(u,v),(u,t),(f,t),(f,v)])
    prev=r;u=f
  for i,j in zip(Is,Is[1:]):
   for k,l in zip(K,K[1:]):
    if (i,k) in omit:continue
    self.face([rings[i][k],rings[i][l],rings[j][l],rings[j][k]],key,[(us[i],vs[k]),(us[i],vs[l]),(us[j],vs[l]),(us[j],vs[k])])
  for end,cap in enumerate([cap1,cap2]):
   if not cap:continue
   name=key+str(end) if cap=='steel' else cap
   i=Is[-1] if end else 0
   ps=P[i,:-1,capax].T;mn=ps.min(0);mx=ps.max(0)
   assert min(mx-mn)>.01,key
   chart(name,*(mx-mn),dims=mx-mn,cap=True)
   a=(P[i,K[:-1]][:,capax]-mn)/(mx-mn)
   loop=[rings[i][k] for k in K[:-1]]
   if key in ('mag','stock','barrel','grip','wood','carrier','knob','tower','blade','guard','catch','hook','earL','earR'):
    center=len(self.V);self.V.append(np.mean([self.V[r] for r in loop],axis=0))
    for k,l in enumerate(loop):
     self.face([center,loop[k-1],l],name,[a.mean(axis=0),a[k-1],a[k]])
   else:self.face(loop,name,[tuple(v) for v in a])
def build(world=False):
 global low,parts,charts,layout
 low=world;parts=[];charts=OrderedDict()
 def part(n,bone=38):
  p=Part(n,bone);parts.append(p);return p
 p=part('frame')
 # Stock wrist and comb. Slope of the cloth reverses at the overlap.
 N=26
 stock=[(-293,16,-38,68),(-292.4,17.7,-40,70.6),(-290,19,-42,72),(-283,19,-41.4,73),(-281,18.7,-41,73),(-280,17.4,-39.7,72),(-278,18.6,-40,73),
 (-258,18.5,-35,74.8),(-254,18.5,-34,75),(-202,18,-21,78),(-178,17.8,-14,78),(-162,17.6,-8,79),(-152,17.5,-4,79),(-145,17.2,0,79),(-140,17,4,78.6),(-136,16.4,9,78),
 (-124,15.7,22,74),(-118,15.4,27,72),(-110,15.4,31,71),(-102,15.2,34,70),(-96,15.2,36,70),(-88,15.3,38,71),(-75,16,40,75),(-62,17.2,41.4,81),(-58,17.5,41.9,82.5),(-56.5,17,42,82.5),(-55,16.7,42,82)]
 wraps=[(-252,.2),(-251,2.2),(-249,3),(-245,2.75),(-241,3.4),(-237,2.2),(-235,2.6),(-233,4.5),(-229,4.8),(-225,3.8),(-223,3.5),(-221,5.4),(-218,5.3),(-214,3.3),(-211,3.6),(-207,2.7),(-205,1.8),(-204,.1)]
 S=[]
 for s,w,b,t in sorted(stock+[(s,18.25,-34+(s+254)*.25,75+(s+254)*.058) for s,a in wraps]):
  layer=dict(wraps).get(s,0)
  pr=[]
  for j,(x,z) in enumerate(halfcurve(w,b,t,.625 if s<-144 else .68,N)):
   ang=j*pi/N;yy=s
   if s<=-278: yy+=.108*(t-z)
   if -258<=s<=-202:
    u=(s+258)/56;v=(t-z)/(t-b)
    yy+=-10*v+min(1,layer)*(.82*sin(ang*4+u*7)+.52*sin(ang*8-u*3))+5.5*sin(pi*u)*(v-.6)
    a=layer*(.93+.12*sin(ang*3+u*8)+.09*sin(ang*6+u*19))
    x+=a*sin(ang);z+=a*cos(ang)
   pr.append((x,yy,z))
  S.append((s,pr))
 wk=[2,5,8,12,15,16,19,22,24]
 p.skin('stock',S,[-290,-281,-278,-254,-249,-233,-218,-207,-202,-162,-145,-136,-124,-110,-96,-75,-58],wk,'heel',None)
 # One continuous surface through the steel body. Recoil button, rolled
 # beads at the shoulders, return flanges and magazine well reinforcement.
 S=[(-55,S[-1][1])]
 profile=[(0,111.7),(3.4,111.5),(6,110.9),(7.7,110.1),(9.1,109.45),(11.5,108),(13.9,106),(15.9,103.2),(17.4,100),(18.2,96.9),(18.5,93),(19.6,92),(19.7,90),(19.1,89),(16.8,88.6),(16.1,87.7),(16.1,76.4),(16.6,75.5),(18.45,74.4),(18.7,73.4),(18.7,69),(18.7,50),(18.7,45.8),(18.2,44),(16.6,42.4),(14.5,42),(0,42)]
 assert len(profile)==N+1
 stations=[(-54.4,83.6,0),(-53,85,0),(-51.7,86.2,0),(-51,87,0),(-49.5,88.2,0),(-48,90,2),(-46,92.2,4.8),(-44,94.4,5.5),(-35.5,103.9,5.5),(-33.5,106,4.3),(-32,107.4,1),(-30,109,0),(-27.4,110.6,0),(-25,111.45,0),(-22,111.7,0)]
 for c in [-15.5,47]:
  stations+= [(c+d,111.7+u,0) for d,u in [(-6,0),(-4.7,.5),(-3.6,1.82),(-2.4,2.25),(2.4,2.25),(3.6,1.82),(4.7,.5),(6,0)]]
 stations+= [(s,111.7+u,0) for s,u in [(78,0),(80,-.35),(81.3,-1.9),(83,-1.9),(84.7,-.4),(86,0),(149,0),(151,.7),(152,1),(157,1),(159,.55),(160,0)]]
 for s,h,btn in stations:
  pr=[]
  for j,(x,z) in enumerate(profile):
   if j<=19:
    z=73.4+(z-73.4)*((min(h,111.7)-73.4)/38.3)
   swell=max(h-111.7,0) if s<80 or j>11 else 0
   a=j/10*pi*.5
   if j<=10:
    x+=swell*sin(a);z+=swell*max(cos(a),0)
   z+=btn*[1,1,.98,.74,.04][j] if j<5 else 0
   if s>149 and j>=17:x*=1+min(1,(s-149)/3)*.062
   if s<-51:x*=.95
   pr.append((x,s,z))
  S.append((s,pr))
 p.skin('case',S,[-53,-48,-35.5,-27.4,-21.5,-17.9,-13.1,-9.5,41,44.6,49.4,53,81.3,86,151],
        wk,None,None)
 # Matching vents through the forward wood with eased mouths
 S=[(160,S[-1][1])]
 controls=[(162,22,42,110),(164,22.7,42,111),(170,22.7,42,111),(171,21.5,43.4,109),(173,21.8,43,109),(179,22,43.3,109.3),(208,22.7,45,111),(235,23.5,48,111),(270,23.8,50.4,111),(296,23,51,111),(312,21.5,52,109),(314,20.8,52.8,108.8),(316,22,51,111),(318,22,51,111),(327,22,51,111),(329,21.7,51.4,110.5),(331,20,53,109)]
 centers=[198,231,264,297]
 for s in sorted([r[0] for r in controls]+[c+d for c in centers for d in [-13,-11,-8,8,11,13]]):
  w,b,t=[np.interp(s,*np.array(controls)[:,[0,i]].T) for i in [1,2,3]]
  ferrule=s<=170 or s>=316
  q=min(abs(c-s) for c in centers)
  corner=1.9 if q==11 else 0
  r=w-1.5 if ferrule else 18.2
  pr=[(0,t),(4.3,t-.35),(8.6,t-1.6),(12.2,t-3.5),(15,t-6),(16.8,t-9),(r,94),(r,91),(r,88-corner),(r-.3,86),(r-.6,84),(r-.9,82),
    (r-.65,79.5+corner),(w-2,78.7),(w-.4,77),(w,75),(w-.35,73.25),(w-1.6,71),(w-1.65,68),(w-1.45,66),(w-.1,63),(w-.2,61),(w-1.2,b+7),(w-4,b+3),(w-7,b+1.3),(9,b+.35),(0,b)]
  if ferrule:
   for i in range(7,22):pr[i]=(w-.007*(i-15)**2,pr[i][1])
  # Support palm scoop. Preserve the front ferrule and the bridge
  # under the thumb. The two edges of the upper meet the distal pads.
  amount=np.interp(s,[160,181,208,236,273,295,312,331],[0,0,.85,1,.86,.78,0,0])
  shaped=[]
  for k,(x,z) in enumerate(pr):
   lift=np.interp(k,[0,18,19,20,21,22,23,24,26],[0,0,.5,2,2.3,3.78,5.32,5.47,4.82])
   swell=np.interp(k,[0,4,5,6,7,8,12,13,15,18,20,21,23,24,26],[0,0,.89,2.62,3.23,3.08,2.91,.75,-.42,-2.,-2.9,-3.7,-3.4,-2.7,0])
   shaped.append((x+swell*amount,z+lift*amount))
  S.append((s,axis(s,shaped)))
 p.skin('wood',S,[164,170,173,235,312,316,329]+[c+d for c in centers for d in [-11,-8,8,11]],wk,None,'breech',holes=[(c-11,c+11,8,12) for c in centers])
 # Swaged magazine with concave channels. Each crease dies into the
 # flat at its own radius. The top lip and folded base turn into caps.
 m=part('magazine',40);S=[]
 stations=[(0,12,35,0),(2,13,36,0),(6,13.1,36,0),(8,13.9,37,0),(11.5,14.2,37,0),(13,13.9,37,0),(15,13,36,0),
  (17,13.7,36.2,.12),(19,13.7,36.2,.65),(21,13.7,36.2,.96)]
 stations+=[(s,13.7,36.2,1.) for s in range(24,181,9)]
 stations+=[(182,13.7,36.2,.94),(184,13.7,36.2,.76),(186,13.7,36.2,.27),(188,13.7,36.2,0),
  (190,13.3,36.2,0),(192,14.9,38,0),(193.5,15.2,38.4,0),(198,15.1,38.4,0),(200,14.3,38.2,0),(201,13,37,0)]
 for s,w,h,e in stations:
  r=234;t=.893*s/r
  pr=[(0,h),(5,h),(w-4,h),(w-2,h-.52),(w-.5,h-2),(w,h-4)]
  for yy in [24,12,0,-12,-24]:
   for dy,dep in [(5.7,0),(4.3,.16),(3,.77),(1.9,1),(-1.9,1),(-3,.77),(-4.3,.16),(-5.7,0)]:
    pr.append((w-2.08*e*dep,yy+dy*(.6+.4*e)))
  pr.extend([(w,4-h),(w-.5,2-h),(w-2,.52-h),(w-4,-h),(5,-h),(0,-h)])
  S.append((s,[(x,112+r-(r-y)*cos(t),41.86-(r-y)*sin(t)) for x,y in pr]))
 m.skin('mag',S,[8,13,21,42,60,87,114,141,168,182,190,193.5,198],[2,5]+[i+d for i in range(6,46,8) for d in [0,2,5,7]]+[46,48],'grain','pad',capax=(0,1))
 # pistol grip swept back with finger scallop, flared base and ferrule
 p=part('handle')
 S=[]
 for s,w,b,t in [(0,17,-38,19),(4,17,-38,19),(5.5,16.6,-37.4,18.4),(6,15.1,-36,17),(8,15,-37,18),(16,14.7,-32,15),(27,15,-30,14),(39,15.6,-32,15),(52,16,-37,13.5),(70,16,-44,8),(86,16.3,-49,2.5),(101,16,-51,-1),(104,15.6,-51,-1.5),(106,17,-54,0),(111,17,-54,0),(115,14.5,-51,-4)]:
  fullness=np.interp(s,[0,8,16,27,39,52,70,86,101,115],[0,0,.2,.65,1,1,1,1,.45,.28])
  w+=fullness*3.18
  t+=np.interp(s,[0,16,27,39,52,70,86,101,115],[0,0,2.25,4.42,4.3,4.23,6.1,3.,1.67])
  S.append((s,[(x,y,41.85-s) for x,y in halfcurve(w,b,t,.65-.089*fullness,19)]))
 p.skin('grip',S,[5.5,8,16,27,39,52,70,101,106,111],[2,5,9,14,17],'steel','steel',capax=(0,1))
 # turned barrel with integrated front sight ramp, stepped crown, recessed bore
 p=part('barrel');S=[]
 for s,y,r,h in [(331.15,331.15,12.9,0),(337,337,13.2,0),(339,339,12.9,0),(342,342,11,0),(344,344,10.8,0),(371,371,10.8,0),(374,374,11,0),(377,377,13,0),(396,396,13,0),(399,399,10.2,0),(400,400,9.8,0),(422,422,9.8,0),(424,424,10.2,0),(427,427,13,2),(431,431,13,8),(432,432,13,9),(453,453,13,9),(454,454,13,8),(456,456,13,0),(459,459,10,0),(466,466,10,0),(468,468,13.5,0),(470,470,13.5,0),*[(v,v,13.25,0) for c in (475,482,489) for v in (c-2,c+2)],(494,494,13.25,0),(496,496,12.9,0),(498,497,11,0),(503,497,6.8,0),(506,494,5.3,0),(538,462,5.3,0)]:
  pr=oval(r,82-r,82+r,20)
  if y in (377,396):pr[:5]=[(0,95),(2,95),(4,95),(6,95),(7.8,95)]
  if h:pr[:7]=[(0,82+r+h),(3,82+r+h),(6,82+r+h),(7.5,81.5+r+h),(8.5,82+r+h*.8),(9.5,94),(11,90)]
  S.append((s,axis(y,pr)))
 p.skin('barrel',S,[339,342,374,377,396,399,424,432,453,456,459,466,468,473,477,480,484,487,491,496,498,503,506], [3,5,7,10,13,16,18], 'steel','ring',holes=[(c-2,c+2,3,5) for c in (475,482,489)])
 # bent gas conduit, down into the saddle
 p=part('piston');S=[]
 for s,y,z,r in [(0,331.14,102.2,6.95),(8,339,102.2,6.95),(10,341,102.2,6),(33,364,102.2,6),(35,366,102.2,7.3),(43,374,102.2,7.3),(47,378,101.7,7.3),(51,382,100.8,7.3),(57,389,97,7.2),(61,393,95.75,5.4)]:
  pr=oval(r, max(95.2,z-r),z+r,14)
  if s>=47:pr[-5:]=[(r*.99,96.84),(r*.97,96.39)]+[(r*.94,95.8),(r*.72,95.18),(0,95.18)]
  S.append((s,axis(y,pr)))
 p.skin('gas',S,[8,10,33,35,43,47,57],[3,6,9,12],'steel','steel')
 # guard follows an elliptical return. Local half-width is in X.
 def ribbon(name,key,pts,w,keep,bone=38):
  p=part(name,bone);S=[];s=0
  for i,(y,z,r,ang) in enumerate(pts):
   if i:s+=np.hypot(y-pts[i-1][0],z-pts[i-1][1])
   a=ang*pi/180
   S.append((s,[(x,y+d*cos(a),z+d*sin(a)) for x,d in roundrect(w,-r,r,min(r*.65,1.4))]))
  p.skin(key,S,[S[i][0] for i in keep],[2,5],'steel','steel',capax=(0,1))
 ribbon('bow','guard',[(21.6,41.8,2.4,0),(21.6,20,2,0),(22.8,15,2,25),(26.8,12,2,65),(32,11.7,2,90),(57,11.7,2,90),(60.4,13,2,115),(63.5,17,2,155),(64,23,2,180),(64,41.8,2.5,180)],6.7,[1,2,3,6,7,8])
 ribbon('trigger','hook',[(39,41.82,5,0),(41,38,4.5,6),(43,33,3,8),(43,28,2.5,-11),(41,23,2.4,-32),(38,20,2,-52),(34,18,1.6,-65)],4.1,[1,2,3,4,5],42)
 ribbon('lock','catch',[(71.9,41.8,2.5,0),(71.9,33,2.5,-2),(71.9,23,2.5,-7),(71.6,15,2,-12),(70,8,2.5,-18),(69,5,3,-25)],8.2,[2],43)
 # operating handle and polished bolt. Side hoop is extruded along X.
 for side,key,name,bone in [(-1,'knob','lever',44),(1,'carrier','bolt',39)]:
  p=part(name,bone);S=[]
  if side==-1:
   for d,w,r,y in [(17.5,10,5.55,70),(20.3,10,5.55,70),(21,10,5.55,70),(26,6.5,4.3,71),(33,6.4,4.6,73),(36,9.6,6.6,74),(37,10,7,74),(38,9,6,74.3),(39,10,7,74.5),(40,9,6,74.7),(41,10,7,75),(42,9,6,75),(43,10,7,75),(46,7,5,75)]:
    S.append((d,[(-d,y+u,82+z) for u,z in halfcurve(w,-r,r,.75,16)]))
  else:
   for d,w,r in [(17.3,39,4.8),(19.4,39,4.8),(20.6,37,4.3)]:
    S.append((d,[(d,106+u,82+z) for u,z in roundrect(w,-r,r,2)]))
  p.skin(key,S,[21,26,33,37,43,19.4],([2,5,8,11,14] if side<0 else [1,3,4,6]), 'steel','shoe' if side==-1 else 'ridge',mirror=1,capax=(1,2))
 # rear tangent sight with stepped adjustment slide and wide V-notch
 p=part('backsight')
 S=[]
 for y,w,t,b in [(87,14,119,111.88),(90,15,119.3,111.9),(96,16,120.7,111.9),(98,16,121,111.9),(100,17.6,122,111.9),(104,17.6,122,111.9),(105,16,121,111.9),(109,13,121,111.9),(135,13,122,111.9),(137,16,124,111.9),(139,16,126,111.9),(150,16,126,111.9),(157,14,120,111.9)]:
  S.append((y,axis(y,[(x,z-.021*x*x if i>=4 else z) for i,(x,z) in enumerate(roundrect(w,b,t,2.6)[:-1]+[(8,b),(5,b),(3,b),(0,b)])])))
 p.skin('leaf',S,[96,100,105,109,135,139,150],[1,3,4,6,7,9],'steel','steel')
 p=part('notch');S=[]
 for y,w,t,b in [(85,15.4,134.7,120.2),(86,16.8,135.8,119.65),(87.5,17,136,119.62),(94,17,136,120.8),(96,15.8,134.5,121.21)]:
  pr=[(0,128),(2.5,128),(3.8,129),(4.3,t),(w-3,t),(w-1,t-1),(w,t-3),(w,125),(w-1,b+2),(w-3,b),(0,b)]
  S.append((y,axis(y,pr)))
 p.skin('notch',S,[87.5,94],[2,3,4,6,7,9],'block','block2')
 p=part('frontsight');S=[]
 for z,w,b,f in [(104.12,7,432,453),(107,7,433,452),(115,5,438,451),(119,6,439,451),(122,12,439,451),(126,13.4,439,451)]:
  S.append((z,[(x,y,z) for x,y in roundrect(w,b,f,2)]))
 p.skin('tower',S,[115,122,126],[1,4],'steel','steel',capax=(0,1))
 if S:
  p=part('post')
  S=[(z,[(x,y,z) for x,y in roundrect(w,445-w,445+w,min(1,w*.45))]) for z,w in [(126.12,3.5),(129,2.7),(130,1.65),(136,1.65)]]
  p.skin('blade',S,[],[1,4],'steel','steel',capax=(0,1))
  for side,name in [(-1,'left'),(1,'right')]:
   p=part('ear-'+name);S=[]
   for z,b,f,w in [(126.14,439,451,13),(130,439,451,14),(136,440,451,14),(142,441,450,12.4),(145,442,449,10.6)]:
    S.append((z,[(side*(w+d),445+x,z) for x,d in roundrect((f-b)/2,-2,2,.9)]))
   p.skin('earL' if side<0 else 'earR',S,[130,136,142],[1,3,4,6],'steel','steel',mirror=1,capax=(0,1))
 for factor in np.arange(1.22,.70,-.005):
  layout=pack(factor)
  if layout:break
 assert layout
 for p in parts:
  # Remove shavings from vents and cropped profiles.
  used=sorted(set(k for f in p.F for k in f));re={k:i for i,k in enumerate(used)}
  p.V=np.array(p.V)[used];p.F=[[re[i] for i in f] for f in p.F]
  for i,key in enumerate(p.key):
   x,y,w,h=layout[key]
   p.U[i]=np.array(p.U[i])*[w,h]+[x+.5,y+.5]
 return parts,charts
if __name__=='__main__':
 for level in [False,True]:
  parts,maps=build(level)
  print([(p.name,p.ntri()) for p in parts],sum(p.ntri() for p in parts),round(sum(w*h for x,y,w,h in layout.values())/4096**2,3),[(key,layout[key],round(layout[key][2]/(maps[key]['w']/a),2)) for key,a in list(dpi.items())[:7]])
