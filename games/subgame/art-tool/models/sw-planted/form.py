"""Cross sections and brush coordinates of The Planted. Z up, facing -Y."""
import numpy as np
from math import sin,cos,pi,sqrt,radians,atan2
from collections import Counter
def a(*p):return np.array(p,float)
X,Y,Z=np.eye(3)
O=X*0
def length(x):return np.linalg.norm(x)
def unit(x):return x/max(length(x),1.e-9)
def mix(x,y,f):return x*(1-f)+y*f
def clamp(x):return max(0,min(1,x))
def smooth(x):
    x=clamp(x)
    return x*x*(3-2*x)
def cross(x,y):return np.cross(x,y)
def axis(x,z):
    x=unit(x);y=unit(cross(z,x))
    return np.stack([x,y,cross(x,y)],axis=1)
def blend(k,l,f):
    f=clamp(f)
    return {k:1-f,l:f}
sides={'R':-1,'L':1}
bones={}
def bone(n,p,b,e):bones[n]=(p,b,e)
bone('root',None,O,Y*.21)
for n,parent,b,e in [
 ('trunk','root',(0,0,.06),(0,0,.325)),('spine','trunk',(0,0,.325),(0,.02,.552)),('chest','spine',(0,.02,.552),(-.036,-.045,.828)),
 ('neck','chest',(-.036,-.045,.828),(-.058,-.25,.94)),('head','neck',(-.058,-.25,.94),(-.06,-.27,1.139))]:
    bone(n,parent,a(*b),a(*e))
for n,end in zip('ABC',[(-.285,-.48,.05),(.15,-.46,.43),(-.30,.44,.20)]):
    bone('grass'+n,'head',a(-.05,-.26,1.081) if n!='C' else a(-.139,.12,.94),a(*end))
arms={}
# stations are arc distances on the three long links, palm and phalanges
links=[.80,.775,.692,.219,.214]
svals=np.r_[0,np.cumsum(links)]
for k,s in sides.items():
    A=a(.395*s,.004,.633 if s>0 else .736)
    E=A+links[0]*unit(a(s*.755,.17 if s<0 else .256,.401-A[2] if s<0 else .355-A[2]))
    B=E+links[1]*unit(a(s*(.58 if s>0 else .5),-.475 if s>0 else -.547,.137-E[2]))
    W=B+links[2]*unit(a(s*(.612 if s<0 else .683),-.319 if s<0 else .079,.093-B[2]))
    D=unit(a(s*.845,-.47 if s<0 else -.155,-.027))
    G=W+D*links[3]
    H=G+unit(D+.38*Z)*links[4]
    arms[k]=[A,E,B,W,G,H]
    parent='chest';u=a(s*.092,0,.759)
    for n,v in zip(('shoulder','arm','mid','fore','hand','fingers'),arms[k]):
        bone(n+k,parent,u,v);u=v;parent=n+k
def bodyweight(z):
    if z<.10:return blend('root','trunk',smooth((z-.037)/.065))
    if z<.42:return blend('trunk','spine',smooth((z-.193)/.218))
    return blend('spine','chest',smooth((z-.43)/.215))
class Skin:
    def __init__(m):
        m.p=[];m.w=[];m.f=[];m.uv=[];m.tex=[];m.sizes={};m.tags=[]
    def vert(m,p,w):
        m.p.append(p);m.w.append({n:q for n,q in w.items() if q>1.e-7})
        return len(m.p)-1
    def panel(m,name,width,height):
        m.sizes[name]=(width,height)
        m.tag=name
    def tri(m,i,j,k,u,v,w,flip=False):
        m.f.append((i,k,j) if flip else (i,j,k))
        m.uv.append((u,w,v) if flip else (u,v,w))
        m.tags.append(m.tag)
    def strip(m,r,t,y,z,flip=False,skip=(),start=0):
        h=len(r)
        for j in range(h):
            l=(start+j)%h;o=(l+1)%h
            if l in skip:continue
            u=(j/h,y); v=((j+1)/h,y); w=((j+1)/h,z);q=(j/h,z)
            if length(m.p[r[l]]-m.p[t[o]])<length(m.p[r[o]]-m.p[t[l]]):
                m.tri(r[l],r[o],t[o],u,v,w,flip);m.tri(r[l],t[o],t[l],u,w,q,flip)
            else:
                m.tri(r[l],r[o],t[l],u,v,q,flip);m.tri(r[o],t[o],t[l],v,w,q,flip)
    def tip(m,r,i,y,z,flip=False,start=0):
        h=len(r)
        for j in range(h):
            m.tri(r[(j+start)%h],r[(j+start+1)%h],i,(j/h,y),((j+1)/h,y),((j+.5)/h,z),flip)
