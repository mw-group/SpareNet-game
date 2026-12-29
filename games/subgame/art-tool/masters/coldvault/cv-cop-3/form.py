"""Pattern drafting and sculpture in mm. Each strip has its own arc-length chart."""
from math import *
import numpy as np
from collections import Counter
pi2=pi*2
def cl(x):return min(1.,max(0.,x))
def smooth(x):x=cl(x);return x*x*(3-2*x)
def gp(x,w=1):return exp(-(x/w)**2)
def power(x,p):return copysign(abs(x)**p,x)
def mix(a,b,t):return a*(1-t)+b*t
def tween(a,b,t):return tuple(mix(x,y,t) for x,y in zip(a,b))
def lerp(table,x):
 for a,b in zip(table,table[1:]):
  if x<=b[0]:return tween(a[1:],b[1:],cl((x-a[0])/(b[0]-a[0])))
 return table[-1][1:]
def wt(*pairs):
 d={}
 for b,w in pairs:
  if w>.0001:d[b]=d.get(b,0)+w
 return d
def along(z,keys):
 for (a,b),(c,d) in zip(keys,keys[1:]):
  if z<=c:
   t=smooth((z-a)/(c-a))
   return wt((b,1-t),(d,t))
 return {keys[-1][1]:1}
def torso(x,y,z):
 return along(z,[(994,'hips'),(1097,'spine'),(1189,'chest'),(1280,'chest2'),(1465,'chest2'),(1522,'neck'),(1574,'head')])
def side(s):return '.L' if s==1 else '.R'
def leg(s):
 def weight(x,y,z):
  a=side(s)
  if z<119:return along(-y,[(62,'foot'+a),(155,'toe'+a)])
  return along(z,[(106,'foot'+a),(222,'leg2'+a),(474,'leg2'+a),(618,'leg1'+a),(822,'leg1'+a),(973,'hips'),(1060,'spine')])
 return weight
def arm(s):
 def weight(x,y,z):
  a=side(s)
  if z>1280:
   d=abs(x)-max(0,1370-z)*.25
   t=smooth((d-95)/72)
   k=smooth((abs(x)-137+(1390-z)*.5)/94)
   return wt(('chest2',1-t),('clavicle'+a,t*(1-k)),('arm1'+a,t*k))
  return along(z,[(916,'hand'+a),(982,'arm2'+a),(1123,'arm2'+a),(1240,'arm1'+a)])
 return weight
def ring(n,fn,at=0):return [fn(pi2*i/n+at) for i in range(n)]
def oval(n,z,w,d,y=0,x=0,p=1):return ring(n,lambda t:(x+w*power(sin(t),p),y-d*power(cos(t),p),z))
def close(r):return list(r)+[r[0]]
charts=[]
group='body'
class Chart:
 def __init__(self,name,mat,grid,weight,scale=1,reverse=False,skip=None,custom=None):
  self.name=name;self.mat=mat;self.group=group;self.scale=scale;self.reverse=reverse;self.skip=skip or set()
  self.p=p=np.array(grid,dtype=float)
  self.m,self.n=p.shape[:2];self.weight=weight
  self.u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=1),axis=-1).mean(axis=0))]
  self.v=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=-1).mean(axis=1))]
  if custom is not None:self.u,self.v=custom
  self.u=np.maximum.accumulate(self.u+np.arange(self.n)*.001)
  self.v=np.maximum.accumulate(self.v+np.arange(self.m)*.001)
  self.size=np.array([self.u[-1],self.v[-1]])*scale
  charts.append(self)
def strip(name,mat,rows,weight,scale=1,rev=False,skip=None):
 return Chart(name,mat,[close(r) for r in rows],weight,scale,rev,skip)
def center(r):return np.mean(r,axis=0).tolist()
def disk(r,cen=None):return [center(r) if cen is None else cen]*len(r)
def tube(name,mat,points,radius,weight,n=8,scale=1,loop=False,up=(0,1,0)):
 path=np.array(points,float);rows=[];B=np.array(up,float)
 for i,O in enumerate(path):
  T=path[(i+1)%len(path) if loop else min(i+1,len(path)-1)]-path[i-1 if loop else max(i-1,0)]
  T/=np.linalg.norm(T)
  A=np.cross(B,T);A/=np.linalg.norm(A)
  B=np.cross(T,A)
  a,b=radius if isinstance(radius,tuple) else (radius,radius)
  rows.append(ring(n,lambda t:O+a*cos(t)*A+b*sin(t)*B))
 if loop:rows.append(rows[0])
 else:rows=[disk(rows[0])]+rows+[disk(rows[-1])]
 return strip(name,mat,rows,weight,scale)
