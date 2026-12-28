from math import *
import numpy as np
from collections import Counter
# UV rectangles, in pixels from top left. All stations run up from the bottom.
rect={'face':(6,6,385,342),'bang':(6,354,385,460),'bob':(397,6,1018,270),'hat':(397,282,1018,460),
      'coat':(6,472,478,717),'sleeve':(490,472,748,662),'hand':(490,674,748,766),
      'leg':(6,729,236,1018),'sole':(490,778,575,905),'bow':(684,778,860,871),
      'frame':(490,917,748,953),'trim':(490,965,676,1018),'under':(688,965,1018,1018),
      'ear':(872,778,938,838),'thumb':(872,850,938,905),'nose':(684,883,737,905),'crown':(749,883,853,905)}
for key,dx in [('sleeve',270),('hand',270),('leg',242),('sole',97),('ear',78),('thumb',78),('frame',270)]:
    x,y,r,b=rect[key];rect[key+'L']=(x+dx,y,r+dx,b)
V=[];W=[];F=[];T=[];K=[]
def pt(co,w='head'):
    n=len(V);V.append(tuple(co));W.append({w:1} if isinstance(w,str) else {k:v for k,v in w.items() if v>0.0001});return n
def f(key,idx,uv):
    x,y,r,b=rect[key]
    F.append(list(idx));K.append(key)
    T.append([(x+u*(r-x),b-v*(b-y)) for u,v in uv])
def band(key,lo,hi,v0,v1,cut=(),uvfunc=None,closed=True):
    m=len(lo);n=len(hi)
    if closed:lo=lo+[lo[0]];hi=hi+[hi[0]]
    else:m-=1;n-=1
    i=j=0
    while i<m or j<n:
        d=(i+1)/m-(j+1)/n
        a=i+(d<.45/max(m,n) and i<m)
        b=j+(d>-.45/max(m,n) and j<n)
        if a==i and b==j: raise Exception()
        ids=[lo[i]]+([lo[a]] if i<a else [])+([hi[b]] if b>j else [])+[hi[j]]
        uvs=[(i/m,v0)]+([(a/m,v0)] if i<a else [])+([(b/n,v1)] if b>j else [])+[(j/n,v1)]
        if i not in cut:f(key,ids,uvs if not uvfunc else [uvfunc(p,u,v) for p,(u,v) in zip(ids,uvs)])
        i,j=a,b
def rev(a,k):return a[k:]+a[:k]
def report():
    c=Counter()
    for a,k in zip(F,K):c[k]+=len(a)-2
    print('TRI',sum(c.values()),c,len(V))
    ed=Counter(tuple(sorted((i,j))) for a in F for i,j in zip(a,a[1:]+a[:1]))
    print('bad edges',Counter(e for e in ed.values() if e!=2),[k for k,v in ed.items() if v!=2][:15])
def pole(key,a,mid,t,v):
    for i,p in enumerate(a):
        f(key,[p,a[(i+1)%len(a)],mid],[(i/len(a),t),((i+1)/len(a),t),((i+.5)/len(a),v)])
