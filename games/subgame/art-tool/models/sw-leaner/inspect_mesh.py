import numpy as np
from collections import Counter
import motion,form
m=form.build();globals().update(dict(np.load('tmp/body.npz')))
W,pose=motion.skinning(m,ix)
E=np.unique(np.sort(np.vstack([F[:,[j,j-1]] for j in range(3)]),axis=1),axis=0)
def dot(a,b):return (a*b).sum(-1)
def candidates(a,b,margin=0):
    lo=a.min(1)-margin;hi=a.max(1)+margin
    ll=b.min(1);hh=b.max(1)
    # choose the long axis, bucket by position
    hit=[]
    for t in range(int(lo[:,-1].min()*30)-2,int(hi[:,-1].max()*30)+2):
        qa=np.where((lo[:,-1]<(t+1)/30)&(hi[:,-1]>=t/30))[0]
        qb=np.where((ll[:,-1]<(t+1)/30)&(hh[:,-1]>=t/30))[0]
        if len(qa)*len(qb)==0:continue
        x,y=np.where((lo[qa,None,0]<=hh[qb,0])&(hi[qa,None,0]>=ll[qb,0])&(lo[qa,None,1]<=hh[qb,1])&(hi[qa,None,1]>=ll[qb,1]))
        i,j=qa[x],qb[y]
        mask=(lo[i,-1]<=hh[j,-1])&(hi[i,-1]>=ll[j,-1])
        hit.append(i[mask]*len(b)+j[mask])
    return np.divmod(np.unique(np.concatenate(hit)),len(b))
def cross(P):
    a,b=candidates(P[E],P[F])
    ok=~(E[a,:,None]==F[b,None,:]).any((1,2));a,b=a[ok],b[ok]
    p,q=P[E[a]].transpose(1,0,2)
    A,B,C=P[F[b]].transpose(1,0,2)
    d=q-p;t=p-A;e=B-A;f=C-A
    g=np.cross(d,f);h=np.cross(t,e)
    den=dot(e,g);den=np.where(abs(den)>1e-14,den,np.nan)
    u=dot(t,g)/den;v=dot(d,h)/den;r=dot(f,h)/den
    j=(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)&(r>=0)&(r<=1)
    return list(zip(a[j].tolist(),b[j].tolist()))
def dst(p,x,y):
    v=y-x;u=np.clip(dot(p-x,v)/dot(v,v),0,1)
    return np.linalg.norm(p-x-v*u[:,None],axis=-1)
def near():
    i,j=candidates(P[:,None],P[F],.006)
    adj=np.eye(len(P),dtype=bool);adj[E[:,0],E[:,1]]=True;adj|=adj.T
    sel=~(adj[i[:,None],F[j]].any(-1));i,j=i[sel],j[sel]
    p=P[i];a,b,c=P[F[j]].transpose(1,0,2)
    n=np.cross(b-a,c-a);n/=np.linalg.norm(n,axis=1)[:,None]
    d=np.min([dst(p,x,y) for x,y in [(a,b),(b,c),(c,a)]],axis=0)
    inside=np.all([dot(n,np.cross(y-x,p-x))>=0 for x,y in [(a,b),(b,c),(c,a)]],axis=0)
    d=np.where(inside,abs(dot(p-a,n)),d)
    sel=(dot(n,N[i])>.65)&(d<.006)
    print('near',len(i[sel]),list(zip(ix[i[sel]].tolist(),ix[F[j[sel]]].tolist(),d[sel].round(4).tolist()))[:22])
def uvcheck():
    # a rounded copy of one UV coord for each end of each edge
    nodes,ids=np.unique(UV.reshape(-1,2),axis=0,return_inverse=True);ids=ids.reshape(-1,3)
    ed,cnt=np.unique(np.sort(np.vstack([ids[:,[j,j-1]] for j in range(3)]),axis=1),axis=0,return_counts=True)
    labels=np.arange(len(nodes))
    for a,b in ed:
        if labels[a]!=labels[b]:labels[labels==labels[b]]=labels[a]
    print('charts',len(set(labels)))
    ed=ed[cnt==1]
    p,q=candidates(nodes[:,None],nodes[ed],.016)
    sel=labels[p]!=labels[ed[q,0]]
    d=dst(nodes[p[sel]],nodes[ed[q[sel],0]],nodes[ed[q[sel],1]])
    print('margin',d.min()*1024)
def analyze(name,fs):
    pairs=Counter();counts=[]
    for t,f in enumerate(fs):
        Q=pose(P,f);hits=cross(Q)
        pairs.update(hits)
        counts.append(len(hits))
    print(name,'hit edges',min(counts),max(counts),'unique',len(pairs),'floor',round(Q[:,2].min(),3))
    print([(ix[E[i]].tolist(),ix[F[j]].tolist(),cnt) for (i,j),cnt in pairs.most_common(15)],flush=True)
if __name__=='__main__':
    print('rest',cross(P));near();uvcheck()
    for name,f in motion.tests().items():analyze(name,[f])
    analyze('idle',[motion.idle(i) for i in range(90)])
    analyze('walk',[motion.walk(i) for i in range(36)])
