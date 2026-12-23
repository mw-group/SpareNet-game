from math import *
import numpy as np
def norm(v):return v/np.linalg.norm(v)
def band(u,w,v,h):
    return [(u,v),(u,h),(w,h),(w,v)]
def shelluv(u,v):
    return (801+214*u,351+240*v)
def fit(m,lo,hi,start=0):
    p=np.array(m.P[start:])
    p=lo+((p-p.min(0))/np.ptp(p,axis=0))*(np.array(hi)-lo)
    m.P[start:]=list(p)
def snail(Clay):
    m=Clay('snail',240)
    a=norm(np.array([-.76,.28,.59]))
    u=norm(np.array([0,-1,0])+a*a[1])
    v=np.cross(a,u)
    center=np.array([-.02,-.025,.505])
    rings=[]
    # Whorl cross-sections from columella to apex. A sinusoidal shift opens the shoulder
    profile=[(-.543,.21,.607),(-.39,.436,.514),(-.115,.586,.337),(.12,.478,.117),(.212,.343,.012),(.349,.368,.332),(.473,.194,.038),(.585,.212,.338)]
    for j,(s,r,tx) in enumerate(profile):
        R=[]
        for i in range(12):
            t=tau*(i-1.5)/12
            axial=s+.078*sin(t+.58*j)
            radius=r*(1+.055*cos(t+.9*j)+.025*cos(3*t-.42*j))
            q=center+a*axial+(u*cos(t)+v*sin(t))*radius
            R.append(None if j in (1,2) and i in (1,2) else m.pt(q))
        if rings:
            for i in range(12):
                if j<=3 and i<=2:continue
                k=(i+1)%12
                faces=[rings[-1][i],rings[-1][k],R[k],R[i]]
                y0=(i-4)%12/12
                m.quad(faces,[shelluv(x,y) for x,y in band(profile[j-1][2],tx,y0,y0+1/12)])
        rings.append(R)
    # closed ends
    for j,tip,reverse in [(0,-.601,True),(7,.889,False)]:
        cen=m.pt(center+a*tip)
        for i in range(12):
            f=[rings[j][i],rings[j][(i+1)%12],cen]
            y=(i-4)%12/12
            if reverse:
                m.put(f[::-1],[shelluv(.456,y+1/24),shelluv(.607,y+1/12),shelluv(.607,y)])
            else:
                def apex(q):return (974+39*cos(tau*q),974+39*sin(tau*q))
                m.put(f,[apex(y),apex(y+1/12),(974,974)])
    # continuous rolled cream rim, flared at the right lip
    R=rings[0][:4]+[r[3] for r in rings[1:4]]+rings[3][2::-1]+[rings[j][0] for j in [2,1]]
    for k,(rx,rz,Y) in enumerate([(.331,.276,-.58),(.256,.199,-.608)]):
        B=[]
        for i in range(12):
            t=tau*i/12 - .148
            x=.099+rx*cos(t)+.052*sin(t)
            z=.433+rz*sin(t)-.018*cos(t*2+.25)
            y=Y+.052*sin(t+.66)+.037*cos(t*2-.12)
            B.append(m.pt(x,y,z))
        m.belt(R,B,lambda i:[shelluv(x,y) for x,y in band([.653,.797][k],[.797,.853][k],i/12,(i+1)/12)])
        R=B
    cen=m.pt(.025,-.264,.46)
    for i in range(12):
        m.put([R[i],R[(i+1)%12],cen],[shelluv(.853,i/12),shelluv(.853,(i+1)/12),shelluv(.998,(i+.5)/12)])
    fit(m,[-.677,-.629,.013],[.477,.538,1.098])
    return m