def turn(i,n):return 2*pi*(i/n-.5)
def sp(x,n):return copysign(abs(x)**n,x)
def legname(s):return 'legR' if s==1 else 'legL'
def armname(s):return 'armR' if s==1 else 'armL'
def suffix(k,s):return k if s==1 else k+'L'
# feet up through roll of trouser. inner thigh loops share the saddle.
def lower():
    last={}
    for s in [1,-1]:
        joint=legname(s)
        for k,(v,z,w,d,y,tilt,bend) in enumerate([
            (0,.0,.094,.134,-.031,0,0),(.042,.011,.105,.145,-.031,0,0),
            (.123,.039,.105,.145,-.031,0,0),(.163,.049,.102,.141,-.031,0,0),
            (.251,.092,.096,.128,-.025,.011,0),(.35,.127,.082,.089,-.004,.004,0),
            (.38,.128,.069,.072,-.001,.003,0),(.468,.166,.071,.07,0,0,0),
            (.501,.166,.094,.093,0,0,0),(.613,.213,.098,.1,.002,0,0),(.644,.219,.09,.092,.001,0,0),
            (.716,.248,.093,.101,-.006,.006,.002),(.83,.297,.106,.119,.002,0,.008),
            (.926,.343,.114,.143,.006,0,.035),(1,.38,.117,.164,0,0,.072)]):
            a=[]
            for i in range(16):
                t=turn(i,16);c=cos(t);q=sin(t)
                px=.129-.009*min(1,z/.31)+w*sp(q,.88)*(1+(.07*c if k<=4 else 0))
                py=y-d*sp(c,.87)
                pz=z-tilt*c
                if k<7:px-=.066*py
                if k>=12:
                    px-=bend*abs(c)**2
                    if k in (12,13) and i in (2,3,4,5,6):
                        px=max(.012,px)
                        pz-=(.023 if k==12 else .051)*cos((4-i)*.82)
                        if k==13 and i in (2,6):px=.023
                    if k==14:
                        if i in [2,3,4,5,6]:
                            if s<0:a.append(last[1][i]);continue
                            px=0;py=(4-i)*.084;pz=.31+.018*abs(i-4)**2
                        if i not in (2,3,4,5,6):
                            angle=pi*(i-6)/12
                            if i<6:angle+=4*pi/3
                            px=.236*sin(angle);py=-.17*cos(angle)
                        
                influence=[1]*11+[.954,.795,.64,.51]
                wt=influence[k] if px>0 else .43
                a.append(pt((s*px,py,pz),{joint:wt,'hips':1-wt} if px>0 else {'hips':.52,'legR':.24,'legL':.24}))
            if k==0:
                m=pt((s*.129,-.031,0),joint)
                for i,p in enumerate(a):
                    j=(i+1)%16
                    f(suffix('sole',s),[p,a[j],m],[(.5+.485*sp(sin(turn(l,16)),.88),.5+.485*sp(cos(turn(l,16)),.87)) for l in (i,j)]+[(.5,.5)])
            else:band(suffix('leg',s),o,a,lastv,v)
            o=a;lastv=v
        last[s]=a
    a=rev(last[1],6)[:13]+rev(last[-1],6)[1:12][::-1]
    # start centre-front, run around toward +X
    return rev(a,12)
