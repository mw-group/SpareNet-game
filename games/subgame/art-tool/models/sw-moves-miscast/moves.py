"""The Miscast. Animation controls in seconds and metres, Blender axes.
Uses the original armature's pin solver. All animated spaces resolve to the same 19 joints.
"""
from pathlib import Path
import os,sys
HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE/'refs'))
import motion as m
from motion import *
from functools import lru_cache
from proof import skin,eyes,flat
FORM=['low','tall','long']
HOME=[controls(i,0) for i in range(3)]
IDLE=[solve(c) for c in HOME]
TIMES={'notice':.8,'pounce':2.2,'snap':1.2,'snap-long':1.2,'topple':3.,'stamp':1.9,'sweep':2.3,'lash':1.7,
       **{a+'-'+b:d for a,d in [('hurt',.45),('open',2.30),('form',.9)] for b in FORM},
       'killed':1.6,'rise':.9,'die':3.}
WINDOWS={'pounce':(.30,.70,.85,1.10),'snap':(.18,.36,.5,.62),'snap-long':(.18,.36,.5,.62),
         'topple':(.70,.98,1.25,1.32),'stamp':(.4,.74,.90,1.02),'sweep':(.45,.72,.95,1.25),'lash':(.26,.54,.75,.90)}
TRAVEL={'pounce':(.72,1.08,3.8),'snap':(.36,.50,.4),'snap-long':(.36,.50,.4)}
def travel(n,t):
    if n not in TRAVEL:return 0
    a,b,d=TRAVEL[n]
    return d*min(1,max(0,(t-a)/(b-a)))
def curve(t,*keys):return track(t,keys)
def val(t,*keys):return curve(t,*keys)[0]
def cc(i):return {n:a.copy() for n,a in HOME[i].items()}
def weight(t,a,b):return smooth((t-a)/(b-a))
def base(c,t,*poses):c['base']=curve(t,(0,*c['base']),*poses)
def pin(c,k,t,*poses):
    a=c[k];s=SIDES[k]
    a[5:]=curve(t,(0,*(a[5:]*v(s,1,1,s,1,1,s,1,1,1,s))),*poses)*v(s,1,1,s,1,1,s,1,1,1,s)
def hang(c,t,*keys):
    # Angle of cord in world pitch, lateral deflection and rocking of lid
    a=c['seed'];b=c['lid'];p=c['base'][3]
    h,l,g,r=curve(t,*keys)
    a[:2]=[h-p,l];b[:]=g,r
def start(i):return (0,HOME[i]['base'][3]+HOME[i]['seed'][0],HOME[i]['seed'][1],*HOME[i]['lid'])
def tail(f,n):
    p,M=f[n];return p+M[:,1]*np.linalg.norm(bones[n][2]-bones[n][1])
def move(f,n,d):
    p,R=f[n];f[n]=p+d,R
def assembly(f,n,d):
    move(f,n,d)
    if n=='barT':
        for part in ('spout','seed','armL','armR'):move(f,part,d)
        for k in SIDES:link(f,'arm'+k,f['arm'+k][0],f['fore'+k][0])
def shunt(f,n,amount,angle=0):
    a,B=f[n];M=f['core'][1]@rx(-90)
    f[n]=a+M@amount,M@ry(angle)@M.T@B
def orient(d,ref):
    u=unit(d);x=tangent(u,ref)
    return np.stack([x,u,np.cross(x,u)],axis=1)
def strut(f,n,a,b,R):
    f[n]=a,R@np.diag([1,np.linalg.norm(b-a)/np.linalg.norm(bones[n][2]-bones[n][1]),1])
def rotmix(A,B,q):
    if q<=0:return A
    if q>=1:return B
    M=A.T@B
    ax=v(M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1])
    w=np.arctan2(np.linalg.norm(ax),np.trace(M)-1)
    if w<1e-8:return A
    if np.linalg.norm(ax)<1e-7:
        ax=(M+I)[:,np.argmax(np.diag(M))]
    x,y,z=unit(ax);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return A@(I+sin(q*w)*K+(1-cos(q*w))*K@K)
def trmix(a,b,q):
    p,R=a;g,B=b
    u=np.linalg.norm(R,axis=0);w=np.linalg.norm(B,axis=0)
    return mix(p,g,q),rotmix(R/u,B/w,q)*mix(u,w,q)
def retwist(f,n,ref,q):
    p,M=f[n];u=np.linalg.norm(M,axis=0)
    f[n]=p,rotmix(M/u,orient(M[:,1],ref),q)*u
def delay(t,offset,a,b):
    return t-offset*weight(t,0,a)*weight(t,b,b-.19)
def notice(t):
    c=cc(0)
    base(c,t,(.055,.014,.034,.482,79,1,-8),(.21,.022,.122,.842,21,-7,9),
         (.287,.013,.111,.804,26,-4,4),(.445,-.004,.095,.81,23,1,0),(.55,-.017,.076,.78,26,2,-2),
         (.707,.008,-.023,.493,76,-2,-5),(.8,*HOME[0]['base']))
    hang(c,t,start(0),(.105,18,-6,3,1),(.24,-31,9,-7,-2),(.363,15,-4,2,2),(.525,-1,2,0,0),(.68,42,-7,5,-1),(.8,*start(0)[1:]))
    for k,s in SIDES.items():
        c[k][3]+=.056*weight(t,.08,.24)*weight(t,.705,.55)
        c[k][14]+=.055*weight(t,.06,.27)*weight(t,.74,.55)
    f=solve(c)
    for j,b in enumerate(['barL','cross','barR','barB']):
        h=.20+j*.061
        a=val(t,(0,0),(.065+j*.019,0),(h-.031,1),(h,.06),(h+.018,-.105),(h+.058,0))
        shunt(f,b,v((j%2*2-1)*.019,-.085,.009)*a,a*(5-j*3))
    return f
def hurt(i,t):
    c=cc(i);base0=c['base'].copy()
    a=val(t,(0,0),(.079,1),(.147,.81),(.259,-.245),(.37,.056),(.45,0))
    b=val(t,(0,0),(.029,0),(.122,1),(.205,.32),(.313,-.27),(.45,0))
    d=val(t,(0,0),(.055,0),(.147,1),(.26,-.58),(.364,.22),(.45,0))
    s=[-1,-1,1][i]
    c['base']+=v(s*.081,.122,[-.048,-.126,-.074][i],-12,s*10,-s*16)*a
    c['lid']+=v(7,-s*5)*b;c['seed']+=v(-16,-s*21,0)*d
    for k,u in SIDES.items():
        if i:c[k][5:8]+=b*v(.082*s,.228+u*s*.13,u*s*.184)
        c[k][14]+=.071*b
    f=solve(c)
    w=val(t,(0,0),(.047,1),(.109,.83),(.181,-.31),(.277,.191),(.378,-.05),(.45,0))
    shunt(f,'barL' if s<0 else 'barR',v(-s*.012,.304,-.054)*w,-s*39*w)
    shunt(f,'cross',v(s*.076,.064,.014)*b,s*14*b)
    return f
