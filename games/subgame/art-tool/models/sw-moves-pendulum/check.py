from dance import *
def turn(f,g):
    return max((angle((f.rot(p).T@f.rot(n)).T@g.rot(p).T@g.rot(n)),n) for n,(p,*_) in bones.items() if p)
def diag(n):
    ts=np.arange(0,clips[n]+.0001,1/120)
    fs=[controls(n,t) for t in ts]
    print(n)
    for k in ['legR','legL','armR','armL']:
        v1=[round(f.errors[k]*1000,1) for f in fs]
        print(k,max(v1),[(round(float(t),3),round(float(d),1)) for t,d in zip(ts[::4],v1[::4]) if d>2][:20])
    turns=[(*turn(a,b),round(float(t),3)) for t,a,b in zip(ts[4:],fs,fs[4:])]
    print('turns',max(turns),[k for k in turns[::4] if k[0]>40])
    print(' disc x   y    z   angle    R   | fist x y z    |knee R')
    for t in sorted(set(np.round(np.arange(0,clips[n]+.001,.1),3).tolist()+[.54,.75,.98])):
        f=controls(n,t)
        p=disc(f)
        print('%5.2f'%t,' '.join('%5.2f'%q for q in p),' %4d %.2f |'% (round(degrees(atan2(p[0],p[1]))),norm(p[:2])), ' '.join('%5.2f'%q for q in f.pos('gripR')), '  %.3f'%f.pos('shinR')[2])
if __name__=='__main__':
    for n in sys.argv[1:] or clips:diag(n)
