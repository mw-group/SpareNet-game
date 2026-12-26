from math import asin
from strokes import *
import functools
walk=File('refs/sw-moves-walk.glb')
body=walk.meshes[0]
base=walk.base
def blade(f):
    return f.rot('gripR')@base['gripR']
def tip(f):
    return f.pos('gripR')+1.5*blade(f)[:,1]
def steelmin(f):
    M=blade(f); d=M[2,1];g=f.pos('gripR')[2]
    return min(g+min(.1*d,1.5*d)-.06*abs(M[2,2])-.009*abs(M[2,0]),g+.08*d-.054*abs(M[2,2])-.006,g-.33*d-.03)
def foot(f,k,F,off,turn):
    x,y,a,u,z=F
    rot=yaw(a)@pitch(u)
    # pin the ball of the foot as the heel leaves and returns
    pivot=v(0,.192 if u>=0 else -.062,-.08)
    ankle=v(x,y-off,.08+z)+(yaw(a)-rot)@pivot
    pole=yaw(.58*a+.22*turn+14*sides[k])@Y
    f.leg(k,ankle,rot,pole,z<.00001)
def arms(f,g,bl,turn,dist=-.24,extra=O,free=None):
    a,e,roll=bl
    mat=yaw(a)@pitch(-e)@lean(roll)
    d=mat@Y
    M=np.column_stack((-mat@Z,d,mat@X))
    # matrix columns in GLTF grip space: local Z is the cutting edge
    # X = Y cross Z
    targets={'R':O,'L':dist*d+extra}
    if free is not None:targets['L']=free-g
    A={}
    for k,s in sides.items():
        c=f.rot('chest')
        before=f.pos('chest')+c@(rest['arm'+k][0]-rest['chest'][0])
        r=c.T@(g+targets[k]-before)
        lift=37*smooth((r[2]+.04)/.61)-5*smooth(-r[2]/.51)
        advance=9+24*smooth((r[1]+.06)/.76)+10*smooth((-s*r[0]-.01)/.35)
        f.attached('shoulder'+k,c@yaw(-s*advance)@lean(-s*lift))
        f.attached('arm'+k)
        A[k]=f.pos('arm'+k)
    req=g.copy()
    # Move the whole grip through the intersection of the two reach spheres
    for _ in range(5):
        change=False
        for k in sides:
            if free is not None and k=='L':continue
            dp=g+targets[k]-A[k];l=norm(dp)
            if l>.671 or l<.211:
                g=g+dp*(min(.671,max(.211,l))/l-1);change=True
        if not change:break
    f.errors['g']=norm(req-g)
    for k,s in sides.items():
        tgt=g+targets[k] if free is None or k=='R' else free
        # elbow out beside ribs, dropped under the line when extending
        cross=-s*(f.rot("chest").T@(tgt-A[k]))[0]
        around=smooth((cross-.085)/.266)
        pole=yaw(turn)@v(s*(.96-.45*around),-.54+1.06*around,-1.1+.17*around)
        C1,B,r1,r2=ik(A[k],tgt,pole,.315,.359,145)
        f.errors['arm'+k]=norm(B-tgt)
        f.move('arm'+k,A[k],r1)
        f.move('fore'+k,C1,r2)
        # Roll around the forearm so the thumb turns with the hilt without
        # moving either socket. Curl the knuckle group around the grip.
        hand=f.rot('fore'+k)@rest['hand'+k][1]
        swivel=hand@pitch(-27*(hand[:,2]@d))
        f.attached('hand'+k,swivel@rest['hand'+k][1].T)
        fingers=swivel@yaw(-12 if k=='L' and dist>.7 else 13)
        f.attached('fingers'+k,fingers@rest['fingers'+k][1].T)
        f.attached('grip'+k,M@base['grip'+k].T)
    f.dist=dist
def form(h,b,s,feet=None,old=None,off=0,dist=-.24,extra=O,free=None):
    f=Frame()
    torso(f,h,b[:3],(*b[3:5],.24*b[2]))
    if old:
        for k in sides:
            for n in ('leg','shin','foot','toe'):f.d[n+k]=old.d[n+k]
    else:
        for k,F in zip(('L','R'),feet):foot(f,k,F,off,h[3])
    arms(f,s[:3]+v(*h[:2],0),s[3:],b[0],dist,extra,free)
    for n in ('cape1','cape2','skirtF','skirtB'):f.attached(n)
    return f
@functools.lru_cache(None)
def tracks(n):return globals()[n.replace('-','_')]()
def motion(n,t):
    if n in names[9:19]:return cycle(n,t)
    h,b,s,l,r=[curve(t,q) for q in tracks(n)]
    if n=='toss' and .001<t<.714:
        alt=curve(t,[(.001,.344,-.122,1.043),(.033,.286,.082,1.064),(.066,.207,.287,1.141),(.103,.014,.424,1.284),(.14,-.188,.326,1.436),(.19,-.256,.023,1.553),(.24,-.222,.214,1.718),(.30,-.171,.736,1.598),(.36,-.146,.758,1.247),(.458,-.208,.461,.991),(.546,.002,.344,.932),(.61,.204,.226,.95),(.665,.298,.044,1.016),(.714,.344,-.122,1.043)])
        home=s[:3]+v(*h[:2],0)-.24*(yaw(s[3])@pitch(-s[4])@Y)
        free=mix(home,alt,smooth((t-.001)/.016)*smooth((.714-t)/.027))
        f=form(h,b,s,(l,r),free=free)
        flip=smooth((t-.258)/.042)*smooth((.625-t)/.148)
        f.attached('fingersL',f.rot('handL')@rest['handL'][1]@yaw(13-31*flip)@rest['fingersL'][1].T)
        return f
    if n in ("kill","backstab"):
        T=dur[n];q=smooth((t-.149)/.151)*smooth((T-.25-t)/.16)
        if n=='kill':
            s[5]+=q*72
        else:
            s[5]+=q*(25+36*smooth((.53-t)/.19))
        return form(h,b,s,(l,r),dist=mix(-.24,.617 if n=="kill" else .626,q),extra=-.105*sin(np.pi*q)*X)
    return form(h,b,s,(l,r),off=offset(n,t))
