from brush import *
import forge as F
from math import tau
def dish(b,inside):
    r,t=b.round()
    noise1=noise(t*8,b.y*11,b.k)
    q=r+.02*b.rag
    beat=noise(t*3,r*4,b.k+1)+.61*noise1
    shadow=sin(t-.77)
    if inside:
        z=115+40*shadow+20*beat+b.ink
        z+=go(.47-q,0,.065)*29
        z-=stripe(q,.67,.046,.09)*23
        z-=go(q,.73,.05)*45
        z+=stripe(q,.37,.016,.048)*36
    else:
        z=83+18*beat+28*shadow+b.ink
        z+=go(q,.77,.16)*51
        z=mix(z,56+b.ink,go(.35-q,0,.028))
        z-=stripe(q,.37,.035,.042)*36
        z+=stripe(q,.45,.023,.06)*58
        z-=stripe(q,.837,.023,.047)*66
    z=mix(z,223+b.ink,go(q,.859,.038))
    z+=23*go(q,.93,.04)
    z-=stripe(q,.94,.064,.03)*go(beat,.63,.19)*64
    return z
def beam(b):
    x=b.x;y=b.y
    u=x+.01*b.rag+.017*b.flow
    z=45+b.ink*.69+12*b.flow+14*b.fiber
    z+=band(u,.15,.46,.036)*42+band(u,.74,.94,.033)*20
    z+=stripe(u,.71,.052,.024)*45
    z=mix(z,188+.83*b.ink,stripe(u,.50,.03,.025)*go(b.flow+b.wash,-.35,.4))
    z+=stripe(u,.045,.029,.022)*92*go(b.flow+.66*b.wash,-.5,.49)
    z=mix(z,203+b.ink,stripe(u,.833,.031,.019)*go(b.cloud+.52*b.rag,-.43,.35))
    z=mix(z,170+b.ink,stripe(u,.333,.026,.027)*go(b.wash,-.35,.34))
    z-=band(y,.13,.33,.09)*19
    z+=stripe(y,.012,.006,.009)*88
    for i in range(14):
        mid=.452+i*.037
        d=y-mid+.0025*b.rag+.014*(x-.725)*cos(i*5)
        h=.59 if i%4==0 else (.66 if i%2==0 else .71)
        m=band(x,h,.914,.057)
        z=mix(z,18,stripe(d,0,.006,.003)*m)
        z=mix(z,236+.5*b.ink,stripe(d,.002,.0036,.0028)*m)
        d2=y-mid-.002*b.rag
        z+=stripe(d2,.001,.003,.003)*band(x,.08,.23 if i%3 else .31,.04)*101
    z=mix(z,22+b.ink*.45,go(y,.964,.008))
    z+=stripe(y,.97,.004,.004)*143
    z+=stripe(y,.991,.006,.008)*74
    return z
def poise(b):
    x=b.x;y=b.y;v=x+.006*b.rag
    z=131+49*sin(tau*x-2.6)+b.ink*1.11+b.fiber*16+b.flow*25
    z-=go(.28-y,0,.048)*55
    z+=go(y,.72,.05)*43
    z+=stripe(v,.22,.051,.025)*42
    z+=stripe(v,.667,.036,.019)*54
    z-=stripe(v,.84,.023,.016)*34
    z=mix(z,43+23*b.rag,go(abs(y-.5),.41,.016))
    z+=stripe(abs(y-.5)+.011*b.rag,.378,.016,.018)*76
    z=rivet(z,b,.5,.49,6)
    return z
def chain(b,k):
    x=b.x;y=b.y
    L=y*12+sin(k*4)
    v=abs((L+.5)%1-.5)
    dx=near(x,.51+.1*cos(pi*L))
    r=sqrt((dx/.33)**2+(v/.48)**2)
    z=31+14*b.fiber+b.ink*.67+24*go(x,.68,.06)
    z+=120*stripe(r,.78,.18,.21)
    z+=51*stripe(r,.78,.18,.21)*go(dx,.02,.09)
    z+=stripe(x,.14,.062,.043)*84
    z+=stripe(x,.84,.053,.07)*107*go(b.wash+.68*b.rag,-.48,.56)
    z=mix(z,28+b.ink,stripe(v,.467,.071,.029))
    z+=stripe(v,.4,.019,.04)*101
    return z
def hook(b):
    z=44+.7*b.ink+19*b.flow+22*b.fiber+51*band(b.x,.11,.37,.08)
    z+=stripe(b.x+.014*b.rag,.81,.04,.058)*144*go(b.grit,-.58,.26)
    z+=stripe(b.x,.22,.065,.043)*72
    z+=stripe(b.y,.042,.014,.021)*104
    return z
