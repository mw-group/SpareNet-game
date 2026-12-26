"""Metres in Blender axes. A length channel is always local Y, including the stretch IK.
The control pins and poles are evaluated offline. Only the 19 driven joints ship."""
import numpy as np
from math import sin,cos,sqrt,pi,radians
def v(*a):return np.array(a,float)
I=np.eye(3);X,Y,Z=I;O=0*X
def unit(t):return t/max(1e-9,np.linalg.norm(t))
def rx(t):
    a=radians(t);c=cos(a);s=sin(a)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(t):
    a=radians(t);c=cos(a);s=sin(a)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(t):
    a=radians(t);c=cos(a);s=sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def aim(d):
    x,y,z=unit(d);k=1/max(1e-9,1-z)
    return np.array([[1-x*x*k,x,-x*y*k],[-x*y*k,y,1-y*y*k],[x,z,y]])
def smooth(x):
    x=min(max(x,0.),1.)
    return x*x*(3-2*x)
def mix(a,b,t):return (1-t)*a+b*t
def track(t,keys,period=0):
    # Monotone cubics with a cyclic tangent at the seam
    if period:
        t%=period
        keys=[(keys[-2][0]-period,*keys[-2][1:]),*keys,(period+keys[1][0],*keys[1][1:])]
    k=np.array(keys,float)
    if t<=k[0,0]:return k[0,1:]
    if t>=k[-1,0]:return k[-1,1:]
    j=np.searchsorted(k[:,0],t)-1
    d=np.diff(k[:,1:],axis=0)/np.diff(k[:,0,None],axis=0)
    def slope(i):
        if i<1 or i>=len(d):return 0.
        a,b=d[i-1:i+1]
        return np.where(a*b>0,2*a*b/np.where(abs(a+b)<1e-9,1,a+b),0.)
    h=k[j+1,0]-k[j,0];x=(t-k[j,0])/h
    return mix(k[j,1:],k[j+1,1:],smooth(x))+h*x*(1-x)*((1-x)*slope(j)-x*slope(j+1))
SIDES={'L':-1,'R':1}
DUR={'crouches':60,'creeps':24,'towers':90,'stalks':48,'spreads':78,'sways':36,'melt01':27,'melt12':27,'melt20':27}
SPEED={'creeps':2.9,'stalks':1.5,'sways':1.9}
A=.665;F=.605;T=.175;L=.30;S=.545-L*cos(pi/6)
def hip(s):return v(s*.219,.01,-.455)
def shoulder(s):return v(s*.322,.0,.373)
bones={};bind={}
def bone(n,p,a,b):
    bones[n]=(p,a,b)
    bind[n]=(a,aim(b-a) if (b-a)[2]<=0 else rx(90))
bone('root',None,O,.18*Y)
bone('core','root',Z,1.11*Z)
for n,pos in [('barT',v(0,0,.391)),('barB',v(0,0,-.39)),('barL',v(-.23,0,0)),('barR',v(.23,0,0)),('cross',v(0,0,-.154)),('spout',v(-.1,.08,.44)),('seed',v(0,0,.350))]:
    bone(n,'core',Z+pos,Z+pos-.08*Z)
for k,s in SIDES.items():
    u=ry(-30*s)@-Z
    a=Z+shoulder(s)
    for n,l in [('arm',A),('fore',F),('tip',T)]:
        bone(n+k,'core',a,a+l*u);a=a+l*u
    h=Z+hip(s);knee=h+L*u
    bone('leg'+k,'root',h,knee)
    bone('shin'+k,'root',knee,knee-S*Z)
def at(n,d,x=0,y=0):
    a,r=bind[n]
    return a+r@v(x,d,y)
def deform(pose):
    mats=[]
    for n,(p,R) in bind.items():
        a,b=pose[n];m=b@R.T
        mats.append(np.column_stack((m,a-m@p)))
    return np.array(mats)
def link(f,n,a,b,roll=0):
    l=np.linalg.norm(b-a)/np.linalg.norm(bones[n][2]-bones[n][1])
    f[n]=(a,aim(b-a)@ry(roll)@np.diag([1,l,1]))
