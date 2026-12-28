from gl import *
g,b=read(ref)
a=lambda i:accessor(g,b,i)
p=a(0)[:,[0,2,1]]*[1,-1,1]
q,inv=np.unique(p,axis=0,return_inverse=True)
f=inv[a(4).ravel()].reshape(-1,3)
idx=np.arange(len(q))
for _ in range(70):
    for i,j in [(0,1),(1,2),(2,0)]:np.minimum.at(idx,f[:,i],idx[f[:,j]])
for j,k in enumerate(np.unique(idx)):
    ix=idx==k
    x=q[ix]; v=ix[inv]
    print(j,len(x),v.sum(),x.min(0).round(4),x.max(0).round(4),x.mean(0).round(3),np.unique(a(2)[v,0]))
    if len(x)<24 and x.mean(0)[0]>=-.001:print(x.round(3))