def press(name,mat,fn,w,h,weight,bevel=4,count=3,scale=1,depth=9,nx=1,ny=1):
 # open backed, padded, radiused patch in local tangent coordinates
 def rim(off,z):
  out=[]
  for j in range(4):
   a=j*pi/2;X=(1 if j in [0,3] else -1)*(w/2-bevel);Y=(1 if j<2 else -1)*(h/2-bevel)
   for k in range(count):
    t=a+k*pi*.5/(count-1)
    out.append(fn(X+(bevel-off)*cos(t),Y+(bevel-off)*sin(t),z))
   for k in range(1,nx if j%2==0 else ny):
    t=k/(nx if j%2==0 else ny)
    out.append(fn((X*(1-2*t) if j%2==0 else X)+(bevel-off)*cos(a+pi/2),(Y*(1-2*t) if j%2 else Y)+(bevel-off)*sin(a+pi/2),z))
  return out
 r=min(bevel*.72,depth*.4);rs=[rim(.7,0),rim(0,depth-r),rim(r,depth)]
 for k in ([.88,.73,.47,.2] if w>65 else [.76,.4]):
  ring2=[]
  for point in rs[2]:
   ring2.append(tween(fn(0,0,depth+2),point,k))
  rs.append(ring2)
 rs+=[disk(rs[-1],fn(0,0,depth+2))]
 return strip(name,mat,rs,weight,scale)
def pin(name,mat,fn,r,weight,n=10,h=7):
 rows=[ring(n,lambda t:fn(a*r*cos(t),a*r*sin(t),z)) for a,z in [(.95,0),(1,h*.72),(.73,h),(0,h+.35)]]
 return strip(name,mat,rows,weight,1)
def corner(w,h,r,count=3):
 return [(x*(w/2-r)+r*cos(pi/2*(k+i/(count-1))),y*(h/2-r)+r*sin(pi/2*(k+i/(count-1)))) for k,(x,y) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for i in range(count)]
def buckle(name,fn,w,h,weight,mat='steel',r=8,g=4):
 tube(name,mat,[fn(x,y,0) for x,y in corner(w,h,r)],g,weight,8,1,True,tuple(np.subtract(fn(0,0,1),fn(0,0,0))))
 tube(name+'bar',mat,[fn(x,0,0) for x in [-w*.5,w*.5]],g*.87,weight,6,.85,False,tuple(np.subtract(fn(0,0,1),fn(0,0,0))))
def seamrows(rows,i,j,w,h):
 return [rows[j][k%len(rows[0])] for k in range(i,i+w)]+[rows[k][(i+w)%len(rows[0])] for k in range(j,j+h)]+[rows[j+h][k%len(rows[0])] for k in range(i+w,i,-1)]+[rows[k][i] for k in range(j+h,j,-1)]
def gaps(i,j,w,h):return {(b,a) for a in range(i,i+w) for b in range(j,j+h)}
def sole(s):
 # sculpted last with raised heel, curved arch, rocking toe and turned welt
 def loop(z,w,F,B,p=0.8,bow=0):
  def pt(t):
   u=power(cos(t),p);y=(F+B)/2-(B-F)*u/2
   x=w*power(sin(t),p)*(1-.15*gp(y-68,60)-.13*gp(y+10,43)+.045*gp(y+107,45))
   x+=161-.105*(y-29)
   return (s*x,y,z+bow*(10*gp(y+182,35)+8*gp(y+6,30)))
  return ring(24,pt,-pi/4)
 rows=[loop(*a) for a in [(7,57,-178,105,.69,1),(11,61,-183,108,.7,1),(23,62,-185,109,.7,.8),(26,64,-187,110,.7,.8),(32,63,-186,109,.7,.8),(34,59,-182,105,.74,.8),(47,58,-179,102,.82,.65),(62,56,-173,99,.8,.4),(73,55,-159,97),(78,53,-122,95),(92,53,-81,91),(117,51,-55,87),(131,48,-42,83),(145,48,-37,82),(158,52,-38,84),(168,50,-35,83),(208,53,-30,86),(233,54,-30,88),(246,55,-31,89)]]
 strip('boot','boot',[disk(rows[0])]+rows,leg(s),1,s<0)
 # lacing paths follow eye stays
 for i,(y,z,w) in enumerate([(-105,83,31),(-72,99,28),(-54,121,25),(-43,144,24),(-41,166,24),(-38,189,24),(-36,212,25)]):
  for k in (-1,1):
   X=161-.105*(y-29)
   if i>0:
    tube('lace','lace',[(s*(px-k*pw),py+7,pz),(s*(px*.5+X*.5),.5*(py+y)-5,.5*(pz+z)+6*k),(s*(X+k*w),y+7,z)],3.3,leg(s),5,.78,up=(0,0,1))
   if True:pin('eyelet','brass',lambda a,b,c:(s*(X+k*w+a),y+9-c,z+b),6,leg(s),7)
  px,py,pz,pw=X,y,z,w
 for i,y in enumerate([-155,-124,-93,-62,-31,38,68,90]):
  half=[44,53,56,55,49,46,47,44][i]
  def tread(u,v,d):
   return (s*(161-.105*(y-29)+u),y-v,13+7*gp(y+182,34)-d)
  press('lug','pad',tread,2*half,21,leg(s),6,2,.7,11)
 return rows[-1]
