import numpy as np
from ref import *
from math import pi,sin,cos
def R(d,a):
 c=cos(d*pi/180);s=sin(d*pi/180)
 return np.roll(np.roll(np.array([[1,0,0],[0,c,-s],[0,s,c]]),a,0),a,1)
tr=lambda *p:mat(t=p)
def place(x=0,y=0,z=0,yaw=0,pitch=0,roll=0):return mat(R(yaw,2)@R(pitch,0)@R(roll,1),[x,y,z])
def turn(p,*args):return tr(*p)@place(*args)@tr(*(-np.array(p)))
def unit(x):return x/max(1e-10,np.linalg.norm(x))
def between(a,b):
 a=unit(a);b=unit(b);x,y,z=np.cross(a,b)
 K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return np.eye(3)+K+K@K/(1+np.dot(a,b)+1e-10)
def mixrot(a,b,k):
 if k<=0:return a
 if k>=1:return b
 d=a.T@b;theta=np.arccos(np.clip((np.trace(d)-1)*.5,-1,1))
 if theta<.001:return a*(1-k)+b*k
 w=(d-d.T)/(2*np.sin(theta))
 return a@(np.eye(3)+w*np.sin(theta*k)+w@w*(1-np.cos(theta*k)))
def mixmat(a,b,k):return mat(mixrot(a[:3,:3],b[:3,:3],k),a[:3,3]*(1-k)+b[:3,3]*k)
def ease(t,a,b):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def path(t,*keys):
 # monotone cubic interpolation to avoid wobbles or sliding at contacts
 a=np.array(keys,float)
 if t<=a[0,0]:return a[0,1:]
 if t>=a[-1,0]:return a[-1,1:]
 i=np.searchsorted(a[:,0],t)-1;h=a[i+1,0]-a[i,0];u=(t-a[i,0])/h
 slope=np.diff(a[:,1:],axis=0)/np.diff(a[:,0,None],axis=0)
 def tangent(k):
  if k==0 or k==len(a)-1:return 0
  x,y=slope[k-1:k+1]
  return np.where(x*y>0,2*x*y/np.where(x+y==0,1,x+y),0)
 return (a[i,1:]*(1-u)**2*(1+2*u)+a[i+1,1:]*u*u*(3-2*u)+h*u*(1-u)*((1-u)*tangent(i)-u*tangent(i+1)))
def reference(ac,i):
 m=mats(car,ac,i)
 aim=mats(car,'aim-idle')
 a=aim[38]@np.linalg.inv(m[38])@m
 a[:,:3,3]-=a[38,:3,3].copy()
 return a
grip=reference('aim-idle',0)
maghand=reference('reload',18)
maghand=tr(5,-7,104)@maghand
# Fit the distal pads to the angled frontstrap and the trigger face.
for k in (26,29,32):
 grip[k:k+3]=tr(0,-10,0)@grip[k:k+3]
 grip[k+2]=turn(grip[k+2,:3,3],-4,0,0,61,0,0)@grip[k+2]
grip[24:26]=turn(grip[24,:3,3],0,1,-1,37,0,0)@grip[24:26]
grip[35:38]=tr(0,0,-4)@grip[35:38]
fist=grip.copy()
fist[23:26]=turn(fist[23,:3,3],-3,-7,-4,35,-31,0)@fist[23:26]
fist[35:38]=turn(fist[35,:3,3],0,3,5,-24,0,0)@fist[35:38]
# Curl the free fingers under the knob, pivoting at the knuckles.
for k,angle in [(29,24),(32,33)]:
 fist[k+1:k+3]=turn(fist[k+1,:3,3],1,0,-1,angle,0,0)@fist[k+1:k+3]
 fist[k+2]=turn(fist[k+2,:3,3],0,2,0,17,0,0)@fist[k+2]
