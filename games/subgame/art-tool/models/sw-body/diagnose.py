from moves import *
def diagnose(name,F,times):
    print(name)
    for i,(t,f) in enumerate(zip(times,F)):
        err={k:round(float(d)*1000) for k,d in f.errors.items() if d>.003}
        if i:
            def local(f,n):
                p=bones[n][0]
                return f.rot(p).T@f.rot(n)
            dif={k:round(angle(local(f,k).T@local(F[i-1],k))) for k in bones if k!='root'}
            high={k:d for k,d in dif.items() if d>45}
        else:high={}
        if high or err or f.tip()[2]<.04:
            print(t,'error',err,'turn',high,'tip',round(f.tip()[2],2))
if __name__=='__main__':
    for name,n in lengths.items():
        if name not in globals():continue
        ts=np.r_[np.arange(n),n]
        diagnose(name,[globals()[name](t) for t in ts],ts)
