from readref import *
import math
from math import pi,sin,cos
def unit(V):return V/max(np.linalg.norm(V),1.e-9)
def rz(a):return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
def rx(a):return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def ry(a):return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
def trans(x=0,y=0,z=0):return mat((x,y,z))
def qrot(m):
 w=.5*math.sqrt(max(0.,1+np.trace(m)))
 if w>.001:
  q=np.r_[np.array([m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1]])/(4*w),w]
 else:
  i=np.argmax(np.diag(m));q=np.r_[m[i]+np.eye(3)[i],0.]
 return unit(q)
def blend(a,b,t):
 if t<=0:return a
 if t>=1:return b
 qa=qrot(a[:3,:3]);qb=qrot(b[:3,:3])
 if qa@qb<0:qb=-qb
 return mat((1-t)*a[:3,3]+t*b[:3,3],quat(unit(qa*(1-t)+qb*t)))
def smooth(t):t=max(0,min(1,t));return (3-2*t)*t*t
def ramp(f,a,b):return smooth((f-a)/(b-a))
def shift(a,b):
 a=unit(a);b=unit(b);x,y,z=np.cross(a,b)
 K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return np.eye(3)+K+K@K/max(.001,1+a@b)
def arm(P,base,hand,G):
 S=rest[base,:3,3];E=rest[base+1,:3,3];W=rest[base+2,:3,3]
 l=np.linalg.norm(E-S);r=np.linalg.norm(W-E)
 dest=hand[0,:3,3]
 axis=unit(dest-S);d=np.linalg.norm(dest-S)
 along=(l*l-r*r+d*d)/(2*d);height=math.sqrt(max(0,l*l-along**2))
 pole=(E-S)+np.array([(-70 if base==2 else 15),-20,-130 if base==2 else -20])
 if base==20:pole=G[:3,:3]@np.array([315,-44,-144])
 el=S+axis*along+unit(pole-axis*(pole@axis))*height
 P[base]=mat(S,shift(E-S,el-S)@rest[base,:3,:3])
 P[base+1]=mat(el,shift(W-E,dest-el)@rest[base+1,:3,:3])
 P[base+2:base+18]=hand
 return d-l-r
frames={'idle':90,'run':18,'draw':21,'away':12,'fire':13,'aim-in':6,'aim-idle':60,'aim-fire':16,'reload':72,'reload-empty':91,'look':90}
ref=localhand('idle',0)
lh=trans(0,-31,0)@ref[4:20]
rh=trans(0,4,-.6)@ref[22:38]
lh[13:]=trans(6,-2,0)@lh[13:]
rh[1:4]=trans(0,-6,0)@rh[1:4]
maghand=trans(4,-264,-9)@localhand('reload',14)[4:20]
chargehand=trans(0,-4,15)@localhand('reload-empty',67)[4:20]
origin=mat([121,293,-222],hold[:3,:3])
aim=trans(0,214,-160)
def mixhand(a,b,t):
 if t<=0:return a
 if t>=1:return b
 m=blend(a[0],b[0],t)
 # blend each joint relative to its parent
 result=[m]
 for i in range(1,16):
  j=0 if i%3==1 else i-1
  result.append(result[j]@blend(inv(a[j])@a[i],inv(b[j])@b[i],t))
 return np.array(result)
