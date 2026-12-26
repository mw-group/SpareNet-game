from choreo import *
def check(fun,l,step=.02):
    old=None
    print('t      Hip xyz     R palm xyz    tip xyz   error mm R L / feet R L    turns')
    for t in np.arange(0,l+.0001,step):
        f=fun(t)
        def rel(f,n):
            p=bones[n][0]
            return f.rot(p).T@f.rot(n)
        turns=sorted([(angle(rel(old,n).T@rel(f,n)),n) for n in f.d if n!='root'],reverse=True) if old else []
        g=f.pos('gripR')
        arr=np.r_[f.pos('hips'),g,g+lens[fun.__name__]*direction(f)]
        e=['%3d'%round(f.errors[n]*1000) for n in ['armR','armL','legR','legL']]
        print('%4.3f'%t,*['%4d'%round(x*100) for x in arr], '  ',*e, ' ',*[n+str(round(v)) for v,n in turns if v>step*1500][:5])
        old=f
lens={'spike':.34,'shears':.5,'minute':1.42}
if __name__=='__main__':
 for a in sys.argv[1:]:
    name,step=a.split(':')
    check(globals()[name],dict(spike=.96,shears=1.2,minute=1.95)[name],float(step))
