from moves import *
from collections import defaultdict
def sat(p,q):
    # Mesh edges through opposite faces (two-sided Moller-Trumbore)
    lo=q.min(1);hi=q.max(1)
    take=((p.max(1)>=lo.min(0))&(p.min(1)<=hi.max(0))).all(1)
    if not take.any():return [],[]
    u=p[take]
    bounds=(u.max(1)[:,None]>=lo)&(u.min(1)[:,None]<=hi)
    i,j=np.where(bounds.all(2))
    if not len(i):return [],[]
    a=p[np.flatnonzero(take)[i]];b=q[j]
    def hits(a,b):
        vert=b[:,0];e1=b[:,1]-vert;e2=b[:,2]-vert
        d=a[:,[1,2,0]]-a
        A=np.cross(d,e2[:,None])
        dot=lambda v,u:np.sum(v*u,axis=-1)
        det=dot(e1[:,None],A)
        rel=a-vert[:,None]
        cross=np.cross(rel,e1[:,None])
        det=np.where(abs(det)<1.e-8,1.e-8,det)
        u=dot(rel,A)/det;v=dot(d,cross)/det;t=dot(e2[:,None],cross)/det
        return ((t>=0)&(t<=1)&(v>=0)&(u>=0)&(u+v<=1)).any(1)
    test=hits(a,b)|hits(b,a)
    return np.flatnonzero(take)[i[test]],j[test]
@lru_cache(None)
def parts():
    m=skins()[0]
    zones={}
    for name in ['armL','armR','legL','legR','head','chest']:
        test=m.zone==name
        if name=='head':test|=m.zone=='ear'
        if name[:3] in ('arm','leg'):
            test&=m.st[:,:,1].min(1)>=(2 if name[:3]=='arm' else 1)
            test|=(m.zone==('edge' if name[:3]=='arm' else 'sole'))&(np.sign(m.p[m.f[:,0],0])==sides[name[-1]])
        zones[name]=np.flatnonzero(test)
    return zones
def collisions(v,allparts=False):
    m=skins()[0];zones=parts()
    out={}
    for arm in ['armL','armR','legL','legR']:
        for b in ['chest','head','legL','legR','armR']:
            if arm.startswith('leg') and (b!='chest' and (not allparts or b!='legR' or arm=='legR')):continue
            if arm==b:continue
            i,j=sat(v[m.f[zones[arm]]],v[m.f[zones[b]]])
            if len(i):
                out[arm+'-'+b]=(len(i),int(m.st[zones[arm][i],:,1].max()))
    return out
def scan(name,dt=.5):
    m=skins()[0];group=defaultdict(list)
    for t in np.arange(0,lengths[name]+.01,dt):
        f=evaluate(name,t);v=f.skin(m)
        for part,(num,ring) in collisions(v,True).items():group[part].append((t,num,ring))
    print(name)
    for part,H in group.items():
        for a in np.split(H,np.flatnonzero(np.diff(np.array(H)[:,0])>dt*1.001)+1):
            print(part,'%.2f-%.2f peak %d@%.2f ring %d'%(a[0,0],a[-1,0],max(a[:,1]),a[a[:,1].argmax(),0],max(a[:,2])))
if __name__=='__main__':
    for name in sys.argv[1:] or lengths:scan(name)
