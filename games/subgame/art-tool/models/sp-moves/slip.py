import sys
from glb import *
def report(a,clip,log=False):
    name=clip['name']; m,trs=sample(a,clip)
    speed=SPEEDS.get(name,0)
    xyz=deform(a,m)
    floor=xyz[:,:,1].min()
    err=0
    if clip.get('extras',{}).get('loop'):
        err=abs(xyz[0]-xyz[-1]).max()
    xyz[:,:,2]+=np.arange(len(m))[:,None]/30*speed
    worst=0;dist=0
    for s in ('L','R'):
        mask=(a.weights('foot.'+s)+a.weights('toe.'+s)>.97)&(a.pos[:,1]<.065)
        pos=xyz[:,mask]
        contact=pos[:,:,1]<.002
        diff=np.linalg.norm(np.diff(pos[:,:,[0,2]],axis=0),axis=2)*100
        delta=(diff*(contact[1:]&contact[:-1]))
        # max drift over any run of continuous contact
        acc=np.zeros_like(delta[0])
        for i,d in enumerate(delta):
            acc=(acc+d)*(contact[i]&contact[i+1])
            dist=max(dist,acc.max())
        worst=max(worst,delta.max())
        if log and delta.max()>.01:print(s,[(i,round(float(d),2)) for i,d in enumerate(delta.max(1)) if d>.01])
    if log:print('%12s max %.4f total %.4f min %.6f loop %.6f'%(name,worst,dist,floor,err))
    return worst,dist,floor,err
def between_keys(a,clip):
    # Inspect the intervals in each plant. Track the actual vertices of
    # both soles as the player interpolates the parent rotations in glTF.
    m,t=sample(a,clip)
    speed=SPEEDS.get(clip['name'],0)
    mask=np.zeros(len(a.pos),dtype=bool)
    for side in ('L','R'):
        mask|=(a.weights('foot.'+side)+a.weights('toe.'+side)>.97)&(a.pos[:,1]<.065)
    idx=a.idx[mask]
    w=a.w[mask]
    v=np.c_[a.pos[mask],np.ones(mask.sum())]
    def sole(m,u):
        skin=(m@a.inv)[:,:,:3]
        mat=np.einsum('nvkij,vk->nvij',skin[:,idx],w,optimize=True)
        pts=np.einsum('nvij,vj->nvi',mat,v)
        pts[:,:,2]+=(np.arange(len(m))+u)[:,None]/30*speed
        return pts
    start=sole(m,0)
    dist=0.
    planted=(start[:-1,:,1]<.002)&(start[1:,:,1]<.002)
    times=np.arange(1,12)/12
    if np.any(planted):
        for u,k in zip(times,interpolate(a,t,times)):
            delta=(sole(k,u)-start[:-1])[:,:,::2]
            dist=max(dist,np.linalg.norm(delta[planted],axis=1).max()*100)
    return dist

if __name__=='__main__':
    a=File(sys.argv[1])
    for c in a.doc['animations']:report(a,c,True)
