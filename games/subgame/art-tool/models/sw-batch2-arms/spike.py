from brush import *
import forge as F
from math import tau
def metal(b):
    x,y=b.x,b.y
    v=10*x+.034*b.rag+.05*b.flow
    u=v%1;j=v.astype(int)%10
    # different widths in the stock and off-centre flats left by the file
    value=np.array([102,220,78,41,143,223,142,52,161,225])[j]
    value=value+17*b.flow+9*b.fiber+b.ink*.8
    value-=go(.45-y,.24,.36)*22
    value-=band(u,.15+.28*y,.43+.26*y,.06)*17
    value+=23*go(u-.18*b.flow,.71,.05)
    cold=(b.wash*.51+b.grit*.43+b.rag*.41)
    value=mix(value,236+9*b.rag,go(.11-u+.064*b.fiber,.04,.053)*go(cold,-.36,.36))
    value=mix(value,50+b.ink,go(u,.941,.07)*go(cold,.12,.4))
    # deep root scale, chipped where the file first bit
    t=.18+.036*b.wash+.023*b.rag+.03*sin(24*x)+.09*sin(63*x+4)
    rough=86+27*cos(x*tau*3)+b.ink*1.38+24*b.fine
    value=mix(value,rough,go(t-y,0,.029))
    value+=stripe(t,y,.008,.02)*57
    value-=go(.075-y,0,.096)*59
    rng=np.random.default_rng(67)
    for k in range(44):
        a,c=rng.random(2)
        m=b.dab(a,c,.014+rng.random()*.037,rng.uniform(.002,.014),rng.uniform(.6,.96),.52)
        value+=m*(rng.choice([-1,1])*rng.uniform(19,45))
    value-=go(u,.63,.07)*np.isin(j,[2,6,9])*42
    value=mix(value,240+b.ink*.42,go(y+.023*b.rag,.917,.18)*.84)
    return value
def binding(b):
    x,y=b.x,b.y
    h=y+.014*b.rag
    z=97+20*sin(x*4*pi)+b.ink*1.3+24*b.flow+31*b.rag
    z+=go(y,.89,.14)*20
    z=mix(z,34+12*b.rag,band(h,.14,.94,.045))
    z+=stripe(h,.1,.015,.028)*48
    for i,(mid,w,tilt,phase,light) in enumerate([
      (.21,.098,-.07,0,67),(.32,.076,-.12,.11,57),(.429,.088,.11,.2,82),(.55,.08,.04,.19,60),
      (.706,.116,.09,.6,72),(.856,.095,.08,.23,62),(.68,.063,.25,.3,64),(.399,.042,-.16,-.1,96),
      (.495,.094,-.294,.47,89),(.87,.029,-.04,.35,108)]):
        arc=tau*(x+phase)
        d=(y-mid+tilt*sin(arc)+.017*cos(arc*3)+.009*b.rag+.004*b.fiber)/w
        q=noise(x*25,d*5,i)
        ink=light+16*b.wash+9*b.grit+11*q+18*noise(x*9,d*2,i)+7*b.fine+17*sin(tau*(x-.42))
        ink+=25*g((d-.51)*2)-33*g((d+.76)*3.3)
        ink+=59*stripe(d,.83,.096,.17)*go(q,-.31,.44)
        ink+=27*stripe(d,-.28,.06,.16)*go(q,-.1,.37)
        ink+=27*g(near(x,.77)*9)+21*g(near(x,.23)*14)
        z=mix(z,12,stripe(d,.0,1+.019/w,.014/w))
        ink+=37*stripe(d,-.57,.052,.13)*go(q,.17,.6)
        ink+=14*b.fine
        z=mix(z,ink,stripe(d,0,1,.008/w))
    # tensioned loose strand pulled back through the crossing
    for s in (0,.013):
        d=x-.52-.087*sin(5*y)+s+.002*b.rag
        mask=band(y,.36+s*11,.857,.016)
        z=mix(z,19,stripe(d,0,.009,.005)*mask)
        z=mix(z,151+28*b.wash,stripe(d,.001,.003,.004)*mask)
    return z
def end(b):
    r,t=b.round()
    u=b.x+.3*b.y+.043*b.rag
    z=113+b.ink*1.4+34*cos(10*t)+b.rag*47
    z-=42*stripe(u,.74,.052,.04)+32*stripe(u,.5,.08,.06)
    z+=stripe(r+.063*b.rag,.84,.08,.13)*72
    z+=go(u,.61,.048)*39
    return z
def build():
    a=Sheet(17)
    a.cut(0,5,5,502,268,metal)
    a.cut(1,5,283,388,224,binding)
    a.cut(2,403,283,104,104,end)
    sew(a,1,1,1,8)
    b=F.Body('spike',a);n=10
    prev=None
    for j,(h,r) in enumerate([(-118,21),(-102,25),(-85,23.5),(-73,26),(-47,23),(-22,25),(0,23),(27,24),(48,25),(57,21.5),(81,21),(163,16),(278,8)]):
        row=[]
        for i in range(n):
            t=tau*i/n
            if j==0:y=[-115,-120,-112,-116,-109,-117,-120,-116,-110,-119][i]
            elif j<=2:y=h+3*cos(t*4)
            elif j<=9:y=h+4*sin(2*t+j)
            else:y=h+8*sin(t*2)+7*cos(t*3)
            rr=r+(sin(4*t+j*.73)*1.1+cos(3*t+j*.47)*1.35)*(1.6 if j<2 else .8 if j<10 else .55)
            angle=t+.12*sin(t*3+.6)*(j>=9)+.06*sin(t*2+j*.67)
            row.append(b.vert(rr*sin(angle)+2*max(0,j-9)/3,y,-rr*cos(angle)*.965))
        if j==0:
            c=b.vert(1,-111,2)
            uv=F.disc(n,.487)
            for i in range(n):b.face([row[i-1],row[i],c],2,[uv[i-1],uv[i],(.5,.5)])
        elif j<=9:b.bridge(prev,row,1,(last+118)/175,(h+118)/175)
        else:b.bridge(prev,row,0,(last-57)/283,(h-57)/283)
        prev=row;last=h
    p=b.vert(2,340,1)
    for i in range(n):
        b.face([prev[i],prev[(i+1)%n],p],0,[(i/n,221/283),((i+1)/n,221/283),((i+.5)/n,1)])
    return [b.fix()]
