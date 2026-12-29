"""Adapt the instance poses of the studio arm rig. Bake all targets at 30 Hz."""
import numpy as np
import rig
from rig import G,C,rest,ib,parent
from math import sin,cos,pi
def move(x=0,y=0,z=0):
 M=np.identity(4);M[:3,3]=np.array([x,y,z])*.001;return M
def turn(axis,ang,o=None):
 r=np.identity(4);i=(axis+1)%3;j=(axis+2)%3
 r[i,i]=r[j,j]=cos(ang);r[j,i]=sin(ang);r[i,j]=-sin(ang)
 if o is not None:r[:3,3]=o-r[:3,:3]@o
 return r
def unit(a):return a/max(1e-9,np.linalg.norm(a))
def align(a,b):
 l=unit(a);r=unit(b);x,y,z=np.cross(l,r)
 k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return np.eye(3)+k+k@k/(1+np.dot(l,r))
def ease(v):
 v=min(1,max(v,0));return v*v*(3-2*v)
def gate(k,a,b,c,d):return ease((k-a)/(b-a))*ease((d-k)/(d-c))
def ik(m,j):
 # use the elbow plane of the original takes, then place both joints
 a,b=m[j,:3,3].copy(),m[j+1,:3,3].copy()
 end=m[j+2,:3,3]
 d=np.linalg.norm(end-a)
 u=unit(end-a);pole=unit(b-a-u*np.dot(u,b-a))
 L,R=[np.linalg.norm(rig.local[k,:3,3]) for k in (j+1,j+2)]
 p=(d*d+L*L-R*R)/(2*d)
 joint=a+p*u+pole*max(.001,L*L-p*p)**.5
 olddir=m[j+1,:3,:3]@rig.local[j+2,:3,3]
 m[j,:3,:3]=align(b-a,joint-a)@m[j,:3,:3]
 m[j+1,:3,3]=joint
 m[j+1,:3,:3]=align(olddir,end-joint)@m[j+1,:3,:3]
def actions():
 out={}
 for key,take in rig.frames.items():
  if key=='aim-fire':take=take[6:]
  stream=[]
  for k,base in enumerate(take):
   # Change of basis into the sight line. Work on hand poses independently.
   A=G@rest[38]@np.linalg.inv(base[38]);m=A@base
   view=C@np.linalg.inv(A)
   n=len(take)-1
   support=1
   m[43]=G@rest[43]
   if key in ('aim-idle','aim-in','aim-fire'):
    v=ease(k/n) if key=='aim-in' else 1
    view=move(0,8*v,-.39*v)@view
   if key=='run':
    step=sin(4*pi*k/n)*sin(pi*k/n)
    view=view@turn(1,step*.056)@move(1.6*step,0,3.4*step)
   if key in ('fire','aim-fire'):
    # drive the carrier with the reciprocating handle. Let the sights settle.
    q=np.interp(k,[0,1,2,4,8,11,13,16],[0,.82,1,.63,.18,-.055,0,0])
    view=view@move(2*q,-8*q,2*q)@turn(0,q*.026)@turn(1,q*.024)
    if key=='aim-fire':
     # Shoulder-supported recoil, pivot at the rear notch. Keep the eye in the notch.
     z=np.interp(k,[0,1,2,3,4,6,8,10,12,14,16],[0,.75,1,.9,.78,.5,.21,.09,.02,0,0])
     sight=move(0,90,136)[:3,3]
     view=move(1.2*z,228-52*z,-136.5-2.2*z)@turn(0,z**2*.022,sight)@turn(2,-.014*z,sight)@turn(1,.062*z,sight)
    travel=np.interp(k,[0,1,2,3,4],[0,64,52,23,0])
    pull=np.interp(k,[0,1,4,6,9],[0,1,.96,.65,0])
    m[42]=move(0,0,-1.54*pull)@turn(0,-.31*pull,move(0,38,40)[:3,3])@G@rest[42]
    m[39]=move(0,-travel,0)@G@rest[39]
    m[44]=move(0,-travel,0)@G@rest[44]
   if key in ('draw','away'):
    w=(1-ease(k/11)) if key=='draw' else ease((k-5)/7)
    view=move(0,0,-52*w)@view@turn(0,-.13*w)
   if key=='look':
    roll=gate(k,36,53,79,90)
    view=move(-39*roll,8*gate(k,0,17,70,90),-8*gate(k,0,16,33,48)-56*roll)@view
    view=view@turn(1,-.105*gate(k,2,20,33,50)+.105*gate(k,36,60,67,84))
   if key.startswith('reload'):
    support=1-gate(k,1,10,55 if key=='reload' else 74,65 if key=='reload' else 85)
    grab=gate(k,6,13,49,55)
    rock=gate(k,13,18,42,47)
    # Rock the top edge into its pocket. Left palm tracks the tangent of the curve.
    mag=m[40]@ib[40]@np.linalg.inv(G)
    pivot=move(0,148,42)[:3,3]
    twist=turn(0,rock*.188,pivot)
    m[40]=mag@twist@G@rest[40]
    m[4:20]=mag@twist@move(3*grab,5*grab,2*grab)@turn(0,.26*grab,move(0,165,-20)[:3,3])@np.linalg.inv(mag)@m[4:20]
    press=gate(k,11,14,17,20)+gate(k,43,46,47,50)
    m[43]=turn(0,-.058*press,move(0,71,42)[:3,3])@m[43]
    if key=='reload-empty':
     pull=gate(k,54,61,70,75)
     m[4:20]=move(-6*pull,0,-3*pull)@m[4:20]
    view=move(28*gate(k,0,10,n-12,n),-14*gate(k,55,60,65,71) if key=='reload' else 0)@view@turn(1,.045*gate(k,2,14,42,56))@move(0,0,-3*rock)
   # close the support fingertips into the scooped sides of the fore-end
   m[4:20]=move(1.6*support,-6*support,-.3*support)@m[4:20]
   for i in (5,8,11,14):
    m[i+1:i+3]=turn(1,.05*support,m[i+1,:3,3])@m[i+1:i+3]
    m[i+2]=turn(1,-.208*support,m[i+2,:3,3])@m[i+2]
   m[18:20]=turn(1,.034*support,m[18,:3,3])@m[18:20]
   m[19]=turn(1,.121*support,m[19,:3,3])@m[19]
   # right index hooks the face of the trigger, close the three fingertips
   m[25]=turn(2,-.167,m[25,:3,3])@m[25]
   for i in (28,31,34):m[i]=turn(2,-.17,m[i,:3,3])@m[i]
   m[37]=turn(2,-.087,m[37,:3,3])@m[37]
   b=C@view@m
   b[[0,1,2,3,20,21]]=base[[0,1,2,3,20,21]]
   ik(b,2);ik(b,20)
   stream.append(b)
  out[key]=np.array(stream)
 # guarantee exact transitions and closed loops
 for key,t in out.items():
  if key!='draw':t[0]=out['aim-idle'][0] if key in ('aim-idle','aim-fire') else out['idle'][0]
  if key!='away':t[-1]=out['aim-idle'][0] if key.startswith('aim-') else out['idle'][0]
 return out
if __name__=='__main__':
 for k,t in actions().items():
  print(k,len(t),end=' ')
  for j in (3,4,21,22):
   l=np.linalg.norm(t[:,j,:3,3]-t[:,j-1,:3,3],axis=1);print(np.round([l.min(),l.max()],4),end=' ')
  print()