def pounce(t):
    c=cc(0);home=HOME[0]
    base(c,t,(.046,-.009,-.044,.55,65,-3,-5),(.197,.01,.785,.323,81,4,3),(.30,0,.973,.176,88,0,0),
        (.7,0,.973,.176,88,0,0),(.787,.011,.656,.575,62,-2,1),(.904,-.01,.067,1.139,69,-3,0),
        (.961,-.02,-.138,1.20,87,2,-1),(1.079,-.04,-.285,.515,102,-1,5),
        (1.157,-.062,-.504,.23,93,-4,8),(1.278,-.045,-.591,.296,81,3,7),
        (1.417,.012,-.623,.229,87,4,4),(1.67,.056,-.267,.396,58,5,0),(1.824,.025,-.133,.33,80,-5,-7),
        (2.015,-.009,.026,.555,68,-1,-3),(2.2,*home['base']))
    hang(c,t,start(0),(.141,34,2,4,1),(.30,61,0,0,-4),(.70,61,0,0,-4),(.885,61,-5,-6,3),
        (1.004,35,2,-7,3),(1.091,79,8,3,-3),(1.158,103,4,0,2),(1.3,69,-8,-3,1),(1.45,78,-3,1,-1),
        (1.69,14,11,4,3),(1.85,52,-4,-4,1),(2.05,2,-8,2,-2),(2.2,*start(0)[1:]))
    tight=val(t,(0,0),(.08,.08),(.3,1),(.7,1),(.855,0))
    for k,s in SIDES.items():
        a=c[k];delta=.072 if s>0 else 0
        a[3]=val(t,(0,a[3]),(.28,.11),(.70,.11),(.87,.218),(1.07,.364),(1.16,.177),(1.48,.186),(1.78,.222),(2.2,a[3]))
        # Push clear of the ground before the travel starts. Hind pins then swing freely.
        a[:3]=curve(t,(0,*a[:3]),(.70,*a[:3]),(.72,s*.493,.59,.05),(.811,s*.58,1.048,.204),
           (.933,s*.487,.819,.561),(1.067,s*.466,.676,.527),(1.195+delta,s*.493,.59,0),(2.2,*a[:3]))
        u=t-(.014 if s<0 else 0)*weight(t,0,.097)*weight(t,.298,.146)
        pin(c,k,u,(.073,.958,-.418,.137,.21,0,-1,1,.1,.44,.258,5),
           (.216,1.001,.81,.219,.05,1,-.55,1,-.28,.45,.28,45),
           (.3, .863,1.173,.146,-.1,1,-.45,1,-.56,.86,.231,59),
           (.7, .863,1.173,.146,-.1,1,-.45,1,-.56,.86,.231,59),
           (.808,1.058,.39,.503,.46,-.22,-1,1,-.46,.46,.287,1),
           (.858,1.171,-.226,.831,.13,-1,-.57,1,-.1,.42,.26,-21),
           (.957,.605,-2.13,1.041,-.21,-1,.01,1,0,.35,.109,-48),
           (1.014,.728,-1.88,.608,.06,-1,-.54,1,0,.2,.17,-46),
           (1.08,.798,-1.466,.00113,.08,0,-1,1,.02,.54,.258,-10),
           (1.181,.798,-1.466,.00113,.08,0,-1,1,.05,.34,.238,-5),
           (1.424+delta,.798,-1.466,.00113,.08,0,-1,1,.05,.45,.264,-4),
           (1.567+delta,1.04,-1.091,.177,.14,.31,-1,1,.1,.43,.21,-3),
           (1.76+delta,.85,-.656,.00113,.08,0,-1,1,.08,.66,.29,6),(2.2,.85,-.656,.00113,.08,0,-1,1,.08,.62,home[k][14],6))
    f=solve(c);M=f['core'][1]@rx(-90)
    # The rails telescope into the lead rim.
    if tight:
        for n in ('barL','barR'):f[n][1][:,1]*=1-.577*tight
        d=.18*tight*M[:,2]
        for n in ('barT','seed','spout'):move(f,n,-d)
        move(f,'barB',d);move(f,'cross',d*.53)
        p0,Q=f['spout']
        u=weight(t,.1,.3)*weight(t,.84,.70)
        f['spout']=p0+v(.0076,.0393,.0224)*u+Z*.109*weight(t,.149,.212)*weight(t,.297,.253),rz(-8.34*u)@ry(18.59*u)@rx(-19.01*u)@Q
        f['seed'][1][:,1]*=1-.39*tight
        for k,s in SIDES.items():
            a=c[k];A0=f['arm'+k][0]-d
            reach(f,k,A0,a[5:8],a[8:11],a[11:14],a[14],a[15])
            link(f,'leg'+k,f['leg'+k][0]+d,f['shin'+k][0])
    rock(f,weight(t,.864,.96)*weight(t,1.104,.999),.057,-26)
    for j,n in enumerate(['cross','barR','barL']):
        x=t-j*.049
        a=val(x,(1.07,0),(1.14,1),(1.32,.633),(1.55,.561),(1.677,-.15),(1.76,.083),(1.89,0))
        shunt(f,n,a*v([-.072,.044,-.058][j],.057,.021),a*[17,-12,9][j])
    return f
