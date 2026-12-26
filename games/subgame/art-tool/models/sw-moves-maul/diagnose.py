from study import *
def poses(n,t):return getattr(motion,n.replace('-','_'))(t)
def debug(n,dt=1/60):
    ts=np.arange(0,durations[n]+.0001,dt)
    fs=[poses(n,t) for t in ts]
    m=body.geo[0];labels=np.array(body.names)[m['W'].argmax(1)]
    rows={}
    def report(k,t,d):
        rows.setdefault(k,[]).append((t,d))
    for t,f in zip(ts,fs):
        p=skin(m,body.names,f)
        dif=p-f.pos('gripR');b=dif@direction(f)
        sep=np.linalg.norm(dif-np.clip(b,-.25,1.06)[:,None]*direction(f),axis=1)
        for k in set(labels[sep<.045]):
            if k in ['fingersR','handR']:continue
            s=min(sep[labels==k]); 
            if s<.028:report(k,t,s)
        if min(p[:,2])<-.008:report('floor'+labels[p[:,2].argmin()],t,min(p[:,2]))
        if max(e for k,e in f.errors.items() if 'leg' in k)>.001:report('legIK',t,max(e for k,e in f.errors.items() if 'leg' in k))
        wrist=degrees(acos(np.clip(unit(f.pos('handR')-f.pos('foreR'))@unit(f.pos('gripR')-f.pos('handR')),-1,1)))
        if wrist>92:report('wrist',t,wrist)
    print(n)
    for k,d in rows.items():
        runs=np.split(np.array(d),np.where(np.diff(np.array(d)[:,0])>dt*1.1)[0]+1)
        print(' ',k,' '.join('%.3f-%.3f:%.3f'%(r[0,0],r[-1,0],(max if k in ('legIK','wrist')else min)(r[:,1])) for r in runs))
    print(' turns',[(round(float(t),3),k,round(e))for t,f,g in zip(ts,fs,fs[2:]) for k,e in turns(f,g).items() if e>54])
if __name__=='__main__':
    for n in sys.argv[1:] or durations:debug(n)
