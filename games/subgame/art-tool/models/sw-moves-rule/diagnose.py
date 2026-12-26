from motions import *
def diag(n,detail=False):
    fs=[]
    for t in times(n):
        f=pose(n,t)
        fs.append(f)
    ts=times(n)
    def mm(x):return int(round(x*1000))
    print(n)
    for k in ['legR','legL','armR','armL']:
        a=np.array([f.errors[k] for f in fs])
        print(k,'max',mm(a.max()),'at',round(ts[a.argmax()],3),'plant',max([mm(b) for f,b in zip(fs,a) if k.startswith('leg') and f.plant[k[-1]]]+[0]),[(round(float(t),2),mm(b)) for t,b in zip(ts,a) if b>.02 and abs(t*30-round(t*30))<.02])
    for k in ['armR','handR','armL','legR','legL','footR','footL']:
        p=bones[k][0]
        def angular(f):return f.rot(p).T@f.rot(k)
        ch=sorted([(angle(angular(f).T@angular(pose(n,min(t+1/30,info[n][0])))),round(float(t),3)) for f,t in zip(fs,ts)],reverse=True)
        if ch[0][0]>44:print(k,'turn',[(round(a,1),b) for a,b in ch[:3]])
    for t in (0,info[n][-1]):
        f=pose(n,t)
        print(t,'hips, shinR, fist, tip',*(f.pos(k).round(3) for k in ('hips','shinR','gripR')),point(f).round(3),'bends',list(map(round,f.angles.values())))
    if detail:
        for t,f in zip(ts,fs):
            if abs(t*30-round(t*30))>.01:continue
            print('%.3f'%t,*(f.pos(k)[1:].round(3) for k in ('armR','foreR','gripR')),point(f).round(3),list(map(round,f.angles.values())))
if __name__=='__main__':
    for n in sys.argv[1:] or info:diag(n,len(sys.argv)>1)