def trousers(s):
 wgt=leg(s)
 boot=sole(s)
 # asymmetrical compression folds following the knee and ankle
 prof=[(243,61,68),(247,73,78),(259,79,84),(272,80,84),(281,66,73),(293,70,79),(306,76,86),(325,76,85),(340,70,77),(360,73,81),(392,71,83),(432,70,82),(475,67,80),(498,69,80),(513,73,83),(528,70,83),(545,73,85),(565,73,87),(581,78,92),(597,78,89),(612,74,90),(635,78,94),(671,82,98),(719,86,105),(752,89,110),(781,90,112),(796,93,116),(811,94,116),(829,96,117),(847,96,119)]
 def pt(z,w,d,t):
  x=125-.089*(z-548)
  y=lerp([(240,28),(440,6),(545,-12),(615,-4),(756,12),(855,9)],z)[0]
  az=t+s*.63;front=cos(t)
  a=sin(2*az+.023*z)+.65*sin(5*t-.021*z)+.35*cos(7*t+.019*z)
  rr=(2+gp(z-303,90)*3+2.4*gp(z-560,57))*a
  zz=z+(7*sin(2*t+s+.01*z)+5*sin(t-.018*z))*(.5+1.25*gp(z-338,80)+gp(z-570,87))
  zz+=front*(12*gp(z-520,74)+9*gp(z-795,100))*sin(t*1.4+s)
  for level,tilt,amp,ang,breadth in [(279,11,6,1,8),(323,-24,9,.3,13),(381,38,8,-1,15),(466,-34,7,.4,12),(517,20,6,-2,8),(548,-13,9,3,10),(576,17,8,2.4,10),(603,-22,7,-.1,11),(740,39,6,.2,14),(792,29,9,0,10),(823,-24,7,3,8)]:
   h=(zz-level-tilt*sin(t+s*.29)-s*6)/breadth
   rr+=amp*(gp(h+1.3,1.25)-1.1*gp(h))*exp(1.4*(cos(t-ang)-1))
  rr*=1-.7*gp(z-847,40)
  return (s*(x+(w+rr)*sin(t)),y-(d+rr)*cos(t),zz)
 rs=[boot]+[ring(24,lambda t:pt(z,w,d,t),-pi/4) for z,w,d in prof]
 # saddle: share the inside six edges across the crotch
 def top(i):
  if i>18:return (0,73-21.667*(i-18),858-10*sin((i-18)*pi/6))
  t=pi*i/18
  return (s*191*sin(t)**.86,8-122*power(cos(t),.82)+57*power(cos(t),28),858+18*sin(t))
 end=[top(i) for i in range(24)]
 for i in range(24):
  rs[-1][i]=tween(rs[-1][i],end[i],.63)
  rs[-2][i]=tween(rs[-2][i],end[i],.32)
 rs.append(end)
 strip('trouser','pant',rs,wgt,1,s<0)
 return end[:19]
def pockets(s):
 def cargo(u,v,d):
  z=691+v-u*.06
  return (s*(111-.076*v+86*sqrt(1-(u/112)**2)+d+2*cos(u*.09+v*.035)),9+u,z)
 press('bellows','cargo',lambda u,v,d:cargo(u,v,d-6),143,185,leg(s),14,4,1.18,23,6,4)
 press('flap','flap',lambda u,v,d:cargo(u,v+69-8*gp(u,38),d+16),154,51,leg(s),8,3,1.15,10,6)
 for k in [-1,1]:
  pin('snap','brass',lambda u,v,d:cargo(k*52+u,60+v,25+d),6,leg(s),9)
def trunk():
 R=trousers(-1);L=trousers(1)
 rise=[L[:-1]+R[:0:-1]]
 for z,w,d,y,p in [(885,189,128,11,.83),(903,188,135,10,.83),(924,184,134,11,.85),(958,179,127,8,.85),(982,174,122,6,.88),(999,171,120,5,.88),(1005,170,118,4,.89)]:
  def pt(t):
   a=(3*sin(7*t+.06*z)+2*sin(12*t-.028*z))*gp(z-933,67)
   return ((w+a)*power(sin(t),p),y-(d+a)*power(cos(t),p)+10*gp(sin(t),.09)*cos(t),z+sin(3*t+z*.03)*4*gp(z-900,60))
  rise.append(ring(36,pt))
 strip('rise','pant',rise,torso)
 belt=[rise[-1]]+[oval(36,z,w,d,4,p=.87) for z,w,d in [(1006,181,130),(1011,184,132),(1050,181,129),(1056,179,127),(1057,167,116)]]
 strip('belt','belt',belt,torso,1.13)
 tuck=[belt[-1]]
 for z,w,d in [(1063,161,117),(1075,163,120),(1084,173,124),(1096,166,120),(1105,167,118)]:
  tuck.append(ring(36,lambda t:((w+4*sin(t*8+z*.03))*power(sin(t),.9),2-(d+4*sin(9*t+z*.05))*power(cos(t),.9),z+4*sin(t*4+z*.048))))
 strip('tuck','knit',tuck,torso)
 return tuck[-1]
