import numpy as np,form,collections
m=form.build();globals().update(dict(np.load('tmp/body.npz')))
def peek(*indices):
 for i in indices: print(i,m.tag[i],m.v[i].round(1))
def shell():
 ed={}; nb=[[] for t in F]
 for i,(f,uv) in enumerate(zip(F,UV)):
    for j in range(3):
        u=tuple(sorted((tuple(uv[j]),tuple(uv[j-1]))))
        if u in ed:nb[i].append(ed[u]);nb[ed[u]].append(i)
        ed[u]=i
 a,b=(UV[:,1:]-UV[:,:1]).transpose(1,0,2);det=a[:,0]*b[:,1]-a[:,1]*b[:,0]
 seen=set()
 for i in range(len(F)):
    if i in seen:continue
    g=[i];seen.add(i)
    for t in g:
        for k in nb[t]:
            if k not in seen:g.append(k);seen.add(k)
    q=UV[g].reshape(-1,2)
    print(i,len(g),m.tag[ix[F[i,0]]],(q.min(0)*1024).astype(int),(q.max(0)*1024).astype(int),round(det[g].sum()*500),ix[F[g]][det[g]<0].tolist())
if __name__=='__main__':shell()