def torso():
    a=lower()
    rows=[];vs=[]
    for k,(v,z,w,d,pleat,wave) in enumerate([
         (.017,.396,.245,.185,0,0),(.052,.409,.259,.207,.009,.006),
         (.087,.416,.28,.228,.016,.010),(.13,.446,.274,.221,.015,.010),
         (.286,.534,.232,.192,.012,.004),(.401,.612,.21,.17,.005,0),
         (.425,.624,.212,.174,0,0),(.451,.64,.214,.177,0,0),
         (.54,.709,.223,.185,0,0),(.64,.77,.247,.174,0,0),
         (.703,.801,.229,.157,0,0),(.742,.832,.19,.15,0,0),
         (.763,.837,.196,.169,0,0),(.8,.852,.194,.167,0,0),
         (.89,.888,.101,.096,0,0),(.932,.89,.086,.079,0,0),
         (1,.927,.085,.077,0,0)]):
        n=32 if 1<=k<=13 else 24
        o=a;a=[]
        for i in range(n):
            t=turn(i,n);c=cos(t);x=sin(t)
            if 8<=k<=9 and i%16 in [7,8,9]:
                a.append(None);continue
            fold=cos(10*t+.3*sin(4*t))
            px=x*(w+pleat*fold);py=-c*(d+pleat*fold)
            pz=z+wave*fold
            if k==7:pz+=.021*x**12
            if k==8:pz+=.026*x**12
            if k==10:pz+=.053*x*x-.012
            if k==11:pz+=.024*x*x
            if k==11:
                petal=abs(sin(t*4))**.7
                pz+=.019*(1-petal)-.012*petal
                px*=.81+.19*petal;py*=.81+.19*petal
            if k in (12,13):
                petal=abs(sin(t*4))**.7
                pz+=.025*x*x+.032*(1-petal)-.018*petal
                px*=.82+.18*petal;py*=.82+.18*petal
            chest=[.05,.09,.13,.205,.51,.82][k] if k<6 else 1.
            head=(.32 if k==15 else .85 if k==16 else 0.)
            leg=[.39,.35,.29,.235,.135,.065][k] if k<6 else 0
            if k<6:leg*=1+.54*max(0,c)**2
            share=max(0,.5-abs(x)*1.5)
            arm=0
            if k in [7,8,9,10] and abs(x)>.73:arm=[.14,.26,.32,.18,.0][k-7]*((abs(x)-.73)/.27)**.66
            a.append(pt((px,py,pz),{'chest':chest-head-arm,'head':head,'hips':1-chest-leg,legname(1 if x>0 else -1):leg*(1-share),legname(-1 if x>0 else 1):leg*share,armname(1 if x>0 else -1):arm}))
        band('coat',o,a,0 if k==0 else vs[-1],v,cut=[6,7,8,9,22,23,24,25] if 8<=k<=10 else [])
        rows.append(a);vs.append(v)
    for i,p in enumerate(rows[11]):
        V[p]=tuple(.48*np.array(V[rows[10][i]])+.52*np.array(V[rows[12][i]]))
    for s in [1,-1]:
        m=24 if s==1 else 8
        def point(k,i):return rows[k][m+s*i]
        # Around shoulder in order inner armpit to front to top
        loop=[point(7,i) for i in [0,-1,-2]]+[point(k,-2) for k in [8,9,10]]+[point(10,i) for i in [-1,0,1,2]]+[point(k,2) for k in [9,8,7]]+[point(7,1)]
        sleeve(s,loop)
    sculpt(a)