if __name__=='__main__':print(trunk())
def hand(s,start):
 a=side(s);hw=arm(s)
 def palm(z,x,y,w,d):
  def pt(t):
   k=-power(sin(t),.69);j=-power(cos(t),.76)
   return (s*(x+w*k-j*4-2*j*j-5*gp(z-894,22)*gp(t-1,.8)),y+d*j,z+5*j*j*gp(z-865,24))
  return ring(24,pt)
 rows=[start]+[palm(*p) for p in [(928,361,-66,25,36),(916,363,-69,26,39),(903,364,-71,26,42),(890,367,-72,25,44),(877,369,-73,20,46),(865,370,-72,17,46)]]
 # knuckles and interdigital webs
 bases=[]
 for k in range(5):
  y=-120+k*23;z=[862,856,852,855,863][k];x=375-2*k
  bases.append([(s*(x+j*11.4),y,z+1.2*abs(j)) for j in [-1,0,1]])
 edge=[(s*374,-120,861),(s*365,-119,860)]
 for i in range(4):
  edge.extend([bases[i][0],(s*(358-2*i),-108.5+i*23,850+3*(i-1)**2)])
 edge.extend([bases[4][0],(s*360,-28,863),(s*367,-26,864),(s*375,-28,862)])
 for i in reversed(range(4)):edge.extend([bases[i+1][-1],(s*(390-2*i),-108.5+i*23,848+4*(i-1)**2)])
 edge+=[bases[0][-1],(s*384,-119,860)]
 # 24 edges, 6 outer edges per finger + separating webs
 rows.append(edge)
 strip('palm','skin',rows,hw,1.38,s<0,gaps(2,1,2,4))
 thumb=seamrows(rows,2,1,2,4)
 def digit(root,points,bone,name):
  n=len(root);p0=np.mean(root,axis=0)
  start=np.array(root[0])-p0
  rs=[root]
  for i,(x,y,z,w,d) in enumerate(points):
   p=np.array([x*s,y,z],float);v=p-np.array(([points[i-1][0]*s,*points[i-1][1:3]]) if i else p0)
   v/=np.linalg.norm(v)
   if not i:
    B=np.cross(v,start)*s;B/=np.linalg.norm(B)
   A=np.cross(B,v)*s;A/=np.linalg.norm(A);B=np.cross(v,A)*s
   rs.append(ring(n,lambda t:p+A*(w*power(cos(t),.86))+B*(d*power(sin(t),.86))))
  rs.append(disk(rs[-1],p+v*2))
  z0=899 if name=='thumb' else 852;z1=861 if name=='thumb' else 808
  strip(name,'finger',rs,lambda x,y,z:along(z,[(z1-13,bone+'2'+a),(z1+13,bone+'1'+a),(z0-12,bone+'1'+a),(z0+12,'hand'+a)]),1.5,s<0)
 digit(thumb,[(338,-106,895,17,17),(328,-119,882,15,14),(319,-130,865,13,14),(319,-134,858,14,13),(321,-136,850,12,12),(326,-141,835,12,11),(330,-143,825,9,9),(331,-143,822,6,6)],'thumb','thumb')
 div=[0,4,6,8,12]
 for i in range(4):
  j,k=div[i:i+2]
  root=edge[j:k+1]
  if k!=12:root+=[bases[i+1][1],edge[24-k]]
  root+=[edge[l%24] for l in range(25-k,25-j)]
  if j:root+=[bases[i][1]]
  else:root=root[:-1]
  y=-108.5+i*23;x=375-2*i;z=[852,847,850,857][i];r=[11,11.4,10.7,9.6][i]
  length=[79,87,81,68][i]
  pts=[]
  for t,f in [(.12,.985),(.35,.91),(.49,.98),(.57,.94),(.71,.84),(.79,.85),(.93,.76),(.98,.5)]:
   pts.append((x-13*t-19*t**2-3*i*t,y+(i-1.6)*t*2-3*t,z-t*length,r*f,r*f*.91))
  digit(root,pts,'index' if i==0 else 'fingers','finger')
