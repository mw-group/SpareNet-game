"""Fit finger rotations against the grip using sampled skinned glove surface."""
import numpy as np
import rig
def R(angles,axis):
 a=np.radians(angles)
 c=np.cos(a);s=np.sin(a);k=np.ones_like(c);o=k*0
 if axis=='X':q=[[k,o,o],[o,c,-s],[o,s,c]]
 else:q=[[c,-s,o],[s,c,o],[o,o,k]]
 return np.array(q).transpose(2,0,1)
def solve(folder):
 arm=list(rig.arms_data())[1]
 v,j,w=[arm[x] for x in ['POSITION','JOINTS_0','WEIGHTS_0']]
 p=np.column_stack([v,np.ones(len(v))])
 M=np.array([t.inverted() for t in rig.rest])
 q=np.einsum('ijkl,il->ijk',M[j],p)[:,:,:3]
 winner=j[np.arange(len(v)),w.argmax(1)]
 G=np.array(rig.grip(folder).inverted())
 rng=np.random.default_rng(924)
 for k,i in enumerate([23,26,29,32,35]):
  mask=(winner>=i)&(winner<=i+2)
  # glove points partitioned by joint
  n=1900
  if k==4:
   mid=[62,27,-9]
   dz=np.array(mid)+rng.uniform(-23,23,(n,3))
   elev=[10,3,-16]
  else:
   mid=np.array([[32,86,134],[30,79,128],[30,77,129],[27,78,130]][k])+[int(folder)*7,int(folder)*8,int(folder)*10]
   dz=mid+rng.uniform(-1,1,(n,3))*[17,23,25]
   elev=[[-5,-4,-4],[-8,-7,-7],[-8,-7,-7],[-6,-5,-5]][k]
  rest=np.array([l.translation[:] for l in rig.local])
  r=np.zeros((n,mask.sum(),3))
  for jj in range(3):
   rot=R(dz[:,jj],'Z')@R(np.full(n,elev[jj]),'X')
   pos=rest[i+jj] if jj==0 else pos+(last@rest[i+jj])
   last=rot
   for z in range(4):
    relevant=j[mask,z]==i+jj
    if relevant.any():
     ab=q[mask,z][relevant]
     r[:,relevant]+=((rot@ab.T).transpose(0,2,1)+(pos if jj==0 else pos[:,None,:]))*w[mask,z][relevant][None,:,None]
  # palm blend
  for z in range(4):
   relevant=j[mask,z]==22
   if relevant.any():r[:,relevant]+=q[mask,z][relevant]*w[mask,z][relevant][:,None]
  X,Y,Z=((r@G[:3,:3].T+G[:3,3])*1000).transpose(2,0,1)
  if folder:
   ry,rz=10.35,12.6
   Z=Z-.7*np.sin(-X/21)
  else:
   ry=12.1+2*np.sin(np.pi*(X+12)/100)**2
   rz=ry+4.6
  D=(np.sqrt((Y/ry)**2+(Z/rz)**2)-1)*ry
  penalties=0
  ds=[]
  for m in range(3):
   sub=D[:,winner[mask]==i+m]
   low=np.partition(sub,5,axis=1)[:,:6].mean(1)
   ds.append(low)
   penalties+=np.maximum(0,-low-2.2)**2*(1 if m==0 else 3)+np.maximum(0,low)**2*[.03,.32,1][m]
  if k<4:penalties+=np.maximum(0,27-(dz[:,2]-dz[:,1]))**2*.1
  penalties+=((dz-mid)**2).sum(1)*.003
  best=penalties.argmin()
  print(i,dz[best].round(),np.array(ds)[:,best].round(2))
