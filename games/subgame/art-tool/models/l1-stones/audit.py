from inspect_ref import *
from layout import ORDER
import collections,hashlib,sys
def run(f,detail=False):
 v,t,u,j,b=read('out/'+f+'.glb')
 r=read('refs/'+f.split('-far')[0]+'.glb')[0]
 q=v[t];s=u[t]*1024
 area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2
 den=np.sqrt(abs(np.linalg.det(s[:,1:]-s[:,:1]))/np.maximum(1e-10,area*2))
 points,inverse=np.unique(v.round(5),axis=0,return_inverse=True)
 triangles=inverse.ravel()[t];e=collections.Counter((a,b) for f0 in triangles for a,b in zip(f0,np.roll(f0,1)))
 edges=collections.Counter(tuple(sorted(key)) for key in e.elements())
 sh=shells(v,t)
 cen=(q.mean(axis=1)[:,2]>0)
 low=(den<69.99)&cen
 desc=collections.Counter()
 if low.any():
  from trims import R
  for x,y in s[low].mean(axis=1):
   desc.update([next((k for k,(a,b1,c,d) in R.items() if a<=x<=c and b1<=y<=d),'x')])
 sizes=np.max(abs(np.ptp(v,axis=0)/np.ptp(r,axis=0)-1))
 print('%-15s %4d T %3dshell  %4.1f%% sz %3d open %d nm %d bad %d zero %d u0 %4d min %4.1f%%low %s'%(f,len(t),len(sh),100*sizes,sum(i==1 for i in edges.values()),sum(i>2 for i in edges.values()),sum(i>1 for i in e.values()),sum(area<.000001),sum(den<1),min(den),100*area[low].sum()/area[cen].sum(),str(dict(desc)) if not f.endswith('-far') else ''))
 if detail:
  for i in np.where(low)[0][:16]:print(i,q[i].mean(0).round(2),s[i].mean(0).round(1),round(den[i],2))
 return len(t),len(sh),den,area,edges
if __name__=='__main__':
 for f in sys.argv[1:] or ORDER:run(f,bool(sys.argv[1:]))