def sleeve(s,hole):
 aw=arm(s);rows=[hole]
 def pt(t,z,w,d):
  if z>=1185:
   x=lerp([(1185,256),(1250,232),(1340,209),(1395,181)],z)[0]
   y=lerp([(1185,22),(1400,1)],z)[0];ang=.39+.74*smooth((z-1310)/96)
  else:x=257+(1181-z)*.435;y=22-(1181-z)*.35;ang=.39
  a=sin(3*t+z*.03)+.45*cos(6*t+.04*z+s)+.32*cos(8*t-.035*z)
  r=a*(1.4+gp(z-1210,90)*3)
  for level,tilt in [(1175,16),(1215,-17),(1260,17),(1293,23),(1360,-18)]:
   h=(z-level+tilt*sin(t+s)+6*sin(2*t+1.9*s))/11
   r+=(6*gp(h-1)-7*gp(h))*exp(.8*(cos(t+level*.02)-1))
  return (s*(x+(w+r)*cos(t)*cos(ang)),y+(d+r)*sin(t),z+(w+r)*cos(t)*sin(ang)+gp(z-1200,80)*6*sin(2*t+s+z*.037)+max(0,1180-z)*.0016*d*sin(t)*-1)
 for z,w,d in [(1381,77,85),(1360,78,84),(1335,77,82),(1306,71,76),(1280,68,72),(1262,72,74),(1246,67,68),(1230,71,73),(1214,72,72),(1201,65,66),(1187,74,73),(1175,71,70),(1166,62,63),(1156,67,66),(1149,59,60)]:
  if z>=1280:
   X,Z,dx,dz,D={1381:(168,1345,10,83,83),1360:(184,1338,25,82,87),1335:(201,1325,36,78,86),1306:(214,1304,45,68,81),1280:(226,1280,56,54,77)}[z]
   rows.append(ring(24,lambda t:(s*(X+dx*cos(t)+2*sin(4*t+z*.03)),8+D*sin(t),Z+dz*cos(t)+2*cos(5*t+z*.033)),-pi*.75))
  else:rows.append(ring(24,lambda t:pt(t,z,w,d),-pi*.75))
 rows=[rows[0]]+[r[:1]+r[:0:-1] for r in rows[1:]]
 strip('sleeve','knit',rows,aw,1,s<0)
 r=[rows[-1]]
 for z,w in [(1153,66),(1149,71),(1141,74),(1128,70),(1124,72),(1114,70),(1107,64),(1109,51)]:
  r.append(ring(24,lambda t:pt(t,z,w,w-2),-pi*.75))
 r=[r[0]]+[a[:1]+a[:0:-1] for a in r[1:]]
 strip('turnup','cuff',r,aw,1,s<0)
 fore=[r[-1]]
 for z,w,d in [(1106,45,49),(1081,42,48),(1051,37,44),(1025,33,40),(991,29,35),(971,28,32),(957,28,33),(946,25,32),(938,25,33)]:
  def q(t):
   x=257+(1181-z)*.435;y=22-(1181-z)*.35
   u=t+pi*.25
   f=gp(z-1065,85)*(2.4*cos(3*u+.01*z)+1.7*sin(u+.02*z))
   return (s*(min(x,360)-(w+f)*sin(u)),max(-65,y)-(d+f)*cos(u),z+smooth((z-930)/150)*(-w*.37*sin(u)+d*.32*cos(u)))
  fore.append(ring(24,q))
 strip('forearm','skin',fore,aw,1.18,s<0)
 hand(s,fore[-1])
 if s==1:
  strap=[ring(16,lambda t:(346+w*cos(t),-49+(w+5)*sin(t),976+v+9*cos(t)-8*sin(t))) for w,v in [(26,-14),(31,-14),(33,-11),(33,11),(31,14),(26,14)]]
  strip('watchband','belt',strap,aw,1.3)
  def dial(x,y,d):return (373+d-x*.14,-49+x,984+y)
  pin('watch','steel',dial,24,aw,20,12)
  pin('dial','dial',lambda x,y,d:dial(x,y,11+d),18,aw,20,6)
def carapace(base):
 rows=[base];n=36
 for z,w,d,y in [(1099,171,130,1),(1104,178,138,1),(1113,181,140,1),(1159,182,142,0),(1214,187,147,-1),(1245,189,148,-2),(1275,189,147,-3),(1314,186,145,-4),(1358,180,142,-3),(1395,177,127,0),(1423,166,103,3),(1442,146,85,3),(1453,107,72,2),(1460,81,61,1)]:
  def pt(t):
   a=cos(t);b=sin(t)
   return (w*power(b,.77)-42*power(b,1)*abs(b)**5*gp(z-1245,52),y-d*power(a,.69),z+(abs(b)**6)*(-11*gp(z-1440,42))+3*cos(3*t)*gp(z-1100,50))
  rows.append(ring(n,pt))
 # fair the shoulder junction along the yoke
 for j in (11,12,13):
  for i in range(36):
   x,y,z=rows[j][i]
   rows[j][i]=(x,y,z+10*gp(abs(x)-140,24))
 skip=gaps(6,6,6,6)|gaps(24,6,6,6)
 strip('vest','vest',rows,torso,1.12,False,skip)
 for s in [1,-1]:
  hole=seamrows(rows,6 if s==1 else 24,6,6,6)
  if s<0:hole=[hole[(6-i)%24] for i in range(24)]
  sleeve(s,hole)
 return rows[-1]