def trunk(m):
    # Base rises in flutes. The nape and the chin occupy opposite sides of one twisted loop.
    rows=[ # mean Z, width, depth front, depth back, dx, dy, tilt, UV
        (-.014,.756,.632,.638,.0,.0,0,0),(.043,.674,.564,.55,.0,.0,0,.082),
        (.139,.517,.416,.448,-.003,.0,.01,.203),(.263,.442,.365,.372,.008,0,.009,.29),
        (.445,.395,.335,.343,.004,0,.034,.431),(.663,.416,.337,.347,0,0,.054,.586),
        (.854,.398,.319,.30,-.012,.0,.066,.737),(.913,.324,.283,.231,-.028,-.019,.058,.833),
        (.948,.24,.205,.169,-.046,-.069,.026,.925),(.936,.176,.139,.123,-.052,-.13,.013,1),
        (.873,.144,.194,.122,-.055,-.189,.006,.108),
        (.854,.142,.218,.141,-.056,-.221,.004,.226),
        (.881,.154,.231,.166,-.055,-.232,.0,.31),
        (.949,.174,.228,.203,-.057,-.232,.006,.462),
        (1.041,.187,.208,.206,-.064,-.218,.007,.638),
        (1.112,.151,.145,.154,-.061,-.221,.005,.80),
        (1.144,.075,.081,.094,-.055,-.224,.0,.937)]
    T=[];n=18
    m.panel('earth',2.88,1.24)
    for i,(z,rx,fr,ba,cx,cy,til,t) in enumerate(rows):
        ring=[]
        for j in range(n):
            th=(j+.5)*pi/9;cs=cos(th);sn=sin(th);front=max(0,-sn)
            # varied scars around the radial skirt, avoid a round footprint
            fold=sin(th*7+.54*i)+.54*sin(th*4-.65*i)+.6*cos(th*9)
            scale=1+fold*([.069,.085,.072,.047,.032,.018,.014,.012][i] if i<8 else .007)
            xx=cx+rx*cs*scale; yy=cy+(fr if sn<0 else ba)*sn*scale
            zz=z-til*cs
            if i in [1,2,3]:zz+=.016*sin(5*th+i)+.009*cos(8*th)
            if i in [4,5,6]:
                xx-=cs**9*[.042,.056,.006][i-4]
                zz+=[.016,.025,.04][i-4]*(sn*sn)
            if i==5:zz-=.105*front**3
            if 6<=i<=14:
                back,fz,sz=[(.89,.688,.852),(.948,.713,.864),(.984,.721,.875),(1.004,.736,.889),(1.014,.749,.899),(1.024,.764,.91),(1.035,.817,.932),(1.046,.912,.973),(1.078,1.019,1.046)][i-6]
                zz=sz*(1-sn*sn)+(back if sn>0 else fz)*sn*sn-til*cs*abs(cs)**3
                if i==6:yy+=.02*front
                if i==7:yy+=.011*front
                if i in (10,11,12,13):yy-=(.057,.065,.062,.048)[i-10]*max(0,sn)
            if i==10:yy-=.024*front**7
            if i==11:yy-=.017*front**10
            if i==12:yy-=.007*front**14
            if i==13:yy-=.023*front**22
            w=bodyweight(z)
            if 4<=i<=7:
                w=blend('chest','shoulder'+('L' if cs>0 else 'R'),smooth((abs(cs)-.42)/.55)*[.27,.76,.81,.36][i-4])
            if i>=8:
                w=blend('chest','neck',.42) if i==8 else blend('neck','head',[.07,.70,.95,1,1,1,1,1][i-9])
            ring.append(m.vert(a(xx,yy,zz),w))
        if i:
            if i==10:m.panel('crown',1.52,.83)
            m.strip(T[-1],ring,rows[i-1][-1] if i!=10 else 0,t,skip=[16,17,0,7,8,9] if i in [5,6] else [],start=4)
        T.append(ring)
    m.tip(T[-1],m.vert(a(-.064,-.235,1.15),{'head':1}),.937,1)
    return T
def arm_weight(k,d):
    smooth_regions=[(-.056,.21),(.513,1.078),(1.293,1.84),(2.045,2.446),(2.43,2.553)]
    names=[n+k for n in ['shoulder','arm','mid','fore','hand','fingers']]
    for i,(l,h) in enumerate(smooth_regions):
        if d<h:return blend(names[i],names[i+1],smooth((d-l)/(h-l)))
    return {names[-1]:1}
