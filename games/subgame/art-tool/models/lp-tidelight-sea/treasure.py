from mesh import Surface
from paint import *
def shimmer(c,x,y,r):
    L=(abs(x/r)**.53+abs(y/(r*1.5))**.53)
    c=mix(c,'fff4d4',G((x*x+y*y)/r**2)*.61)
    return mix(c,'fffef6',smooth(1.18,.82,L))
def opal(u,v,inset):
    x=(u-.5)*322
    y=v*158
    a=x/322*7
    grain=brush(y,x*.85)
    w=noise(y/16,x/3,9)*.017+noise(y/5,x/2,11)*.006
    t=(a+.5+w)%1-.5
    k=cos(tau*t)
    lin=sin(tau*7*v+3*sin(a*3))*.018
    val=v+lin
    if inset:
        c=ramp(val,0,'b53160',.12,'fe7098',.22,'d74376',.54,'ffa3a7',.78,'ffb9ce',.94,'fff7e4',1.,'fff4e6')
        c=mix(c,'b1456d',.37*G((t-.16)*4.5))
        c=depth(c,24*G((t+.32)*13)+12*G((t-.345)*14))
        c=mix(c,'862758',.94*G(((x-2)/58)**2+((y-55)/30)**2))
        c=mix(c,'ffbd7a',G(x/50)*G((y-75)/20)*.51)
    else:
        c=ramp(val,0,'b32969',.10,'ff7ba1',.16,'ce4581',.25,'ee6591',.5,'ffabc4',.72,'ffd6d4',.88,'fff2ec',1,'ffdde3')
        c=mix(c,'b34280',.35*G((t-.365)*6))
        c=mix(c,'ffdff1',.4*G((t+.1)*10))
    c=mix(c,'a975bb',.23*G((val-.51-t*.24)*9))
    c=mix(c,'ffdc85',.38*G((val-.70+t*.3)*12))
    c=mix(c,'fff2f5',.41*G((val-.78-t*.2)*15))
    c=depth(c,grain+wood(y,x)*.52+19*k-16*G((abs(t)-.48)*20)+24*G((t+.205)*23)+33*G((t+.135)*42)*G((v-.62)*4))
    c=depth(c,-18*G((v-.11)*95)+26*G((v-.135)*90))
    rim=ramp(v,.934,'e06862',.948,'f68d6b',.957,'fffac9',.971,'fff6e6',.976,'ffc06f',.985,'ffbb65',1,'fff0c8')
    c=mix(c,depth(rim,grain*.57+k*18),smooth(.935,.948,v))
    # tiny strings of salt-light along the lip
    for i in range(-3,4):
        c=shimmer(c,x-(i-.226)*46,y-124-15*sin(i*.82),4+(i%3))
        c=mix(c,'fff9db',smooth(2.4,1.3,np.hypot(x-(i+.193)*46,y-133-8*cos(i*2))))
    if inset:
        # pearl's warm bounce light and the small cool shadow in the cup
        c=mix(c,'951943',.65*G((((x+2)/35)**2+((y-51)/23)**2)*.87))
        c=mix(c,'ffcb8f',.43*G(x/27)*G((y-80)/13))
    return c
def gem(u,v):
    az=(u-.5)*tau;el=(v-.5)*pi
    x=sin(az)*cos(el);z=sin(el);y=cos(az)*cos(el)
    n=brush(x*65,z*50)
    c=ramp(z,-1,'e97961',-.88,'ffd993',-.73,'ffc078',-.54,'e68966',-.16,'dfa286',.15,'ffdfa2',.64,'fff9ec',1,'ffe0bb')
    c=mix(c,'83cee8',G((x-.42)/.46)*G((z-.04-.1*sin(4*x))/.55)*.85)
    c=mix(c,'f19ec8',.67*G((x+.77)/.34)*G((z+.07)/.73))
    c=mix(c,'fff4c5',.61*G((y-.31)/.14))
    c=depth(c,n*.64+36*G((y-.23)/.054))
    c=mix(c,'fffefb',smooth(.53,.28,np.hypot(x+.32,z-.45)))
    return shimmer(c,x-.19,z-.56,.131)
def painting():
    tile('pearl',gem)
    tile('rose',lambda u,v:opal(u,v,False))
    tile('nacre',lambda u,v:opal(u,v,True))
def shell():
    m=Surface('soft','present_shine')
    # each line travels from the hinge around the scolloped lip and back
    def p(u,t,f):
        a=2*u-1
        r=1.37*a
        w=abs(sin(7*pi*u))
        end=.85*w**.75+.15*w**2
        X=.695*sin(r)*(.896+.104*end)
        Z=-.52+1.207*cos(r)**1.05*(.94+.06*end)
        x=(1-t)*a*.252+X*t
        z=(1-t)*(-.52+.015*a*a)+Z*t
        b=[.035,.009,-.038,.035,.116,.132,.028][f]
        y=b+.041*sin(r)**2*t-[0,.022,.068,.048,.040,.037,.036][f]*w**1.65
        return (x,y,z)
    # Order across its surface, exterior then lining
    U=np.linspace(0,1,29)
    P=[[p(u,t,j) for u in U] for j,t in enumerate([0,.118,.513,.944,1,.926,.427])]
    m.grid('rose',P[:5],[0,.12,.512,.937,1],U)
    m.grid('nacre',[P[0],P[6],P[5],P[4]],[0,.431,.922,1],U)
    for j in [0,28]:
        Q=[row[j] for row in P]
        m.face(Q,[(.5+.45*cos(k*tau/7),.06+.046*sin(k*tau/7)) for k in range(7)],'rose')
    rows=[]
    for e in np.linspace(-pi/2,pi/2,7):
        rows.append([(.152*sin(a)*cos(e),.15785+.147*cos(a)*cos(e),-.064+.152*sin(e)) for a in (np.arange(12)/12-.5)*tau])
    m.grid('pearl',rows,wrap=True)
    return [m]
