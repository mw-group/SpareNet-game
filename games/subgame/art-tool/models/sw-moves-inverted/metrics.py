from review import *
def motion(a,n,j):
    ts=a.times[n]/30
    v=[]
    for t in ts:
        p,J=a.skin(n,t*30,True)
        v.append([J['hand'+j],J['fingers'+j],p[a.region=='hand'+j].mean(0),p[a.region=='fingers'+j].mean(0)])
    return ts,np.array(v)
def speed(a,n,j,world=True):
    ts,p=motion(a,n,j)
    if n=='leap' and world:p[:,:,1]-=2.4*np.clip((ts-.62)/.38,0,1)[:,None]
    v=np.linalg.norm(np.diff(p,axis=0),axis=-1)/np.diff(ts)[:,None]
    return ((ts[1:]+ts[:-1])/2)[v.argmax(0)],v.max(0)
def slip(a,n,kind,j,first,last,speed):
    t=np.arange(first,last+.01,.25)
    p=np.array([a.skin(n,i%lengths[n] if n in loops else i) for i in t])
    idx=np.isin(a.region,[s+j for s in kind])
    q=p[:,idx]-p[0,idx]-Y*speed*((t-first)/30)[:,None,None]
    return np.linalg.norm(q,axis=2).max()*1e3
def creep(a):
    return [slip(a,'creeps',kind,k,b,b+duration,.95) for kind,init,duration in [(['hand','fingers'],0,17),(['foot','toes'],21,27)] for k,b in zip(sides,[init,init+24])]
if __name__=='__main__':
    a=Actor(out if not sys.argv[1:] else 'tmp/trial.glb')
    for n in ('drop','leap'):
        for k in sides:
            for world in ([False,True] if n=='leap' else [True]):
                t,v=speed(a,n,k,world);print(n,k,world,'peak',t.round(4),v.round(3))
        t=32.4 if n=='drop' else 30
        p,J=a.skin(n,t,True)
        for k in sides:
            print(k,J['hand'+k].round(3),J['fingers'+k].round(3),p[a.region=='fingers'+k].min(0).round(3))
    print('creep',np.round(creep(a),3))
    for k in sides:print('toe drop',slip(a,'drop',['toes'],k,0,87,0))
    for n in lengths:
        print(n,'max v',max((round(float(np.degrees(2*np.arccos(np.clip((v[1:]*v[:-1]).sum(1),-1,1))).max()),2),k) for (k,r),v in a.tracks[n].items() if r=='rotation'))