def limb(m,k,T):
    s=sides[k];hi=s<0
    ix=lambda j:j%18 if s>0 else (8-j)%18
    prev=[T[4][ix(j)] for j in (-2,-1,0,1)]+[T[5][ix(1)]]+[T[6][ix(j)] for j in (1,0,-1,-2)]+[T[5][ix(-2)]]
    A,E,B,W,G,H=arms[k]
    def pivot(d):
        i=np.clip(np.searchsorted(svals,d)-1,0,4)
        return mix(arms[k][i],arms[k][i+1],(d-svals[i])/links[i])
    def point(d):
        # bow the weight-bearing first and third links, retain a broad second crook
        zs=[(0,A[2]),(.087,A[2]-.012),(.22,A[2]-.07),(.40,.413 if hi else .326),(.50,.384 if hi else .287),(.65,E[2]-.003),(.8,E[2]+.027),(.928,E[2]-.007),(1.08,.278 if hi else .212),(1.275,.139),(1.44,.124),(1.58,.134),(1.72,.115),(1.87,.137),(2.06,.207 if not hi else .182),(2.17,.151),(2.267,.095),(2.39,.067),(2.487,.089)]
        p=pivot(d)
        for dv in (.8,1.575,2.267):
            t=smooth(1-abs(d-dv)/.315)
            p=mix(p,.5*(pivot(d-.152)+pivot(d+.152)),t*.92)
        p[2]=np.interp(d,*zip(*zs))
        if d<.8:p[1]+=(.047 if hi else .066)*sin(d*pi/.8)
        if 1.575<d<2.267:p[1]-=.063*sin((d-1.575)*pi/.692)
        return p
    # distance, radial and dorsoventral gauge
    rows=[(.076,.203,.209),(.153,.193,.195),(.253,.17,.172),(.39,.15,.153),(.501,.141,.141),(.625,.151,.149),(.741,.156,.149),(.825,.155,.144),(.94,.134,.138),(1.06,.131,.134),(1.20,.143,.137),(1.315,.151,.132),(1.454,.137,.121),(1.567,.125,.119),(1.691,.123,.112),(1.814,.129,.119),(1.941,.135,.12),(2.066,.116,.112),(2.177,.101,.097),(2.267,.094,.081),(2.338,.119,.067),(2.406,.145,.061),(2.485,.137,.052)]
    m.panel('bough'+k,1.01,2.64)
    y=0; rings=[]
    for i,(d,wide,high) in enumerate(rows):
        center=point(d)
        D=unit(point(d+.086)-point(d-.086))
        if d<.54:D=unit(mix(X*s,D,.53))
        if d>2.22:D=unit(mix(D,unit(G-W),smooth((d-2.22)/.20)))
        F=unit(cross(Z,D))*s;N=unit(cross(D,F))*s
        cur=[]
        for j in range(10):
            th=(j-1.5)*pi/5
            u,v=sin(th),-cos(th)
            w=arm_weight(k,d)
            if d<2.32:
                flute=1+.072*cos(3*th+d*7+s*.5)+.05*sin(5*th-5*d+s)+.026*sin(2*th+d*11)
                sh=.018*sin(3*th+d*6)*min(1,d*8)
                p=center+flute*(wide*u*F+high*v*N)+sh*D
                if d<.20:
                    p=mix(m.p[prev[j]]+.042*X*s,p,.64 if i==0 else .87)
                    p+=Z*.014*v
                if d>1.14:p[2]=max(.004+.002*sin(j),p[2])
            else:
                u=mix(u,((j if j<=4 else 9-j)-2)*.5,{20:.24,21:.65,22:1}[i])
                v=(1 if j>4 else -1)*(1-.35*u*u)
                p=center+wide*u*F+high*v*N+.036*u*u*N
                p-=D*.028*max(0,-u)**2
                if j>=5:p-=N*(1-u*u)*.014
            cur.append(m.vert(p,w))
        t=(d+.075)/2.56
        m.strip(prev,cur,y,t,s<0,skip=[4] if i in [20,21] else (),start=1)
        prev=cur;y=t;rings.append(cur)
    # Four webbed arches share the edge of the palm. No overlapping finger bases.
    Dir=unit(G-W); F=s*unit(cross(Z,Dir))
    for i in range(4):
        lip=[prev[i],prev[i+1],prev[8-i],prev[9-i]]
        L=[.15,.195,.214,.195][i]
        base=sum(m.p[q] for q in lip)*.25
        spread=[-.33,-.121,.066,.224][i]
        arc=[.86,.69,.55,.72][i]+(.13 if hi else 0)
        def fp(f):
            return base+L*((f-.25*f*f)*Dir+(spread*f)*F+Z*(.064*f+arc*f*f*.77))
        m.panel('digit'+k+str(i),.208,.24)
        y=0
        for j,(t,r) in enumerate([(.25,.032),(.63,.034),(.917,.028)]):
            cen=fp(t)
            D=unit(fp(t+.02)-fp(t-.02));R=unit(cross(Z,D))*s;Up=unit(cross(D,R))*s
            cur=[]
            profile=[(-.92,-.96),(.92,-.96),(.92,.96),(-.92,.96)] if j==0 else [(-.61,-1.06),(.61,-1.06),(1.,0),(.61,1.06),(-.61,1.06),(-1.,0)]
            for u,v in profile:
                p=cen+r*(u*R+v*Up*(1.04 if i else .91))
                cur.append(m.vert(p,arm_weight(k,2.487+t*L)))
            ny=t*.9
            if j!=1:m.strip(lip,cur,y,ny,s<0)
            else:
                lo=hi=0
                for advance in [1,0,1,0,1,0,1,1,0,1]:
                    u=(lo/4,y);v=(hi/6,ny)
                    if advance:
                        m.tri(lip[lo%4],cur[(hi+1)%6],cur[hi%6],u,((hi+1)/6,ny),v,s<0);hi+=1
                    else:
                        m.tri(lip[lo%4],lip[(lo+1)%4],cur[hi%6],u,((lo+1)/4,y),v,s<0);lo+=1
            lip=cur;y=ny
        m.tip(cur,m.vert(fp(1.048),arm_weight(k,2.67)),y,1,s<0)
    # opposable thumb comes out of the hypothenar loop
    lip=[rings[19][4],rings[19][5],rings[20][5],rings[21][5],rings[21][4],rings[20][4]]
    base=sum(m.p[q] for q in lip)/6
    D=unit(.36*Dir+F+.54*Z)
    R=unit(cross(Z,D))*s; Up=unit(cross(D,R))*s
    m.panel('digit'+k+'4',.266,.223)
    y=0
    for t,r in [(.386,.052),(.68,.046),(.934,.036)]:
        cur=[]
        cen=base+.179*(D*t+.34*Dir*t*t+.37*Z*t*t-.34*F*t*t*t)
        for l in range(6):
            th=(l+.5)*pi/3
            cur.append(m.vert(cen+r*(cos(th)*R-sin(-th)*Up),{'hand'+k:1}))
        m.strip(lip,cur,y,t*.93,s<0);lip=cur;y=t*.93
    m.tip(cur,m.vert(cen+.027*unit(D+.64*Dir+.75*Z-.89*F),{'hand'+k:1}),y,1,s<0)
