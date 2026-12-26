from inspect_pose import *
from prop import V
from collections import defaultdict
m=walk.meshes[0]
labels=np.array(list(bones))[m[1].argmax(1)]
def intrusions(f,P):
    g,R=mount(f);x,y,z=((P-g)@R).T
    mask=(x*x+z*z<.027**2)&(y>-.16)&(y<.6)
    hit=(abs(x)<.036)&(y>.43)&(y<.74)&(z>-.14)&(z<.18)
    return set(labels[mask])-{'foreR','foreL','fingersL','fingersR','handR','handL'},set(labels[hit])
def diagnose(n,dt=1/60):
    hits=defaultdict(list)
    F=[];ts=[];prop=[];err=[];bodyfloor=[];turn=[];edgepos=[];joints=[]
    for t in np.arange(0,duration[n]+.0001,dt):
        f=record(n,t)
        P=points(m,f)
        h,b=intrusions(f,P)
        for k in h:hits[str(k)].append(t)
        for k in b:hits['blade/'+str(k)].append(t)
        if F:
            d,bone=maxrot(f,F[-1])
            if d>35:turn.append((round(t,3),bone,round(d)))
        F.append(f);ts.append(t)
        prop.append(axe(f)[0]);edgepos.append(edge(f))
        bodyfloor.append(P[:,2].min())
        err.append([f.errors.get('leg'+k,0) if f.plant.get(k) else 0 for k in sides])
        joints.append([f.angles.get('arm'+k,0) for k in sides])
    prop=np.array(prop);ts=np.array(ts);err=np.array(err)
    a=prop[:,:,2].min(1)
    reach=prop[:,:,1].max(1);speed=np.linalg.norm(np.diff(edgepos,axis=0),axis=1)/dt
    print(n,'Floor mm %d body %d / %.3f. IK foot err %d %.3f / peak %.2f at %.3f speed %.1f at %.3f'%(
        round(a.min()*1000),round(min(bodyfloor)*1000),ts[np.argmin(bodyfloor)],round(err.max()*1000),ts[err.max(1).argmax()],reach.max(),ts[reach.argmax()],speed.max(),ts[speed.argmax()]+dt/2))
    if hits:print(' hits', ', '.join('%s %.3f-%.3f (%d)'%(k,min(v),max(v),len(v)) for k,v in hits.items()))
    if turn: print(' turn',' '.join('%s:%d/%.3f'%(b,d,t) for t,b,d in turn))
    if n in ('jog','toss','run','walk','ready','idle','guard'):print(' arms',np.int32(np.min(joints,0)),np.int32(np.max(joints,0)))
if __name__=='__main__':
    for n in sys.argv[1:] or duration:diagnose(n,1/60 if duration[n]<2 else 1/30)