def sleeve(s,loop):
    joint=armname(s)
    prev=loop;lastv=1
    for j,(v,x,y,z,w,d,angle,wt) in enumerate([
        (.877,.267,-.006,.77,.077,.094,49,.52),
        (.747,.293,-.013,.737,.085,.088,42,.82),
        (.516,.338,-.028,.672,.078,.084,32,.96),
        (.324,.391,-.018,.612,.088,.093,34,1),
        (.234,.402,-.021,.585,.084,.088,34,1),
        (.177,.408,-.022,.573,.073,.077,32,1),
        (.14,.415,-.023,.565,.079,.081,32,1),
        (.035,.435,-.025,.533,.076,.079,32,1),
        (0,.436,-.025,.53,.06,.063,32,1)]):
        a=[]
        for i in range(12):
            t=turn(i,12);p=radians(angle);r=w*cos(t)
            if j==0:
                r-=.005*cos(t)**2
            ww=wt if j>=2 else wt+.095*cos(t)
            offset=min(1,max(0,(.73-z)/.16))
            adj=.032*offset; fy=-.044*offset
            a.append(pt((s*(x+cos(p)*r-adj),y+d*sin(t)+fy,z+sin(p)*r+.01*(j==0)),{joint:ww,'chest':1-ww}))
        band(suffix('sleeve',s),a,prev,v,lastv)
        prev=a;lastv=v
    def h(x,y,d):
        return pt((s*(.404+.91*x+.4*d),-.069+y-.15*d,.53+.4*x-.91*d),joint)
    b=[h(.056*cos(turn(i,12)),.069*sin(turn(i,12)),.034) if i!=2 else None for i in range(12)]
    # across knuckles from index to little finger
    l=[h(-.035,y,.074+.006*cos(y*30)) for y in [-.062,-.031,0,.031,.062]]
    r=[h(.044,y,.071+.007*cos(y*30)) for y in [-.062,-.031,0,.031,.062]]
    m=[h(.003,y,.079-.006*abs(y)*14) for y in [-.073,-.031,0,.031,.073]]
    c=[l[2],l[1],l[0],m[0],r[0],r[1],r[2],r[3],r[4],m[4],l[4],l[3]]
    key=suffix('hand',s)
    band(key,b,a,.77,1,cut=[1,2]);band(key,c,b,.49,.77,cut=[1,2])
    th=[a[1],a[2],a[3],b[3],c[3],c[2],c[1],b[1]]
    # thumb with its own webbing
    keyt=suffix('thumb',s)
    for j,(dx,dy,dz,rx,ry,v) in enumerate([(-.059,-.065,.049,.027,.03,.38),(-.079,-.077,.081,.026,.028,.68),(-.077,-.08,.105,.021,.02,.89)]):
        a=[h(dx-rx*cos(2*pi*i/7-.98),dy-ry*sin(2*pi*i/7-.98),dz-.019*cos(2*pi*i/7-.98)) for i in range(7)]
        band(keyt,th,a,0 if j==0 else pv,v);th=a;pv=v
    pole(keyt,th,h(-.075,-.079,.113),pv,1)
    for i in range(4):
        a=[l[i],m[i],r[i],r[i+1],m[i+1],l[i+1]]
        length=[.057,.068,.06,.042][i]
        y=(i-1.5)*.036
        for j,(z,rx,ry,dx,v) in enumerate([(.4,.034,.0175,-.001,.23),(.88,.023,.015,-.012,.083)]):
            q=[h(dx-rx*cos((k+0.5)*pi/3),y-ry*sin((k+.5)*pi/3),.077+length*z-.005*cos((k+.5)*pi/3)) for k in range(6)]
            # indices 0,1,2 front, 3,4,5 back
            band(key,a,q,.38 if j==0 else .23,v,uvfunc=lambda p,u,v:(.25*i+.022+.206*u,v));a=q
        p=h(-.016,y,.077+length+.001)
        for k in range(6):
            f(key,[q[k],q[(k+1)%6],p],[(.25*i+.022+.206*u,v) for u,v in [(k/6,.083),((k+1)/6,.083),((k+.5)/6,0)]])
# brow line rises at the part and sweeps down to either temple
def brow(x):
    a=(x-.049)/(.33 if x<.049 else .235)
    return 1.412-.108*max(0,sin(abs(a)*2.38))**.82+.01*a
def brim(t,r=.345):
    y=.018-r*cos(t)*.97
    return (r*sin(t),y,1.395-.125*(y-.018)-.011*cos(t*2))