def shells(Clay):
    m=Clay('shells',90)
    # a fan balanced on its hinge
    def fan(x,y,z):return m.pt(x,y-.268*x,z)
    R=[fan(0,.016,.032)]
    for i in range(11):
        a=1.09-i*.218
        R.append(fan(.358*sin(a),.022+.036*cos(a),.058+.355*cos(a)+.009*cos(i*4)))
    R.append(fan(-.255,.014,.15))
    R.insert(1,fan(.255,.014,.15))
    def coord(q):
        x,y,z=m.P[q]
        return (47+x*115,1014-(z-.032)*242)
    M=[fan(.226*sin(t),-.112-.03*cos(t),.043+.233*cos(t)) for t in [1,.52,0,-.52,-1]]

    def tri(*f):m.put(f,list(map(coord,f)))
    A=R[2:13]
    for i in range(5):
        tri(A[2*i],A[2*i+1],M[i])
        if i<4:
            tri(A[2*i+1],A[2*i+2],M[i+1])
            tri(M[i],A[2*i+1],M[i+1])
    tri(A[-2],A[-1],M[-1])
    tri(A[-1],R[-1],M[-1])
    tri(R[1],A[0],M[0])
    contour=R[1:2]+M+[R[-1]]
    for i in range(1,len(contour)):tri(contour[i-1],contour[i],R[0])
    back=fan(0,.094,.214)
    for i in range(len(R)):tri(R[i],R[i-1],back)
    fit(m,[-.327,-.20,.022],[.327,.121,.406])
    # Cockle with a rounded and a pinched valve
    start=len(m.P)
    A=[]
    for j,(z,sz) in enumerate([(.054,.84),(.183,1)]):
        B=[]
        for i in range(6):
            t=tau*i/6
            B.append(m.pt(.655+sz*(.127*cos(t)+.054*sin(t)),-.363+sz*.139*sin(t),z+.025*sin(t)))
        if j:m.belt(A,B,lambda i:[(x,y) for x,y in [(101+76*(i%3)/3,997),(101+76*(i%3+1)/3,997),(101+76*(i%3+1)/3,947),(101+76*(i%3)/3,947)]])
        A=B
        q=m.pt(.65,-.36+.045*j,.287 if j else .012)
        for i in range(6):
            f=[B[i],B[(i+1)%6],q]
            m.put(f if j else f[::-1],[(101+76*(i%3)/3,947 if j else 997),(101+76*(i%3+1)/3,947 if j else 997),(101+76*(i%3+.5)/3,920 if j else 1015)])
    fit(m,[.518,-.51,.012],[.771,-.224,.287],start)
    # A screw shell lying diagonally across the third mark in the sand
    start=len(m.P)
    a=norm(np.array([-.75,.66,-.094]))
    u=norm(np.cross(a,[0,0,1]));v=np.cross(a,u)
    c=np.array([-.406,-.53,.124])
    profile=[(-.131,.151,.802),(-.006,.193,.35),(.167,.127,.08)]
    rings=[]
    for i,(d,r,tx) in enumerate(profile):
        B=[]
        for k in range(5):
            t=tau*k/5+.22*i
            B.append(m.pt(c+a*(d+.028*sin(t))+(u*cos(t)+v*sin(t))*r))
        if i:
            m.belt(rings[-1],B,lambda j:[shelluv(x,y) for x,y in band(profile[i-1][2],tx,j/5,(j+1)/5)])
        rings.append(B)
    tip=m.pt(c+a*.498);end=m.pt(c-.071*a)
    for i in range(5):
        m.put([B[i],B[(i+1)%5],tip],[shelluv(.08,i/5),shelluv(.08,(i+1)/5),shelluv(.69,(i+.5)/5)])
        m.put([rings[0][(i+1)%5],rings[0][i],end],[shelluv(.82,(i+1)/5),shelluv(.82,i/5),shelluv(.998,(i+.5)/5)])
    fit(m,[-.814,-.75,.016],[-.19,-.155,.283],start)
    return m

def drift(Clay):
    m=Clay('drift',90)
    # pentagonal heartwood. Two pairs of missing panels become the branch collars
    rings=[]
    loops=[(-1.658,-.092,.128,.132,.11),(-.863,.054,.248,.204,.095),(-.571,.092,.276,.225,-.112),(.309,-.061,.219,.198,.01),(.635,-.103,.193,.176,.07),(1.737,.18,.397,.084,.29)]
    for j,(x,y,z,r,t) in enumerate(loops):
        R=[]
        for i in range(5):
            a=i*tau/5-pi*.5+t
            q=x+(.065 if j in [0,5] else .027)*sin(i*2.55+j)
            R.append(m.pt(q,y+r*cos(a)*(1+.09*cos(i*4+j)),z+r*sin(a)))
        if j:
            for i in range(5):
                if j==2 and i in (1,2) or j==4 and i in (2,3):continue
                k=(i+1)%5
                b=[rings[-1][i],rings[-1][k],R[k],R[i]]
                m.quad(b,[(801+135*u,10+321*(m.P[p][0]+1.76)/3.62) for p,u in zip(b,[i/5,(i+1)/5,(i+1)/5,i/5])])
        rings.append(R)
    def cut(R):
        n=len(R)
        m.cap(R,lambda i:(292+22*cos(R.index(i)*tau/n),944+22*sin(R.index(i)*tau/n)))
    cut(rings[0][::-1]);cut(rings[-1])
    m.collars=[]
    def limb(index,offset,axis,profile):
        A,B=rings[index:index+2]
        R=A[offset:offset+3]+B[offset:offset+3][::-1]
        m.collars.append([(801+135*(i%5)/5,10+321*(m.P[i][0]+1.76)/3.62) for i in R+[R[0]]])
        axis=norm(np.array(axis))
        v=norm(np.cross(axis,[-1,0,0]))
        u=np.cross(v,axis)
        old=0
        for n,x,y,z,r,dist,sway in profile:
            B=[]
            for i in range(n):
                a=tau*i/n-.56+sway
                B.append(m.pt(np.array([x,y,z])+r*(u*cos(a)+v*sin(a)+axis*.55*cos(2*a+.51))))
            i=k=0
            def twig(s,t):
                return 950+65*s,dist0+159*t
            dist0=9 if index==1 else 175
            while i<len(R) or k<n:
                a,b=R[i%len(R)],B[k%n]
                p,q=twig(i/len(R),old),twig(k/n,dist)
                if (i+1)/len(R)<=(k+1)/n:
                    i+=1
                    m.put([a,R[i%len(R)],b],[p,twig(i/len(R),old),q])
                else:
                    k+=1
                    m.put([a,B[k%n],b],[p,twig(k/n,dist),q])
            R=B;old=dist
        cut(R)
    limb(1,1,[-.49,.51,.61],[(6,-1.085,.469,.688,.060,.81,.12)])
    limb(3,2,[.35,-.49,.89],[(6,.784,-.356,.745,.107,.62,.02),(5,.755,-.567,1.126,.065,1.0,.33)])
    fit(m,[-1.722,-.623,.014],[1.821,.521,1.168])
    return m
