"""Unskinned controls. Gravity reference, delayed angular drag and clearance cones."""
from solve import *
cloths=('cape1','cape2','skirtF','skirtB')
def near(f,n):
    r=f.rot(n)
    return degrees(atan2(-r[1,0],r[0,0])),degrees(atan2(norm(r[:2,2]),r[2,2]))
def wind(n,fs,ts):
    loop=n in names[9:19];T=dur[n]
    ch=np.array([near(f,'chest') for f in fs])
    hp=np.array([near(f,'hips') for f in fs])
    xyz=np.array([f.pos('hips')+offset(n,t)*Y for f,t in zip(fs,ts)])
    def delay(a,d):
        if a.ndim==2:return np.stack([delay(b,d) for b in a.T],axis=1)
        return np.interp((ts-d)%T if loop else ts-d,ts,a)
    def lag(a,d):return (delay(a,d-.033)+2*delay(a,d)+delay(a,d+.033))*.25
    push=np.clip((xyz-lag(xyz,.095))*np.array([80,42,0]),-16,23)
    drift={'run':33,'jog':21,'walk':10,'back':-10,'guard-walk':11}.get(n,0)
    sway={'strafeL':13,'strafeR':-13}.get(n,0)
    # Keep the leading cape tangent outside the moving spine.
    front=[];back=[]
    for i,f in enumerate(fs):
        y=yaw(hp[i,0])@Y
        knee=[f.pos('shin'+k)-f.pos('hips') for k in sides]
        u=max(degrees(atan2(y@k-.045,max(.076,-k[2]))) for k in knee)
        v0=max(degrees(atan2(-y@k-.031,max(.076,-k[2]))) for k in knee)
        front.append(max(8,u+5))
        back.append(max(9,v0+6,hp[i,1]*.86))
    front=np.array(front);back=np.array(back)
    def soften(a):
        return sum(delay(a,d/30) for d in [-2,-1,0,1,2])*.2
    ca,ha=ch[:,0],hp[:,0]
    swing=lag(ca,.09)-ca
    speed=push[:,1]+drift
    al=ch[:,1]+10+speed*.65
    a1=np.maximum(ch[:,1]+5,lag(al,.077))
    a2=lag(al,.128)*.67+5
    b1=np.maximum(soften(front)*.9,lag(front,.075)-.34*speed)
    b2=np.maximum(soften(back),lag(back,.094)+.62*speed)
    if n=='roll-hit':
        b1=np.array([curve(t,[(0,47),(.19,55),(.42,45),(.69,50),(.88,35),(1.15,27)])[0] for t in ts])
    if n=='fall-hit':
        b1=np.array([curve(t,[(0,43),(.045,56),(.72,51),(.91,33),(1.12,30)])[0] for t in ts])
    def floor(z,length):
        return degrees(acos(np.clip((z-.015)/length,-1,1)))
    for i,(f,t) in enumerate(zip(fs,ts)):
        turns=[ca[i]+.44*swing[i],ca[i]+.86*swing[i],ha[i],ha[i]]
        angles=[min(113,a1[i]),min(95,a2[i]),min(74,b1[i]),min(100,b2[i])]
        for j,k in enumerate(cloths):
            f.attached(k)
            at=f.pos(k);d=bones[k][2]-bones[k][1];s=1 if j!=2 else -1
            bank=(push[i,0]-sway-swing[i]*.25)*[.5,.8,.28,.43][j]
            az=turns[j]
            if j==2 and n in ('roll-hit','fall-hit'):
                az*=.23+.77*smooth((t-.83)/.29)
            tilt=max(angles[j],floor(at[2],norm(d)))
            r=yaw(az)@lean(bank)@pitch(s*tilt-degrees(atan2(-d[1],-d[2])))
            f.d[k]=at,r
    # lock combo sockets and freeze the measure including cloth
    if not loop:
        for i,(f,t) in enumerate(zip(fs,ts)):
            weight=0
            if n=='heavy':
                weight=smooth((t-.349)/.091)*smooth((.696-t)/.096)
                target=fs[np.argmin(abs(ts-.52))]
                if weight:
                    blendcloth(f,target,weight)
            if n in ('light1','light2'):
                w=1.08 if n=='light1' else 1.1
                if abs(t-w)<.117:blendcloth(f,restcloth(motion(n,w)),smooth(1-abs(t-w)/.117))
            if t<.108 and n not in ['fall-hit','run-hit','roll-hit']:
                blendcloth(f,restcloth(motion(n,0)),smooth(1-t/.108))
            if t>T-.118:blendcloth(f,restcloth(motion('ready',0)),smooth(1-(T-t)/.118))
def blendcloth(f,g,w):
    for k in cloths:
        f.attached(k,f.rot(k))
        m=mix(f.rot(k),g.rot(k),w)
        f.d[k]=f.pos(k),axes(m[:,0],m[:,1])
def restcloth(f):
    for i,k in enumerate(cloths):
        f.attached(k,f.rot(k))
        y,a=near(f,'chest' if i<2 else 'hips')
        f.d[k]=f.pos(k),yaw(y)@pitch([a+6,9,-23,10][i])
    return f
