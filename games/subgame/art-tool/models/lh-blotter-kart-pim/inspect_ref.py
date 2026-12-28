from glbio import *
g,b=read('refs/kart-pim.glb')
p,c,j,w,f=[acc(g,b,i) for i in range(5)]
p=p[:,[0,2,1]]*[1,-1,1]
ps,idx=np.unique(p,axis=0,return_inverse=True)
ds=list(range(len(ps)))
def root(i):
    while ds[i]!=i:i=ds[i]
    return i
for a,b,c1 in idx[f].reshape(-1,3):
    ds[root(b)]=root(a);ds[root(c1)]=root(a)
gr=np.array([root(i) for i in idx])
for k in sorted(set(gr),key=lambda k:-sum(k==gr)):
    m=k==gr
    print(k,len(np.unique(idx[m])), np.round(p[m].min(0),3),np.round(p[m].max(0),3),(np.mean(c[m],0)**.4545*255).astype(int),np.unique(j[m,0]))