def snap(i,t):
    c=cc(i);home=HOME[i]
    high=(0,.225,.89,-8,0,0) if i==0 else (0,.044,.66,36,0,-1)
    base(c,t,(.061,.012,.016,.558 if not i else .701,54 if not i else 21,-3,-1),
        (.18,*high),(.36,*high),(.445,0,.086,.853 if not i else .708,21 if not i else 33,0,0),
        (.54,0,-.23,.52,61,0,0),(.625,.025,-.276,.368,72,-5,2),
        (.73,.034,-.244,.403,68,-2,6),(.833,.016,-.202,.374,72,4,3),
        (1.065,-.018,.024,home['base'][2]+.065,home['base'][3]-7,0,-6),(1.2,*home['base']))
    h=(0,2,-2,0) if not i else (8,-2,0,1)
    hang(c,t,start(i),(.114,-13 if not i else 14,5,-4,3),(.18,*h),(.36,*h),(.5,44,2,-6,-2),
        (.612,28,-4,4,3),(.724,58,-6,-3,0),(.854,27,8,0,-2),(1.07,-7,-4,2,1),(1.2,*start(i)[1:]))
    for k,s in SIDES.items():
        a=c[k];d=.067 if s<0 else 0
        q=weight(t,.50+d,.728+d)
        a[1]+=travel('snap',t)*(1-q)
        a[2]=val(t,(.5+d,0),(.61+d,.167),(.746+d,0))
        if i:
            lift=weight(t,.36,.555+.35*d)
            a[1]=home[k][1]+travel('snap',t)-.4*lift
            a[2]=val(t,(.36,0),(.434,.084),(.555+.35*d,0))
        a[3]=val(t,(0,a[3]),(.18,.218),(.36,.218),(.52,.297),(.667,.208),(.91,.177),(1.2,a[3]))
        p=(1.17,-.37,1.84,.18,-.31,1,1,.36,.43,.29,5) if not i else (1.037,-1.19,.462,-.38,-.23,-1,1,.32,1.72,.902,-5)
        pin(c,k,t,(.106,*((1.23,-.59,.863,1,-.2,.09,1,.33,.66,.301,-4) if not i else (1.75,-.36,.545,.71,-1,-.27,1,.5,.77,.34,-19))),
           (.18,*p),(.36,*p),(.449,1.466,-.789,1.48 if not i else .839,.031,-1,-.22,1,.26,.36,.282,-20),
           (.492,1.28,-1.194,1.097 if not i else .791,-.39,-1,-.51,1,.12,.39,.28,-42),
           (.563,.00265,-1.5,.51,-1,-.29,-.07,1,.1,.23,.295,-62),
           (.598,.066,-1.535,.469,-1,-.12,-.08,1,.14,.157,.243,-62),
           (.641,.03,-1.463,.35,-1,-.18,-.21,1,.05,.15,.229,-63),
           (.797+d,.235,-1.31,.231,-1,-.31,-.38,1,.035,.22,.267,-58),
           (.972+d,1.104+.248*i,-.694,.267,.19,.15,-1,1,.03,.61,.278,-12),
           (1.12+d*.4,*([.85,-.656,.00113,.08,0,-1,1,.08,.62,.251,6] if not i else [1.596,.061,.569,.41,0,-1,.58,0,1,.269,1])),
           (1.2,*(home[k][5:]*v(s,1,1,s,1,1,s,1,1,1,s))))
    f=solve(c)
    move(f,'spout',Z*.074*weight(t,.541,.609)*weight(t,.69,.628))
    # The lifted fan rotates through vertical, preserving the side of the stay.
    if not i:
        for k,s in SIDES.items():
            for n in ('arm','fore','tip'):
                # Follow the swing around the outside rather than spinning over the top.
                angle=val(t,(0,0),(.1,41),(.18,139),(.36,139),(.435,85),(.503,31))
                q=weight(t,.036,.09)*weight(t,.551,.452)
                if q:retwist(f,n+k,ry(-s*angle)[:,0],q)
    return f
def ease_socket(f,d):
    # Hinge the rim contact out onto the end of its casting.
    for k,s in SIDES.items():
        n='arm'+k;p,M=f[n];a=p+f['core'][1][:,0]*(s*d)
        b=f['fore'+k][0]
        strut(f,n,a,b,orient(b-a,M[:,0]))
def action(n,t):
    t=max(0,min(t,TIMES[n]))
    i=FORM.index(n.split('-')[1]) if '-' in n else (1 if n in ('topple','stamp') else 2 if n in ('sweep','lash') else 0)
    if n.startswith('hurt'):f=hurt(i,t)
    elif n.startswith('snap'):f=snap(i,t)
    elif n in ['notice','pounce','topple','stamp','sweep','lash']:f=globals()[n](t)
    else:return pieces(n,t,i)
    if n not in ('topple','sweep','lash','stamp'):
        ease_socket(f,.011*weight(t,0,.062)*weight(t,TIMES[n],TIMES[n]-.105))
    if n in ('sweep','topple','stamp','lash'):
        seatweight=weight(t,0,.19)*weight(t,TIMES[n],TIMES[n]-.193)
        for k in SIDES:
            if n=='sweep':seat(f,'leg',k,seatweight)
            if n in ('sweep','topple','lash'):seat(f,'arm',k,seatweight)
    return f
def rock(f,q,travel,angle):
    M=f['core'][1]@rx(-90)
    a,B=f['spout']
    f['spout']=a+M[:,1]*(q*travel),M@rx(angle*q)@M.T@B
def topple(t):
    c=cc(1);h=HOME[1]
    # A hinge about the two heels. Keep the whole upper frame in the falling space.
    pitch,r,g,radius,x,dy=curve(t,(0,h['base'][3],*h['base'][4:],h['base'][2],0,h['base'][1]),
        (.082,9,-2,-2,1.948,.033,.082),(.422,0,1,0,2.013,-.028,0),
        (.7,-20,0,0,2.03,0,0),(.807,-19.2,.73,-.6,2.038,.017,0),(.98,-20,0,0,2.03,0,0),
        (1.092,-9,0,0,2.01,0,0),(1.174,13,0,0,1.817,0,0),(1.20,29,0,0,1.628,0,0),(1.23333,57,0,0,1.419,0,0),(1.248,85,0,0,1.325,0,0),(1.25,89.6,0,0,1.32,0,0),
        (1.25014,90,0,0,1.32,0,0),(1.298,88.8,-.7,.5,1.30,.004,0),(1.339,90,0,0,1.32,0,0),
        (2,90,0,0,1.32,0,0),(2.125,82,-6,1,1.316,.038,0),(2.249,75,3,-4,1.322,-.063,0),
        (2.32,76,4,-5,1.278,-.075,0),(2.51,47,7,-6,1.406,-.115,0),(2.757,-7,-6,5,2.13,.054,0),
        (2.864,8,-2,-7,2.018,-.01,.062),(3,h['base'][3],*h['base'][4:],h['base'][2],0,h['base'][1]))
    U=rx(pitch);M=rz(g)@ry(r)@U
    rot=weight(t,.18,.664)*weight(t,2.78,2.52)
    support=val(t,(0,0),(.2,0),(.7,1),(2.52,1),(2.78,0))
    C=mix(v(x,dy,radius),v(x,0,(.125-.027*weight(t,1.12,1.25)*weight(t,2.16,2.023))*abs(U[1,2]))+U[:,2]*radius,rot)
    c['base']=v(*C,pitch,r,g)
    hang(c,t,start(1),(.182,12,-4,6,-3),(.427,-6,2,-10,4),(.70,-4,1,-9,1),(.98,-4,1,-9,1),
        (1.108,-3,2,-10,0),(1.23,72,0,-6,0),(1.251,89,0,0,0),(1.321,95,2,-4,2),(1.404,90,0,0,0),
        (2,90,0,0,0),(2.177,79,1,-4,-1),(2.32,77,-3,-7,3),(2.476,23,7,-7,4),(2.7,-17,9,4,-1),
        (2.82,17,-8,-3,3),(3,*start(1)[1:]))
    f=solve(c)
    for k,s in SIDES.items():
        ankle=h[k][:3]+.092*support*abs(U[1,2])*Z
        K=ankle+rotmix(I,U,support)[:,2]*mix(h[k][3],(radius-.473)*.49,support)
        H=C+M@hip(s)
        if t<.21 or t>2.69:
            q=weight(t,0,.21)*weight(t,3,2.69)
            K=mix(f['shin'+k][0],K,q);H=mix(f['leg'+k][0],H,q)
        link(f,'leg'+k,H,K)
        link(f,'shin'+k,K,ankle)
        d=.054 if s==1 else 0
        # Sweep each spar through the outside quadrant. Separate keys for the three sections.
        ref=IDLE[1];B=rz(h['base'][5])@ry(h['base'][4])@rx(h['base'][3])
        a0=B.T@(ref['arm'+k][0]-h['base'][:3])
        shift=weight(t,.005,.23)*weight(t,3,2.75)
        a=C+M@mix(a0,v(s*.358,-.011+(.027 if s<0 else -.002)*weight(t,1.12,1.25)*weight(t,2.16,2.023),.373),shift)
        for j,name in enumerate(('arm','fore','tip')):
            n=name+k
            D=B.T@ref[n][1];b=unit(D[:,1])
            ang=np.degrees(np.arctan2(b[0]*s,-b[2]));ln=np.linalg.norm(D[:,1])*[A,F,T][j]
            theta=[174,195,191][j]
            delay1=.035*j+d;delay2=d*1.58+.034*j
            u,l,dep=curve(t,(0,ang,ln,b[1]),(.072+delay1,ang+6,ln*.92,b[1]-.055),
                 (.30+delay1,[105,77,51][j],[.9,.83,.175][j],-.15),
                 (.466+delay1,[172,192,191][j],[.836,.763,.175][j],-.04),
                 (.692,theta,[.86,.792,.175][j],.0),(.98,theta,[.86,.792,.175][j],.0),
                 (1.21,theta,[.784,.718,.175][j],0),(1.251,theta,[.767,.694,.175][j],.004),
                 (1.316,theta-3,[.752,.707,.175][j],.026),(1.398,theta,[.767,.694,.175][j],.004),
                 (2,theta,[.767,.694,.175][j],.004),(2.126+delay2,[151,167,184][j],[.74,.68,.175][j],[.12,-.17,-.45][j]),
                 (2.32+delay2,[112,135,149][j],[.693,.617,.175][j],[-.10,-.44,-.69][j]),
                 (2.536+delay2,[62,42,62][j],[.82,.735,.175][j],-.36),
                 (2.735+delay2*.78,[21,-4,-25][j],[.833,.755,.175][j],.14),
                 (2.894+delay2*.4,ang+6,ln*.98,b[1]-.045),(3,ang,ln,b[1]))
            V=ry(-s*u);w=V@-Z*sqrt(max(0,1-dep*dep))+dep*Y
            axis=mix(D[:,0],V[:,0],weight(t,0,.22)*weight(t,3,2.8))
            tw=weight(t,.235+delay1,.444+delay1)*weight(t,2.624+delay2,2.309+delay2)
            if tw:
                axis=cos(tw*pi)*axis+s*sin(tw*pi)*(orient(w,axis)[:,2])
            new=a+M@w*l
            strut(f,n,a,new,M@orient(w,axis));a=new
    rock(f,weight(t,.27,.43)*weight(t,2.55,2.31),.057,-21)
    return f