def build():
    m=Skin();T=trunk(m)
    for k in sides:limb(m,k,T)
    # Roll the palm towards the viewer. Open the web of the supporting thumb.
    for i,wt in enumerate(m.w):
        p=m.p[i];k='L' if p[0]>0 else 'R'
        if abs(p[0])<1.98:continue
        A,E,B,W,G,H=arms[k];D=unit(G-W)
        side=unit(cross(Z,D))*sides[k]
        along=(p-W)@D
        rr=(p-W)@side
        up=p[2]-.094
        phi=(.48 if k=='L' else .39)*smooth((along+.13)/.32)
        delta=rr*sin(phi)+up*(cos(phi)-1)
        m.p[i]=p+Z*(delta+.045*smooth((along+.11)/.30))+side*(rr*(cos(phi)-1)-up*sin(phi))
    extras(m)
    sedge=np.unique([q for i,face in enumerate(m.f) if m.tags[i].startswith('tuft') for q in face])
    width=np.ptp(np.array(m.p)[sedge,0])
    for i in sedge:m.p[i][0]*=1.5/width
    for j in range(54):m.p[j][0]*=1.-(1-1.5/width)*[1.,1.,.65][j//18]
    return m
def extras(m):
    from mantle import load,hair,grass,knot
    load(m);hair(m);grass(m);knot(m)
if __name__=='__main__':
    m=build()
    print(len(m.p),len(m.f),Counter(m.tags))
    for k in sides:print(k,np.round(arms[k],3))
