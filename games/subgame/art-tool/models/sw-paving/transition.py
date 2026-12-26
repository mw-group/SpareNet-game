from motion import *
from examine import collision
def blend(R,t):
    a=np.arccos(np.clip((np.trace(R)-1)*.5,-1,1))
    if a<.000001:return I
    k=(R-R.T)/2/sin(a)
    return I+sin(a*t)*k+(1-cos(t*a))*k@k
def rise(fromPose,toPose,t):
    f=Pose(O)
    for n,(pa,a,c) in bones.items():
        if not pa:continue
        def local(q):
            r=q.r[pa].T
            return r@(q.p[n]-q.p[pa]),r@q.r[n]
        p,r=local(fromPose);P,R=local(toPose)
        f.set(n,f.p[pa]+f.r[pa]@mix(p,P,t),f.r[pa]@r@blend(r.T@R,t))
    return f
def test(p,b,S,full=False):
    stats=[]
    for t in ([0,.15,.33,.5,.75,.95] if full else [.5]):
        f=rise(p,stoops(0),t)
        v=f.skin(b);w=f.skin(S)
        m=(v-f.p['slab'])@f.r['slab']@slabR
        z=np.r_[m[:667,2],m[667:783,2],m[911:1027,2],m[1155:,2]].max()
        e=np.array([f.p['hand'+k]-f.point('slab',wrist(s)) for k,s in sides.items()])
        if full:print(t,'body',len(collision(b,va=v)),len(collision(b,S,v,w)),z.round(),'delta',e.round().ravel())
        stats.append((z,e))
    return stats
def low(ang=32,x=0,d=130,h=-685,sp=71,pol=(.95,-.16,-.7)):
    f=Pose(V(0,-376,h),pitch(83),pitch(sp),pitch(ang),pitch(ang*.7+24),pitch(77))
    for k,s in sides.items():
        f.leg(k,V(s*330,-1268+s*13,h+65),pitch(118),V(s*.36,0,-1))
    f.carry(V(x,d,-45),I,poles=lambda s:V(s*pol[0],pol[1],pol[2]))
    return f
if __name__=='__main__':
    b=body();s=stone()
    for ang in [22,32,42]:
        p=low(ang)
        test(p,b,s,True)