def tangent(d,pole):
    u=unit(d);return unit(pole-u*np.dot(pole,u))
def reach(f,k,a,end,tipdir,pole,bow,roll=0):
    """Three links. Pin the ferrule, solve in the plane of the outside strut."""
    w=end-T*unit(tipdir)
    d=w-a
    h=max(bow,sqrt(max(0,(A*.501)**2-(np.linalg.norm(d)*.52)**2)))
    e=a+.52*d+tangent(d,pole)*h
    link(f,'arm'+k,a,e,roll)
    link(f,'fore'+k,e,w,roll*.73)
    link(f,'tip'+k,w,end,roll*.4)
def stilt(f,k,a,end,length,tilt):
    """Constrained knee circle. A plumb lower link keeps the entire planted sole still."""
    d=unit(tilt-Z)
    knee=end-length*d
    if np.linalg.norm(knee-a)>L*3.29:
        u=a-end
        projection=-u@d
        length=min(3.29*S,projection-sqrt(max(0,(L*3.29)**2-u@u+projection**2)))
        knee=end-length*d
        if np.linalg.norm(knee-a)>L*3.3:
            knee=a+unit(knee-a)*L*3.295
    if np.linalg.norm(knee-a)<L*.5:
        u=a-end
        projection=-u@d
        cap=sqrt(max(0,(L*.502)**2-u@u+projection**2))
        if projection-cap>S*.501:
            knee=end-d*(projection-cap)
        else:
            knee=end-d*(projection+cap)
    link(f,'leg'+k,a,knee)
    link(f,'shin'+k,knee,end)
def step(t,N,speed,stance,lift):
    u=(t%N)/N;pace=speed*N/30
    if u<=stance:return (u-.5*stance)*pace,0.,0.
    q=(u-stance)/(1-stance)
    # Ground derivative runs through both ends of the passing arc
    return (u-.5*stance-smooth(q))*pace,lift*sin(pi*q)**2*(1+.18*sin(2*pi*q)),sin(2*pi*q)*sin(pi*q)
def wave(t,N):
    return track(t,[(0,0),(.14*N,.65),(.237*N,1),(.325*N,.79),(.51*N,-.12),(.69*N,-1),(.755*N,-.86),(.86*N,-.67),(N,0)],N)[0]
def controls(i,t,walk=False):
    n=list(DUR)[i*2+walk];N=DUR[n];vel=SPEED.get(n,0)
    w=lambda delay=0:wave(t-delay,N)
    b=lambda delay=0:wave(t-delay,N*.5)
    if i==0:
        z=.526+(.046*b(1) if walk else .027*w())
        base=v(.046*w() if walk else .023*w(),.018*w(3),z,72+4*w(1),2*b(3),6*w(2) if walk else -3+2*w(4))
    elif i==1:
        base=v(.063*w(),.018*b(1),2.081+(.058*b(2) if walk else .036*w(9)),5+3*w(1),-3+5*w(3),-7*w(2) if walk else -4+4*w(6))
    else:
        base=v(.08*w(),.03*b(2),.748+(.046*b(1) if walk else .027*w(3)),12+4*w(4),4*w(2),6*w(1))
    c={'base':base,'seed':v(-base[3]*.77+5*w(4),9*w(5),-5*w(2)),'lid':v(3*w(3),3.5*w(2))}
    for k,s in SIDES.items():
        u=t-(N*.5 if s==1 else 0)
        dy,z,tilt=step(u,N,vel,[.42,.495,.485][i],[.17,.288,.087][i]) if walk else (0.,0.,0.)
        if i==0:
            foot=v(s*.493,.59+dy,z)
            sl=.256+.034*b(2)-.27*z if walk else .255+.022*w(3)
            ay,az,ar=step(u-N*.5+1,N,vel,.425,.183) if walk else (0.,0.,0.)
            tip=v(s*.85,-.656+ay,.00113+az)
            direction=v(s*.08,ar*.52,-1)
            pole=v(s,.08,.62)
            bow=.258+.03*b(2);roll=6*s
        elif i==1:
            foot=v(s*(.228 if walk else .26),.04+dy+(.0 if walk else s*.093),z)
            sl=.867+.022*b(3) if walk else .784+.019*w(6)
            tip=v(s*(.655+.073*w(5)),.04+s*(.544*w(4) if walk else .107*w(7)+.159),.795+.116*s+.072*w(4))
            direction=v(s*(-.31+.18*w(6)),s*.28*w(5),-1)
            pole=v(s,.29*s,.21)
            bow=.216+.038*w(2);roll=8*w(2)
        else:
            foot=v(s*(.47+.89*z),.089+dy,z)
            sl=.173+.018*b(2)-.23*z
            tip=v(s*(1.53+.085*w(5)),.076+s*(.29*w(4) if walk else .098*w(6)),.60+s*.042+.117*w(5))
            direction=v(s*.55,.14*s*w(4),-1)
            pole=v(s*.58,.0,1.)
            bow=.25+.038*w(3);roll=s*6*w(3)
        c[k]=np.r_[foot,sl,tilt*.48,tip,direction,pole,bow,roll]
    return c
