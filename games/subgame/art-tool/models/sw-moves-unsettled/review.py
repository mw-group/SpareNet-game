from diagnose import *
def inspect(name):
    fn,d=actions[name];times=np.r_[np.arange(0,d),d]
    poses=[fn(t) for t in times]
    ps=np.array([p.skin(M) for p in poses])
    delta=np.linalg.norm(np.diff(ps,axis=0),axis=-1)
    i,j=np.unravel_index(delta.argmax(),delta.shape)
    print(name,'min z',ps[:,:,2].min().round(4),'max speed',dan[j],(delta[i,j]*30).round(2),i,flush=True)
    issues=defaultdict(list)
    for j,p in enumerate(ps):
        if p[:,2].min()<-.009:issues['floor '+dan[p[:,2].argmin()]].append(j)
        for tag in contacts(p).split():issues[tag.split('/')[0]].append(j)
    for k,l in issues.items():print(k,l if len(l)<16 else [min(l),max(l),'x',len(l)])
    if 'film' in sys.argv:
        page({'%s %d'%(name,j):p for j,p in enumerate([fn(t) for t in np.linspace(0,d,12)])},name,[(0,2),(90,0),(-8,29)],w=232,h=172,cols=2)
    return poses
if __name__=='__main__':
 for n in [i for i in sys.argv if i in actions] or actions:inspect(n)