def stamp(t):
    c=cc(1);h=HOME[1]
    base(c,t,(.085,-.049,0,1.89,9,4,-7),(.259,-.223,.036,2.019,-7,-7,12),
        (.40,-.245,.088,2.06,-12,-13,16),(.74,-.245,.088,2.06,-12,-13,16),
        (.855,-.169,.018,2.13,-5,-5,8),(.944,.031,-.112,1.737,24,7,-9),
        (1.031,.063,-.184,1.157,41,14,-17),(1.11,.014,-.216,1.277,31,9,-9),
        (1.23,.047,-.194,1.202,37,11,-12),(1.407,.07,-.135,1.25,33,8,-10),
        (1.707,-.025,.031,2.118,0,-6,-4),(1.9,*h['base']))
    hang(c,t,start(1),(.143,17,16,4,3),(.312,-16,-11,-3,-3),(.4,-1,3,0,1),(.74,-1,3,0,1),
        (.899,-9,-9,-4,-3),(1,31,8,8,6),(1.066,-11,-13,-6,-5),(1.127,23,11,5,4),
        (1.207,5,-7,-3,-2),(1.347,13,0,2,1),(1.682,-14,7,2,-2),(1.817,6,-6,-1,1),(1.9,*start(1)[1:]))
    for k,s in SIDES.items():
        a=c[k];q=.077 if s<0 else 0
        p=(1.983,.04,1.926,1,-.1,-.46,1,0,1,.236,-5) if s<0 else (1.484,.338,3.071,1,.13,.07,1,.14,.7,.231,-1)
        pin(c,k,t,(.11+q,.991,.143,1.049,.33,0,-1,1,.26,.27,.235,-6),(.4,*p),(.74,*p),
            (.926+q,1.685,.076,2.341,.808,-.02,-.74,1,.11,.56,.237,4),
            (1.091+q,1.043,-.687,.244,-.46,-.065,-1,1,.12,.13,.295,4),
            (1.224+q,1.09,-.705,.457,-.39,.11,-1,1,.06,.13,.279,3),
            (1.422+q,.833,-.623,.196,-.41,.19,-1,1,.1,.1,.26,4),
            (1.728+q,.57,.2*s,.872+.076*s,-.4,0,-1,1,.3*s,.21,.211,-3),
            (1.9,*(h[k][5:]*v(s,1,1,s,1,1,s,1,1,1,s))))
        a[3]=val(t,(0,a[3]),(.119,.64),(.40,.788),(.74,.788),(.881,.846),(.971,.433),
                 (1.04,.326),(1.125,.419),(1.219,.34),(1.41,.35),(1.729,.795),(1.9,a[3]))
    f=solve(c)
    if 0<t<.944:
        # Free knee pin, outside the window. Dwell on a contrasting diagonal.
        a=HOME[1]['R'][:3]
        e=curve(t,(.058,*a),(.106,.294,.094,.076),(.217,.691,-.493,.423),(.346,.936,-.998,1.527),
            (.4,.907,-1.014,1.767),(.74,.907,-1.014,1.767),(.839,.577,-.693,1.578),(.894,.322,-.11,.933),(.944,*a))
        K=curve(t,(0,*IDLE[1]['shinR'][0]),(.051,.26,.133,.752),(.11,.351,.039,.819),(.212,.759,-.299,1.358),(.314,.782,-.466,2.254),
            (.4,.665,-.494,2.738),(.74,.665,-.494,2.738),(.835,.857,-.552,2.253),
            (.895,.718,-.41,1.485),(.944,*f['shinR'][0]))
        H=f['legR'][0];M=f['core'][1]@rx(-90)
        q=weight(t,.105,.212)*weight(t,.938,.911)
        H=mix(f['barB'][0]+M@v(.219,.01,-.084),H,1-weight(t,0,.046)*weight(t,.948,.915))
        H=mix(H,f['barB'][0]+M@v(.328,-.074,-.046),q)
        link(f,'legR',H,K);link(f,'shinR',K,e)
    for j,n in enumerate(('barR','cross','barL','barT')):
        x=t-.031*j
        u=val(x,(.941,0),(.974,1),(1.034,-.66),(1.101,.4),(1.177,-.17),(1.27,0))
        if n!='barT':shunt(f,n,v(.016,-.05,.032)*u,u*(j-1)*6)
        elif u:assembly(f,n,v(0,-.012,.035)*u)
    move(f,'spout',-f['core'][1][:,2]*.083*weight(t,.884,.991)*weight(t,1.166,1.074))
    ease_socket(f,.014*weight(t,0,.105)*weight(t,1.9,1.756))
    return f