def melt(i,j,t):
    a=controls(i,0);b=controls(j,0)
    q=controls(0,0);q['base']=v(-.046,.013,.407,78,-5,6)
    q['seed']=v(-67,-16,0);q['lid']=v(-3,4)
    def wr(d):
        return track(t,[(0,0,0),(3+d*.4,.14,-.052),(9+d,1,0),(11.5+d,.941,.024),(16+d,.48,.55),(20+d,-.084,1.057),(23.5+d,.021,.983),(27,0,1)])
    c={}
    for n in a:
        if n in SIDES:
            s=SIDES[n]
            q[n]=v(s*.522,.465,0,.185,0,s*.73,-.72,.006,s*.09,0,-1,s,.02,.43,.231,0)
            h,f=wr(1);r,g=wr(3)
            h=np.r_[np.full(3,r),h,h,np.full(3,r),np.full(8,h)];f=np.r_[np.full(3,g),f,f,np.full(3,g),np.full(8,f)]
        else:h,f=wr({'base':0,'seed':3,'lid':2}[n])
        c[n]=a[n]*(1-h-f)+q[n]*h+b[n]*f
    for k in SIDES:
        if i==1:c[k][0]+=SIDES[k]*.105*smooth((t-2)/4)*smooth((10-t)/3)
        if i==1:c[k][5]+=SIDES[k]*.253*smooth((t-3)/4.5)*smooth((13-t)/5)
        c[k][2]=max(0,c[k][2]);c[k][7]=max(.00113+.0034*sin(pi*t/27)**2,c[k][7])
    return c
def solve(c,n='',t=0):
    x,y,z,p,r,g=c['base'];M=rz(g)@ry(r)@rx(p);C=v(x,y,z)
    f={'root':bind['root'],'core':(C,M@bind['core'][1])}
    slip={}
    if n in SPEED:
        stepT=DUR[n]/2
        for i,rail in enumerate(('barL','barB' if n=='stalks' else 'barT')):
            a=(t-i*stepT)%DUR[n]
            amt=track(a,[(0,0),(1.4,.032),(3.3,.027),(4.3,-.005),(6,0)])[0]
            slip[rail]=amt*(unit(-X-.33*Y) if i==0 else X)
    if 'barT' in slip:slip['seed']=slip['barT']
    for j in ('barT','barB','barL','barR','cross','seed','spout'):
        p0,Q=bind[j];B=I
        if j=='seed':B=rx(c['seed'][0])@ry(c['seed'][1])@rz(c['seed'][2])
        if j=='spout':B=rx(c['lid'][0])@ry(c['lid'][1])
        f[j]=(C+M@(p0-Z+slip.get(j,O)),M@B@Q)
    for k,s in SIDES.items():
        a=c[k]
        socket=hip(s)+slip.get('barB',O)
        K=a[:3]-a[3]*unit(Y*a[4]-Z)
        # Round support at the corner of the sill, including deeply flexed poses.
        line=M.T@(K-C)-socket
        u=unit(line)
        radius=sqrt(max(0,1-u[2]*u[2]))
        off=max(.018*radius+line[2]*.009/L,.04*radius+line[2]*.028/L)
        oc=smooth((u[2]+.69)/.79)
        turn=smooth((u[2]+.13)/.72)
        corner=v((.060+.076*turn)*s,.022*u[1],-.051+.039*turn)
        pos=socket+mix(-Z*(off+.004*oc),corner,oc)
        stilt(f,k,C+M@pos,a[:3],a[3],Y*a[4])
        a1=C+M@(shoulder(s)+slip.get('barT',O))
        reach(f,k,a1,a[5:8],a[8:11],a[11:14],a[14],a[15])
        d=M.T@f['arm'+k][1][:,1]
        # Let the ferrule roll round the rim as the frame tips forwards.
        loc=smooth((.76-d[0]*s)/.48)*.010+.001+.004*smooth((p-25)/40)
        loc+=.0085*smooth((d[2]-.015)/.26)+.008*smooth((d[1]-.135)/.16)
        if loc:
            reach(f,k,a1+M[:,0]*s*loc,a[5:8],a[8:11],a[11:14],a[14],a[15])
    return f
