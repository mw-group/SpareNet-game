"""Project skin weights onto edge strain limits sampled from the game.
Keep all bind positions and the unmodified hand and seam anchors fixed."""
from test import *
def relax(m,M,limit=1.972):
 e=np.unique(np.sort(np.column_stack([m.f.ravel(),np.roll(m.f,-1,axis=1).ravel()]),1),axis=0)
 l=np.linalg.norm(m.p[e[:,0]]-m.p[e[:,1]],axis=1)
 assert l.min()>0
 n=len(m.p)
 allowed=[]
 for i,(q,w) in enumerate(zip(m.p,m.w)):
    x,y,z=q;S=side(1 if x>=0 else -1);keys=list(w)
    if m.name=='coat-head' and 28<=i<196:keys+=['head','neck']
    if m.name=='coat-legs' and 20<=i and y>648:
        if i==40 or x==0:keys+=['hips','legR','legL']
        else:keys+=['hips','leg'+S]
    if m.name=='coat-legs' and 390<y<=648:keys+=['shin'+S,'leg'+S]
    if m.name=='coat-body':
        if 1230<y and abs(x)>85 and abs(x)<320:keys+=['chest','shoulder'+S,'arm'+S]
        if 1080<y<1340 and abs(x)<170:keys+=['chest','spine']
        if y<1050 and y>640 and abs(x)>2:keys+=['hips','leg'+S,('skirtB' if z<0 else 'skirtF')]
        if 200<y<=640:keys+=['leg'+S,'shin'+S,('skirtB' if z<0 else 'skirtF'),'hips']
        if y<820 and z<-50:
            S=next((k[-1] for k in w if k.startswith('leg')),S)
            keys=['leg'+S,'shin'+S,'skirtB','hips']
    if m.name=='coat-arms' and 363<abs(x)<500:keys+=['arm'+S,'fore'+S]
    allowed.append(list(dict.fromkeys(keys))[:4])
 W=np.zeros((n,4));J=np.zeros((n,4),int);valid=np.zeros_like(W)
 for i,bones in enumerate(allowed):
    for h,b in enumerate(bones):
        W[i,h]=m.w[i].get(b,0);J[i,h]=hero.joints.index(b);valid[i,h]=1
 pts=np.c_[m.p,np.ones(n)]
 def freeze():
    m.j=J.astype('u1');m.v=W.astype('f')
    m.w=[{hero.joints[int(j)]:float(v) for j,v in zip(a,b) if v>1e-7} for a,b in zip(J,W)]
 freeze()
 A=deform(m,M)
 active=np.where(np.linalg.norm(A[:,e[:,0]]-A[:,e[:,1]],axis=2).max(0)>limit*l)[0]
 def project(w,g):
    d=(g*valid[w]).sum()/valid[w].sum()
    a=(g-d)*valid[w]
    for _ in range(3):
        mask=valid[w]*((W[w]>1e-6)|(a<0))
        d=(g*mask).sum()/max(1,mask.sum());a=(g-d)*mask
    return a
 for k in range(140 if m.name=="coat-body" else 94):
    if not len(active):break
    I=np.unique(e[active])
    d=A[:,e[active,0]]-A[:,e[active,1]]
    r=(d*d).sum(2)
    T=r.argmax(0)
    bad=(r.max(0)>(limit*l[active])**2)
    for i,t in zip(active[bad],T[bad]):
        a,b=e[i]
        qa=M[t,J[a],:3]@pts[a];qb=M[t,J[b],:3]@pts[b]
        delta=W[a]@qa-W[b]@qb;d=np.linalg.norm(delta)
        excess=d-l[i]*(limit-.008)
        if excess<=0:continue
        va=project(a,qa@(delta/d));vb=project(b,qb@(-delta/d))
        step=.92*excess/(va@va+vb@vb+1e-6)
        for index,vec in ((a,va),(b,vb)):
            W[index]=np.maximum(0,W[index]-step*vec)
            W[index]/=W[index].sum()
    m.v[:]=W
    if k%8==0 or not bad.any():
        check=np.flatnonzero(np.isin(e,I).any(1))
    else:check=None
    A[:,I]=0
    for i in np.unique(m.j[I]):
            ix,h=np.nonzero(m.j[I]==i);idx=I[ix]
            if not i:continue
            A[:,idx]+=(m.p[idx]@M[:,i,:3,:3].transpose(0,2,1)+M[:,i,None,:3,3])*m.v[idx,h][None,:,None]
    if check is not None:
        active=check[np.linalg.norm(A[:,e[check,0]]-A[:,e[check,1]],axis=2).max(0)>limit*l[check]]
 freeze()
 print('remaining strained edges',m.name,len(active),flush=True)
 return m
if __name__=='__main__':
 k,M=loadposes()
 for m in build():
    relax(m,M)
    edges(m,deform(m,M),k)
