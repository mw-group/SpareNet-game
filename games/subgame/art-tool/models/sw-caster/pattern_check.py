"""Fast rest checks during tailoring. Blender BVH checks are run separately."""
from cut import *
def cross(m,n):
 a=m.p[m.f];b=n.p[n.f]
 mask=np.ones((len(a),len(b)),bool)
 for j in (2,0,1):
  mask&=(a[:,:,j].max(1)[:,None]>=b[:,:,j].min(1))
  mask&=(a[:,:,j].min(1)[:,None]<=b[:,:,j].max(1))
 if m is n:mask=np.triu(mask,1)
 i,j=np.nonzero(mask)
 if m is n:
  keep=~(m.f[i,:,None]==m.f[j,None,:]).any((1,2))
  i=i[keep];j=j[keep]
 def hit(a,b):
  p,q,r=a.transpose(1,0,2);e=q-p;f=r-p
  normal=np.cross(e,f)
  u=b-p[:,None,:];v=np.roll(u,-1,axis=1)
  d=np.einsum('ijk,ik->ij',u,normal);g=np.roll(d,-1,axis=1)
  ok=d*g<0
  pt=u+(v-u)*(d/np.where(ok,d-g,1))[:,:,None]
  c=np.einsum('ijk,ik->ij',np.cross(e[:,None,:],pt),normal)
  z=np.einsum('ijk,ik->ij',np.cross(pt,f[:,None,:]),normal)
  return (ok&(c>0)&(z>0)&(c+z<np.sum(normal*normal,1)[:,None])).any(1)
 h=hit(a[i],b[j])|hit(b[j],a[i]);i=i[h];j=j[h]
 if len(i):print(m.name,n.name,len(i),np.unique(m.f[i]),np.unique(n.f[j]))
if __name__=='__main__':
 from types import SimpleNamespace as NS
 h,b,a,l=model()
 for m in [h,b,a,l]:
  cross(m,m)
  for i,n in enumerate(old):
   if (m==b)==(i!=1):cross(m,NS(**n,name='old'+str(i)))
  if m!=b:cross(m,b)
