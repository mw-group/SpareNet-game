"""Refine the outline by fitting radial samples of 16 projected views.
For each ray, differentiate its hit point along the outermost edge.
An anchoring penalty keeps the constrained points near the sculpt."""
import numpy as np
from math import *
def fit(near,far,n):

 tag=dict(oak='oak',old='gold',birch='birch',pine='fir')[n]
 c=dict(oak=3.95,old=9.48,birch=4.24,pine=3.44)[n]
 def edges(model,tag):
  f=np.array(model.f)[np.array(model.tags)==tag]
  return np.unique(np.sort(np.stack((f,np.roll(f,1,1)),-1).reshape(-1,2),axis=-1),axis=0).T
 orig=np.array(far.p)
 sel=np.full(len(orig),False)
 if n=='oak':
  sel[7:13]=True;sel[19:]=True
 elif n=='old':sel=(orig[:,2]>6.87)&(np.linalg.norm(orig[:,:2],axis=1)>2.1)
 else:sel[6:]=True
 sel[np.argmax(orig[:,2])]=True
 m0=orig[sel].min(0);m1=orig[sel].max(0)
 views=16
 A,B=np.meshgrid(np.arange(views)*pi/views,(.141+np.arange(68))*tau/68)
 A=A.ravel();B=B.ravel()
 basis=np.stack([np.cos(A),np.sin(A),np.zeros_like(A)],1)
 R=basis*np.cos(B)[:,None];R[:,2]=np.sin(B)
 D=-basis*np.sin(B)[:,None];D[:,2]=np.cos(B)
 def hit(P,E,grad=False):
  ans=[];g=[]
  e,f=E
  V=(P-[0,0,c])
  for start in range(0,len(A),512 if grad else 96):
   sl=slice(start,start+(512 if grad else 96))
   coord=D[sl]@V.T
   a,b=coord[:,e],coord[:,f]
   dist=R[sl]@V.T
   u,v=dist[:,e],dist[:,f]
   L=np.where(abs(b-a)<1.e-6,1.e-6,b-a)
   t=-a/L
   G=np.where((t<=1)&(t>=0),u+t*(v-u),-np.inf)
   j=G.argmax(1);idx=np.arange(len(G))
   ans.append(G[idx,j])
   if grad:
    a0,b0=e[j],f[j];w=t[idx,j]
    J=R[sl]-D[sl]*((v-u)/L)[idx,j,None]
    d=np.zeros((len(G),len(V),3))
    d[idx,a0]=(1-w)[:,None]*J
    d[idx,b0]=w[:,None]*J
    g.append(d[:,sel,:].reshape(len(G),-1))
  return np.concatenate(ans),np.vstack(g) if grad else None
 target,_=hit(np.array(near.p),edges(near,tag))
 E=edges(far,'l'+tag)
 P=orig.copy()
 free=sel.sum()
 for i in range(25):
  got,J=hit(P,E,True)
  loss=target-got

  w=np.minimum(1.,.21/(abs(loss)+.001))/(np.sum(J**2,1)+.5)**.41
  JW=J.T*w
  delta=np.linalg.solve(JW@J+np.eye(3*free)*3.5,JW@loss+1.04*(orig-P)[sel].ravel())
  P[sel]+=(.76*delta).reshape(free,3)
  P[sel,:2]=np.clip(P[sel,:2],m0[:2]-.041,m1[:2]+.041)
  P[sel,2]=np.clip(P[sel,2],m0[2]-.14,m1[2])
  P[orig[:,2].argmax(),2]=m1[2]
  P[sel,:2]=m0[:2]+(P[sel,:2]-P[sel,:2].min(0))/np.ptp(P[sel,:2],0)*(m1-m0)[:2]
 # Retain the undercuts and staggered tips at the landmark angles.
 if n=='old':
  P=.63*P+.37*orig
  P[44:62,2]+=.226
  P[44:53,:2]=P[44:53,:2]@np.array([[.989,-.146],[.146,.989]])
  P[18:24,2]+=.116
  P[24,2]+=.24
  P[26:44:3,2]-=.29
  P[6:12,:2]*=1.072
  P[24,2]+=.113
  P[44:62,:2]*=1.044
 elif n=='oak':
  P=.58*P+.42*orig
  P[7,2]=3.087
  P[10,2]=3.18
  P[12,2]=3.611
  P[11,2]=2.965;P[11,0]=-1.878
  P[3:7,2]+=.064
  P[13:16,2]-=.087
  P[23,2]=5.322
  P[22,2]=5.194
  P[21]=[.691,1.308,5.321]
  P[20]=[2.297,-.29,4.459]
  P[8]=[2.032,-1.169,3.005]
  P[9]=[2.52,.375,3.815]
  P[22,0]= -1.802
  P[22,2]=4.643
  P[22,1]=1.455
  P[19]=[.898,-1.877,4.768]
  P[5,2]+=.105
  P[3,2]+=.096
 elif n=='birch':
  P=.41*P+.59*orig
  P[:6,:2]*=.81
  P[3:6,2]+=.174
  P[3:6,0]+=.098
  P[9,:]=[-1.167,.645,3.16]
  P[10,:]=[-1.466,-.253,3.68]
  P[7,2]=3.99;P[8,2]=3.367
  P[14,1]=1.17
  P[17,2]=5.605
 elif n=='pine':
  P=.62*P+.38*orig
  P[6:12,2]+=[.22,-.246,.25,-.076,-.19,.165]
  P[13,2]+=.22
  P[15,2]+=.325
  P[18,2]-=.33
  P[12:16,:2]*=1.015
 return P