aim=[0,232,-150,0,0,0]
idle=[117,306,-228,7.5,.45,-3]
low=[124,141,-494,16,-45,12]
zero=[0]*6
frames={'idle':90,'run':18,'draw':21,'away':12,'fire':15,'bolt':33,'aim-in':6,'aim-idle':60,'aim-fire':18,'reload':72,'reload-empty':101,'look':90}
anchors={39:[0,0,93],40:[0,113,0],41:[0,113,0],42:[0,37,39],43:[0,-30,91],44:[54,-26,47],45:[0,146,93],46:[0,87,150],47:[0,908,93],48:[18,79,99]}
reloadpose=[116,332,-129,32,4,34]
boltpose=[62,318,-198,18,3,-23]
def gunpose(n,t):
 p=np.array(idle,float)
 if n=='idle':
  a=2*pi*t/90;p+=np.array([1.6*sin(a),.9*sin(a),1.65*(1-cos(a)),.22*sin(a),.13*(1-cos(a)),.26*sin(a)])
 if n=='draw':p=path(t,[0,*low],[5,155,188,-399,26,-31,16],[12,112,269,-254,16,4,1],[16,120,301,-229,12.3,3,-3.6],[21,*idle])
 if n=='away':p=path(t,[0,*idle],[3,129,283,-252,15,-2,1],[9,148,196,-416,26,-35,12],[12,*low])
 if n=='run':p=path(t,[0,*idle],[4,152,284,-261,30,-5,11],[8,122,292,-244,35,-4,16],[13,106,269,-268,29,-7,9],[16,113,282,-249,17,-1,0],[18,*idle])
 if n=='fire':p=path(t,[0,*idle],[1,124,256,-221,8.5,6,-5],[2,125,245,-214,9,8.5,-6],[5,126,265,-220,8.4,5.4,-4.5],[11,117,304,-229,7.5,.34,-3],[15,*idle])
 if n=='aim-in':p=path(t,[0,*idle],[3,64,259,-184,5,1,1.8],[6,*aim])
 if n=='aim-idle':p=np.array(aim)+np.array([0,1.4*sin(t*pi/30),0,0,0,0])
 if n=='aim-fire':p=path(t,[0,*aim],[1,1,200,-144,.15,4,-.9],[2,2,193,-141,.26,5.5,-1.5],[6,1,211,-143,.12,3.3,-.6],[13,0,231,-150.4,0,-.2,0],[18,*aim])
 if n=='look':p=path(t,[0,*idle],[11,143,321,-163,25,2,18],[25,186,352,-116,40,1,43],[36,190,349,-122,41,1,45],[44,145,355,-192,32,1,13],[50,89,358,-213,35,3,-18],[62,79,353,-155,43,2,-61],[72,85,348,-160,40,2,-58],[82,106,324,-197,21,3,-17],[90,*idle])
 if n.startswith('reload'):
  end=[[60,126,326,-152,28,3,27],[72,*idle]] if n=='reload' else [[60,120,324,-221,20,2,15],[65,89,324,-212,19,3,-8],[70,*boltpose],[77,67,313,-195,18,4,-26],[84,64,326,-201,19,3,-19],[91,88,322,-211,16,3,-15],[101,*idle]]
  p=path(t,[0,*idle],[10,115,322,-151,29,3,27],[16,*reloadpose],[24,116,323,-134,31,4,34],[38,122,325,-137,32,3,32],[47,119,331,-132,32,4,34],[51,116,337,-125,32,4,35],[54,*reloadpose],*end)
 if n=='bolt':p=path(t,[0,*idle],[8,*boltpose],[15,63,313,-194,18,4,-25],[21,66,327,-201,19,3,-21],[26,83,318,-206,17,3,-16],[33,*idle])
 return place(*p)
