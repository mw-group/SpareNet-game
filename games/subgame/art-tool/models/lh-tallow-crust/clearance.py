import numpy as np
from package import dst
from analyze import readglb
g,r,b=readglb(dst)
def dist(a,b):
    # closest points on the edges and perpendicular projections to face interiors
    def dot(a,b):return np.einsum('ij,ij->i',a,b)
    def norm(a):return dot(a,a)
    def vp(a,b):
        d=b[:,1]-b[:,0];e=b[:,2]-b[:,0]
        n=np.cross(d,e)
        w=a-b[:,0]
        beta=dot(np.cross(w,e),n)/norm(n)
        gamma=dot(np.cross(d,w),n)/norm(n)
        return np.where((beta>=0)&(gamma>=0)&(beta+gamma<=1),dot(n,w)**2/norm(n),10)
    def ee(a,p,b,q):
        u=p-a;v=q-b;w=a-b
        x=dot(u,u);y=dot(u,v);z=dot(v,v);t=dot(u,w);s=dot(v,w)
        alpha=np.clip((y*s-z*t)/np.maximum(x*z-y*y,1.e-23),0,1)
        beta=np.clip((alpha*y+s)/z,0,1)
        alpha=np.clip((beta*y-t)/x,0,1)
        return norm(w+alpha[:,None]*u-beta[:,None]*v)
    D=np.minimum.reduce([vp(t[:,i],s) for t,s in [(a,b),(b,a)] for i in range(3)])
    T=np.minimum.reduce([ee(a[:,i],a[:,i-1],b[:,j],b[:,j-1]) for i in range(3) for j in range(3)])
    return np.sqrt(np.minimum(D,T))
fs=[]; vs=[]
for m in g['meshes']:
 p=m['primitives'][0]
 fs.extend(r(p['indices']).astype(int).reshape(-1,3)+len(vs))
 vs.extend(r(p['attributes']['POSITION']))
u,inv=np.unique(vs,return_inverse=True,axis=0)
f=inv[np.array(fs)]
v=u[f].astype(float)
a=v.min(1); b=v.max(1)
n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
n/=np.linalg.norm(n,axis=1,keepdims=True)
pairs=[]
for i,x in enumerate(v):
 j=np.flatnonzero((a[:i]<b[i]+.004).all(1)&(b[:i]>a[i]-.004).all(1))
 for k in j:
  if not set(f[i]).intersection(f[k]):pairs.append([i,k])
ia,ib=np.array(pairs).T
d=dist(v[ia],v[ib]); dot=(n[ia]*n[ib]).sum(1)
print('min dist',min(d),'# <4mm',sum(d<.004),'# <4mm same',sum((d<.004)&(dot>.6)))
for i in np.argsort(d)[:35]:
 if d[i]>.004:break
 def pos(q):return np.rint(v[q].mean(0)[[0,2,1]]*[396,-396,-396]+[0,0,839]).astype(int)
 print('%.1fmm %.3f'%(1000*d[i],dot[i]),ia[i],ib[i],pos(ia[i]),pos(ib[i]))
