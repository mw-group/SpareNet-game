"""Side travel for the Miscast. Frame numbers (30 Hz), Blender axes, metres.
Pins are solved with the original casting rig. In this rig R is the +X side.
"""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE/'refs'))
from motion import (v,X,Y,Z,O,rx,ry,rz,unit,sin,cos,pi,track,smooth,bind,bones,
                    SIDES,solve,link,reach,stilt,deform,np)
FORMS=['creeps','stalks','sways']
IDLES=['crouches','towers','spreads']
RATE=[1.6,1.,1.2]
DIR={'left':1,'right':-1}
PERIOD=[27,48,39]
LENGTH={f+'-'+d:N for f,N in zip(FORMS,PERIOD) for d in DIR}
START=[.107,0,.108]
# In actual clip frames: lead lifts / lands, trailing foot lifts / lands.
# Negative times wrap through the seam. Each transfer has double support.
SCHEDULE=[(-3.5,10,11.10,22.73),(.912,22.8,24.864,47.232),(-5.187,14.664,16.029,32.76)]
FERRULES=(-4.157,8.101,9,21.79)
ARM_ADVANCE=1.43

def params(name):
    f,d=name.split('-')
    return FORMS.index(f),DIR[d],LENGTH[name]

def curve(u,keys):
    return track(u,keys+[(1,*keys[0][1:])],1)

def swing(i,lead,palm=False):
    a,b,c,d=FERRULES if palm else SCHEDULE[i]
    offset=START[i]+(ARM_ADVANCE/PERIOD[i] if palm else 0.)
    return tuple(offset+q/PERIOD[i] for q in ((a,b) if lead else (c,d)))

def pin(i,lead,u,span,width,lift,palm=False):
    # x is in moving space. In world space there is exactly one
    # monotonic advance of 'span' per cycle, and one stationary plant.
    u=u%1
    off,on=swing(i,lead,palm)
    if off<0 and u>on:u-=1.
    q=np.clip((u-off)/(on-off),0.,1.)
    x=width if lead else -width
    # Integrate a smooth ramp in speed into a long, even glide.
    # The cap is clear of the floor before it gains lateral speed.
    ramp=.397
    def depart(q):
        if q>ramp:return (q-.5*ramp)/(1-ramp)
        a=q/ramp
        return ramp*a**3*(1-.5*a)/(1-ramp)
    x+=span*((depart(q) if q<.5 else 1-depart(1-q))-u)
    h=sin(pi*q)**2 if 0<q<1 else 0.
    return x,lift*h*(1+.76*(1-h)+.14*sin(2*pi*q)),sin(2*pi*q)*h,h