def sweep(t):
    c=cc(2);h=HOME[2]
    base(c,t,(.102,.06,-.031,.686,18,6,-9),(.319,.094,.083,.781,10,8,43),
        (.45,.036,.097,.833,12,16,53),(.72,.036,.097,.833,12,16,53),
        (.855,.051,.047,.813,22,6,54),(.95,0,0,.663,38,4,29),
        (1.066,0,0,.617,41,2,-26),(1.152,0,0,.63,39,3,-78),(1.25,0,0,.667,33,6,-121),
        (1.38,-.074,.025,.738,31,7,-143),(1.53,-.082,.061,.711,32,2,-132),
        (1.682,-.068,.049,.676,25,-6,-124),(1.921,.027,-.036,.662,22,-8,-56),
        (2.151,.018,-.027,.77,7,3,6),(2.30,*h['base']))
    hang(c,t,start(2),(.191,9,8,4,3),(.338,-7,-9,-4,1),(.45,9,7,1,-1),(.72,9,7,1,-1),
        (.918,-3,21,3,-4),(1.136,5,27,-1,5),(1.344,15,7,-4,2),(1.48,27,-25,4,-3),(1.72,21,1,3,1),
        (1.967,6,-23,-3,3),(2.164,-5,6,2,0),(2.3,*start(2)[1:]))
    # Polar IK for the cutting edge. Vary angular velocity, not the reach.
    theta,r,z,bow,lead=curve(t,(0,91.374,1.50155,h['R'][7],h['R'][14],0),
        (.124,76,1.677,.617,.254,-6),(.285,149,1.786,1.138,.474,10),(.45,222,1.347,1.404,.618,39),(.72,222,1.347,1.404,.618,39),
        (.841,163,2.211,1.15,.477,21),(.95,100,3.9,.90,.072,1),(1.014,65,3.9,.9,.049,0),
        (1.1,0,3.9,.9,.025,0),(1.186,-65,3.9,.9,.033,-2),(1.25,-100,3.9,.90,.041,-3),
        (1.346,-142,2.317,.794,.311,-32),(1.51,-158,1.219,.514,.367,-57),
        (1.684,-144,1.14,.312,.389,-44),(1.947,8,1.416,.343,.246,-52),
        (2.141,91,1.667,.7,.283,9),(2.30,91.374,1.50155,h['R'][7],h['R'][14],0))
    w=weight(t,0,.19)*weight(t,2.30,2.107)
    g=c['base'][5];U=rz(g);hand=rz(theta)@-Y
    a=c['R'];a[5:8]=mix(h['R'][5:8],hand*r+z*Z,w)
    a[8:11]=mix(h['R'][8:11],rz(lead)@hand+Z*val(t,(.12,-.82),(.45,.04),(.72,.04),(.95,0),(1.27,0),(1.54,-.64),(2.17,-.46)),w)
    a[11:14]=mix(a[11:14],rz(theta)@X*val(t,(.12,0),(.45,-1),(.72,-1),(.947,.4),(1.25,1),(1.67,1),(1.94,.44),(2.17,0))+.56*Z,w)
    a[14]=bow
    # Other rib rides the turning frame like a brake.
    pin(c,'L',t,(.174,1.294,-.253,.342,.12,-.14,-1,1,.08,.49,.279,4),
        (.45,.623,-.369,.185,-.52,.21,-1,1,-.14,.048,.546,9),(.72,.623,-.369,.185,-.52,.21,-1,1,-.14,.048,.546,9),
        (1.068,.892,.749,.461,.22,.31,-1,1,.19,.29,.256,11),(1.279,1.017,.424,.39,.28,-.09,-1,1,.12,.47,.28,6),
        (1.521,.863,-.235,.184,-.13,-.12,-1,1,0,.41,.295,7),(1.883,.896,-.53,.336,.39,-.01,-1,1,-.15,.44,.298,4),
        (2.093,1.374,-.225,.409,.442,-.31,-1,1,.3,.59,.243,1),
        (2.3,*(h['L'][5:]*v(-1,1,1,-1,1,1,-1,1,1,1,-1))))
    l=c['L']
    for j in (5,8,11):l[j:j+3]=mix(I,U,w)@l[j:j+3]
    for k in SIDES:c[k][3]=val(t,(0,h[k][3]),(.45,.176),(.72,.176),(.95,.131),(1.33,.129),(1.52,.125),(1.87,.135),(2.3,h[k][3]))
    w=weight(t,0,.18)*weight(t,2.3,2.126)
    f=solve(c)
    # Drive from a turning hip collar, leave both feet pinned in world space.
    M=f['core'][1]@rx(-90)
    for k,s in SIDES.items():
        a=f['leg'+k][0];b=f['shin'+k][0]
        link(f,'leg'+k,mix(a,f['barB'][0]+M@v(s*.217,-.034,-.081)-Z*.063,w),b)
        for n in ('arm','fore','tip'):
            j=n+k
            if s<0:
                u=f[j][1][:,1]
                f[j]=f[j][0],rotmix(f[j][1]/np.linalg.norm(f[j][1],axis=0),U@aim(U.T@u)@ry(l[15]*{'arm':1,'fore':.73,'tip':.4}[n]),w)*np.linalg.norm(f[j][1],axis=0)
            else:
                # Rotate the flat of the blade edge-on during the working arc.
                u=f[j][1][:,1];M0=f[j][1]/np.linalg.norm(f[j][1],axis=0)
                blade=orient(u,rz(theta)@X+Z*1.62*weight(t,.218,.45)*weight(t,.942,.72))
                f[j]=f[j][0],rotmix(M0,blade,w)*np.linalg.norm(f[j][1],axis=0)
    ease_socket(f,w*(.022+.032*weight(t,1.345,1.469)*weight(t,1.857,1.67)))
    return f