def build():
    a=Sheet(292)
    a.cut('shaft',5,5,116,502,beam)
    a.cut('out',131,5,232,232,dish,False)
    a.cut('in',131,247,232,232,dish,True)
    a.cut('caps',131,489,232,18,lambda b:46+b.ink)
    a.cut('weight',373,5,134,125,poise)
    a.cut('hook',373,140,134,128,hook)
    for i in range(3):a.cut(i,373+48*i,278,38,229,chain,i)
    for key in ['shaft','hook','weight',0,1,2]:sew(a,key,key,1,5)
    return [state(a,j) for j in (False,True)]
def state(a,swung):
    b=F.Body('swung' if swung else 'still',a)
    old=None
    for h,r in [(-220,12),(78,12),(93,32),(128,31),(141,24),(147,12),(620,12)]:
        row=F.ring(b,6,h,r*1.15,d=r)
        if old is None:b.face(row,'out',[(.06+.035*sin(i*tau/6),.94+.035*cos(i*tau/6)) for i in range(6)])
        elif h<=147 and h>78:b.bridge(old,row,'weight',(last-78)/69,(h-78)/69)
        else:b.bridge(old,row,'shaft',(last+220)/840,(h+220)/840)
        old=row;last=h
    if swung:
        path=[(643,1,10),(655,21,9),(676,18,9),(679,-2,8),(667,-21,8),(650,-21,6.9)]
    else:
        path=[(639,23,10),(636,64,9),(616,82,9),(586,78,8),(578,53,8),(597,37,6.9)]
    pp=np.array([(620,0)]+[(y,z) for y,z,r in path])
    for i,(y,z,r) in enumerate(path):
        dy,dz=pp[min(i+2,6)]-pp[i]
        theta=np.arctan2(dz,dy)
        if swung:
            row=[b.vert(z+r*1.16*sin(tau*j/6)*cos(theta),y-r*1.16*sin(tau*j/6)*sin(theta),-r*cos(tau*j/6)) for j in range(6)]
        else:
            row=[b.vert(r*1.16*sin(tau*j/6),y+r*cos(tau*j/6)*sin(theta),z-r*cos(tau*j/6)*cos(theta)) for j in range(6)]
        b.bridge(old,row,'hook',i/6,(i+1)/6);old=row
    b.face(row,'out',[(.06+.037*sin(i*tau/6),.06+.037*cos(i*tau/6)) for i in range(6)])
    if swung:
        yy=1130;zz=27
        start=[(0,628,18.75),(13,686.7,0),(-14,686.5,0)]
    else:
        yy=611;zz=480.35
        start=[(0,601,89.55),(8,618,90),(-8,618,90)]
    # Each chain ends in a bearing point on a ridge of the hook.
    def seat(ids,i):
        if swung:
            k,u,v,f=[(3,39,45,.35),(4,56,62,.16),(4,62,68,.12)][i]
        else:
            k,u,v,f=[(0,54,60,.65),(1,54,55,.27),(4,54,59,.27)][i]
        seatpoint=(1-f)*np.array(b.v[u])+f*np.array(b.v[v])
        seatpoint[1 if swung and i else 2]+=.012
        b.v[ids[k]]=tuple(seatpoint)
    for i,(o,phase) in enumerate(zip(start,[0,1,-1])):
        angle=phase*tau/(6 if swung else 3)
        p=(102*sin(angle),yy-102*cos(angle),zz-7.5 if swung else zz)
        direct=np.array(p)-o;direct=direct/np.linalg.norm(direct)
        m=np.cross([1,0,0],direct);m/=np.linalg.norm(m);n=np.cross(m,direct)
        def cross(pos,flat=False):
            vs=[]
            for j in range(5):
                t=tau*j/5
                v=pos+7.5*(m*cos(t)+n*sin(t))
                if flat and not swung:v-=direct*(v[2]-(zz-1.25*(1-cos(t))))/direct[2]
                if flat and swung and j==0:v[2]=zz
                vs.append(b.vert(*v))
            return vs
        l=cross(o);r=cross(p,True);seat(l,i)
        b.bridge(l,r,i,0,1)
        for j,q in enumerate([l,r]):
            b.face(q,'caps',[(.075+.17*(i*2+j)+.039*sin(tau*h/5),.5+.43*cos(tau*h/5)) for h in range(5)])
    old=None
    for j,(r,h,d) in enumerate([(59,48,.36),(110,0,.498),(94,0,.42),(55,33,.23)]):
        row=[b.vert(r*sin(i*tau/12),yy-r*cos(i*tau/12),zz+h) for i in range(12)]
        uv=F.disc(12,d)
        if j==0:b.face(row,'out',uv)
        else:b.link(old,row,'out' if j==1 else 'in',prev,uv)
        old=row;prev=uv
    b.face(row,'in',uv)
    return b.fix()