def stride(name,t):
    i,d,N=params(name)
    span=RATE[i]*N/30
    u=(START[i]+t/N)%1.
    def at(keys,delay=0):
        return curve(u-delay/N,keys)
    # Trunk. X and roll follow the direction of travel. The mass on
    # the spout side and the fore-aft stagger stay on the actual sides.
    if i==0:
        x,y,z=at([(0,.027,.002,.524),(.188,-.043,-.02,.548),(.289,-.096,-.03,.535),
            (.449,-.022,-.006,.477),(.539,.014,.014,.446),(.771,.149,.037,.512)])
        r,p=at([(0,-.7,72),(.254,-7.5,67),(.39,-4.6,70),(.645,8.7,78),(.8,6.1,76)],1.3)
        yaw=-1.55
    elif i==1:
        x,y,z=at([(0,.003,-.002,2.062),(.179,-.099,.024,2.102),
            (.405,.004,.003,1.88),(.545,.006,-.029,1.829),
            (.778,.099,-.021,1.987),(.889,.066,-.003,2.042)])
        r,p=at([(0,-1.4,5),(.196,-14.7,3.1),(.307,-12.,4.5),(.44,-4,7),(.669,14.8,10),(.78,11.2,8)],2.4)
        yaw=-2.4
    else:
        x,y,z=at([(0,.028,-.015,.778),(.10,-.004,-.002,.775),(.25,-.112,.04,.835),
            (.418,-.007,.028,.774),(.512,.005,.007,.721),(.751,.14,-.044,.811),(.855,.12,-.038,.803)])
        r,p=at([(0,5.,13),(.145,-2.,10),(.275,-7.8,7),(.507,1,14),(.702,10.1,17),(.87,8.4,15)],1.7)
        yaw=-.6
    base=v(d*x-.006,y,z,p,d*r-[.5,1.55,.45][i],yaw)
    # Pendulum hangs in the open pane. Kettle rocks later and much less.
    s0,s1=at([(0,.0,-.2),(.215,.66,.5),(.375,1.,1.),(.542,.17,.5),(.768,-1.,-.87),(.847,-.81,-1.)],3.6)
    l0,l1=at([(0,.55,.17),(.231,1.,1),(.438,.17,.48),(.672,-1.,-.94),(.81,-.48,-.76)],5.8)
    c={'base':base,'seed':v([-57,-6,-10][i]+4*s1,1+d*[12,11,11][i]*s0,0),
       'lid':v(-.7+1.85*l1,-.8+d*2.3*l0)}
    for k,s in SIDES.items():
        lead=s==d
        # The +X leg has a longer broken rung. Keep its return lower.
        w=[.345,.20,.34][i]
        x0,z0,toe,h=pin(i,lead,u,span,w,([.103,.246,.079][i] if lead else [.078,.173,.064][i])*(.83 if s>0 else 1))
        if i==0:
            foot=v(d*x0,.59+s*.012+.058*h,z0)
            sl=.249+.48*(z-.526)-.55*z0
            tilt=.19*toe
            ax,az,ar,arc=pin(i,lead,u+ARM_ADVANCE/N,span,.728,(.108 if lead else .093)*(.92 if s<0 else 1),True)
            tip=v(d*(ax+.041),-.664+s*.012-(.082 if lead else .073)*arc,.00113+az)
            direction=v(s*(.08+.38*arc),ar*.35,-1)
            pole=v(s,.08,.62+.33*arc)
            bow=.266-(.102 if lead else .116)*smooth((abs(tip[0]-base[0])-.73)/.64)+.032*ar
            roll=6*s+10*ar
        elif i==1:
            foot=v(d*x0,.04+s*.13+s*.053*h,z0)
            sl=.802+.129*smooth((2.096-z)/.24)-.14*z0
            tilt=-s*.113*h
            # Opening of the long frame, followed by elbow, then ferrule.
            spread=[(0,0),(.12,.08),(.34,.78),(.487,1.),(.666,.79),(.835,.136)]
            fan=at(spread,1.7)[0]
            pull=at(spread,3.2 if s>0 else 4.1)[0]
            spread2=[(0,0),(.138,.174),(.294,.59),(.456,.921),(.546,1),(.7,.682),(.875,.053)]
            dragback=at(spread2,2.05 if s>0 else 2.68)[0]
            lift,drag=at([(0,0,0),(.176,.11,.67),(.337,.197,1),(.54,.038,.64),(.722,-.103,-.72),(.819,-.048,-.56)],3.6 if lead else 5.2)
            tip=v(s*(.634+.887*(pull if lead else dragback))+d*.08*drag,
                  .04+s*(.115+.213*fan)+(-.125 if lead else .046)*drag,
                  .795+s*.116+lift*(1.73 if lead else -1.09))
            direction=v(s*(-.36+.45*pull)+d*.23*drag,s*(.11+.23*fan),-1)
            pole=v(s,s*(.29+.16*fan),.21)
            bow=.212+(.128 if lead else .084)*fan
            roll=s*4.1*fan-3*drag
        else:
            foot=v(d*x0,.116+s*.01+.04*h,z0)
            sl=.16+.14*(z-.748)-.15*z0
            tilt=.23*toe
            # Let the ribs describe the leading arc. Different turns of
            # the long and short torn panels change the hang on the return.
            casting=[(0,0,0,0),(.165,.132,.208,.43),(.311,.513,.573,1.),(.47,.751,.282,.63),
                (.646,.451,-.183,-.23),(.791,.088,-.281,-.794),(.884,-.02,-.165,-.46)]
            folding=[(0,0,0,0),(.235,-.166,-.184,-.567),(.43,.068,-.315,-.85),
                (.603,.296,-.14,-.45),(.762,.152,.18,.83),(.864,.048,.151,.71)]
            keys=casting if lead else folding
            a1,_,b1=at(keys,1.35)
            a2,z2,b2=at(keys,2.95 if s>0 else 3.45)
            tip=v(s*(1.501+a2),.076-s*.04+(-.36 if lead else .235)*b2,.56+s*.042+z2)
            direction=v(s*(.55+.47*b2+.23*a2),(-.25 if lead else .25)*b2,-1)
            pole=v(s*.58,-.35*b1,1.)
            bow=.248+.077*b1-.091*a1
            roll=s*14*b1
        c[k]=np.r_[foot,sl,tilt,tip,direction,pole,bow,roll]
    return c

def sample(n,t):
    c=stride(n,t)
    f=solve(c)
    if params(n)[0]==1:
        # Let the free spindle trail a little, then point into the new
        # plant. The grounded lower link stays completely plumb.
        _,d,N=params(n)
        for k,s in SIDES.items():
            off,on=swing(1,s==d)
            q=np.clip(((t/N)%1-off)/(on-off),0,1)
            bend=(.207-.168*d*s*sin(2*pi*q))*sin(pi*q)**2
            a=c[k]
            stilt(f,k,f['leg'+k][0],a[:3],a[3],s*X*bend+Y*a[4])
        # Extra clearance at the thicker end cap under the spout.
        a=c['L']
        start=f['armL'][0]-.009*f['core'][1][:,0]
        reach(f,'L',start,a[5:8],a[8:11],a[11:14],a[14],a[15])
    # At full spread, snug the upper casting back under the rail.
    # Keep the solved knee and pin fixed while rolling around the corner.
    up=-f['barB'][1][:,1]
    for k in SIDES:
        j='leg'+k
        start=f[j][0]
        drop=up@(f['barB'][0]-start)-.038
        inset=.021*smooth((drop-.042)/.032)
        link(f,j,start+up*inset,f['shin'+k][0])
    return f