def lash(t):
    c=cc(2);h=HOME[2]
    base(c,t,(.083,.024,.028,.69,14,-7,8),(.26,.078,.079,.736,-4,12,-9),(.54,.078,.079,.736,-4,12,-9),
        (.682,.088,.024,.845,-9,4,8),(.81,.143,-.171,.816,18,-14,31),(.907,.125,-.281,.694,37,-21,39),
        (1.016,.06,-.35,.523,54,-13,32),(1.165,.007,-.276,.553,51,-7,26),
        (1.363,-.05,-.122,.6,36,9,9),(1.567,.018,.055,.804,2,-3,-5),(1.70,*h['base']))
    hang(c,t,start(2),(.12,7,8,3,-3),(.26,-5,-7,0,1),(.54,-5,-7,0,1),(.733,-8,8,3,-1),(.86,45,16,-6,5),
        (1.026,21,-8,4,-3),(1.195,42,9,0,-1),(1.438,0,-4,-4,1),(1.579,-9,-6,2,0),(1.7,*start(2)[1:]))
    for k in SIDES:
        c[k][3]=val(t,(0,h[k][3]),(.26,.154),(.54,.154),(.71,.207),(.922,.143),(1.17,.157),(1.579,.21),(1.7,h[k][3]))
    end=lambda k:(1.7,*(h[k][5:]*v(SIDES[k],1,1,SIDES[k],1,1,SIDES[k],1,1,1,SIDES[k])))
    u=(.604,-.219,2.769,-.046,.134,1,1,.24,.12,.206,-3)
    pin(c,'L',t,(.104,1.312,-.233,1.141,1,-.18,-.36,1,.1,1,.274,0),
        (.197,1.005,-.248,2.357,.41,-.02,1,1,.37,.12,.206,2),(.26,*u),(.54,*u),
        (.679,.821,-.672,2.575,.14,-.44,1,1,.14,.19,.213,1),(.738,.735,-1.365,2.163,-.03,-1,.405,1,.0,.86,.241,-5),
        (.848,.018,-4.3,1.326,-.052,-1,.04,1,0,.6,.029,-64),(.887,.026,-4.267,1.305,-.059,-1,-.04,1,0,.65,.063,-65),
        (.984,.255,-3.745,.495,.117,-1,-.813,.48,0,.97,.351,-59),(1.083,.449,-3.252,.148,.04,-.49,-1,.39,0,1,.249,-47),
        (1.228,.787,-2.49,.072,.29,-.44,-1,.56,.15,.56,.127,-42),
        (1.397,1.18,-1.301,.114,.08,.05,-1,.74,.09,.7,.273,-16),
        (1.548,1.41,.102,.44,.73,.41,-1,.42,.11,1,.292,2),end('L'))
    pin(c,'R',t,(.145,1.366,-.139,.299,-.1,-.26,-1,1,.3,.49,.269,7),
        (.26,.775,-.514,.12,-.45,.065,-1,1,-.01,.04,.373,6),(.54,.775,-.514,.12,-.45,.065,-1,1,-.01,.04,.373,6),
        (.781,1.367,.313,.774,.511,.44,-1,.63,.11,.7,.237,-2),(.976,1.27,.623,.316,.22,.41,-1,1,.28,.49,.215,1),
        (1.179,1.134,.31,.187,.29,.24,-1,1,.26,.38,.241,3),(1.423,1.233,-.089,.287,.194,-.16,-1,1,.14,.62,.244,1),
        (1.608,1.521,.095,.664,.55,.13,-1,.65,.03,1,.256,-1),end('R'))
    f=solve(c)
    # Use the projected transverse axis over the +Z singularity of the rest rig's aim.
    for n in ('armL','foreL','tipL'):
        q=weight(t,.065,.186)*weight(t,.929,.737)
        if q:
            u=f[n][1][:,1]
            rest=aim(u) if q<1 else I
            x=v(-1,.18,0)
            R=orient(u,x)
            if t>.54:
                a=weight(t,.625,.888)
                R=orient(u,mix(x,v(0,1,.97),a))
            f[n]=f[n][0],rotmix(f[n][1]/np.linalg.norm(f[n][1],axis=0),R,q)*np.linalg.norm(f[n][1],axis=0)
    rock(f,val(t,(0,0),(.089,.177),(.132,.23),(.18,.115),(.26,0),(.54,0),(.715,.164),(.745,.119),(.867,.019),(1.016,.13),(1.24,0))/.23,.078,-41)
    link(f,'legL',f['legL'][0]-.014*Z*weight(t,1.308,1.407)*weight(t,1.491,1.436),f['shinL'][0])
    ease_socket(f,.027*weight(t,0,.156)*weight(t,1.7,1.49))
    return f

# Loose castings. A web and outer stay share one skin and travel with the spar.
from source import raw
GEO=raw()
GROUPS={n:[n] for n in ('barL','barR','barT','barB','cross','spout','seed')}
for k in SIDES:
    GROUPS['wing'+k]=[n+k for n in ('arm','fore','tip')]
    GROUPS['foot'+k]=[n+k for n in ('leg','shin')]
MASK={n:np.flatnonzero(GEO[1][:,[list(bind).index(j) for j in group]].sum(1)>.5) for n,group in GROUPS.items()}
def shift(f,n,d):
    for j in GROUPS[n]:move(f,j,d)
def lay(f,notes=None,down=False):
    P=skin(GEO,f)
    for n,ids in MASK.items():
        z=P[ids,2].min()
        target=0 if notes is None else notes.get(n,0)
        if z<target or down:shift(f,n,(target-z)*Z)
    return f
def casting(f,n,x,y,spin,tip=0,bank=0):
    B=rz(spin)@ry(bank)@rx(tip)
    f[n]=v(x,y,0),B@bind[n][1]
def flatwing(f,k,x,y,angle,length,tilt,hook,roll):
    a=v(x,y,0)
    for i,(n,l) in enumerate(zip(('arm','fore','tip'),(.52*(length-T),.48*(length-T),T))):
        B=rz(angle+[0,hook,hook*1.13][i])@rx([tilt,-tilt*.71,-tilt*.87][i])
        b=a-l*B[:,1]
        strut(f,n+k,a,b,B@aim(-Y)@ry(roll))
        a=b
def flatleg(f,k,x,y,angle,length,bend=0,roll=0):
    a=v(x,y,0)
    for i,n in enumerate(('leg','shin')):
        B=rz(angle+i*bend)
        b=a+B[:,1]*length*[.54,.46][i]
        strut(f,n+k,a,b,B@aim(Y)@ry(roll))
        a=b
def jewel(f,x,y,z,angle,up):
    B=rz(angle)@rx(-up)@aim(-Y)
    f['seed']=v(x,y,z)-.382*B[:,1],B
@lru_cache(None)
def opened():
    f=bind.copy();f['core']=v(0,0,.11),rx(180)
    casting(f,'barT',.004,.731,-5,76,0)
    casting(f,'barB',-.012,-.656,14,99,1)
    casting(f,'barL',-.254,-.209,4,89,-1)
    casting(f,'barR',.251,-.193,-2,92,2)
    casting(f,'cross',.002,.008,-6,23,10)
    B=rz(-23)@rx(18)@ry(-14)
    f['spout']=v(.091,.351,0)-B@v(.134,.039,.079),B@bind['spout'][1]
    flatwing(f,'L',-.657,.267,-3,.819,-3,18,18)
    flatwing(f,'R',.66,.263,4,.846,-6,-24,-17)
    flatleg(f,'L',-.509,.202,-11,.482,23,0)
    flatleg(f,'R',.497,.108,12,.49,-21,-8)
    lay(f,down=True)
    jewel(f,-.016,-.303,.25,-9,26)
    return f
@lru_cache(None)
def heap():
    f=bind.copy();f['core']=v(0,0,.253),rx(119)
    casting(f,'barT',.0,.386,-11,73,-6)
    casting(f,'barB',-.014,-.437,2,116,0)
    casting(f,'barL',-.205,-.05,1,64,-5)
    casting(f,'barR',.211,-.029,7,68,3)
    casting(f,'cross',-.024,-.159,-18,59,16)
    B=rz(-9)@ry(-12)@rx(42)
    f['spout']=v(.064,.139,0)-B@v(.134,.039,.079),B@bind['spout'][1]
    flatwing(f,'L',-.495,.094,6,.777,-7,-12,67)
    flatwing(f,'R',.508,.109,2,.788,-9,13,-71)
    flatleg(f,'L',-.518,.126,1,.472,5,0)
    flatleg(f,'R',.484,.189,-1,.467,8,-4)
    lay(f,{'spout':.198},True)
    jewel(f,0,-.336,.19,0,1)
    return f
