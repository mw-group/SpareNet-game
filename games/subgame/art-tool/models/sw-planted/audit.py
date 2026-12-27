from form import *
def normals(p,f):
    ab=p[f[:,1]]-p[f[:,0]];ac=p[f[:,2]]-p[f[:,0]]
    fn=np.cross(ab,ac)
    area=np.linalg.norm(fn,axis=-1)
    fn=fn/np.maximum(1.e-8,area[:,None])
    vn=np.zeros_like(p)
    for i in range(3):
        u=p[f[:,(i+1)%3]]-p[f[:,i]];v=p[f[:,i-1]]-p[f[:,i]]
        angle=np.arctan2(area,(u*v).sum(1))
        np.add.at(vn,f[:,i],fn*angle[:,None])
    return vn/np.maximum(1.e-8,np.linalg.norm(vn,axis=1)[:,None]),fn
def contacts(m,points=None,verbose=False,limit=.006):
    f=np.array(m.f);p=np.array(m.p) if points is None else points
    vn,fn=normals(p,f)
    t=p[f]
    low=t.min(1);high=t.max(1)
    pairs=[]
    order=np.argsort(low[:,0]);ids=np.arange(len(t))
    for q,i in enumerate(order):
        can=order[q+1:np.searchsorted(low[order,0],high[i,0]+limit)]
        j=can[((high[can,1:]>=low[i,1:]-limit)&(low[can,1:]<=high[i,1:]+limit)).all(1)]
        j=j[~(f[j,:,None]==f[i]).any((1,2))]
        if len(j):pairs.append(np.array([np.full(len(j),i),j]))
    i,j=np.concatenate(pairs,1)
    i,j=np.r_[i,j],np.r_[j,i]
    # edge/triangle intersection
    def dot(u,v):return np.sum(u*v,axis=-1)
    d=fn[j,None];u=t[i]-t[j,:1];v=np.roll(u,-1,axis=1)
    da=dot(d,u);db=dot(d,v);r=da/np.where(abs(da-db)<1e-10,1,da-db)
    point=u+r[:,:,None]*(v-u)
    e=t[j,1:]-t[j,:1];q=np.cross(d,e)
    x=dot(q[:,0:1],point);y=-dot(q[:,1:2],point)
    h=dot(q[:,0:1],e[:,1:2])
    hit=(da*db<0)&(x>=0)&(y>=0)&(x+y<=h)
    # vertex/triangle distance
    x=dot(q[:,0:1],u);y=-dot(q[:,1:2],u)
    near=(abs(da)<limit)&(x>=0)&(y>=0)&(x+y<=h)&(dot(vn[f[i]],d)>.61)
    near&=~hit
    if verbose:
        for which in (hit,near):
            u1,v1=np.where(which)
            for b,l in list(zip(u1,v1))[:55]:print(m.tags[i[b]],m.tags[j[b]],f[i[b]],f[j[b]],np.round((point[b,l]+t[j[b],0]) if which is hit else t[i[b],l],3))
    for key,which in [('cross',hit),('tight',near)]:
        uniq=set(tuple(sorted([b,v])) for b,v in zip(i[which.any(1)],j[which.any(1)]))
        print(key,len(uniq),Counter(tuple(sorted([m.tags[b],m.tags[v]])) for b,v in uniq))
    return hit.sum(),near.sum()
if __name__=='__main__':
    import sys
    m=build();contacts(m,verbose='-v' in sys.argv)
    edges=Counter((i,j) for t in m.f for i,j in zip(t,(*t[1:],t[0])))
    print('winding',[(k,v) for k,v in edges.items() if v>1][:20])
