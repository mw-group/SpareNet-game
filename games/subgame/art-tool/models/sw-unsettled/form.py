"""The Unsettled | section drawings in mm, in Blender axes."""
import math
import elder
import numpy as np
from math import pi,cos,sin,sqrt
def v(*a):return np.array(a,float)
X,Y,Z=np.eye(3)
def blend(a,b,t):return a+(b-a)*t
def unit(a):return a/max(1.e-9,np.linalg.norm(a))
def ease(x):
    u=min(1,max(0,x))
    return u*u*(3-2*u)
def pair(a,b,r):return {a:1-r,b:r}
side={'L':1,'R':-1}
bones={}
def bone(name,parent,p,q):bones[name]=(parent,p/1000,q/1000)
bone('root',None,0*Z,-160*Y)
parent='root'
for n,p,q in [('hips',(0,0,900),(0,-5,1070)),('spine',(0,-5,1070),(0,6,1255)),('chest',(0,6,1255),(0,-25,1450)),('neck',(0,-25,1450),(0,-82,1554)),('head',(0,-82,1554),(-27,-96,1730))]:
    bone(n,parent,v(*p),v(*q));parent=n
for k,s in side.items():
    a=v(s*175,-3,1417+6*s);e=v(s*243,-12,1120+6*s);w=v(s*327,-62,862+6*s)
    bone('shoulder'+k,'chest',v(32*s,1,1426),a)
    bone('arm'+k,'shoulder'+k,a,e)
    bone('fore'+k,'arm'+k,e,w)
    bone('hand'+k,'fore'+k,w,w+v(54*s,-25,-356))
    h=v(88*s,0,900);knee=v(s*110,-29+s*14,504);ankle=v(126*s,5+s*28,94)
    bone('leg'+k,'hips',h,knee)
    bone('shin'+k,'leg'+k,knee,ankle)
    bone('foot'+k,'shin'+k,ankle,v(151*s,-178+s*28,20))
bone('flakeA','chest',v(-26,131,1400),v(-134,171,1312))
bone('flakeB','chest',v(110,82,1475),v(197,108,1390))

class Body:
    def __init__(m):
        m.p=[];m.w=[];m.param=[];m.face=[];m.seam=set();m.zone=[];m.tag=[];m.lift=[]
    def point(m,p,w,t):
        m.p.append(np.array(p)*.001);m.w.append(w);m.param.append(np.asarray(t,dtype=float));return len(m.p)-1
    def f(m,idx,zone,label=None):
        m.face.append(list(idx));m.zone.append(zone);m.tag.append(label)
    def cut(m,*line):
        for a,b in zip(line,line[1:]):m.seam.add(tuple(sorted((a,b))))
    def ringcut(m,r):m.cut(*r,r[0])
    def sew(m,r,q,zone,level,cuts=(),skip=()):
        for j in range(len(q)):
            l=(j+1)%len(q)
            if j not in skip:m.f([r[j],r[l],q[l],q[j]],zone,(zone,level,j))
            if j in cuts:m.cut(r[j],q[j])
    def peel(m,zone,i,j,delta,push,skew=0,loose='',bark=False):
        # Raise a tapered shard from a quad, keeping the hinge and undercut in the same skin
        index=m.tag.index((zone,i,j))
        a,b,c,d=m.face[index]
        if zone.startswith(('leg','arm')):a,b,c,d=d,c,b,a
        A,B,C,D=(m.p[x] for x in [a,b,c,d])
        W={};center=np.mean([m.param[x] for x in (a,b,c,d)],0)
        for x in (a,b,c,d):
            for n,t in m.w[x].items():W[n]=W.get(n,0)+t*.25
        if loose:W={loose:1}
        top=(A+B)*.5;low=(C+D)*.5
        tip=top+np.array(delta)*.001
        ridge=blend(top,low,.56)+np.array(push)*.001
        param=lambda t:blend(m.param[a],m.param[b],t)
        e=m.point((tip+(A-B)*(.08 if not bark else .17))*1000,W,param(.25)+[0,skew,0,0])
        f=m.point((tip+(B-A)*(.13 if not bark else .27)+(low-top)*.26)*1000,W,param(.8)+[0,skew,0,0])
        g=m.point(ridge*1000,W,center)
        m.face[index]=[a,b,f,e]
        for q in [[a,e,g],[e,f,g],[f,b,g],[b,c,g],[c,d,g],[d,a,g]]:m.f(q,zone)
        m.lift.append((index,len(m.face)-6,[a,b,c,d,e,f,g]))
        if bark:
            for q in range(index,index+1):m.zone[q]='under'
            # The sides turn from clay into the dark underside in the bake.
        return (e,f,g)
    def finish(m):
        # smooth transitions at the yoke and pelvis along mesh edges
        links=[set() for p in m.p]
        for f in m.face:
            for a,b in zip(f,f[1:]+f[:1]):links[a].add(b);links[b].add(a)
        for rep in range(3):
            ww=[]
            for j,p in enumerate(m.p):
                x,y,z=p
                if (.77<z<1.03 and abs(x)<.20 or 1.285<z<1.505) and not any(n.startswith('flake') for n in m.w[j]):
                    w={}
                    for a in [j,*links[j]]:
                        for n,t in m.w[a].items():
                            if not n.startswith('flake'):w[n]=w.get(n,0)+t*(.6 if j==a else .4/max(1,len(links[j])))
                else:w=m.w[j]
                w=dict(sorted([(k,x) for k,x in w.items() if x>1.e-6],key=lambda x:-x[1])[:4]);ww.append({k:t/sum(w.values()) for k,t in w.items()})
            m.w=ww
        m.p=np.array(m.p);m.param=np.array(m.param)
        return m

