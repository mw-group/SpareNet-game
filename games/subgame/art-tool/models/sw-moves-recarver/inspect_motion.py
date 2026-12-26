from tweak import *
def stat(c,detail=False):
    c.ready()
    fs=[c.pose(t) for t in np.arange(0,c.N+.01,.5)]
    ts=np.arange(len(fs))*.5
    print(c.name)
    for k in ['armR','armL','legR','legL']:
        x=np.array([f.res.get(k,0) for f in fs])
        idx=np.where(x>.018)[0]
        if len(idx):print(k,'clamp',round(x.max(),3),ts[x.argmax()],'frames',ts[idx][::max(1,len(idx)//14)])
    edge=np.array([f.edge() for f in fs])
    speed=np.linalg.norm(np.diff(edge,axis=0),axis=1)*60
    ix=np.argmax(speed)
    print('max speed',round(speed[ix],2),ts[ix]+.25,edge[ix].round(3), 'reach',np.round(edge.max(0),3))
    if detail:
        for i,f in enumerate(fs):
            if i%2:continue
            print(i//2,*[f.pos[n].round(2) for n in ('gripR','gripL','head')],f.edge().round(2),round(speed[i] if i<len(speed) else 0,1))
    p=np.array([[m.pose(f)[:,2].min() for m in ms] for f in fs])
    p+=np.array([ground(c,t) for t in ts])[:,None]
    for j in range(len(ms)):
        if j==(3 if c.cut else 4):continue
        l=p[:,j];idx=np.where(l<-.01)[0]
        if len(idx):print(ms[j].name,round(l.min(),3),ts[l.argmin()],'below at',ts[idx][::max(1,len(idx)//14)])
    for n,(par,_,_) in bones.items():
        if not par:continue
        rots=np.stack([f.rot[par].T@f.rot[n] for f in fs])
        ang=np.degrees(np.arccos(np.clip((np.einsum('ijk,ijk->i',rots[:-1],rots[1:])-1)/2,-1,1)))
        j=ang.argmax()
        if ang[j]>38:print(n,round(ang[j],1),ts[j],end=' | ')
    print()
if __name__=='__main__':
    for c in clips.values():
        if len(sys.argv)<2 or c.name in sys.argv:stat(c,'detail' in sys.argv)
