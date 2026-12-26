from controls import *
def track(P,t,speed,eps=.002,info=False):
    pts=P+t[:,None,None]*speed[None,None,:]/30
    peak=0
    for i in range(P.shape[1]):
        z=pts[:,i,2]
        contact=z<=eps
        for a,b in np.where(np.diff(np.r_[False,contact,False]))[0].reshape(-1,2):
            if b-a<2: continue
            xy=pts[a:b,i,:2]
            ex=np.ptp(xy,axis=0)
            if norm(ex)>peak:peak=norm(ex);mark=(i,t[a],t[b-1],xy[0].round(3),xy[-1].round(3))
    if info and peak:print(mark)
    return round(float(peak)*1000,3)
if __name__=='__main__':
 g=File(out_path)
 for n,(ts,d) in g.clips.items():
    m=g.meshes[0]
    t=np.unique(np.r_[ts,np.arange(0,ts[-1],.25)])
    ps=np.array([g.points(g.pose(n,r))[0][m['P'][:,2]<.012] for r in t])
    t2=np.r_[t[:-1],t+ts[-1]]
    p2=np.concatenate((ps[:-1],ps))
    print(n,round(float(ps[:,:,2].min())*1000,2),[track(p2,t2,speeds.get(n[5:],O),e,e==.002) for e in (.0005,.001,.002,.003,.004,.006)],flush=True)
