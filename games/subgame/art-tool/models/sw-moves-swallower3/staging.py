"""Repose two brief anticipation beats. No re-export of bind or geometry."""
from playback import *
import copy
def C(t,*keys):
    # Cubic segments, with independent outgoing and incoming speeds.
    for a,b in zip(keys,keys[1:]):
        if t<a[0]:return a[1]
        if t<=b[0]:
            d=b[0]-a[0];u=(t-a[0])/d
            start=(a[2] if len(a)==3 else a[3] if len(a)>3 else 0)
            end=(b[2] if len(b)>2 else 0)
            return lerp(a[1],b[1],u*u*(3-2*u))+u*(1-u)*d*(start*(1-u)-end*u)
    return keys[-1][1]
def local(p,n):return p.r[bones[n][0]].T@p.r[n]
def refresh(p,q):
    for n in list(bones)[2:]:
        p.follow(n,p.r[n],q.scale[n]/q.scale[bones[n][0]])
def gulp(a,t):
    q=a.pose(t)
    p=copy.deepcopy(q)
    # Rise first. Roll the whole foot over the extreme end of the sole.
    up=C(t,(27.6,0),(29.6,.55,.39),(31.55,1),(31.8,.99,-.06),(35.5,0))
    bow=C(t,(28.45,0),(31.6,1),(33,.95,-.08),(37.6,0))
    p.pos['hips']+=v(0,-.088*up,.184*up)
    p.r['hips']=pitch(4*up)@q.r['hips']
    p.r['spine']=pitch(23*bow)@q.r['spine']
    p.r['chest']=pitch(34*bow)@q.r['chest']
    look=C(t,(29,0),(30.55,32,36),(31.8,62),(32.4,61,-3),(35,53,-6),(38,24,-9),(40,0,-1))
    p.r['neck']=pitch(look*.575)@q.r['neck']
    p.r['head']=pitch(look)@q.r['head']
    mouth=C(t,(29.4,0),(31.45,9),(33,4,-3),(35,0))
    p.r['jaw']=p.r['head']@local(q,'jaw')@pitch(mouth)
    lag=C(t,(29,0),(31.8,7),(34.5,6),(37,0))
    p.r['apron']=p.r['chest']@local(q,'apron')@pitch(lag)
    refresh(p,q)
    for i in range(3):
        n='belly'+str(i+1)
        w=C(t,(28.55+i*.68,0),(31.8,1),(32.7+i*.22,.94,-.12),(36.4+.65*i,0))
        p.follow(n,pitch(-[4,9,13][i]*w)@q.r[n],1-.12*w)
    for k,s in sides.items():
        n='foot'+k
        c=v(.254*s,-.835,-.235)
        U=pitch(24*up)@q.r[n]
        anchor=pivot(n)+c+Y*a.travel(t)
        lift=C(t,(31.8,0,0,.07),(33,.126,.1),(34,.236,.12))
        f=ramp(31.8,34,t)
        ankle=lerp(anchor-U@c+Z*lift,q.pos[n],f)
        air=ankle+Z*.056*ramp(31.85,33.65,t)*ramp(35.85,34.3,t)
        pole=lerp(v(.39*s,-1,0),unit(q.pos['shin'+k]-q.pos['leg'+k]),ramp(31.5,35,t))
        p.leg(k,air,U,pole)
        # Splay the long lever, with the heel of the hand trailing the elbow.
        u=t-.095*s
        cl=C(u,(28.48,0),(31.43,1),(33,.94,-.11),(38,0))
        swing=C(u,(28.8,0),(30,.37,.52),(31.63,1),(32.6,.98,-.044),(36,.43,-.18),(39.6,0))
        wrist=C(u,(29.7,0),(31.9,1),(32.8,.99,-.04),(36.8,.38,-.17),(39.9,0))
        fan=roll(s*31.77*swing)@pitch(22*swing)
        h=roll(s*21.15*wrist)@pitch(24*wrist)@q.r['hand'+k]@yaw(s*58*wrist)
        A='arm'+k;E='fore'+k;H='hand'+k
        D=q.pos[H]-q.pos[A]
        pole=q.pos[E]-q.pos[A]
        p.follow('shoulder'+k,p.r['chest']@local(q,'shoulder'+k)@yaw(-s*3*cl)@roll(-s*15*cl))
        p.follow(A)
        flap=C(t,(29.9,0),(32.3,1),(35,-.36),(38,0))
        c=C(u,(30.2,0),(32.12,1),(35,0))
        p.solve(A,E,H,p.pos[A]+fan@(D+unit(D)*.027*swing),fan@pole,h)
        p.follow('flap'+k,p.r[A]@local(q,'flap'+k)@roll(-s*12*flap))
        p.grasp(k,-7-6*c,-10-3*c,-4+3*c)
    return p

def spread_pose(q,t):
    p=Pose().body(q.pos['hips']-pivot('hips'),pitch(75),pitch(79),pitch(83),pitch(69)@roll(3),pitch(73),3,pitch(-8))
    p.gut(tails=(pitch(-19),pitch(-29+6*C(t,(46,0),(47.3,1),(49.5,0)))))
    for k,s in sides.items():
        # The shoulders and the striking palms reach out along two diagonals.
        settle=C(t,(45.83,0),(46.37,1),(47.9,0))
        e=121+s*1.5+settle*1.75;ang=24+settle*.8
        swing=p.r['chest']@yaw(-s*ang)@roll(-s*(e-25))
        reach(p,k,swing,-.012,roll(-s*24)@yaw(-s*40),14,12,roll(s*19)@pitch(3),(-7,-11,-5))
        D=pitch(53+3*settle)@roll(-s*(50+2*settle))
        p.follow('leg'+k)
        p.leg(k,p.pos['leg'+k]+D@(-Z*1.478),D@pitch(72)@roll(s*7),D@v(.40*s,-1,0))
    return p
