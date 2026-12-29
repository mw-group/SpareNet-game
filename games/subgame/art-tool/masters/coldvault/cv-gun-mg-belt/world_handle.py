import numpy as np
# Preserve circular sections on the distant phenolic grip. Each band reuses
# the matching full-res strip with the same winding and angular stations.
def fit_handle(wr,lo,uv):
 i=next(i for i,part in enumerate(lo) if part[0]==171)
 old=lo[i];tri=old[5];tex=uv[i]
 verts=np.asarray(old[4]).reshape(-1,18,3)
 path=[(208,8),(210,10),(227,9),(230,14.45),(238,13.35),(282,14.25),(343,13.35),(352,14.45),(355,10.5),(362,8)]
 source=[0,1,4,6,15,35,52,54,56]
 new=[];new_n=[];f=[];u=[]
 for k,(s,r) in enumerate(path):
  k1=max(0,k-1);k2=min(len(path)-1,k+1)
  slope=(path[k2][1]-path[k1][1])/(path[k2][0]-path[k1][0])
  for t in np.arange(18)*np.pi/9:
   new.append([55+np.cos(t)*r,s,141+np.sin(t)*r])
   new_n.append([np.cos(t),-slope,np.sin(t)])
 for k,j in enumerate(source):
  sel=(tri.min(1)//18==j)&(tri.max(1)//18==j+1)
  assert sel.sum()==36
  f.extend(tri[sel]+(k-j)*18);u.extend(tex[sel])
 for k,j in [(0,0),(9,len(verts)-1)]:
  sel=(tri.min(1)//18==j)&(tri.max(1)//18==j)
  f.extend(tri[sel]+(k-j)*18);u.extend(tex[sel])
 f=np.asarray(f,'i');n=np.asarray(new_n,'f')[f]
 n/=np.linalg.norm(n,axis=2,keepdims=True)
 n[-32:-16]=[0,-1,0];n[-16:]=[0,1,0]
 ix=next(i for i,(c,v,ff,nn,uu) in enumerate(wr) if c=='carry' and np.ptp(v[:,1])>100)
 wr[ix]=('carry',np.array(new,'f'),f,n,np.asarray(u,'f'))
 assert sum(len(row[2]) for row in wr)<=7000
 return wr