@lru_cache(None)
def ended():
    f=opened().copy()
    for n in GROUPS:
        if n in ('seed','barT'):continue
        a,_=f[GROUPS[n][0]]
        shift(f,n,v(-a[0]*.032,-a[1]*.028,0))
    jewel(f,-.005,-.31,.061,-2,-3)
    return lay(f)
@lru_cache(None)
def row():
    f=bind.copy();f['core']=v(0,0,.082),rx(180)
    casting(f,'barL',-.931,0,0,90)
    casting(f,'barR',.816,0,0,90)
    casting(f,'barT',-.705,0,90,90)
    casting(f,'barB',.512,0,90,90)
    casting(f,'cross',.23,0,90,90)
    B=rz(90)@rx(19)@ry(-15)
    f['spout']=v(-.342,.126,0)-B@v(.134,.039,.079),B@bind['spout'][1]
    for k,s in SIDES.items():
        flatwing(f,k,s*1.743,.472,0,.944,0,0,-17*s)
        flatleg(f,k,s*1.233,-.316,0,.632)
    jewel(f,.0,-.155,.064,0,0)
    return lay(f,down=True)
ORDER=['footL','footR','barB','barR','barL','cross','barT','wingL','wingR','spout','seed']
def joinchain(f,key,a,b,w,delta=O):
    p=None
    for j in GROUPS[key]:
        alpha=w if np.isscalar(w) else w[GROUPS[key].index(j)]
        h,R=trmix(a[j],b[j],alpha)
        f[j]=(p if p is not None else h+delta,R)
        p=tail(f,j)
def drift(f,n,B):
    p=f[GROUPS[n][0]][0]
    for j in GROUPS[n]:
        h,M=f[j];f[j]=p+B@(h-p),B@M
def away(f,n,alpha,side=.34,up=.09):
    s=SIDES[n[-1]]
    shift(f,n,alpha*v(s*side,0,up))
def fall(t,i):
    a=IDLE[i];b=opened()
    if t>=.35:return b.copy()
    if t<=0:return a.copy()
    f={'root':bind['root'],'core':trmix(a['core'],b['core'],weight(t,.037,.31))}
    # Each section drops hard onto its own resting face. A small second impact dies
    # out before the vulnerability window. Translate detached limbs around the rim.
    for j,key in enumerate(ORDER):
        begin=[0,.008,.049,.034,.059,.039,.069,.012,.031,.063,.072][j]
        hit=[.194,.234,.216,.244,.288,.271,.307,.258,.267,.325,.311][j]
        x=np.clip((t-begin)/(hit-begin),0.,1.)
        q=x*x*(1.4-.4*x)
        arc=4*x*(1-x)
        u=(t-hit)/(.35-hit)
        rebound=max(0,4*u*(1-u))*(.018+.007*(j%4))
        if key.startswith(('foot','wing')):
            w=[min(1,q+arc*d) for d in [0,-.042,-.085]]
            joinchain(f,key,a,b,np.clip(w,0,1))
            away(f,key,arc,.54 if key.startswith('wing') else .305,.084 if key.startswith('wing') else -.195)
        else:
            joinchain(f,key,a,b,q)
            d={'barT':v(.03,.124,.223),'barB':v(.03,-.23,-.248),'cross':v(.029,.031,-.007),
              'barL':v(-.118,-.09,.119),'barR':v(.137,-.063,.14),'spout':v(-.076,.156,.302),'seed':v(0,-.41,.1)}[key]
            shift(f,key,d*arc)
        if key=='wingL':shift(f,key,-X*.025*weight(t,.239,.263)*weight(t,.346,.294))
        if rebound:
            shift(f,key,rebound*Z)
            drift(f,key,rx(rebound*141*(-1)**j))
    return lay(f)
def form(t,i):
    if t<=0:return heap().copy()
    if t>=.9:return IDLE[i].copy()
    a=heap();b=IDLE[i]
    f={'root':bind['root'],'core':trmix(a['core'],b['core'],weight(t,.133,.62))}
    # A wave of tension passes up the stiles. The lamp remains on the ground
    # until the head is nearly supported by the legs.
    for j,key in enumerate(ORDER):
        begin=[.017,.073,0,.097,.154,.218,.158,.031,.069,.217,.487][j]
        hit=[.526,.569,.559,.605,.647,.681,.633,.673,.723,.716,.822][j]
        x=weight(t,begin,hit);arc=4*x*(1-x)
        lag=max(0,4*(t-hit)*(.9-t)/(.9-hit)**2)
        if key.startswith(('foot','wing')):
            w=[weight(t,begin+idx*.039,hit) for idx in range(3)]
            joinchain(f,key,a,b,w)
            away(f,key,arc,.585 if key.startswith('wing') else .361,.126 if key.startswith('wing') else -.068)
            if key=='wingL':shift(f,key,weight(t,.045,.101)*weight(t,.249,.138)*v(-.061,-.057,-.079))
            if key.startswith('foot'):
                shift(f,key, (.209*Y if i==1 else .131*Y)*arc)
                if i==1:shift(f,key,-Z*.279*arc)
                away(f,key,weight(t,.28,.421)*weight(t,.626,.481),.203,.0)
            if key.startswith('wing'):
                drift(f,key,ry(SIDES[key[-1]]*lag*5))
        else:
            joinchain(f,key,a,b,x)
            offset={'barT':v(0,-.013,.306),'barB':v(0,-.067,-.056),'barL':v(-.087,0,.082),'barR':v(.099,0,.123),
                 'seed':v(.082,-.475,.064),'spout':v(.051,.02,.528),'cross':v(-.06,-.248,.041)}[key]
            shift(f,key,offset*arc)
            if key=='seed':drift(f,key,rx(-22*lag))
            elif key=='spout':drift(f,key,ry(9*lag))
            elif key in ['cross','barL','barR']:shift(f,key,lag*v(.004,-.021,.018))
    # weight through the whole assembly, settling in two beats
    z=val(t,(0,0),(.17,.021),(.376,-.022),(.582,.082 if i!=1 else .161),(.702,-.038),(.81,.011),(.90,0))
    for key in GROUPS:
        if key not in ('footL','footR'):shift(f,key,max(0,z)*Z)
    move(f,'core',z*Z)
    return lay(f)
