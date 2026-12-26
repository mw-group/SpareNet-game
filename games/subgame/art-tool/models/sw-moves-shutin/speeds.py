from actions import *
def marker(n,k,f,t):
    if n=='gulp':
        b='hand'+k
        pos=armrest(k)[2]+armrest(k)[3]*.21
    elif n=='slam':
        b='doorR';pos=P+v(.068,-.236,1.971)
    elif n=='whirl':
        b='door'+k;pos=P+v(.007*S[k],-.28,1.971)
    else:
        b='case';pos=P+v(0,-.282,2.10)
    return f.x(b,pos)-game(n,t)*Y
def test(fn):
    for n,(a,b) in HITS.items():
        t=np.arange(0,DUR[n]+.01,.2)
        poses=[fn(n,r) for r in t]
        for k in ('LR' if n in ['gulp','whirl'] else 'R'):
            points=np.array([marker(n,k,f,r) for f,r in zip(poses,t)])
            speed=np.linalg.norm(np.diff(points,axis=0),axis=1)*150
            idx=speed.argmax()
            fwd=points[:,1]+np.array([game(n,i) for i in t])
            print(n,k,'max',round(t[idx]+.1,2),round(speed[idx],2),'reach',round(fwd.min(),3),'at',round(t[fwd.argmin()],1),points[fwd.argmin()].round(3))
if __name__=='__main__':test(act)