def cycle(n,t):
    p=(t/dur[n])%1;w=p*np.pi*2
    if n=='ready':
        a=sin(w);k=sin(w-.62)+sin(.62);b=sin(w-.27)+sin(.27)
        return form(v(*H)+v(.009*a,.009*b,.011*a,1.3*b,-a,-.48*b),v(*B)+v(1.6*k,-1.7*b,-.33*a,-1.3*b,-1*k),
            v(*S)+v(.006*k,.01*b,.016*b,-1.5*k,.91*k,-2*a),(L,R))
    if n=='idle':
        look=curve(t,[(0,3,2),(1,2,-2),(1.423,-31,1),(1.72,-44,4),(2.247,-43,5),(2.653,-21,1),(3.114,5,-1),(4,3,2)],4)
        h=v(.029*sin(w),.006*cos(w),.919+.01*sin(w),6+3*cos(w),4,-1)
        b=v(7+look[0]*.23,7-1.6*sin(w-.35),-1,*look)
        # both fists stacked near the end of the hilt, point pinned
        a=1.5; e=-40.55-.43*sin(w-.51);ang=-1.4*sin(w)
        m=yaw(ang)@pitch(-e)
        g=v(0,1.49,.06*cos(radians(e)))-a*m[:,1]
        return form(h,b,v(g[0]-h[0],g[1]-h[1],g[2],ang,e,90),((-.129,.097,-6,0,0),(.129,-.101,16,0,0)),dist=-.112)
    if n=='guard':
        h=v(-.018+.012*sin(w),-.13,.737+.011*sin(w),19+1.6*sin(w),-1,-2)
        b=v(6+1.3*sin(w-.34),-5-1.5*sin(w),-4,1,4-cos(w))
        s=v(.268,.463,1.35+.015*sin(w-.28),-88+1.2*cos(w),-27+.9*sin(w),90)
        return form(h,b,s,(L,R),dist=.75,extra=-.055*Y)
    old=walk.pose(n,t)
    hip=old.rot('hips');x,y,z=old.pos('hips')
    a=degrees(atan2(hip[0,1],hip[1,1]));e=degrees(asin(-hip[2,1]))
    h=v(x,y,z,a,e,degrees(atan2(hip[2,0],hip[2,2])))
    if n in ('walk','jog'):
        jog=n=='jog'
        theta=19 if jog else 7
        nod=sin(2*w-1.35)
        b=v((16 if jog else 10)+2.5*cos(w+.38),theta+1.6*sin(2*w),-5+1.8*sin(w),.8*cos(w),2+.95*sin(2*w-.6))
        # lift a little from the right shoulder, with the heel of the hand beneath
        s=v(.268+.009*cos(w),.449 if jog else .352,z+(.312+.020*cos(4*np.pi*p) if jog else .367-.018*cos(w)+.013*sin(w+.5)+.007*sin(2*w))+.006*nod,184-1.5*cos(w-.38),36+(2.25 if jog else .92)*nod,4+3*sin(w))
    elif n=='run':
        b=v(37+4*cos(w),31+2.8*sin(2*w),-4+2*sin(w),5+2*cos(w),4+sin(2*w))
        zf=z+.068+.024*sin(2*w-.76)
        s=v(.407+.019*sin(w),-.136+.027*cos(w),zf,171+2*sin(w),degrees(asin((.20+.026*sin(2*w-1)-zf)/1.5)),69)
    elif n=='guard-walk':
        b=v(6+1.3*cos(w),-7-1.5*sin(2*w),-4,1,4-cos(w))
        s=v(.268,.463,1.35+.015*sin(2*w-.28),-88+1.2*cos(w),-27+.9*sin(2*w),90)
    else:
        b=v(41+2.5*cos(w),9+1.1*cos(2*w),-4,4,1+sin(w))
        s=v(.358,-.22,.911+.019*sin(2*w-.46),171+3*sin(w),-29.5+.7*sin(2*w-1),72)
    f=Frame()
    torso(f,h,b[:3],(*b[3:5],.24*b[2]))
    f.trunk(h[:3],hip, f.rot('spine'),f.rot('chest'),f.rot('neck'),f.rot('head'))
    for k in sides:
        for seg in ('leg','shin','foot','toe'):f.d[seg+k]=old.d[seg+k]
    arms(f,s[:3]+v(*h[:2],0),s[3:],b[0],.75 if n=='guard-walk' else -.24,-.055*Y if n=='guard-walk' else O)
    for j in ('cape1','cape2','skirtF','skirtB'):f.attached(j)
    return f