def kit():
 for s in [-1,1]:
  pockets(s)
  # double leather pouches at belt
  for a,w,h in ([(1.19,97,115),(2.18,92,110)] if s==1 else [(1.53,105,182), (2.32,82,97)]):
   Z=1056-h*.39;X=181*power(sin(a),.88);Y=4-130*power(cos(a),.88)
   def pack(u,v,d):return (s*(X+u*cos(a)+sin(a)*(d-12-.085*v)),Y+u*sin(a)-cos(a)*(d-12-.085*v),Z+v)
   press('kit','hide',pack,w,h,torso,14,3,1.1,49,2,3)
   def lid(u,v,d):return pack(u,v+h*.32-9*gp(u,26),49+d)
   press('lid','lid',lid,w+5,h*.43,torso,10,3,1.15,11,4)
   pin('popper','brass',lambda u,v,d:lid(u,v-8,d+10),7,torso,10)
  for a in [.51,2.8]:
   press('loop','flap',lambda u,v,d:(s*(181*power(sin(a),.87)+u*cos(a)+d*sin(a)),4-130*power(cos(a),.87)+u*sin(a)-d*cos(a),1030+v),24,70,torso,4,2,1,8)
  # vest strap over clavicle
  r=[]
  line=[(-131,1356),(-133,1375),(-119,1405),(-95,1429),(-62,1441),(-18,1451),(27,1450),(68,1440),(97,1427),(119,1405),(131,1375),(130,1351)]
  for j,(y,z) in enumerate(line):
   t=atan2(line[min(j+1,len(line)-1)][1]-line[max(0,j-1)][1],line[min(j+1,len(line)-1)][0]-line[max(0,j-1)][0])
   r.append([(s*(102+.164*(z-1340)+x),y-sin(t)*d,z+cos(t)*d) for x,d in corner(52,16,6,2)])
  # forward y, cross x and z -> -y
  strip('shoulder','web',[disk(r[0])]+r+[disk(r[-1])],torso,1.15,s==1)
  for f in [-1,1]:
   buckle('adjuster',lambda u,v,d:(s*(111+u+v*.17),f*(137-v*.54+d),1396+v),58,39,torso,'steel',6,4)
 for f in [-1,1]:
  def front(u,v,d):
   width=185-4*gp(v-1110,70)
   y=lerp([(1099,136),(1140,142),(1255,148),(1320,145),(1360,141),(1395,126)],v)[0]
   return (u,-2+f*(y*(1-abs(u/width)**2.6)**.345+d),v)
  def panel(u,v,d):return front(u,v+1313+1.6*cos(u*.025),d+1)
  # curved identification tape and MOLLE with loop crowns
  for j,Z in enumerate([1138,1185,1232,1313]):
   W=139 if j==3 else 133;H=60 if j==3 else 26;N=16 if j==3 else 24
   grid=[]
   for v,d in [(-H/2-1,0),(-H/2,6),(-H/2+3,9),(H/2-3,9),(H/2,6),(H/2+1,0)]:
    def xyz(i):
     u=(i/N*2-1)*W;z=Z+v+1.5*cos(u*.025)
     return front(u,z,(d if 0<i<N else .2*d)+(0 if j==3 or d==0 else 3*sin(i*pi/4)**2))
    grid.append([xyz(i) for i in range(N+1)])
   Chart('stripe' if j==3 else 'webbing','stripe' if j==3 else 'web',grid,torso,1.35,f>0)
 buckle('clasp',lambda x,z,d:(x,-130-d,1030+z),60,53,torso,'brass',7,5)
 for s in [-1,1]:
  for z in [1146,1208]:
   rows=[]
   for v,d in [(-13,-2),(-13,7),(13,7),(13,-2)]:
    rows.append([(s*((183+d)*power(sin(t),.77)),(143+d)*-power(cos(t),.69),z+v) for t in np.linspace(.87,pi-.87,11)])
   Chart('cinch','belt',rows,torso,1,s<0)
def scarf(base):
 # bias-cut cowl, deep at sternum, falling diagonally across chest
 rows=[base]
 for i,(z,w,d) in enumerate([(1451,90,91),(1448,102,111),(1456,107,118),(1471,108,117),(1479,103,111),(1484,97,105),(1487,106,114),(1495,110,116),(1502,109,114),(1509,99,106),(1513,102,106),(1521,101,104),(1530,96,99),(1543,87,89),(1549,78,79),(1546,65,69),(1533,57,59)]):
  def pt(t):
   q=i/16;f=max(0,cos(t));a=sin(t)
   dr=sin(5*t+q*5)*2+sin(3*t-q*4)*3+cos(8*t-q)*1.7
   drop=(61*f**3+13*f**13)*(1-q*.92)+8*sin(2*t-3*q)+7*sin(t+.5)
   return ((w+dr)*a-3*sin(2*q),(d+dr)*-cos(t)-f*(45-34*q)+4,z-drop+15*q*q*max(0,-cos(t)))
  rows.append(ring(36,pt))
 strip('scarf','scarf',rows,torso,1.35)
 return rows[-1]
