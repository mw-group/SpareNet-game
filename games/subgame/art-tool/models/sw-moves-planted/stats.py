from motion import *
def groups(m):
    return {tag:np.unique(np.array(m.f)[[g.startswith(tag) for g in m.tags]]) for tag in ['earth','band','stone','hair','crown','digitR','digitL','boughR','boughL']}
def skin(m):
    i=np.array([[(list(bones).index(k),v) for k,v in w.items()]+[(0,0)]*(4-len(w)) for w in m.w])
    j=i[:,:,0].astype(int)
    off=np.array(m.p)[:,None,:]-np.array([q[1] for q in bones.values()])[j]
    w=i[:,:,1:]
    def move(f):
        return (((np.array([f.R(k) for k in bones])[j]@off[:,:,:,None])[:,:,:,0]+np.array([f.at(k) for k in bones])[j])*w).sum(1)
    return move
if __name__=='__main__':
    m=build();grp=groups(m);move=skin(m)
    for n,l in T.items():
        frames=[motion(n,t) for t in range(l+1)]
        p=np.array([move(f) for f in frames])
        print(n,'min mm: ',{g:(round(p[:,ii,2].min()*1000),int(np.argmin(p[:,ii,2].min(1))))for g,ii in grp.items()})
        if n.startswith('mows') or n=='beats':
            k='L' if n.endswith('2') else 'R'
            q=p[:,grp['digit'+k]]
            print(n,'rad',np.linalg.norm(q[:,:,:2],axis=2).max(),q[:,:,2].max(),q[np.unravel_index(q[:,:,2].argmax(),q[:,:,2].shape)[0],:,2].min())
        if n in ['settles','die','beats']:
            for t in range(0,l+1,5):
                print(t,'z min',*[round(p[t,ii,2].min(),3) for ii in grp.values()])