def sculpt(neck):
    faces=[];backs=[]
    # A rounded jaw, wide cheekbones, full cheeks and a small turned nose
    profile=[(.925,.122,.152,.72),(.952,.188,.214,.81),(.993,.239,.261,.886),
         (1.05,.273,.291,.92),(1.092,.281,.301,.935),(1.117,.283,.303,.941),
         (1.143,.285,.304,.94),(1.195,.285,.301,.936),(1.24,.283,.294,.93),
         (1.27,.278,.29,.929)]
    U=[0,.128,.265,.413,.55,.676,.789,.89,1]
    for j,(z,w,d,factor) in enumerate(profile):
        a=[]
        for i in range(-8,9):
            u=copysign(U[abs(i)],i)
            x=w*u
            y=-d*(1-abs(u*factor)**2.34)**.48
            pz=z
            if j<3:pz+=.042*abs(u)**2*(1-j/3)
            if j==5 and i==0:y-=.026
            if j in (4,6) and i==0:y-=.004
            if j==5 and abs(i)==1:y-=.002
            if j>=8:
                pz+=((j-7)/2)**2*(brow(x)-1.27)
            a.append(pt((x,y,pz)))
        faces.append(a)
    ax=2*pi*8/44
    # fringe curls out from the forehead and turns under the brim
    for j in range(4):
        a=[]
        for i in range(-8,9):
            x,y,z=V[faces[9][i+8]]
            bx,by,bz=brim(ax*i/8)
            t=(x-.049)/(.33 if x<.049 else .235)
            r=abs(t)**.76
            if j==3:p=(bx,by,bz)
            else:
                u=[.10,.40,.72][j]
                push=[.026,.055,.046][j]*(.68+.32*r)
                xx=x*(1-u)+bx*u+push*sin(i*pi/16)*1.1
                yy=y*(1-u)+by*u-push*cos(i*pi/22)
                zz=z*(1-u)+bz*u+[-.01,-.014,-.013][j]
                if abs(i)==8:
                    xx+=[.018,.028,.018][j]
                    if i<0:xx+=-2*[.018,.028,.018][j]
                    zz+=[.002,.001,.001][j]
                p=(xx,yy,zz)
            a.append(pt(p))
        faces.append(a)
    def faceUV(p,u,v):
        x,y,z=V[p];return (.5+x/.58,((.926 if p in faces[0] else .958 if p in faces[1] else z)-.921)/.49)
    for k in range(9):band('face',faces[k],faces[k+1],0,0,uvfunc=faceUV,closed=False,cut=[7,8] if k in (4,5) else [])
    outer=[faces[j][i] for i,j in [(7,4),(8,4),(9,4),(9,5),(9,6),(8,6),(7,6),(7,5)]]
    for j,(w,h,front) in enumerate([(.028,.020,.316),(.018,.013,.326)]):
        a=[]
        for i in range(8):
            t=pi*(i-3)/4
            a.append(pt((w*cos(t),-front-.002*sin(t),1.115+h*sin(t))))
        band('face',outer,a,0,1,uvfunc=faceUV)
        outer=a
    for i in range(8):
        ids=[a[i],a[(i+1)%8],faces[5][8]]
        f('face',ids,[faceUV(p,0,0) for p in ids])
    bv=[0,.16,.45,.76,1]
    for k in range(4):band('bang',faces[k+9],faces[k+10],bv[k],bv[k+1],closed=False)
    # hair guides. Vertical sections are swept along the growth of each lock.
    for j in range(14):
        half=[]
        for s in (1,-1):
            edge=faces[j][16 if s>0 else 0];a=[edge]
            x0,y0,z0=V[edge]
            # outer envelope, curl phase, fall
            scale=[.56,.8,.94,1,1.022,1.036,1.04,1.033,.994,.957,.939,.928,.927,1][j]
            z=[.939,.923,.944,.98,1.034,1.09,1.148,1.204,1.246,1.28,1.304,1.321,1.335,1.35][j]
            phase=[.11,0,-.042,-.045,-.035,0,.047,.068,.06,.047,.023,.008,0,0][j]
            for i in range(1,15):
                if i==14 and s<0:a.append(half[0][-1]);continue
                th=pi*(i+8)/22
                if j==13:
                    bx,by,bz=brim(th)
                    a.append(pt((s*bx,by,bz)));continue
                # from root by temple to front curl, ear, turned side tuft, back locks and nape
                tu=[0,.724,1,1.22,1.47,1.61,1.78,1.934,2.065,2.226,2.405,2.598,2.766,2.955,pi][i]
                tu+=phase*sin(tu+.2)*1.32
                r=[0,.351,.389,.39,.362,.366,.404,.401,.367,.397,.414,.397,.371,.407,.416][i]*scale
                xx=r*sin(tu);yy=.037-r*cos(tu)*.947
                zz=z+(.02*cos(tu*6+.8)+.010*cos(tu*10))*(max(0,1-j/7))
                if i<=3:
                    # side curtain turns under at the chin
                    if i==1:
                        xx=abs(x0)+[.022,.025,.009,-.003,-.005,-.005,-.005,-.004,-.003,.004,.009,.011,.008][j]
                        yy=y0-[.009,.037,.045,.048,.055,.053,.053,.052,.05,.036,.011,-.013,-.028][j]
                        zz=z0-[.014,.013,.028,.036,.035,.02,.012,.007,.003,.046,.028,.015,.014][j]
                    elif i==2:
                        xx=[.185,.231,.277,.308,.323,.33,.33,.328,.331,.338,.347,.347,.345][j]
                        yy=[-.061,-.123,-.142,-.144,-.145,-.138,-.131,-.12,-.11,-.098,-.083,-.06,-.048][j]
                        zz=z+.004
                    else:
                        xx-=.026
                        yy+=.018
                        zz=z+.022
                    if i==1:
                        a.append(pt((s*xx,yy,zz)));continue
                if i in [5,6,7,8] and j<=4:
                    q=[0,.58,1,.61,0][j]*(1 if i in [6,7] else .22)
                    xx+=q*.074;zz+=q*.059
                if j>=9:
                    if i==2:zz-=.008
                    zz=min(zz,brim(th)[2]-.045)
                    bx,by,bz=brim(th)
                    alpha=[.04,.25,.54,.8][j-9]
                    xx=(1-alpha)*xx+alpha*bx;yy=(1-alpha)*yy+alpha*by;zz=(1-alpha)*zz+alpha*bz
                a.append(pt((s*xx,yy,zz)))
            half.append(a)
        backs.append(half[0]+half[1][-2::-1])
    vs=[0,.068,.14,.23,.335,.433,.535,.635,.727,.801,.863,.91,.957,1]
    for j in range(13):
        band('bob',backs[j],backs[j+1],vs[j],vs[j+1],closed=False,cut=[3,4,23,24] if j in (4,5) else [])
    for s in (1,-1):
        key=suffix('ear',s)
        loop=[backs[j][i if s>0 else 28-i] for i,j in [(3,4),(4,4),(5,4),(5,5),(5,6),(4,6),(3,6),(3,5)]]
        for l,(cx,cy,d,h,r) in enumerate([(.365,-.017,.046,.047,.394),(.396,-.038,.039,.046,.316),(.398,-.045,.025,.032,.22)]):
            a=[]
            for i in range(8):
                t=(i-3)*pi/4
                a.append(pt((s*(cx+.56*d*cos(t)+(.010 if i==7 and l==0 else 0)),cy+.83*d*cos(t),1.099+h*sin(t))))
            def polar(p,u,v):return (.5+v*cos((u-.375)*2*pi),.5+v*sin((u-.375)*2*pi))
            if l==0:
                def root(p,u,v):
                    ai=int(round(u*8))%8
                    if v==0:
                        i,j=[(3,4),(4,4),(5,4),(5,5),(5,6),(4,6),(3,6),(3,5)][ai]
                        return (i/28 if s>0 else 1-i/28,vs[j])
                    t=(ai-3)*pi/4
                    return ((4+.70*cos(t))/28 if s>0 else 1-(4+.70*cos(t))/28,vs[5]+.075*sin(t))
                band('bob',loop,a,0,1,uvfunc=root)
            else:band(key,loop,a,prev,r,uvfunc=polar)
            prev=r;loop=a
        mid=pt((s*.384,-.033,1.098))
        for i in range(8):
            f(key,[a[i],a[(i+1)%8],mid],[polar(0,i/8,r),polar(0,(i+1)/8,r),(.5,.5)])
    chin=rev(faces[0]+backs[0][1:-1],30)
    band('under',neck,chin,0,1)
    hat(rev(faces[-1]+backs[-1][1:-1],30))
