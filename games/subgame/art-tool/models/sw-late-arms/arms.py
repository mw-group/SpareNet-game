"""Still poses only for the comparison plate. Preserve the hero's bone lengths."""
import numpy as np
from numpy.linalg import norm,inv
def unit(v):return v/norm(v)
def swing(a,b):
 a,b=unit(a),unit(b);x,y,z=np.cross(a,b)
 A=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return np.eye(3)+A+A@A/(1+a@b)
def frame(y,z):
 y=unit(np.array(y,dtype=float));x=unit(np.cross(y,z))
 return np.stack([x,y,np.cross(x,y)],axis=1)
def arm(m,g,p,axis,palm):
 # Solve wrist centre from the grip bind, then shoulder and elbow.
 right=g==3
 P=np.eye(4)
 P[:3,:3]=frame(axis,palm);P[:3,3]=p
 T=P@inv(m[g])
 shoulder=m[g+3][:3,3].copy();elbow=m[g+2][:3,3].copy();wrist=m[g+1][:3,3].copy()
 target=(T@m[g+1])[:3,3]
 a=norm(elbow-shoulder);b=norm(elbow-wrist);r=norm(target-shoulder)
 assert a+b>r, (g,r)
 d=unit(target-shoulder);h=(r*r+a*a-b*b)/(2*r)
 pole=np.array([-.8 if right else .8,-1,-.25])
 E=shoulder+d*h+unit(pole-(pole@d)*d)*np.sqrt(a*a-h*h)
 m[g+3][:3,:3]=swing(elbow-shoulder,E-shoulder)@m[g+3][:3,:3]
 m[g+2][:3,:3]=swing(wrist-elbow,target-E)@m[g+2][:3,:3]
 m[g+2][:3,3]=E
 for i in (g,g+1,g-1):m[i]=T@m[i]
def still(m,which):
 if which=='brace' or which=='push':
  D=unit(np.array([-.63,.46,.69] if which=='brace' else [-.61,.18,.83]))
  P=np.array([-.218,1.105,.493])
  arm(m,3,P,D,[.24,-.86,.54])
  arm(m,9,P-.24*D,D,[-.63,-.14,1])
 if which=='lift':
  arm(m,3,[-.40,1.07,.23],[-.54,.56,.74],[.06,-.61,.92])
 if which=='ward':
  # The shield normal follows the arm, with the additional loop towards the elbow.
  arm(m,9,[.015,1.14,.48],[-.09,.98,.18],[-.03,-.22,1])
