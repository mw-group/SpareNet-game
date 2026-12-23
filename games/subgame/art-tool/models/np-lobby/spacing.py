from verify import *
def near(v):
    ns=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    ns/=np.maximum(np.linalg.norm(ns,axis=1)[:,None],1e-16)
    L=v.min(1);H=v.max(1)
    g=np.all((L[:,None,:]<=H[None,:,:]+.006)&(H[:,None,:]+.006>=L[None,:,:]),axis=2)
    i,j=np.where(g)
    ok=((ns[i]*ns[j]).sum(1)>.94)&(i!=j)
    i,j=i[ok],j[ok]
    a,b,c=v[j].transpose(1,0,2)
    n=ns[j]
    hits=set()
    for r in [[1/3]*3,[.88,.06,.06],[.06,.88,.06],[.06,.06,.88],[.46,.46,.08],[.46,.08,.46],[.08,.46,.46]]:
        pt=np.sum(v[i]*np.array(r)[None,:,None],axis=1)
        lengths=((pt-a)*n).sum(1)
        keep=np.abs(lengths)<.00599
        for u,w in [(a,b),(b,c),(c,a)]:
            keep &= (np.cross(w-u,pt-u)*n).sum(1)>1.e-9
        hits|=set(tuple(sorted((x,y))) for x,y in zip(i[keep].tolist(),j[keep].tolist()))
    if hits:
        print(len(hits),'close pairs')
        for i,j in sorted(hits)[:6]:print(i,j,v[i].mean(0).round(4),v[j].mean(0).round(4),ns[j].round(2))
for k in spec:
 near(test(k))
