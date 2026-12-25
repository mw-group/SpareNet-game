"""Secondary action in the plane of each cloth attachment.
Screen the inertial swing against the animated skin and soften the envelopes."""
from motion import *
def tshift(t,name):
    m=lengths[name]
    if name in ('caught','climb'):return t%m
    return min(max(0,t),m)
def samples(name):
    m=lengths[name]
    regular=np.arange(0,m,.5)
    fast={'toss':(5,15),'clang':(0,10),'dragged':(0,19),'climb-off':(0,18),'take':(8,25),'push':(36,50),'wake':(34,70)}.get(name)
    if fast:regular=np.r_[regular,np.arange(*fast,.25)]
    if name in ('caught','climb'):regular=np.r_[regular,.1,m-.1]
    return np.unique(np.round(np.r_[regular,m],6))
def drape(name,ts,body):
    # sample cached free poses on the same time scale for both the delay and the motion
    lookup={}
    tags=np.array(list(bones))[body['W'].argmax(1)]
    lower=np.array([k.startswith(('hips','leg','shin','foot','toe')) for k in tags])
    trunk=np.array([k.startswith(('chest','spine','hips','leg','shin','neck')) for k in tags])
    def get(t):
        t=round(tshift(t,name),6)
        if t not in lookup:
            lookup[t]=pose(name,t)
            pronation(name,t,lookup[t])
        return lookup[t]
    fs=[get(t) for t in ts]
    for f in fs:
        for j in cloth:f.attached(j)
    # During the side roll, transfer support from shoulder to knee to fist.
    # Finish the vertical hip track on the actual skinned contact envelope.
    if name=='wake':
        for t,f in zip(ts,fs):
            w=ease(t,38,40)*ease(t,48.5,47.5)
            if w:f.shift(-Z*w*points(body,f)[:,2].min())
    clouds=[points(body,f) for f in fs]
    m=lengths[name]
    loop=name in ('climb','caught')
    diff=ts[:,None]-ts[None,:]
    if loop:diff=(diff+m/2)%m-m/2
    def soften(values,r):
        w=np.exp(-.5*(diff/r)**2)
        dt=np.gradient(ts)
        dt[0]*=.5;dt[-1]*=.5
        w*=dt
        return w@values/w.sum(1)
    for j in cloth:
        pa,head,tail=bones[j]
        axis='chest' if j.startswith('cape') else 'hips'
        L=norm(tail-head)
        sign=1 if j=='skirtF' else -1
        base=degrees(atan2(head[1]-tail[1],head[2]-tail[2]))
        delay={'cape1':2.15,'cape2':3.9,'skirtF':2.45,'skirtB':2.8}[j]
        vals=[];safe=[];cross=[]
        for t,f,P in zip(ts,fs,clouds):
            c=f.rot(axis)
            f.attached(j)
            start=f.pos(j)
            rel=(P[lower if j.startswith('skirt') else trunk]-start)@c
            x,y,z=rel.T
            # Lower bound from the back, pelvis and thighs. The cape hem is free to swing inward.
            mask=(abs(x)<(.055 if j=='cape1' else .046)) & (y*y+z*z< (L+.018)**2) & (z<-.025)
            if j=='skirtF':
                mask|=(abs(x)<.04)&(z<.056)&(y>.059)&(y*y+z*z<L**2)
            low=np.max(np.degrees(np.arctan2(sign*y[mask]+.007,-z[mask])),initial=-85)
            low=max(low+2,{'cape1':5,'skirtB':6,'skirtF':6,'cape2':-48}[j])
            if j=='skirtF':
                # Allow enough volume across the two thighs, even when they spread laterally.
                q=np.array([c.T@(f.pos('shin'+k)-start) for k in sides])
                roundk=max(degrees(atan2(b+.044,-d)) for a,b,d in q)
                low=max(low,min(85,roundk*.72))
            safe.append(low)
            d=get(t-delay)
            lag=d.pos(axis)-f.pos(axis)+game(name,t-delay)-game(name,t)
            if loop:lag=d.pos(axis)-f.pos(axis)
            # Rotate gravity into the moving frame. Decouple the cloth from the torso on the ground.
            up=c.T@Z
            flat=ease(up[2],.13,.84)
            trail=c.T@lag
            slant=flat*degrees(atan2(-sign*up[1],max(.31,up[2])))
            flare=sign*np.clip(trail[1]*94,-43,43)*flat
            if j=='cape1': slant*=.65;flare*=.83
            if j=='cape2':slant=slant*.9+6
            drive=slant+flare+({'cape1':11,'cape2':4,'skirtB':14,'skirtF':17}[j])
            if j!='cape2':drive=max(drive,8+.42*abs(flare)+.1*abs(slant))
            vals.append(drive)
            cross.append(np.clip(trail[0]*58-13*up[0],-14,14)*flat)
        safe=np.array(safe)
        delay_drive=np.interp([tshift(t-delay,name) for t in ts],ts,safe)
        # Smoothed nonpenetration envelope with a small amount of delayed give.
        wanted=np.maximum(soften(vals,1.3),safe+1.6+.32*np.maximum(0,delay_drive-safe))
        swell=soften(np.maximum(wanted,soften(wanted,1.16)),.92)
        lateral=soften(cross,1.4)
        for t,f,val,side in zip(ts,fs,swell,lateral):
            val=np.clip(val,-55,125)
            r=f.rot(axis)@pitch(-sign*val)@lean(-side)@pitch(-base)
            f.attached(j,r)
    return fs

# Distribute pronation into the lower arm, about the ulna axis only.
# This leaves the IK solution and the world-space sword and grip unchanged.
def pronation(name,t,f):
    keys={
        'toss':[(0,0),(2,36),(5,48),(7,37),(9,49),(12,72),(15,63),(19,18),(21.6,0)],
        'climb':[(0,15),(3,17),(5,49),(7.8,88),(10,90),(14,61),(18,36),(23,21),(27,15)],
        'climb-off':[(0,15),(2,30),(4,59),(6,87),(8.4,89),(11,75),(14,53),(16,39),(21,6),(24,0)],
        'clang':[(0,93),(1.75,83),(4,49),(6,30),(9,38),(12,39),(16,0),(17.4,0)],
        'caught':[(0,15),(5,21),(10,25),(15,18),(21,12),(28,20),(33,16),(36,15)],
        'dragged':[(0,0),(3,0),(4.5,23),(6.7,73),(9,56),(13,47),(16,52),(20,28),(23,0),(24,0)],
        'take':[(0,0),(3,18),(6,34),(9,49),(12,69),(16,73),(19,52),(23,22),(27,0)],
        'push':[(0,0),(3,16),(7,9),(11,0),(18,10),(25,0),(46,0),(50,9),(54,0)],
        'sit-down':[(0,0),(6,0),(10,-34),(14,-26),(18,-8),(22,-13),(26,-19),(32,-14),(42,-15)],
        'wake':[(0,106),(12,92),(19,83),(26,90),(35,99),(38,94),(40,52),(42,18),(44,3),(47,11),(49,31),(52,36),(55,19),(62,27),(68,13),(73,0),(78,0)]
    }
    twist=curve(t,keys[name],lengths[name] if name in ('climb','caught') else 0)[0]
    n='foreR'
    basis=rest[n][1]
    f.d[n]=(f.pos(n),f.rot(n)@basis@pitch(-twist)@basis.T)