def frame(action,f):
 length=frames[action];t=f/length;phase=t*2*pi
 G=origin.copy();L=lh.copy();R=rh.copy()
 mag=mat();bolt=0;kick=0;pull=0;trigger=0;latch=0
 if action=='idle':
  G=trans(1.5*sin(phase),1.5*sin(phase),2.6*sin(phase+.13)-2.6*sin(.13))@G@mat(Q=rx(.0025*sin(phase)))
 if action=='aim-in':G=blend(origin,aim,smooth(t))@mat(Q=ry(-.074*sin(pi*t)**2))
 if action=='aim-idle':G=aim@trans(0,1.7*sin(phase),0)
 if action in ['fire','aim-fire']:
  aimed=action.startswith('aim')
  kick=ramp(f,0,1.6)*(1-ramp(f,1.45,length-1))
  trigger=ramp(f,0,1)*(1-ramp(f,3,length-1))
  bolt=61*ramp(f,0,1)*(1-ramp(f,1,3))
  G=(aim if aimed else origin)@trans(kick*(.3 if aimed else 3),-kick*(14 if aimed else 21),kick*(2 if aimed else 9))@mat(Q=rx(kick*(.027 if aimed else .065))@ry(-kick*.026))
  R[1:4]=trans(0,-3.6*trigger,trigger)@R[1:4]
 if action=='run':
  v=sin(pi*t)**.72
  G=trans(v*(11+29*sin(phase)),v*(-17+9*sin(phase*2)),v*(-50-17*cos(phase*2)))@G@mat(Q=rz((.32-.073*sin(phase))*v)@rx(-.12*v)@ry(.28*v))
 if action in ['draw','away']:
  w=(1-t) if action=='draw' else t
  G=blend(origin,mat([140,199,-513],rz(.55)@rx(-.56)@ry(.5)),smooth(w))@mat(Q=ry(.21*sin(pi*w)**2))
 if action=='look':
  a=ramp(f,0,21)*(1-ramp(f,67,90));b=ramp(f,30,55)
  turn=blend(mat([108,347,-128],rz(.81)@rx(-.04)@ry(.75)),mat([114,332,-202],rz(.5)@rx(-.16)@ry(-.22)),b)
  G=blend(origin,turn,a)@mat(Q=rx(.038*sin(phase*2)*a))
 if action.startswith('reload'):
  empty=action=='reload-empty';back=length-17
  w=ramp(f,0,14)*(1-ramp(f,back,length))
  present=mat([103,433,-82],rz(.76)@rx(-.214)@ry(.76))
  c=ramp(f,49,62) if empty else 0
  G=blend(origin,blend(present,mat([129,345,-165],rz(.54)@rx(-.01)@ry(.56)),c),w)
  G=trans(0,3*w*sin(phase*2),w*(5*sin(phase*1.5)-5*sin(f*.3)))@G
  # Clear the well before reaching below the field of view, then seat the replacement.
  out=ramp(f,15,21)*(1-ramp(f,42,48));away=ramp(f,19,29)*(1-ramp(f,32,43))
  mag=trans(-8*out,-6*out,-72*out)@trans(-86*away,-25*away,-302*away)@mat(Q=rx(-.2*away)@ry(.36*away))
  latch=ramp(f,12,15)*(1-ramp(f,18,22))+.68*ramp(f,44,46)*(1-ramp(f,47,49))
  j=ramp(f,2,14);k=ramp(f,50,63 if empty else 68)
  if f<15:L=trans(-102*sin(j*pi),5*sin(j*pi),-117*sin(j*pi))@mixhand(lh,maghand,j)
  elif f<=50:L=mag@maghand
  else:
   if empty:
    pull=61*ramp(f,63,68)*(1-ramp(f,69,73));bolt=pull
    end=trans(0,60-pull,0)@chargehand
    L=trans(-88*sin(k*pi),0,-47*sin(k*pi))@mixhand(maghand,end,k)
    if f>69:
     q=ramp(f,69,87)
     L=trans(-64*sin(q*pi),0,-67*sin(q*pi))@mixhand(trans(0,-1,0)@chargehand,lh,q)
   else:L=trans(-116*sin(k*pi),16*sin(k*pi),-138*sin(k*pi))@mixhand(maghand,lh,k)
 P=rest.copy()
 ex=(arm(P,2,G@L,G),arm(P,20,G@R,G))
 P[38:]=G@ref[38:]
 P[39]=G@trans(0,-bolt,0)@ref[39]
 P[40]=G@mag@ref[40]
 P[42]=G@trans(0,38,44)@mat(Q=rx(-trigger*.22))@trans(0,-38,-44)@ref[42]
 P[43]=G@trans(0,-6*latch,1*latch)@ref[43]
 P[44]=G@trans(0,-pull,0)@ref[44]
 P[47]=G@trans(0,464,82);P[48]=G@trans(19,-147,81)
 return P,ex
def keys(act):
 out=[];stats=[]
 for f in range(frames[act]+1):
  p,ex=frame(act,f);stats.append(ex)
  loc=np.array([inv(p[parent[i]] if i else D)@m for i,m in enumerate(p)])
  q=np.array([qrot(m[:3,:3]) for m in loc])
  if f:q[(out[-1][1]*q).sum(1)<0]*=-1
  out.append((loc[:,:3,3]/1000,q))
 print(act,'extension',np.round(np.max(stats,axis=0),2))
 return np.array([v for v,q in out]),np.array([q for v,q in out])
