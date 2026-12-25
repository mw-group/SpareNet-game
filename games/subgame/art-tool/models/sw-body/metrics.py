from scan import *
def metrics(n,fs,ts,o):
    p=np.array([points(o[0],f) for f in fs])
    sw=np.array([points(o[1],f) for f in fs])
    both=[]
    maxslip=0
    for k in sides:
        part=p[:,(o[0]['P'][:,2]<.06)&(o[0]['P'][:,0]*sides[k]>0)]
        vel=np.diff(part,axis=0)
        if n=='run':vel[:,:,1]+=np.diff(ts)[:,None]/6
        low=part[:,:,2]<.009
        speed=np.linalg.norm(vel[:,:,:2],axis=2)
        slips=np.where(low[:-1]&low[1:],speed,0).max(1)
        maxslip=max(maxslip,slips.max()*1000)
        if slips.max()>.014: print(n,k,'slip',[(float(ts[i+1]),round(float(d)*1000)) for i,d in enumerate(slips) if d>.012])
        both.append(low.any(1))
    balance=[]
    for i in np.flatnonzero(both[0]&both[1]):
        feet=p[i,(o[0]['P'][:,2]<.06)&(p[i,:,2]<.009)]
        balance.append((support(feet,com(fs[i])),ts[i]))
    worst=max(balance,default=(-1,0))
    if worst[0]>0:print('balance',n,[(round(float(d)*1000),float(t)) for d,t in balance if d>0])
    return maxslip,min(p[:,:,2].min(),sw[:,:,2].min())*1000,len(balance),worst[0]*1000
if __name__=='__main__':
    o=load()
    for n in lengths:
        ts=frames(n)
        if n=='roll':ts=np.arange(0,21.01,.5)
        if n=='run':ts=np.arange(0,19.21,.2)
        print(n,metrics(n,[evaluate(o,n,t) for t in ts],ts,o))