def visage(base):
 global group
 group='head'
 neck=[base,oval(36,1534,56,57,-2),oval(36,1539,52,54,0)]
 strip('neck','skin',neck,torso)
 # variable transverse sections. half breadth, forward projection, temple, occiput, jaw slope
 profile=[(1538,40,84,53,47,19),(1541,46,96,54,51,20),(1546,51,102,50,56,21),(1553,57,105,46,61,22),(1560,61,103,43,70,21),(1565,63,101,42,76,20),(1570,64,103,41,80,18),(1574,65,104,40,83,17),(1582,66,105,40,86,14),(1590,67,104,41,89,10),(1600,68,104,44,92,6),(1610,70,102,48,94,2),(1625,74,100,54,96,0),(1637,75,97,54,97,0),(1646,74,94,49,97,0),(1655,73,94,47,97,0),(1662,73,98,49,96,0),(1669,74,104,52,95,0),(1677,75,103,54,94,0),(1696,77,98,54,93,0),(1713,75,94,52,91,0)]
 # projection of bridge, septum, alae, half width
 nose=[(1587,0,0,6),(1592,3,1,6),(1595,9,4,6),(1598,15,8,7),(1602,22,11,8),(1606,25,12,9),(1611,25,10,9),(1616,22,6,8),(1624,19,2,8),(1635,15,0,8),(1643,13,0,8),(1652,9,0,9),(1660,6,0,10),(1674,0,0,12)]
 def sculpt(i,z):
  W,F,C,B,J=lerp(profile,z)
  s=1 if i<=36 else -1;i=min(i,72-i)
  if i<=23:
   q=i/23; t=q*pi*.5
   x=W*(.56*sin(t)+.44*(1-(1-q)**1.36))
   # radial landmarks concentrated in centre
   x=W*(.5*sin(t)+.5*(q**1.14))
   f=max(0,1-(x/W)**2.45)**.57
   y=C*(1-f)+F*f
   zn=z+J*(1-f)**.87
   # subsurface cheek and jaw planes
   y+=5.6*gp(x-44,19)*gp(zn-1627,15)-5*gp(x-52,13)*gp(zn-1595,20)
   y+=3*gp(x-25,21)*gp(zn-1669,8)-3*gp(x-47,11)*gp(zn-1653,9)
   y+=2.2*gp(x-24,24)*gp(zn-1549,13)+2.5*gp(x-26,16)*gp(zn-1599,22)
   # nasolabial crease and philtrum
   y-=2.6*gp(x-20+(zn-1597)*.49,3)*gp(zn-1587,16)
   y-=1.7*gp(x,2.9)*gp(zn-1589,7)
   n,al,b=lerp(nose,zn)
   y+=n*exp(-(x/b)**2.2)+al*gp(x-11.8,5.8)-3*gp(x-18.8,2.7)*gp(zn-1603,7)-6*gp(x-10.7,3.1)*gp(zn-1599,2)
   # lip line, vermilion volumes, corners
   a=zn-1574-.6*gp(x-10,6)+1.3*gp(x-24,6)
   y+=(4*gp(a-3,2.4)+4.6*gp(a+4,3.2)-2*gp(a,1.2))*exp(-(x/21)**4)-2*gp(x-24,3.8)*gp(a,4.4)
   # orbital plane, eyeball dome, raised lid margins, under-eye pad
   e=(x-32)/16;h=zn-1650-.95*e
   y+=5.8*gp(e,.94)*gp(h,7.6)-3.2*gp(e,1.25)*gp(h-7,3.5)
   y+=1.8*gp(e,1.1)*gp(h+9,3.7)-1.6*gp(e-0.08,1.05)*gp(h+6-max(0,e*e)*3,1.6)
   y+=1.4*gp(e,.92)*gp(h-3.5+3*e*e,1.4)
   y+=s*(.5*gp(zn-1652,21)*gp(x-35,24)+.65*gp(zn-1576,25)*gp(x-25,12))
   return (s*x,-y+2*gp(x,13)*gp(zn-1609,11),zn)
  t=(i-23)/13*pi/2
  return (s*W*cos(t),-C+(B+C)*sin(t),z+J+min(7,J*.46)*sin(t))
 levels=[1538,1541,1546,1553,1559,1564,1568,1571,1573,1574,1575.5,1577,1580,1585,1591,1595,1598,1600,1602,1605,1609,1612,1616,1620,1625,1630,1636,1640,1643,1645,1647,1650,1653,1655,1657,1660,1664,1669,1674,1680,1685,1688]
 rows=[sum(([p,p] for p in neck[-1]),[])]+[[sculpt(i,z) for i in range(72)] for z in levels]
 # recess the hairline inside the sweatband and round jaw and temple transitions
 for k in [1,2,3]:
  for i in range(72):
   x,y,z=rows[-k][i]
   ratio=1-[.142,.087,.032][k-1]
   rows[-k][i]=(x*ratio,y*ratio,z-7*sin(i*pi/36)**2+13*max(0,-cos(i*pi/36)))
 for it in range(2):
  for row in rows[1:]:
   keep=row.copy()
   for i in range(72):
    x,y,z=row[i]
    a=.74*smooth((abs(x)-32)/22)
    row[i]=tween(keep[i],tween(keep[(i+1)%72],keep[i-1],.5),a)
 # put UV seam at nape
 rows=[r[36:]+r[:36] for r in rows]
 strip('face','face',rows,'head',1.06)
 return rows[-1][36:]+rows[-1][:36]
def crown(base):
 cap=[base]
 for z,w,f,b in [(1697,83,106,99),(1700,87,110,103),(1706,87,110,104),(1711,86,108,103),(1730,83,105,101),(1748,79,99,95),(1759,72,90,84),(1767,62,78,71),(1774,48,59,54),(1779,30,36,32),(1781,14,16,15)]:
  def p(t):
   a=(sin(t*6+z*.04)+.35*cos(12*t))*gp(z-1730,18)*1.5-1.25*gp(sin(t*3),.17)
   return ((w+a)*power(sin(t),.94),-(f-b)/2-((f+b)/2+a)*power(cos(t),.9)-5*gp(z-1740,35),z+(2-10*cos(t)-17*sin(t)**2)*cl((1778-z)/72))
  cap.append(ring(72,p))
 cap.append(disk(cap[-1],(0,0,1782)))
 strip('cap','cap',cap,'head',1.18)
 # curved cantilever bill, upper and under surfaces joined on rolled leading edge
 grid=[]
 for l,d in [(0,-5),(.43,-5),(.84,-5),(.97,-4),(1,-2),(1,2),(.98,4),(.83,5),(.45,5),(0,5)]:
  def bill(t):
   x=(80+9*l)*sin(t);yy=-(46+58*cos(t)**1.3)-l*(5+70*cos(t)**.66)
   return (x,yy,1699-19*sin(t)**2-14*l+3*cos(t)*l*l+d)
  grid.append([bill(t) for t in np.linspace(-1.16,1.16,33)])
 for k in (0,-1):
  for i,j in [(0,9),(1,8),(2,7),(3,6),(4,5)]:
   grid[i][k]=grid[j][k]=tween(grid[i][k],grid[j][k],.5)
 Chart('visor','visor',grid,'head',1.42,False)