def gathering(t,dead=False):
    a=ended() if dead else opened();b=heap()
    if t<=0:return a.copy()
    if t>=1:return b.copy()
    f={'root':bind['root'],'core':trmix(a['core'],b['core'],weight(t,.05,.91))}
    for j,key in enumerate(ORDER):
        phase=[.13,.06,.17,.12,.06,.19,.14,.13,.18,.02,.1][j]
        w=weight(t,phase,.837+phase*.8)
        q=4*w*(1-w)
        shake=sin(31*t+3*j)*weight(t,0,.076)*weight(t,.72,.164)
        joinchain(f,key,a,b,w)
        if key.startswith(('wing','foot')):away(f,key,q,.119,.066)
        if key=='spout':shift(f,key,v(.045,.013,.177)*q)
        if key in ('wingR','wingL'):away(f,key,weight(t,0,.119)*weight(t,.395,.21),.042,.0)
        if key=='barT':shift(f,key,v(.034,0,.054)*q)
        shift(f,key,v(.005,-.007,.009)*shake)
        drift(f,key,ry(3*shake+q*(j%3-1)*5)@rz((1+j%3)*shake))
    return lay(f)
def killed(t):
    a=opened();b=ended()
    if t<=.534:return a.copy()
    if t>=1.448:return b.copy()
    f=a.copy()
    for j,key in enumerate(ORDER):
        x=t-[.085,.113,.029,.051,.074,.028,.123,.067,.042,.102,0][j]
        w=val(x,(.532,0),(.6,.3),(.706,1),(.769,.91),(1.047,.91),(1.126,.962),(1.319,0))
        joinchain(f,key,a,b,weight(x,1.05,1.301))
        p=f[GROUPS[key][0]][0]
        if key=='seed':
            q=val(t,(.534,0),(.591,1),(.626,.77),(1.05,.77),(1.121,.5),(1.301,0))
            shift(f,key,v(.008,.103,-.052)*q)
            drift(f,key,rx(4.1*q))
        elif key=='spout':
            drift(f,key,rx(15*w));shift(f,key,v(0,-.076,.107)*w)
        elif key.startswith('wing'):
            s=SIDES[key[-1]]
            shift(f,key,w*v(-s*.043*w,-.093,.204))
            drift(f,key,rz(-s*14*w*w)@ry(s*23*w))
        elif key.startswith('foot'):
            shift(f,key,w*v(0,-.014,.023))
        elif key=='barT':shift(f,key,w*v(0,-.039,0))
        elif key=='barB':shift(f,key,w*v(.026,.063,.015))
        elif key=='cross':shift(f,key,w*v(-.01,-.031,0))
        else:
            shift(f,key,w*v(-p[0]*.24,-.079,.012))
            drift(f,key,rx(-14*w))
    return lay(f)
@lru_cache(None)
def attempt():
    # An incomplete window. The top rail misses its seat.
    f=heap().copy()
    M=rz(-11)@ry(13)@rx(16)
    C=v(.01,-.081,.677)
    for n in ['barT','barB','barL','barR','cross']:
        f[n]=C+M@(bind[n][0]-Z),M@bind[n][1]
    shift(f,'barT',v(.071,.046,.041));drift(f,'barT',ry(-10))
    shift(f,'barR',v(.026,-.041,-.08))
    shift(f,'cross',v(.016,.048,0))
    return f
def die(t):
    a=heap();b=row()
    if t<=0:return a.copy()
    if t>=2.68:return b.copy()
    f=a.copy()
    for j,key in enumerate(ORDER):
        x=t-.044*[0,1,0,2,1,3,4,1,2,3,4][j]
        if key in ('barT','barB','barL','barR','cross'):
            w=val(x,(.007,0),(.16,.45),(.226,.417),(.375,1),(.454,.987),(.661,0),(.715,.055),(.793,0))
            joinchain(f,key,a,attempt(),w)
        elif key=='spout':
            w=val(t,(0,0),(.348,.16),(.786,.125),(.943,.026),(1.252,1),(1.394,.946),(1.615,0),(1.688,.094),(1.79,0))
            shift(f,key,v(-.065,.197,.579)*w)
            drift(f,key,ry(-16*w)@rx(-37*w)@rz(-19*w))
        elif key=='seed':
            u=val(x,(0,0),(.297,.26),(.65,0),(1.14,.68),(1.398,0))
            shift(f,key,v(.012,-.053,.266)*u)
        else:
            u=val(x,(0,0),(.338,1),(.753,.35),(1.14,.464),(1.61,0))
            away(f,key,u*weight(t,1.29 if key.startswith('wing') else 1.50,1.12),.155,.064 if key.startswith('wing') else 0)
        start_at=[1.588,1.512,1.845,1.749,1.702,2.028,1.893,1.296,1.351,1.796,2.177][j]
        end_at=[2.143,2.087,2.316,2.263,2.199,2.467,2.357,1.956,2.03,2.383,2.677][j]
        q=weight(t,start_at,end_at)
        if q:
            joinchain(f,key,a,b,q)
            if key=='spout':shift(f,key,v(.04,.29,.166)*4*q*(1-q))
            if key=='barT':shift(f,key,v(-.225,.265,.392)*4*q*(1-q))
            if key=='barB':shift(f,key,v(.162,-.273,.087)*4*q*(1-q))
            if key=='seed':shift(f,key,v(0,-.045,-.028)*4*q*(1-q))
            drift(f,key,rx((j%4-2)*14*4*q*(1-q)))
    f['core']=trmix(a['core'],b['core'],weight(t,1.62,2.6))
    return lay(f)
def pieces(n,t,i):
    if n.startswith('open'):return fall(t,i) if t<.35 else gathering((t-1.55)/.75)
    if n.startswith('form'):return form(t,i)
    if n=='killed':return killed(t)
    if n=='rise':return gathering(t/.9,True)
    if n=='die':return die(t)
    raise ValueError(n)

# Seat the detached sockets against the end faces of the sill and arch.
# Work in each casting's local frame, sampling support planes there.
@lru_cache(None)
def collar(s,n):
    phi=np.arange(194)*2.399963229728653
    z=(np.arange(len(phi))+.5)/len(phi)*2-1
    r=np.sqrt(1-z*z)
    axes=np.vstack((I,-I,np.c_[r*np.cos(phi),r*np.sin(phi),z]))
    rail='barT' if n=='arm' else 'barB'
    pts=GEO[0][MASK[rail],:3]-bind[rail][0]
    cap=pts[pts[:,0]*s>.073]
    j=n+('R' if s>0 else 'L')
    xyz=(GEO[0][GEO[1][:,list(bind).index(j)]==1,:3]-bind[j][0])@bind[j][1]
    xyz=np.unique(xyz[xyz[:,1]<.097],axis=0)
    return axes,(cap@axes.T).max(0),xyz,rail
def seat(f,n,k,q):
    s=SIDES[k]
    axes,plane,local,rail=collar(s,n)
    p,Q=f[rail]
    M=Q@bind[rail][1].T
    a,U=f[n+k];b=tail(f,n+k)
    centre=p+M[:,0]*s*.232
    d=unit(a-centre)
    # Two passes account for the change of span when the elbow remains pinned.
    for it in range(2):
        pts=(local@U.T+a-p)@M
        delta=(pts@axes.T).min(0)-plane-.0055
        towards=axes@(M.T@d)
        if delta.max()<.0004:break
        amount=(delta/np.maximum(.18,towards)).max()
        a=a-min(.07,amount)*(q if it==0 else q*q)*d
        strut(f,n+k,a,b,orient(b-a,U[:,0]))
        U=f[n+k][1]