def pose(n,t=0):
    if n.startswith('melt'):return solve(melt(int(n[4]),int(n[5]),t))
    j=list(DUR).index(n)
    return solve(controls(j//2,t,j%2),n,t)

def stress(n,data):
    """Additional control tests. No additional actions in the product."""
    if n=='apart':
        f=bind.copy()
        for j,x,y,g in [('barT',-.047,.252,1),('barB',.045,-.304,3),('barL',-.438,-.044,5),('barR',.457,.038,-4),('cross',.126,-.174,6),('seed',-.307,-.171,103),('spout',.029,-.015,10)]:
            f[j]=(v(x,y,0),(rz(g)@rx(-70 if j=="spout" else -90))@bind[j][1])
        for k,s in SIDES.items():
            a=v(s*.689,.304,.0);u=unit(v(.09*s,-1,0))
            link(f,'leg'+k,a,a+u*.288);link(f,'shin'+k,a+u*.288,a+.569*u)
            r0=v(-s*.462,.535*s,0)
            M=rz(1*s)@ry(-90*s)
            u=M@-Z
            for seg,l in [('arm',.446),('fore',.4),('tip',T)]:
                r1=r0+l*u
                link(f,seg+k,r0,r1,90)
                r0=r1
        settle=[['leg'+k,'shin'+k] for k in SIDES]+[['arm'+k,'fore'+k,'tip'+k] for k in SIDES]+[[n] for n in ('barT','barB','barL','barR','cross','spout','seed')]
    elif n=='belly':
        c=controls(1,0);c['base']=v(0,0,.114,90,0,0);c['seed']=v(0,4,0)
        f=solve(c)
        for k,s in SIDES.items():
            a=v(s*.226,.438,.121);end=v(.323*s,1.623,.092)
            mid=mix(a,end,.5)+.024*Z
            link(f,'leg'+k,a,mid);link(f,'shin'+k,mid,end)
            a=f['arm'+k][0]+.014*s*X
            end=v(.688*s,-1.668,.102)
            reach(f,k,a,end,-Y,s*X,.245,s*28)
        settle=[list(bind)[1:]]
    elif n=='raised':
        f=pose('towers',22);a=f['legR'][0]+v(.086,-.042,-.025)
        b=a+v(.303,-.607,.221)
        link(f,'legR',a,b)
        link(f,'shinR',b,b+v(.154,.244,-.517))
        settle=[]
    else:
        f=pose('towers',11);a=f['armR'][0]+v(.019,-.008,0)
        link(f,'armR',a,a-2.145*Y,74)
        link(f,'foreR',a-2.145*Y,a-4.125*Y,74)
        link(f,'tipR',a-4.125*Y,a-4.3*Y,74)
        settle=[]
    if settle:
        from proof import skin
        P=skin(data,f)
        for cluster in settle:
            ids=[list(bind).index(j) for j in cluster]
            z=P[data[1][:,ids].sum(1)>.5,2].min()
            for j in cluster:f[j]=(f[j][0]-z*Z,f[j][1])
    return f
