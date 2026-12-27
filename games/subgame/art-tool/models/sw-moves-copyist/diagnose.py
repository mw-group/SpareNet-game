from choreography import *
from collections import defaultdict,Counter
trunk=np.unique(np.concatenate([np.where(np.array(mesh.reg)==tag)[0] for tag in ['mantle','cowl','neck','pages','low','top','roll0','roll1']]))
tags=np.array(mesh.reg)
limbs=np.where(np.isin(tags,[tag+k for k in sides for tag in ['sleeve','cuff','shaft','brush','end','wrap','lining']]))[0]
def crossing(p):
    tri=p[mesh.faces]
    hi=tri.max(1);lo=tri.min(1)
    u=limbs[((hi[limbs]>=lo[trunk].min(0))&(lo[limbs]<=hi[trunk].max(0))).all(1)]
    if not len(u):return []
    a,b=np.nonzero((hi[u,0,None]>=lo[trunk,0])&(lo[u,0,None]<=hi[trunk,0])&(hi[u,1,None]>=lo[trunk,1])&(lo[u,1,None]<=hi[trunk,1])&(hi[u,2,None]>=lo[trunk,2])&(lo[u,2,None]<=hi[trunk,2]))
    a=u[a];b=trunk[b]
    f=~(mesh.faces[a,:,None]==mesh.faces[b,None,:]).any((1,2))
    a,b=a[f],b[f]
    def edges(a,b):
        dot=lambda a,b:(a*b).sum(-1)
        o=tri[a];d=o[:,[1,2,0]]-o
        u,r,t=tri[b].transpose(1,0,2)[:,:,None,:]
        e=r-u;g=t-u
        h=np.cross(d,g);z=dot(e,h)
        ok=abs(z)>1e-13
        s=o-u;q=np.cross(s,e)
        z=np.where(ok,z,1.)
        i=dot(s,h)/z;j=dot(d,q)/z;k=dot(g,q)/z
        return (ok&(i>=0)&(j>=0)&(i+j<=1)&(k>=0)&(k<=1)).any(-1)
    ok=edges(a,b)|edges(b,a)
    return [(tags[i]+'-'+tags[j],int(i),int(j)) for i,j in zip(a[ok],b[ok])]
def assess(n):
    print(n,flush=True)
    times=np.unique(np.round(np.r_[np.arange(0,dur[n],1/30),dur[n]],6))
    poses=[pose(n,t) for t in times]
    errs=defaultdict(dict);changes=defaultdict(dict);deltas=defaultdict(list)
    for i,(t,r) in enumerate(zip(times,poses)):
        p=r.skin(mesh)
        if p[:,2].min()<-.002:errs['floor '+tags[p[mesh.faces][:,:,2].min(1).argmin()]][t]=-p[:,2].min()
        if r.size['sheet']>0 and r.skin(sh)[:,2].min()<-.002:errs['sheet'][t]=-r.skin(sh)[:,2].min()
        for k,a in r.error.items():
            if k.startswith('leg') and a>.001:errs[k][t]=a
        for k,c in Counter(key for key,a,b in crossing(p)).items():errs[k][t]=c
        if i>0:
            for b in bones:
                angle=degrees(acos(np.clip((np.trace(poses[i-1].r[b].T@r.r[b])-1)/2,-1,1)))
                if angle>45:changes[b][t]=angle
            for k in sides:deltas[k].append(norm(point(r,k)-point(poses[i-1],k))/(t-times[i-1]))
    for k in sides:
        speed=np.array(deltas[k])
        print(k,'peak',round(float(speed.max()),2),round(float(times[np.argmax(speed)+1]),3),'scale',np.round([min(r.size['arm'+k] for r in poses),max(r.size['arm'+k] for r in poses)],3))
    for e in [errs,changes]:
        print(' '.join('%s %g@%.2f [%.2f-%.2f/%s]'%(k,round(max(d.values()),3),max(d,key=d.get),min(d),max(d),len(d)) for k,d in e.items()))
if __name__=='__main__':
    for n in sys.argv[1:] or dur: assess(n)