def plane(p,first,elbow,end):
    A=p.pos[first]
    vec=p.pos[end]-A
    return frame(vec,p.pos[elbow]-A),np.linalg.norm(vec)
def chain(p,q,d,first,elbow,end,w,bend,r):
    # Separate distance and elbow plane. Interpolate in the moving parent's
    # frame so the wrist and ankle follow arcs, with the bind bend preserved.
    n=bones[first][0]
    A,a=plane(q,first,elbow,end);B,b=plane(d,first,elbow,end)
    U=p.r[n]@mix(q.r[n].T@A,d.r[n].T@B,w)
    p.follow(first)
    p.solve(first,elbow,end,p.pos[first]+U[:,0]*lerp(a,b,bend),U[:,1])
    p.follow(end,p.r[elbow]@mix(local(q,end),local(d,end),r))

def snap(a,t):
    src=a.pose(t)
    q=src if t<=48 else a.pose(52)
    d=spread_pose(q,t);p=copy.deepcopy(q)
    p.pos['hips']=src.pos['hips']
    def spread(start,end,release=48,stop=52):
        return ramp(start,end,t)*(1-ramp(release,stop,t))
    for n,i in [('hips',0),('spine',.43),('chest',.85),('neck',1.3),('head',1.6)]:
        p.r[n]=mix(q.r[n],d.r[n],spread(42+i,45.8+.23*i))
    p.r['jaw']=p.r['head']@mix(local(q,'jaw'),local(d,'jaw'),spread(44,46.7))
    refresh(p,q)
    for i in range(3):
        n='belly'+str(i+1)
        p.follow(n,p.r[bones[n][0]]@mix(local(q,n),local(d,n),spread(43+i*.8,46.3+i*.35)))
    for n,i in [('apron',0),('tail1',.25),('tail2',.85)]:
        p.follow(n,p.r[bones[n][0]]@mix(local(q,n),local(d,n),spread(43.6+i,46.5+i,48.5)))
    for k,s in sides.items():
        delay=s*.07
        A='arm'+k;E='fore'+k;H='hand'+k;S='shoulder'+k
        p.follow(S,p.r['chest']@mix(local(q,S),local(d,S),spread(42.85,45.7)))
        chain(p,q,d,A,E,H,spread(43+delay,46.08+delay),spread(43.82,46.18),spread(44.5,46.45))
        chain(p,q,d,'leg'+k,'shin'+k,'foot'+k,spread(42.5-delay,45.96),spread(42.56,46.11),spread(43.85,46.22))
        for n,i in [('flap',0),('thumb',.16),('fingers1',.19),('fingers2',.48)]:
            n+=k
            p.follow(n,p.r[bones[n][0]]@mix(local(q,n),local(d,n),spread(44.74+i,46.76+i,48.6)))
    return p
def animate(a,t):
    return (gulp if a.big else snap)(a,t)

def build():
    g,b=read(base)
    # The first 14 views and 13 accessors describe the entire static asset.
    g['accessors']=g['accessors'][:13];g['bufferViews']=g['bufferViews'][:14]
    b=b[:max(v['byteOffset']+v['byteLength'] for v in g['bufferViews'])]
    g['animations']=[]
    def access(data,typ):
        data=np.asarray(data,dtype='<f4')
        d=dict(componentType=5126,type=typ,count=len(data),bufferView=len(g['bufferViews']))
        if typ=='SCALAR':d.update(min=[float(data.min())],max=[float(data.max())])
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=data.nbytes))
        g['accessors'].append(d);b.extend(data.tobytes())
        return len(g['accessors'])-1
    for a in originals:
        name=a.name
        first,_=a.span
        last=40 if a.big else 52
        frames=sorted(set(a.frames)|{first,a.peak}|set(np.arange(np.ceil(first*4)/4,last,.25)))
        ts=dict(zip(a.frames,a.ts))
        vals=[]
        for t in frames:
            d=a.data(t)
            if first<t<last:
                pose=animate(a,t)
                assert max(pose.errors.values())<.001,(t,pose.errors)
                row=values(pose,d,a.val)
                for k in row:
                    if max(abs(row[k]-d[k]))<1e-6: row[k]=d[k]
                vals.append(row)
            else:vals.append(d)
        times=access([ts.get(t,t/30) for t in frames],'SCALAR')
        anim=dict(name=name,channels=[],samplers=[])
        for n,path in a.val:
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            track=np.array([q[n,path] for q in vals])
            if path=='rotation':
                dots=(track[:-1]*track[1:]).sum(1)
                assert dots.min()>0,(a.name,n)
            out=access(track,'VEC4' if path=='rotation' else 'VEC3')
            anim['samplers'].append(dict(input=times,output=out,interpolation='LINEAR'))
        g['animations'].append(anim)
    write(dest,g,b)
    return [Clip(dest,a.name) for a in originals]