def strapback():
 # sliding web tab and a small unmarked dark nickel keeper
 def tab(u,v,d):
  return (-u,102+d-.0065*u*u,1718+v-.0014*u*u)
 press('cap-tab','belt',tab,115,18,'head',5,3,1,9,8)
 buckle('keeper',lambda u,v,d:tab(u+23,v,d+13),24,23,'head','steel',5,3.2)
def phones():
 # padded spring and stainless fork
 r=[]
 for t in np.linspace(-pi*.5,pi*.5,29):
  r.append([((99+z)*sin(t),u+6,1652+(142+z)*cos(t)) for u,z in corner(38,12,5,3)])
 strip('band','hide',[disk(r[0])]+r+[disk(r[-1])],'head',1.2,False)
 for s in (1,-1):
  # sequential cushion, inner gasket, outer olive shell and moulded ledge
  def ear(t,x,w,h):
   y=w*power(cos(t),.78);z=h*power(sin(t),.83)
   return (s*x,1+y+.12*z,1618+z-.12*y)
  r=[ring(32,lambda t:ear(t,x,w,h)) for x,w,h in [(63,33,43),(70,44,55),(83,47,60),(90,48,61),(94,46,60),(96,43,56),(99,43,56)]]
  strip('pad','pad',r,'head',1,s<0)
  u=[r[-1]]+[ring(32,lambda t:ear(t,x,w,h)) for x,w,h in [(99,47,59),(102,48,60),(107,48,60),(110,46,58),(115,46,58),(121,44,56),(128,42,53),(133,39,50),(137,33,44),(139,25,34),(140,15,24)]]
  u.append(disk(u[-1],(s*141,1,1618)))
  strip('earcup','olive',u,'head',1.1,s<0)
  for a in (-1,1):
   line=[(s*x,y*a+6,z) for x,y,z in [(97,12,1703),(106,16,1691),(110,38,1678),(112,46,1668),(113,51,1647),(114,53,1622)]]
   tube('fork','steel',line,3.8,'head',8,1.2,False,(1,0,0))
   pin('pivot','steel',lambda i,j,k:(s*(113+i),a*(42+k)+4,1620+j),11,'head',14,14)
   pin('slot','brass',lambda i,j,k:(s*(113+i),a*(55+k)+4,1620+j),6,'head',10,6)
  press('slider','pad',lambda i,j,k:(s*(88+k-j*.23),5+i,1706+j),42,36,'head',6,3,1.4,17)
  press('rib','olive',lambda i,j,k:(s*(138+k-.004*i*i),1+i,1612+j-.12*i),68,14,'head',6,3,1.25,8,5)
def design():
 global group
 charts.clear();group='body'
 v=carapace(trunk());kit()
 crown(visage(scarf(v)));phones();strapback()
 for c in charts:
  if c.name in ('earcup','pad','pivot','fork','slot','rib','slider'):
   p=c.p.copy();k=np.sign(p[:,:,0])
   a=np.abs(p[:,:,0])
   p[:,:,0]=k*(a-.24*np.maximum(a-75,0))
   te=np.clip((1705-p[:,:,2])/40,0,1)
   p[:,:,1]*=(1-.07*te)
   p[:,:,2]+=te*(6-.07*(p[:,:,2]-1618))
   c.p=p
  if c.name=='shoulder':
   x,y,z=np.moveaxis(c.p,-1,0)
   c.p[:,:,1]+=np.sign(y)*np.clip((1403-z)/47,0,1)*np.clip((118-abs(x))/34,0,1)*7
  if c.name=='cinch':
   x,y,z=np.moveaxis(c.p,-1,0)
   X=np.sign(x)
   c.p[:,:,0]+=X*(np.interp(z,[1133,1159,1214,1245],[.5,.7,4,6])-42*np.interp(z,[1133,1159,1214,1245],[.01,.064,.70,1])*(1-np.abs(y/150)**2.9)**3.1)
   c.p[:,:,1]*=1.012
  if c.name in ('cap-tab','keeper','keeperbar'):
   c.p[:,:,1]-=5
  if c.name=='snap':
   c.p[:,:,0]-=np.sign(c.p[:,:,0])*3.
  if c.name=='band':
   c.p[:,:,0]*=.956
  if c.name=='scarf':
   z=c.p[1:-1,:,2]
   c.p[1:-1,:,2]+=3.7*np.sin(c.p[1:-1,:,0]*.043+z*.048)*np.cos(c.p[1:-1,:,1]*.022)
 
 for c in charts:
  x,y,z=c.p.mean(axis=(0,1))
  if (c.name in ("eyelet","lug","bellows","flap","snap","kit","lid","popper","loop","slider","rib") and x<0) or (c.name in ("slot","pivot") and x*y>0):c.reverse=not c.reverse
 return charts
