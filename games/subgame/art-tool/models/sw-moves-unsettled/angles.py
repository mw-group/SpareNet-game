from diagnose import *
def bend(f,k,j):return np.degrees(np.arccos(np.clip(unit(f.r[k]@seg(k))@unit(f.r[j]@seg(j)),-1,1)))
def inspect(name):
    fn,D=actions[name]
    ts=np.arange(0,D+.11,.5)
    poses=[fn(t) for t in ts]
    for pair in [('leg','shin'),('arm','fore'),('fore','hand'),('shin','foot')]:
        a,b=pair
        ang=np.array([[bend(p,a+k,b+k) for k in side] for p in poses])
        i,j=np.unravel_index(ang.argmax(),ang.shape)
        print(name,a,'min, max',round(ang.min(),1),round(ang.max(),1),'at',ts[i],list(side)[j],end=' ')
        if a=='leg':
            val=np.array([[(p.r['leg'+k]@-Y)@unit(p.r['shin'+k]@seg('shin'+k)) for k in side] for p in poses]);print(val.max().round(3),ts[val.argmax()//2])
        else: print()
    for t,p in zip(ts[1::2],poses[1::2]):
        P=p.skin(M)
        if (c:=contacts(P)) or P[:,2].min()<-.012:print(t,c,P[:,2].min())
if __name__=='__main__':
    for n in sys.argv[1:] or actions:inspect(n)
