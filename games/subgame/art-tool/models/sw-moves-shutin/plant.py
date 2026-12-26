from actions import *
def contacts():
    for k,s in S.items():
        yield 'notice',k,17,27,'sole'
        yield 'gulp',k,0,31.5 if s>0 else 26.5,'sole'
        yield 'gulp',k,36.5 if s>0 else 31.5,78,'sole'
        yield 'gulp-hold',k,0,33,'sole'
        yield 'slam',k,0,45,'sole'
        yield 'tip',k,0,33.5,'heel'
        yield 'tip',k,87,93,'sole'
        yield 'fall',k,0,15,'toe'
        yield 'fall',k,114,120,'sole'
        yield 'whirl',k,0,20.4,'sole'
        yield 'whirl',k,31.25,57,'sole'
        yield 'hurt',k,0,15,'sole'
        yield 'open',k,0,7+.65*s,'sole'
        yield 'open',k,22,66,'sole'
        yield 'killed',k,0,48,'sole'
        yield 'rise',k,0,4+.5*s,'sole'
        yield 'rise',k,20+s,33,'sole'
        yield 'die',k,0,54,'sole'
def drift(fn,verbose=False):
    results={n:0. for n in DUR}
    m=meshes[0]
    for n,k,a,b,kind in contacts():
        j='foot'+k
        sole=m.V[(m.main==names.index(j))&(m.V[:,2]<.0001)]
        if kind!='sole':
            i=(sole@shoe(k)[1]).argmax() if kind=='heel' else (sole@shoe(k)[1]).argmin()
            sole=sole[i:i+1]
        def evaluate(t):
            p,R=fn(n,t).d[j]
            return (sole-legrest(k)[2])@R.T+p-Y*game(n,t)
        p=evaluate(a)
        err,t=max((np.linalg.norm(evaluate(t)-p,axis=1).max()*1000,t) for t in [*np.arange(a,b,.25),b])
        results[n]=max(err,results[n])
        if verbose and err>1:print(n,k,a,b,kind,round(err,3),t)
    return results
if __name__=='__main__':
    from readback import File
    print(drift(File(),True))