def hat(o):
    # folded woven brim, ribbon and crown
    v0=0
    for k,(v,r,z,n) in enumerate([
         (.127,.454,1.388,36),(.162,.478,1.398,36),(.211,.478,1.425,36),
         (.245,.461,1.434,36),(.453,.316,1.455,30),(.475,.316,1.465,30),
         (.586,.297,1.533,30),(.609,.289,1.54,30),(.734,.255,1.594,28),
         (.84,.19,1.633,24),(.93,.099,1.647,16)]):
        a=[]
        for i in range(n):
            t=turn(i,n)
            y=.018-r*cos(t)*.97
            tilt=.125 if k<8 else [.093,.06,.024][k-8]
            dz=-.011*cos(t*2) if k<4 else 0
            a.append(pt((r*sin(t),y,z-tilt*(y-.018)+dz)))
        band('hat',o,a,v0,v);o=a;v0=v
    pole('hat',o,pt((0,.018,1.650390625)),v0,1)
def frames():
    rings={}
    for s in (1,-1):
        rim=[]
        for i in range(20):
            t=(i-.5)*pi/10
            a=[]
            for j in range(5):
                q=(j-.5)*2*pi/5
                x=.131+(.104+.011*cos(q))*cos(t)
                z=1.166+(.108+.011*cos(q))*sin(t)
                y=-.347+1.46*x*x+.04*(z-1.17)+.011*sin(q)
                a.append(pt((s*x,y,z)))
            rim.append(a)
        for i,a in enumerate(rim):
            band(suffix('frame',s),a,rim[(i+1)%20],i/20,(i+1)/20,cut=[0] if i in (0,10) else [],uvfunc=lambda p,u,v:(v,u))
        rings[s]=[rim[10][0],rim[10][1],rim[11][1],rim[11][0]]
        a=[rim[0][0],rim[0][1],rim[1][1],rim[1][0]]
        for k,(x,y,z,w,d,v) in enumerate([
              (.256,-.256,1.166,.012,.01,.14),(.272,-.246,1.166,.011,.009,.27),
              (.282,-.222,1.167,.007,.007,.44),(.294,-.201,1.17,.007,.007,.72),
              (.303,-.166,1.168,.006,.007,1)]):
            t=[.14,.72,1.17,1.14,1.17][k]
            b=[pt((s*(x-sin(t)*w*j),y+cos(t)*w*j,z+d*l)) for j,l in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            bottom=.61 if s==1 else 0
            band('trim',a,b,0 if k==0 else pv,v,uvfunc=lambda p,u,v:(.68*v,bottom+u*.39))
            pv=v;a=b
        f('trim',a,[(.738,bottom),(.833,bottom),(.833,bottom+.35),(.738,bottom+.35)])
    a=rings[1]
    for k,x in enumerate((.01,-.01,-.03)):
        if k==2:b=rings[-1]
        else:b=[pt((x,-.347+j*.008,1.18+l*.01)) for j,l in [(-1,1),(1,1),(1,-1),(-1,-1)]]
        band('trim',a,b,k/3,(k+1)/3,uvfunc=lambda p,u,v:(.90+.10*u,v))
        a=b
def bow():
    # loops pinch into the binding. Mirrored darts.
    desc=[(.021,.043,.017),(.038,.039,.015),(.119,.067,.029),(.177,.066,.026),(.201,.047,.019)]
    rows=[(-x,h,d) for x,h,d in desc[::-1]]+[(0,.044,.018)]+desc
    def bp(x,z,y):
        return pt((x,.348-.0001*x-1.60*x*x+y-.22*z,1.483+.16*x*x+z))
    for j,(x,h,d) in enumerate(rows):
        a=[]
        for i in range(8):
            t=turn(i,8)
            a.append(bp(x,h*sp(sin(t),.7),d*sp(cos(t),.8)))
        v=.5+x*2.33
        if j:band('bow',b,a,pv,v,uvfunc=lambda p,u,v:(v,u))
        else:
            m=bp(x-.007,0,0)
            for i in range(8):
                f('bow',[a[i],a[(i+1)%8],m],[(v,i/8),(v,(i+1)/8),(0,(i+.5)/8)])
        b=a;pv=v
    m=bp(x+.007,0,0)
    for i in range(8):
        f('bow',[a[i],a[(i+1)%8],m],[(v,i/8),(v,(i+1)/8),(1,(i+.5)/8)])
def relax():
    # Fair the sleeve heads into the bodice
    ix=np.array([(i,j) for a,k in zip(F,K) if k in ('coat','sleeve','sleeveL') for i,j in zip(a,a[1:]+a[:1])])
    I,J=ix.T;I,J=np.r_[I,J],np.r_[J,I]
    cnt=np.bincount(I,minlength=len(V))
    for _ in range(4):
        x,y,z=np.array(V).T
        fl=np.clip((abs(x)-.152)/.069,0,1)*np.clip((.41-abs(x))/.11,0,1)*np.clip((z-.58)/.09,0,1)*np.clip((.882-z)/.04,0,1)
        fl[cnt==0]=0;fl[809:977]=0
        sm=lambda a,alpha:a+fl*alpha*(np.bincount(I,a[J],minlength=len(V))/np.maximum(1,cnt)-a)
        V[:]=list(zip(sm(x,.37),sm(y,.19),sm(z,.3)))
        g=np.array([d.get('armR',d.get('armL',0.)) for d in W])
        w=sm(g,.48)
        for i in np.where(fl>.001)[0]:
            W[i]={armname(1 if x[i]>0 else -1):w[i],'chest':1-w[i]}
def finish():
    # Cuffs turn towards the palm. Keep the hand plane tilted so fingers read in the front view.
    for i,((x,y,z),w) in enumerate(zip(V,W)):
        a=armname(1 if x>0 else -1)
        if a not in w:continue
        if abs(x)<.22:continue
        s=1 if x>0 else -1
        x=abs(x)
        v=(x-.22)*.5+(.80-z)*.866
        p=max(0,min(1,(v-.08)/.246))
        theta=-.53*max(0,min(1,(v-.199)/.151))
        dx=(x-.404)*.91+(z-.53)*.4
        dy=y+.069
        off=dx*(cos(theta)-1)-sin(theta)*dy
        x+=off*.91-.014*p+.032*exp(-((v-.158)/.065)**2)*exp(-((dx+.065)/.077)**2)
        # Round the outside line of the forearm toward the palm
        roll=exp(-((v-.316)/.102)**4)*max(0,min(1,(dx+.062)/.118))
        z+=off*.4-.009*p-.019*roll
        x-=.006*roll
        y+=dx*sin(theta)+dy*(cos(theta)-1)-.019*p
        V[i]=s*x,y,z
        if v>.14:
            delta=.098*min(1,(v-.14)/.09)*max(.32,min(1,(.395-v)/.085))
            # Blend along the arm with a little more give on the outside of the puff
            cushion=exp(-((v-.272)/.139)**4)
            delta+=cushion*(.055+.035*max(0,min(1,(dx+.065)/.113)))
            wt=w[a]-delta
            W[i]={a:wt,'chest':1-wt}
def build():
    torso();frames();bow()
    relax()
    finish()
    for i,(x,y,z) in enumerate(V):
        if .895<z<1.10 and 'head' in W[i] and abs(x)>.16:
            a=exp(-((abs(x)-.314)/.117)**2-((y+.008)/.177)**2)
            V[i]=x,y,z+.042*a*min(1,(1.10-z)/.122)
    for i,(x,y,z) in enumerate(V):
        if .9<z<1.145 and 'head' in W[i] and abs(x)>.13:
            a=exp(-((abs(x)-.27)/.12)**4-((y+.032)/.126)**4)
            V[i]=x,y,z+(.064 if x>0 else .035)*a*min(1,(1.145-z)/.147)
    used=sorted(set(i for a in F for i in a))
    ix={k:i for i,k in enumerate(used)}
    V[:]=[V[i] for i in used];W[:]=[W[i] for i in used]
    F[:]=[[ix[i] for i in a] for a in F]
    report()
if __name__=='__main__':build()
