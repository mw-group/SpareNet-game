"""Pose controls in the accepted measurer's opening-pose space.
The control points are millimetres. A control is a world rotation about
its original marker, followed by a translation to its posed position.
"""
from rig import *
import wind
tape,roll=wind.solve()
def stroke(t,keys):
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if a<=t<=b:
            u=(t-a)/(b-a)
            return x+(y-x)*u*u*(3-2*u)
    return keys[0][1] if t<keys[0][0] else keys[-1][1]
def air(t):
    return stroke(t,[(2,0.),(69,1.),(168,0.)])
def sink(t):
    return stroke(t,[(43,0.),(102,1.),(155,0.)])
def lower(f):
    # These static targets were fitted together on the exported skin, including
    # the lining returning inside the knee, the rear slit and all four pockets.
    # An overall hip scale draws in the fabric without rescaling the limbs.
    mult=.8470064
    f['hips']=pas(v(-41.5024932,-8.6551352,345*mult),mult*yaw(20.4859266),P['hips'])
    def drape(pivot,offset,angles):
        a,b,c=angles
        return pas(pivot+offset,yaw(a)@pitch(b)@lean(c),pivot)
    f['skirtB']=drape(v(0,0,250),v(-24.5941311,-34.9762846,-86.2208013),
                      (3.2683903,.0818226,9.9176995))
    f['skirtF']=drape(v(-155,246,216),v(-58.3616592,-29.4930797,-7.5083678),
                      (-5.4706464,3.3237199,32.8962731))

    # Left knee out, resting on the broad side of the boot.
    knee=v(388.6038845,278.3619126,76.2067293)
    hip=v(50.4567564,-27.5599651,220.982553)
    dx=-10.2512897
    ankle=knee+v(dx,-(381**2-dx**2-(knee[2]-64)**2)**.5,64-knee[2])
    fem=frame(P['shinL']-P['legL'],P['footL']-P['shinL']).T
    tib=frame(P['footL']-P['shinL'],R['shinL'].T@X).T
    r=rot(knee-hip,22.3764844)@frame(knee-hip,ankle-knee)@fem
    f['legL']=fix('shinL',r,knee)
    sr=rot(ankle-knee,-33.3581756)@frame(ankle-knee,Z)@tib
    f['shinL']=fix('shinL',sr,knee)
    boot=yaw(42)@np.array([[0,1,0],[0,0,1],[1,0,0]])@R['footL'].T
    f['footL']=f['toeL']=fix('footL',boot,ankle)

    # Right foot tucked across under the hip. The shin stays on the ground.
    knee=v(-140.9881929,322.9816539,61)
    f['legR']=fix('shinR',yaw(7.7244712)@pitch(-11.8292267)@lean(-3.9391186),knee)
    f['shinR']=fix('shinR',yaw(-20.5449753),knee)
    ankle=at(f['shinR'],P['footR'])
    f['footR']=f['toeR']=fix('footR',yaw(-56.261799)@pitch(-6),ankle)

def ik(a,h,pole,u,l):
    d=unit(h-a);l0=norm(h-a)
    d1=(u*u+l0*l0-l*l)/(2*l0)
    assert abs(d1)<u,(a,h,l0)
    return a+d1*d+unit(pole-d*(d@pole))*(u*u-d1*d1)**.5
touch={"R":O,"L":O}
def arms(f,t,back):
    for k,s in [('R',-1),('L',1)]:
        U='arm'+k;F='fore'+k;H='hand'+k
        cloth=back(t-(4 if s>0 else 3))
        f['shoulder'+k]=cloth
        if s>0:
            f['shoulderL']=fix('shoulderL',lean(-5)@pitch(-18-1.2*air(t-4)),at(cloth,P['shoulderL'])+v(9,-13,7))
        a=at(cloth,P[U]) + (v(33,-46,53) if s==1 else v(-4,10,-9))
        # Pin the fingers in space. Two-bone IK takes up the small change
        # in reach as the shoulders rise and fall behind the hands.
        if s>0:
            old=P['fingersL']-P[H]
            hand=frame(v(-.83,.49,-.49),v(.16,.46,.97))@frame(old,R[H]@Y).T
            h=roll[6]-hand@unit(old)*91+v(6,10,60)
        else:
            hand=yaw(13.46)@pitch(-9.85)@lean(-7.78)
            h=roll[1]+hand@(P[H]-wind.cent[0])+v(-10.47,16.5,14.27)
        h+=touch[k]
        f[H]=f['fingers'+k]=fix(H,hand,h)
        b=ik(a,h,v(.25*s,-.44,-.98) if s==1 else v(-.28,-.39,-.98),287.33,243.5)
        for n,start,end,out in [(U,a,b,F),(F,b,h,H)]:
            r=frame(end-start,X)@frame(P[out]-P[n],X).T
            if s>0:
                r=rot(end-start,7 if n==U else -5)@r
            f[n]=fix(n,r,start)

def pose(t):
    f=dict(tape)
    lower(f)
    pivot=P['spine']
    low=v(-22,-7,362)
    def back(t):
        return pas(low+Z*(3.3*air(t)-2.2*sink(t)),lean(-4)@pitch(-10-1.68*air(t)+.98*sink(t)),pivot)
    # The cloth trails the shoulder, and the chin follows the neck.
    f['chest']=back(t-2)
    f['spine']=back(t)
    f['cape1']=back(t-5);f['cape2']=back(t-7)
    n=at(f['chest'],P['neck'])
    f['neck']=fix('neck',lean(-5)@pitch(20+6*sink(t-5)),n)
    h=at(f['neck'],P['head'])+v(1,8,16)
    f['head']=fix('head',yaw(-1)@lean(-7)@pitch(61+12*sink(t-8)-1*air(t-6)),h)
    arms(f,t,back)
    return f
def key(t):return base(pose(t))
