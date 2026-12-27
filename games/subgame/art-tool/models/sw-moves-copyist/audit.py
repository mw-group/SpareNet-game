"""Read the saved GLB, test all exported keys and intervening playback, and
report in metres in the same coordinates as the game-stage controls."""
from playback import *
def holds(n,k):
    R=k=='R';d=dur[n]
    if n=='hurries':
        return [(x,x+.213) for x in ([0,.42] if R else [.21,.63])]
    if n=='line':return [(0,.50),(.899,1.408),(1.68,d)] if R else [(0,.16),(.48,.85),(1.006,d)]
    if n in ('stroke','stroke2'):
        b=0 if n=='stroke' else .10
        return [(0,.358-b),(.628-b,1.091-b),(1.371-b,d)] if R==(n=='stroke') else [(0,.608-b),(.848-b,1.25-b),(1.465-b,d)]
    if n=='looks-up':return [(0,.474),(.803,d)] if R else [(0,.683),(1.081,d)]
    if n=='dries':return [(0,.012),(.181,2.536),(2.853,d)] if R else [(0,.181),(.50,2.506),(2.865,d)]
    if n=='open':return [(0,.743),(1.21,d)] if R else [(0,.19),(.743,d)]
    if n=='rise':return [(0,.358),(.70,d)] if R else [(0,.069),(.358,d)]
    if n=='die':return [(0,.51),(.878,d)] if R else [(0,.097),(.51,d)]
    return [(0,d)]
def validate(file,n,hz=120):
    d=dur[n]
    ts=np.round(np.unique(np.r_[file.ts[n],np.arange(0,d,1/hz),d,*[i for k in sides for ab in holds(n,k) for i in ab if i<=d]]),7)
    ts=np.unique(ts)
    times=[];mats=[];heights=[];errs=defaultdict(list)
    contacts={k:[] for k in sides};angles=defaultdict(list)
    rows=[]
    for t in ts:
        P=file.palette(n,t)
        p=vertices(mesh,P);q=vertices(sh,P)
        if n not in ['dries','full','looks-up']:assert np.ptp(q,axis=0).max()<.0001
        author=pose(n,min(t,d))
        for k in sides:
            ids=region('sole'+k)
            contacts[k].append(p[ids]+Y*travel(n,t))
            for u,w,f in [('leg','shin','foot'),('arm','fore','pen')]:
                x,y,z=(world(P,b+k) for b in [u,w,f])
                a=degrees(acos(np.clip(unit(x-y)@unit(z-y),-1,1)))
                angles[u].append(a)
                direction=unit(z-x)
                pole=author.ctrl[k+'f'][5:8] if u=='leg' else author.ctrl[k][0][3:6]
                perp=lambda vec:vec-direction*(direction@vec)
                sign=unit(perp(y-x))@unit(perp(pole))
                if sign<0:errs['reversed '+u+k].append((t,sign))
                angles[u+' sign'].append(sign)
        for key,count in Counter(key for key,a,b in crossing(p)).items():errs[key].append((t,count))
        floor=min(p[:,2].min(),q[:,2].min() if np.ptp(q,axis=0).max()>.001 else 999.)
        heights.append(floor);mats.append(P)
        if floor<-.014:errs['floor '+tags[p[mesh.faces][:,:,2].min(1).argmin()]].append((t,round(float(floor),4)))
    slip=0
    for k,arr in contacts.items():
        for a,b in holds(n,k):
            vtx=np.array(arr)[(ts>=a)&(ts<=b)]
            mm0=np.max(np.linalg.norm(vtx-vtx[0],axis=2))*1000
            if mm0>15:print(' SLIP',k,a,b,mm0,flush=True)
            slip=max(slip,mm0)
    print(n,len(ts),'min %.2f mm  slip %.3f mm'%(1000*min(heights),slip),[(key,round(float(min(values)),2),round(float(max(values)),2)) for key,values in angles.items()],flush=True)
    if errs:
        for k,values in errs.items():print(' ',k,'%.5f-%.5f'%(values[0][0],values[-1][0]),'count',len(values),'worst',max(values,key=lambda x:x[1]),flush=True)
    info={}
    if n in hits:
        k='L' if n=='stroke2' else 'R'
        for game in (0,1):
            u=np.arange(0,d-.0001,1/600)
            arr=np.array([nib(file.palette(n,t),k)+game*Y*travel(n,t) for t in u])
            speed=np.linalg.norm(arr[1:]-arr[:-1],axis=1)*600
            i=np.argmax(speed);tm=u[i]+1/1200
            print(' ',game,'peak %.4f %.2f'%(tm,speed[i]),arr[i].round(3))
            info['peak'+str(game)]=(tm,speed[i])
    return len(ts),slip,min(heights)*1000,angles,errs,info
def cuts(file):
    for n,d in dur.items():
        start=file.matrices(n,0);end=file.matrices(n,d*30)
        m=([i for i,b in enumerate(file.names) if b!='sheet'])
        st=file.source.matrices('stands',0)[m]
        if n=='hurries':
            err=np.max(abs(start-end))
            left=(end-file.matrices(n,(d-.0002)*30))/.0002
            right=(file.matrices(n,.0002*30)-start)/.0002
            print('loop',err,np.max(abs(left-right)))
            continue
        s={'killed':('open',2.2),'rise':('killed',1.6),'stroke2':('stroke',.85)}.get(n)
        target=file.matrices(s[0],s[1]*30)[m] if s else file.source.matrices('writes',0)[m] if n=='looks-up' else st
        if n not in ['die','open','killed']:assert np.max(abs(st-end[m]))<1e-5
        print(n,'cut',np.max(abs(target-start[m])))
        assert np.max(abs(target-start[m]))<1.e-5
if __name__=='__main__':
    f=Player()
    cuts(f)
    for n in sys.argv[1:] or dur:validate(f,n)