def solve(m,i,target,turnw=0):
 # project pole into the elbow plane, maintain anatomical lengths
 side=1 if i==20 else -1
 a=bind[i,:3,3].copy();b=target[:3,3]
 def span(k):return np.linalg.norm(bind[k+1,:3,3]-bind[k,:3,3])
 u,f=span(i),span(i+1);d=np.linalg.norm(b-a);e=unit(b-a)
 if d>u+f-1:a+=e*(d-u-f+1);d=u+f-1
 pole=np.array([side*(176 if side>0 else 100),85,-220.])
 perp=unit(pole-e*np.dot(e,pole))
 x=(u*u+d*d-f*f)/(2*d);joint=a+x*e+np.sqrt(max(0,u*u-x*x))*perp
 for k,j,p in [(i,a,joint),(i+1,joint,b)]:
  r=between(np.array([0,1,0]),p-j)
  if k==i+1:r=r@R(turnw,1)
  m[k]=mat(r,j)
def pose(n,t):
 G=gunpose(n,t)
 m=bind.copy();m[38]=G
 for j,p in anchors.items():m[j]=G@tr(*p)
 # fixed punch of the firing finger
 if 'fire' in n:
  pull=ease(t,0,1)*ease(t,9,3)
  m[42]=m[42]@place(0,0,0,0,-16*pull)
  for j in (23,24,25):m[j]=G@turn([29,19,22],0,0,0,9*pull,0,0)@grip[j]
 # Support hand cradles the fore-end slightly lower than on the carbine
 hL=tr(0,-21,-11)@grip
 hR=grip.copy()
 if 'fire' in n:hR[23:26]=np.linalg.inv(G)@m[23:26]
 ls=0;rs=0
 if n.startswith('reload'):
  p=path(t,[0,*zero],[15,*zero],[20,-3,2,-64,0,0,1],[25,-32,0,-146,-7,9,8],[31,-96,-72,-314,-14,19,18],[35,-80,-68,-319,-9,14,15],[41,-19,11,-120,4,5,7],[46,-1,3,-43,0,0,1],[50,*zero])
  shift=turn([0,113,0],*p)
  m[40]=G@shift@tr(*anchors[40])
  ls=ease(t,4,14)*ease(t,63,52)
  # unhook the thumb, arc down and around the bottom metal
  detour=sin(pi*ls)
  for j in range(4,20):
   hL[j]=tr(-38*detour,0,-61*detour)@mixmat(hL[j],shift@maghand[j],ls)
 if n in ['bolt','reload-empty']:
  k=t-(62 if n=='reload-empty' else 0)
  lift,back=path(k,[7,0,0],[11,61,0],[15,64,96],[17,64,99],[21,61,0],[25,0,0])
  slide=turn([0,0,93],0,-back,0,0,0,-lift)
  for j in [39,44]:m[j]=G@slide@tr(*anchors[j])
  rs=ease(k,1,7)*ease(k,32,25)
  knob=xyz(slide,[55,-26,49])
  hh=tr(*knob)@place(0,0,0,24,19,10)@tr(0,-1,-2)
  for j in range(22,38):
   hR[j]=tr(47*sin(pi*rs),-18*sin(pi*rs),3*sin(pi*rs))@mixmat(grip[j],hh@fist[j],rs)
  if n=='bolt':
   # disposable brass, from seated to clear of the frame
   case=path(k,[10,*zero],[12,0,-33,0,0,0,0],[14,18,-77,12,-17,14,0],[16,147,-128,93,-107,42,64],[19,414,-212,160,-278,110,190],[21,639,-259,152,-414,160,267],[23,639,-259,152,-414,160,267],[24,*zero])
   m[45]=G@tr(*anchors[45])@place(*case)
 for j in range(4,20):m[j]=G@hL[j]
 for j in range(22,38):m[j]=G@hR[j]
 solve(m,2,m[4],-73*ls)
 solve(m,20,m[22],14*rs)
 for j in (39,40,41,42,45):m[j]=m[j]@tr(*(-np.array(anchors[j])))@inv[38]@bind[j]
 if n=='bolt' and 22<=t<=24:
  pivot=inv[38]@bind[45]
  m[45][:3,3]+=(m[45][:3,:3]@(np.array(anchors[45])-pivot[:3,3]))*.9999
 return m