def sculpt():
    m=Body()
    T=[]
    # z, half-breadth, front, back, lateral shift
    sections=[(865,171,-108,120,-1),(906,174,-116,124,-1),(963,163,-119,111,1),
        (1031,142,-110,103,6),(1097,125,-98,98,10),(1147,120,-97,90,8),
        (1208,122,-101,105,2),(1263,137,-106,124,-3),(1321,141,-105,131,-5),
        (1364,148,-100,131,-4),(1419,170,-94,113,-2),(1456,164,-79,81,0),
        (1475,106,-80,54,0),(1499,60,-101,18,-1),(1517,48,-124,-7,-1)]
    for i,(z,rad,front,back,shift) in enumerate(sections):
        r=[]
        for j in range(20):
            t=pi*j/10;u=sin(t);h=cos(t)
            x=rad*u+shift
            y=(front+back)*.5-(back-front)*.5*h
            zz=z
            if i==0:zz-=29*h**6
            if 0<i<12:
                # The crust follows the diagonal fall of the hair, accumulating on the far hip.
                fold=8*sin(t*4-i*.72)+4*sin(t*7+.5*i)
                x+=fold*u;y-=fold*h
                zz+=10*sin(1.3*i+3*t)+9*u
                if h<0:
                    y+=max(0,-h)**2*(14+10*cos(i*2.37+5*t))
                if i>7: zz-=17*abs(u)**5
                if i in (8,9,10) and abs(u)>.92: x*=.94
                if i==11: zz+=9*u+2*h*h;zz=min(zz,1461+11*u)
            if i in (12,13):
                zz+=11*u-2*max(0,h)
                y+=8*u
            if i<6:w=pair('hips','spine',ease((zz-974)/195))
            elif i<12:
                w=pair('spine','chest',ease((zz-1150)/180))
                if i>=8:w=pair('chest','shoulder'+('L' if x>0 else 'R'),ease((abs(x)-48)/118)*[.13,.46,.77,.73][i-8])
            else:w=pair('chest','neck',ease((zz-1450)/73))
            r.append(m.point([x,y,zz],w,[u,zz,h,0]))
        if i:
            holes=[4,5,14,15] if 9<=i<=11 else []
            m.sew(T[-1],r,'trunk',i,() if holes else (5,15),holes)
        T.append(r)
    m.ringcut(T[-1])
    # Portrait in its own gently drooping frame
    H=[]
    for i in range(13):
        r=[]
        for j in range(20):
            p=elder.skull(i,j)
            u,h=sin(j*pi/10),cos(j*pi/10)
            w=pair('neck','head',ease((i+.7)*.44)) if h<.51 and i<2 else {'head':1}
            r.append(m.point(p,w,[u,p[2],h,i]))
        m.sew(H[-1] if i else T[-1],r,'head',i,(5,15))
        H.append(r)
    m.ringcut(H[-1])
    pole=m.point([-28,-113,1750],{'head':1},[0,1750,0,13])
    for j in range(20):m.f([pole,H[-1][j],H[-1][(j+1)%20]],'head')
    # crotch saddle and the two continuous leg strips
    cross=m.point([0,3,785],{'hips':1},[0,785,0,0]);m.cut(T[0][0],cross,T[0][10])
    for k,s in side.items():
        leg='leg'+k;shin='shin'+k;foot='foot'+k
        ix=lambda j:(j*s)%20
        last=[T[0][ix(t)] for t in range(11)]+[cross]
        m.ringcut(last)
        for i,(z,x0,y0,rx,rf,rb) in enumerate([
            (807,89,1,84,101,111),(770,91,-1,81,93,98),(701,96,-13,79,87,89),
            (628,101,-18,73,77,79),(555,106,-25,54,65,61),(511,110,-30,49,57,54),
            (471,113,-20,45,49,54),(420,117,-10,49,49,68),(365,122,-2,52,49,61),
            (300,126,7,41,45,51),(223,128,10,31,35,36),(150,127,9,26,31,30),
            (101,126,7,31,39,38),(70,127,5,33,82,49),(46,131,-31,41,131,92),
            (28,136,-59,49,127,119),(4,136,-59,48,125,115)]):
            r=[]
            for j in range(12):
                t=(j-2)*pi/6;u,h=sin(t),cos(t)
                x=x0+rx*u;y=y0-(rf if h>=0 else rb)*h;zz=z
                if i<4:
                    zz+=(-8+22*abs(h))*min(1,(4-i)/3)-max(0,-u)*[13,25,16,7][i]
                    zz+=10*sin(j*1.9+2*s+i)
                    x+=4*sin(4*t+i)*abs(h)
                    if i==0 and u<-.5:x+=7
                if i in (6,7,8,9):
                    zz+=8*sin(t*2-i+s);x+=3*sin(t*3+s)
                if i>=12:
                    x+=max(0,-y-13)*(.195 if s==1 else .155)
                    x+=u*rx*h*.14
                    if i>=13:zz-=max(0,h)**2*[13,17,9,3][i-13]
                    if i==16:zz=0 if h>.1 or h<-.5 else (4 if u>0 else 11)
                if i<=2:w=pair('hips',leg,[.50,.72,.92][i])
                elif i<10:w=pair(leg,shin,blend(ease((570-z)/129),min(1,max(0,(644-z)/278)),ease((.63-h)/1.1)))
                else:w=pair(shin,foot,ease((171-z)/109))
                y+=s*28*ease((900-zz)/780)
                r.append(m.point([s*x,y,zz],w,[u,zz,h,i]))
            m.sew(last,r,leg,i,(5,11))
            if i==12:m.ringcut(r)
            last=r
        m.ringcut(r);m.f(r,'sole')
        arm='arm'+k;fore='fore'+k;hand='hand'+k
        last=[T[8][ix(j)] for j in (4,5,6)]+[T[i][ix(6)] for i in (9,10)]+[T[11][ix(j)] for j in (6,5,4)]+[T[i][ix(4)] for i in (10,9)]
        m.ringcut(last)
        A,E=[p*1000 for p in bones[arm][1:]];W=bones[fore][2]*1000
        # The rim of the scoop is slightly rolled towards the palm, with a single broad cutting edge.
        for i,(d,width,front,back) in enumerate([
            (35,53,65,63),(83,59,61,58),(139,47,47,49),(214,38,40,44),(266,32,35,38),
            (306,32,34,37),(341,36,40,39),(404,40,44,40),(483,31,35,33),
            (544,29,31,31),(577,35,34,31),(619,54,36,33),(683,105,38,36),
            (768,144,34,34),(818,150,31,29),(873,132,26,23),(917,91,18,16),(933,48,11,11)]):
            r=[]
            if d<306:c=blend(A,E,d/306)
            elif d<577:c=blend(E,W,(d-306)/271)
            else:c=W+v(s*min(57,(d-577)*.239),-min(28,(d-577)*.12),577-d)
            for j in range(10):
                t=(j-1)*pi/5;u=-cos(t);h=-sin(t)
                x=c[0]*s+width*u;y=c[1]-(front if h>0 else back)*h;zz=c[2]
                if i<3:
                    f=[.91,.38,0][i]
                    zz+=f*(79*u-8)
                    x+=f*(21-24*max(0,u))
                    y-=h*7*f
                    if i==0:
                        zz-=30*max(0,u)**1.9
                        x-=10*max(0,u)
                        old=m.p[last[j]]*1000
                        x=blend(x,old[0]*s+16,.74*max(0,-u))
                        zz=blend(zz,old[2]-19,.85*max(0,-u))
                if i<3 and u<-.45:
                    x=[161,167,172][i]+(u+1)*37
                    zz=[1311,1294,1271][i]+6*s+(1+u)*37
                if 3<=i<=11:zz+=width*u*.24
                if i>=11:
                    # keep the blade 300 mm across, measured on its canted face
                    x-=u*width*(1-1/sqrt(1+(.32 if s==1 else .21)**2))
                    vskew=(d-577)/356
                    zz+=(10+12*cos(vskew*pi))*u+6*h*(s*.5)-2*abs(u)
                    if i==17:zz=W[2]-356+2*u*u
                    x+=(-30*ease((d-840)/92)+7*sin(vskew*pi*2)*s)
                    y+=u*u*(22 if i<16 else 7)*vskew - 11*h**2*(1-vskew)
                    y+=u*width*(.32 if s==1 else -.21)
                    y+=(-37 if s==1 else 19)*vskew
                    x+=s*14*sin(vskew*pi)
                    zz+=10*u*(s+.5)*vskew if i<17 else 0
                if i<3:w=pair('shoulder'+k,arm,[.42+.10*u,.82,1][i])
                elif i<8:w=pair(arm,fore,ease((d-243)/123))
                else:w=pair(fore,hand,ease((d-496)/152))
                r.append(m.point([x*s,y,zz],w,[u,d,h,i]))
            m.sew(last,r,arm,i,(1,6))
            last=r
        m.ringcut(r);m.f(r,'palm')
    return m

def model():
    m=sculpt()
    for name,i,j,d,p,k in [
        ('trunk',10,10,(-71,30,-60),(-30,43,1),'flakeA'),
        ('trunk',11,7,(88,48,-26),(32,45,27),'flakeB'),
        ('trunk',7,11,(-52,44,-48),(-29,52,7),''),
        ('trunk',5,10,(-38,53,-47),(-17,47,-6),''),
        ('trunk',3,13,(-52,23,-31),(-33,17,0),''),
        ('armL',2,5,(39,24,-46),(30,5,0),''),
        ('armR',2,6,(-31,-12,-39),(-26,-12,0),''),
        ('legR',3,4,(-22,-18,-64),(-30,-10,-9),''),
        ('legL',2,5,(25,7,-53),(32,4,-12),''),
        ]:
        m.peel(name,i,j,d,p,loose=k,bark=True)
    elder.grasses(m)
    from drape import settle
    m.finish()
    elder.old_bones(m)
    settle(m)
    return m
