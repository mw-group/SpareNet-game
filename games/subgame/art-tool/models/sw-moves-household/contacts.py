from ledger import *
def contact(p,act,plants,detail=False):
    ts=p.act[act][0]
    ts2=(ts[:-1,None]+(ts[1:]-ts[:-1])[:,None]*np.arange(4)*.25).ravel()
    ts2=np.append(ts2,ts[-1])
    m,h=p.evaluate(act,ts2)
    tr=travel(act,ts2)
    worst=0;sub=0
    for n in feetlist:
        if n[3:] in cuts(act):continue
        ob=n if n[3]!='B' else 'legsB'
        x,_,_,w,j=p.ob[ob]
        mask=(x[:,2]<.001)&(j[:,0]==p.id[n+'c'])
        pts=x[mask]@m[:,p.id[n+'c'],:3,:3].transpose(0,2,1)+m[:,p.id[n+'c'],None,:3,3]
        pts[:,:,1]-=np.broadcast_to(tr,ts2.shape)[:,None]
        footset=np.array([n in i for i in plants[act]])
        if act=='collapse':footset[ts>61]=False
        a=np.where(np.diff(np.r_[0,footset.astype(int)])==1)[0];b=np.where(np.diff(np.r_[footset.astype(int),0])==-1)[0]
        for l,r in zip(a,b):
            if r<=l:continue
            q=pts[4*l:4*r+1]
            slip=lambda a:np.linalg.norm(np.ptp(a,axis=0),axis=1).max()
            ww=slip(q[::4]);ss=slip(q)
            worst=max(ww,worst);sub=max(ss,sub)
            if detail and ss>.019:print(act,n,ts[l],ts[r],round(ww*1e3,1),round(ss*1e3,1))
    return worst,sub
if __name__=='__main__':
    p=Player();plants=json.load(open('tmp/plants.json'))
    for act in p.act:print(act,*[round(1000*i,3) for i in contact(p,act,plants,True)])
