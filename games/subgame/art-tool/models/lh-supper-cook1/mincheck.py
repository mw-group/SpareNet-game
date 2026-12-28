import numpy as np
m=np.load("tmp/mesh.npz");v=m['v'];f=m['f'];p=m['p'];e={tuple(sorted((i,j))):q for t,q in zip(f,p) for i,j in zip(t,np.roll(t,1))}
print([(str(t),np.round(v[[i,j]]).astype(int).tolist()) for (i,j),t in e.items() if np.linalg.norm(v[i]-v[j])<5.82][:20])
def dot(a,b):return (a*b).sum(-1)
a,b,c=np.moveaxis(v[f],1,0)
n=np.cross(b-a,c-a)
n/=np.linalg.norm(n,axis=1)[:,None]
mid=(a+b+c)/3
# vertex to nearby, nonincident triangles
bad=[]
mn=1e3
for k,x in enumerate(v):
    keep=(dot(x-mid,x-mid)<4000)&(f!=k).all(axis=1)
    q=np.nonzero(keep)[0]
    pa=x-a[q];pb=x-b[q];pc=x-c[q];ab=b[q]-a[q];bc=c[q]-b[q];ca=a[q]-c[q]
    def ds(d,e):
        r=d-(dot(d,e)/dot(e,e)).clip(0,1)[:,None]*e
        return dot(r,r)
    d=np.minimum(np.minimum(ds(pa,ab),ds(pb,bc)),ds(pc,ca))
    inside=(dot(n[q],np.cross(ab,pa))>0)&(dot(n[q],np.cross(bc,pb))>0)&(dot(n[q],np.cross(ca,pc))>0)
    d[inside]=dot(n[q][inside],pa[inside])**2
    mn=min(mn,np.sqrt(d.min()))
    hits=np.nonzero(d<2.91**2)[0]
    for r in hits:bad.append([round(float(np.sqrt(d[r])*1.376),2),str(p[q[r]]),np.round(x).astype(int).tolist(),np.rint(v[f[q[r]]]).astype(int).tolist()])
print('min mm',mn*1.376,len(bad),sorted(bad)[:12])
