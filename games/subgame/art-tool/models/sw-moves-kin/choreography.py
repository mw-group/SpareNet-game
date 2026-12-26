"""Household • choreography in seconds, metres and degrees in the Blender frame."""
from motion import *
from functools import lru_cache
from mathutils import Matrix,Quaternion
from math import atan2
durations={'ring':2.2,'ringback':2.3,'close':2.7,'relink':2.,'relink-R':2.,'relink-L':2.,'hurt':.5,
           'open':2.2,'killed':1.6,'rise':1.2}
clips={f'{n}-{act}':L for n in (6,5,4,3) for act,L in
       [*list(durations.items())[:3],*((f'count2-{i}',4.6) for i in range(n)),*list(durations.items())[3:]]}
clips.update({'fling-'+a:1.9 for a in ('lead','link','hold')})
clips['3-die']=4.
def slerp(a,b,x):
    return np.array(Matrix(a).to_quaternion().slerp(Matrix(b).to_quaternion(),x).to_matrix())
def mix(a,b,x):return a+(b-a)*x
def pair(a,b,x):return mix(a[0],b[0],x),slerp(a[1],b[1],x)
def fade(t,k,h):return smooth((t-k)/(h-k))
def bump(t,a,b,c):return fade(t,a,b)*(1-fade(t,b,c))
def sat(x):return min(1.,max(0.,x))
length=lambda p:np.linalg.norm(p)
@lru_cache(None)
def track(data):
    # Split handles at extrema and holds, weighted slopes at transits.
    ts,*v=np.array(data,dtype=float).T
    v=np.array(v).T
    h=np.diff(ts)[:,None]
    d=np.diff(v,axis=0)/h
    m=np.zeros_like(v)
    a,b=d[:-1],d[1:]
    use=a*b>0
    m[1:-1][use]=(2*a[use]*b[use])/(a[use]+b[use])
    return ts,v,m
def key(t,*data):
    ts,v,m=track(data)
    if t<=ts[0]:return v[0].copy()
    if t>=ts[-1]:return v[-1].copy()
    i=np.searchsorted(ts,t,'right')-1
    h=ts[i+1]-ts[i];u=(t-ts[i])/h
    return mix(v[i],v[i+1],smooth(u))+h*u*(1-u)*((1-u)*m[i]-u*m[i+1])

# Body controls are absolute. Stagger the arrival of the ribs, face and cloth.
# x, y, z, pelvis pitch, lumbar, ribs, chin, yaw, lateral bend, gaze yaw, ear, hem
BASE=(0,.01368,.91923,1,2.8,5,3,-3.7,-1.3,-14.4,-3.7,0)
def skeleton(n,t,keys,lag=.035,d=1,inherit=0):
    def ev(phase):return key(t-lag*phase,*keys)
    h=ev(0);l=ev(1);c=ev(2);a=ev(3);cloth=ev(4)
    f={'root':(O,I)}
    def r(v,i,k=1):
        return orient(d*v[7]*k,v[i],d*v[8]*k)
    f['hips']=(h[:3]*V(d,1,1),r(h,3,.36))
    attach(f,'spine',r(l,4,.73))
    attach(f,'chest',r(c,5))
    attach(f,'neck',orient(d*mix(c[7],a[9],.47),mix(c[5],a[6],.54),d*mix(c[8],a[10],.56)))
    attach(f,'head',orient(d*a[9],a[6],d*a[10]))
    attach(f,'skirt',orient(d*cloth[7]*.56,cloth[3]*.18,d*cloth[11]))
    if inherit:
        for j in ('hips','spine','chest','neck','head','skirt'):
            p,r=pair(f[j],idle[n][j],inherit)
            if j=='hips':f[j]=p,r
            else:attach(f,j,r)
    return f
def limits(t,L,a=.32,b=.31):
    return max(1-fade(t,.012,a),fade(t,L-b,L-.012))
def foot(k,x=None,y=0,z=0,pitch=0,yaw=0,roll=0):
    # z is the space UNDER the tilted shoe. Match the extreme sole vertex.
    s=sides[k]
    r=orient(yaw,pitch,roll)
    lift=-np.min(sole[k]@r[2])
    return V(.12*s if x is None else x,y,z+lift),r
def step(t,k,*points):
    # time, x, y, clearance, pitch, toe-out, roll
    v=key(t,*points)
    return foot(k,*v)
def home(k):return (.12*sides[k],0,0,0,0,0)
def legs(f,feet,spread=.16,seated=0):
    for k,s in sides.items():
        p,r=feet[k]
        q=V(s*spread,-1,0)+.65*r@-Y
        q=mix(q,V(s*1.18,-.12,1),seated)
        solve(f,['leg','shin','foot'],k,p,unit(q),r)
def seam(n,s,ctl):
    # Mid-edge tangential travel, inward radial displacement, level, twist, slope, yaw
    u,y,z,w,tilt,yaw=ctl;a=pi/n
    q=rot(Z,s*a)
    return .75*tangent(s,a)+q@V(u,y,z), q@orient(yaw,w,tilt)@rot(Z,-s*pi/6)
def reset(source,meshes):
    global idle,sole,neutral
    idle=source;neutral={};sole={}
    for k,s in sides.items():
        name='foot'+k
        body=next(m for m in meshes if m.name=='body')
        sole[k]=np.array([p for p,w in zip(body.v,body.w) if w.get(name)==1 and p[2]<.001])-bones[name][1]
    for n,f in idle.items():
        a=pi/n
        A=[]
        for k,s in sides.items():
            p,r=f['knot'+k];q=rot(Z,-s*a)
            A.append((q@(p-.75*tangent(s,a)),q@r@rot(Z,s*pi/6)))
        p,r=pair(*A,.5)
        neutral[n]=(*p,np.degrees(atan2(r[2,1],r[1,1])),0,0)
def grip(f,k,target,pole,slide=O):
    # Same two-bone chain as the source, distributing strong tension between both links.
    s=sides[k];h,r=target
    attach(f,'arm'+k)
    a=f['arm'+k][0]+slide
    # The sleeve cap can ride the collar by up to four centimetres under load.
    C0=f['chest'][1]
    pull=fade(length(h-a),.742,.927)
    a=a+.045*pull*unit(h-a)+.022*pull*s*C0[:,0]
    d=length(h-a);u=(h-a)/d
    A,B,C=bind(s);b=length(B-A);c=length(C-B)
    t=d/(b+c)
    stretch=1+.5*(t-1+sqrt((t-1)**2+.00025))
    b*=stretch;c*=stretch
    x=(d*d+b*b-c*c)/(2*d)
    j=a+u*x+sqrt(max(.000036,b*b-x*x))*unit(pole-u*(pole@u))
    f['arm'+k]=a,C0@swing(B-A,C0.T@(j-a))
    f['fore'+k]=j,swing(C-B,h-j)
    f['knot'+k]=h,r
def finish(f,n,ctl,feet=None,free=None,spread=.16,elbow=-.93,flair=-.27,seated=0):
    legs(f,feet or {k:foot(k) for k in sides},spread,seated)
    for k,s in sides.items():
        target=seam(n,s,ctl)
        out={3:1.,4:.935,5:.017,6:0}[n]
        pole=mix(V(s*flair,.95,elbow),V(1.15*s,.12,-.67),out)
        if free:target,pole=free(k,s,target,pole)
        grip(f,k,target,pole, (V(.031*s,-.051,0)*seated*fade(f["chest"][1][2,1],.16,.83)))
    return f

def spinshoe(n,k,t,T,D,d):
    # At stance, apply the inverse rotation about the table to the entire shoe.
    # Leading foot skims forward and lands wide. The other skips under the hem.
    s=sides[k];lead=s*d>0;r=.75/sin(pi/n)
    cycle=D/3
    w=rad(370)/D*d
    span=cycle*.141
    mid=T+cycle*(.102 if lead else .602)
    u=(t-mid)/cycle
    i=min(2,max(0,int(np.floor(u+.5))))
    tau=t-mid-i*cycle
    X0=.319*s
    Y0=.058 if lead else -.041
    angle0=atan2(X0,r-Y0);rho=np.hypot(X0,r-Y0)
    def planted(v):
        a=angle0-v*w
        return V(rho*sin(a),r-rho*cos(a),0,0,np.degrees(-v*w)+s*12,0)
    if abs(tau)<=span/2:return foot(k,*planted(tau))
    def swingpath():
        if u<0:
            t0=mid-span/2
            if lead:
                return step(t,k,(T-.102,*home(k)),(T-.039,s*.31,-.04,.103,7,16*s,6*s),(t0,*planted(-span/2)))
            wind=.18 if d>0 else .265
            return step(t,k,(wind,*home(k)),(wind+.071,.251*s,.016,.078,17,s*15,7*s),
                        (wind+.143,.354*s,-.087,0,0,s*16,0),(T-.102,.354*s,-.087,0,0,s*16,0),(T-.039,s*.264,-.046 if lead else .087,.081,11,14*s,5*s),(t0,*planted(-span/2)))
        if u>2:
            t0=mid+2*cycle+span/2
            return step(t,k,(t0,*planted(span/2)),(t0+.056,s*.225,.046,.13,24,10*s,4*s),
                        (T+D+(.0 if lead else .08),s*(.356 if lead else .205),-.095 if lead else .103,0,0,s*17,0),
                        (T+D+(.13 if lead else .19),s*(.356 if lead else .205),-.095 if lead else .103,0,0,s*17,0),
                        (T+D+(.215 if lead else .28),s*.206,-.08,.062,11,10*s,0),
                        (T+D+(.306 if lead else .376),*home(k)))
        x=(tau/cycle-.0705)%1/.859
        return step(x,k,(0,*planted(span/2)),(.19,.105*s,.111 if lead else .208,.125,31,4*s,8*s),
                    (.47,.254*s,.187 if lead else .060,.233,37,15*s,13*s),
                    (.77,.526*s,-.071 if lead else .019,.133,7,24*s,4*s),(1,*planted(-span/2)))
    
    air=swingpath()
    # Keep matching the table velocity through toe-off and the instant before
    # landing. Blend back to the airborne path only after clearing the plank.
    dt=abs(tau)-span/2
    if dt>=.018:return air
    p,r=foot(k,*planted(tau))
    clear=.028*fade(dt,0,.016)
    return pair((p+Z*clear,r),air,fade(dt,.004,.018))
def spin(n,t,d=1):
    back=d<0
    T,D,L=(.8,.55,2.3) if back else (.95,.65,2.2)
    end=T+D
    coil=T-.50 if not back else .35
    hold=T-.10
    # The shoulders face across the pull. A low inward hinge opens into a sail.
    keys=[(0,*BASE),(coil*.38,.029,.07,.846,-1,-4,1,14,8,5,-9,-5,3),
          (coil-.076,-.104,.128,.751,-10,-25,-36,-25,-16,-14,29,8,7),
          (hold-.057,-.112,.138,.739,-11,-28,-38,-27,-19,-16,33,9,9),
          (hold+.011,-.042,.101,.736,2,-17,-30,-22,-15,-9,32,3,14),
          (T+.033,.012,.080,.817,19,43,48,33,18,10,46,11,22),
          (T+.122,.024,.096,.856,20,38,39,25,14,7,34,4,20),
          (end-.055,-.018,.083,.819,19,41,42,29,12,4,36,3,28),
          (end+.056,.084,.12,.658,22,45,54,64,13,11,19,19,-8),
          (end+.169,.046,.128,.715,12,23,39,63,7,6,-8,13,-12),
          (end+.244,-.035,.08,.774,4,6,21,39,-14,-9,-18,-12,7),
          (L-.22,-.025,.024,.889,1,-3,-7,6,-9,-6,-13,-6,2),(L-.105,*BASE)]
    if back:
        # The return turn is a lower, sharper hook. The chin tucks across the collar.
        keys[2]=(keys[2][0],-.132,.126,.694,-12,-26,-34,13,-20,-21,41,19,13)
        keys[3]=(keys[3][0],-.138,.134,.684,-13,-29,-37,15,-22,-22,44,21,16)
    f=skeleton(n,t,keys,.027,d,limits(t,L,.32,.285))
    pulse=sin((t-T)*6*pi/D)*bump(t,T,T+.115,end+.075)
    p,r=f['hips'];f['hips']=p+Z*.026*pulse+X*d*.014*pulse,r
    for j in ['spine','chest','neck','head','skirt']:attach(f,j,f[j][1])
    ctl=key(t,(0,*neutral[n]),(.156,.03,.015,1.072,-4,3,5),
        (coil,-.045,.185,.809,-30,-7,-8),(hold,-.052,.206,.798,-32,-9,-9),
        (T-.02,-.027,.134,.862,-17,-6,-8),
        (T+.059,.045,-.109,1.318,28,9,3),(T+.156,.017,-.074,1.242,17,7,3),
        (end-.015,.013,-.082,1.227,23,8,3),
        (end+.121,.013,-.061,.942,10,-9,3),(end+.241,-.048,.058,.796,-19,-12,-5),
        (L-.174,.009,.014,1.033,-6,4,5),(L-.012,*neutral[n]))
    if back:
        hook=fade(t,.119,.35)*(1-fade(t,.7,.84))
        ctl+=V(-.039,-.019,.079,-6,-8,3)*hook
    ctl[[0,4,5]]*=d;ctl[2]+=.032*pulse
    feet={k:spinshoe(n,k,t,T,D,d) for k in sides}
    out=finish(f,n,ctl,feet,spread=.34,elbow=-.96+.51*bump(t,.13,coil,T+.06),flair=.16)
    if back and t<.32:
        old=spin(n,1.65)
        v=fade(t,.01,.32)
        for j in ['hips','spine','chest','neck','head','skirt']:
            p,r=pair(old[j],out[j],v)
            if j=='hips':out[j]=p,r
            else:attach(out,j,r)
        for k,s in sides.items():
            # The late foot at the catch is still airborne.
            p,r=old['foot'+k]
            x=bump(t,.012,.126 if s==1 else .092,.242 if s==1 else .224)
            y=fade(t,.012,.242 if s==1 else .224)
            feet[k]=mix(p,feet[k][0],y)+.093*Z*x,slerp(r,feet[k][1],y)
        def cross(k,s,tr,q):
            return pair(old['knot'+k],tr,v),q
        out=finish(out,n,ctl,feet,cross,spread=.34,flair=.16,elbow=-.96+.51*bump(t,.13,coil,T+.06))
        if t<.01:return old
    return out
def runshoe(k,t):
    s=sides[k];start=.6 if s==1 else .766666666667
    # Five frames between opposite feet. Two and a half in contact.
    end=start+.08333333333
    if t<.6:return foot(k)
    if t<start:
        return step(t,k,(.6,*home(k)),(.681,.152*s,.112,.187,19,7*s,4*s),(start,.159*s,-.337,0,0,0,0))
    if s==1:
        end=.6+1.25/30
        if t<=end:return foot(k,.12,(t-start)*8)
    elif t<=end:return foot(k,.159*s,-.337+(t-start)*8)
    if s==1 and t<=1.016666666667:
        if t<start+1/3:
            return step(t,k,(end,.12*s,1/3,0,0,0,0),
                  (end+.067,.156*s,.493,.19,52,2*s,0),(end+.147,.14*s,.256,.32,59,3*s,-5),
                  (end+.229,.139*s,-.261,.152,5,1*s,-5),(start+1/3,.159*s,-.337,0,0,0,0))
        return foot(k,.159*s,-.337+8*(t-start-1/3))
    last=1.016666666667 if s==1 else end
    return step(t,k,(last,.159*s,.329666667,0,0,0,0),(last+.059,.159*s,.445,.162,42,7*s,0),
             (1.06 if s==-1 else 1.13,.211*s,-.287 if s==-1 else -.092,.103,3,17*s,4*s),
             (1.1 if s==-1 else 1.185,.245*s,-.193 if s==-1 else .057,0,0,14*s,0),
             (2.29 if s==-1 else 2.387,.245*s,-.193 if s==-1 else .057,0,0,14*s,0),
             (2.39 if s==-1 else 2.502,.171*s,-.052,.073,7,6*s,0),
             (2.49 if s==-1 else 2.621,*home(k)))
def close(n,t):
    keys=[(0,*BASE),(.093,0,.03,.851,5,8,13,21,0,0,0,-4,0),
          (.235,0,-.037,.938,-2,-10,-16,-41,0,0,3,4,0),
          (.593,0,-.044,.938,-2,-12,-19,-44,2,0,0,3,0),
          (.68,-.027,-.01,.822,6,11,14,-2,-7,-3,4,-3,2),
          (.83,.019,-.018,.845,7,9,12,3,7,5,-6,4,-4),
          (.991,-.03,-.014,.824,8,8,11,0,-9,-3,5,-3,7),
          (1.09,.031,.061,.886,-5,-8,-13,-21,9,3,-6,0,2),
          (1.127,.035,.119,.874,2,-2,-8,-17,8,6,-5,0,0),
          (1.254,.045,.192,.632,27,63,78,101,-7,4,6,-7,-4),
          (1.405,.041,.186,.673,19,52,64,90,-6,1,3,6,5),
          (1.66,.018,.181,.653,22,57,71,97,-3,1,2,9,3),
          (1.93,-.011,.174,.69,21,52,63,87,3,-4,1,4,-3),
          (2.24,-.026,.183,.647,22,59,71,99,5,-7,1,-5,-4),
          (2.46,.018,.031,.872,6,16,24,51,-5,3,-9,-8,2),
          (2.54,.016,.007,.929,1,0,-1,-4,-8,2,-14,-6,3),(2.606,*BASE)]
    f=skeleton(n,t,keys,.024,inherit=limits(t,2.7,.22,.263))
    p,r=f['hips'];f['hips']=p-.032*Z*cos((t-.64)*12*pi)*bump(t,.59,.78,1.19),r
    for j in ['spine','chest','neck','head','skirt']:attach(f,j,f[j][1])
    ctl=key(t,(0,*neutral[n]),(.129,0,.075,.914,-12,0,0),
          (.3,0,-.05,1.518,27,0,0),(.6,0,-.064,1.557,31,0,0),
          (.755,-.019,-.083,1.484,24,-4,5),(.895,.019,-.068,1.421,18,5,-2),
          (1.078,0,-.065,1.531,25,2,1),(1.145,0,-.086,1.615,30,0,0),
          (1.221,0,-.321,1.241,14,0,0),(1.292,0,-.454,.718,-35,0,0),
          (1.436,0,-.342,.775,-31,5,0),(1.717,.019,-.306,.67,-32,6,0),
          (2.012,-.013,-.291,.736,-19,-6,0),(2.304,-.012,-.307,.65,-28,-5,0),
          (2.525,.018,.05,.994,-9,3,0),(2.68,*neutral[n]))
    ctl[1]*=1-.24*fade(1/n,.19,.333)*bump(t,1.14,1.292,2.43)
    return finish(f,n,ctl,{k:runshoe(k,t) for k in sides},spread=.35,flair=.16,elbow=-1.42)

def count(n,t,i):
    b=(i+1)*.35
    # Keep the gaze sharp and low. The vacant beats get no response.
    gaze=[(0,-14.,3.,-4.)]
    for j in range(n):
        dt=(j+1)*.35
        angle=2*pi*(j-i)/n
        direction=np.sign(sin(angle)) if abs(sin(angle))>.001 else 0
        look=direction*(28+32*abs(sin(angle)))
        if i!=j:
            gaze.extend([(dt-.219,look,17,6*direction),(dt+.013,look,22,4*direction)])
        else:
            gaze.extend([(dt-.225,-16,-12,9),(dt-.085,-13,-9,10),(dt,-9,29,-6)])
    if n==6:gaze[-1]=(2.1,*gaze[-1][1:])
    else:gaze.append((n*.35+.15,0,12,1))
    gaze.append((3.,*gaze[-1][1:]))
    before=[(0,*BASE),(b-.335,*BASE),(b-.208,.073,.053,.891,-3,-6,-7,-10,-13,9,-12,11,-7),
        (b-.101,.097,.065,.921,-6,-11,-12,-10,-16,10,-18,13,-10),
        (b,.004,.036,.828,6,9,13,26,6,-4,-5,-7,9),(b+.147,*BASE)]
    # Finish the sixth stamp dead, with the chin tucked.
    if b>2.09:
        before[-2]=(b,*BASE);before.pop()
    if b<.36:before.pop(0)
    keys=[*before,(3.,*BASE),(3.045,.002,.068,.839,-2,-3,-3,12,0,0,0,0,0),
          (3.112,0,.177,.747,14,26,31,-12,0,1,1,1,3),
          (3.186,0,.192,.755,16,31,37,-9,0,1,0,3,1),
          (3.37,.007,.177,.777,14,27,32,-9,1,1,0,0,1),
          (3.78,.026,.147,.738,16,41,52,25,-4,4,3,10,5),
          (4.034,.013,.125,.765,13,33,43,41,-5,4,5,13,4),
          (4.34,-.016,.016,.904,1,5,8,22,4,-3,-8,0,-3),
          (4.481,*BASE)]
    weight=bump(t,b-.335,b-.115,min(2.10,b+.193))
    f=skeleton(n,t,keys,.022,inherit=(1-weight)*(1-fade(t,3.,3.066))+fade(t,4.25,4.587))
    if t<3.146:
        yaw,pitch,roll=key(t,*gaze)
        wt=fade(t,.012,.136)*(1-fade(t,3.,3.146))
        for k,m in [('neck',.49),('head',1)]:
            attach(f,k,slerp(f[k][1],orient(yaw*m,pitch*m,roll*m),wt))
    feet={'L':foot('L'),'R':step(t,'R',(b-.325,*home('R')),(b-.239,-.199,.013,.242,39,-18,-8),
             (b-.15,-.212,-.199,.412,43,-19,-11),(b-.091,-.208,-.224,.406,33,-19,-8),
             (b-.037,-.156,-.106,.194,15,-8,-3),(b,*home('R')))}
    ctl=key(t,(3.,*neutral[n]),(3.025,0,.019,.95,-13,0,0),
        (3.086,0,-.231,1.169,3,0,0),(3.16,0,-.453,1.304,32,0,0),
        (3.312,.004,-.412,1.279,26,2,1),(3.666,-.007,-.381,1.199,20,-3,0),
        (3.968,-.019,-.321,1.067,3,-4,1),(4.301,.017,.024,.884,-20,7,1),(4.585,*neutral[n]))
    def stamp(k,s,tr,q):
        if n==5:q=mix(q,V(s*1.01,.16,-.65),.93*weight)
        return tr,q
    return finish(f,n,ctl,feet,stamp,spread=.16+.26*weight,flair=-.27+.31*weight)

def relink(n,t,who):
    d=sides.get(who,0)
    keys=[(0,*BASE),(.137,.024,-.026,.82,7,19,21,-13,6,7,13,11,1),
        (.287,-.051,.043,.796,12,26,31,18,-9,-6,-8,-9,11),
        (.479,-.016,.033,.842,6,15,19,26,4,-4,3,1,-6),
        (.742,.043,.014,.759,7,24,31,23,6,8,10,3,-7),
        (1.026,-.025,.007,.837,7,13,9,2,-8,-6,-10,-5,4),
        (1.183,.006,.044,.879,0,1,1,-7,2,0,0,0,0),
        (1.333,.007,.127,.725,-6,-13,-17,25,4,2,0,2,6),
        (1.57,-.027,.087,.766,-7,-16,-21,32,-3,-4,-7,-1,0),
        (1.813,-.008,.012,.927,2,6,9,8,-5,-1,-16,-6,-7),(1.875,*BASE)]
    f=skeleton(n,t,keys,.032,inherit=limits(t,2.,.215,.299))
    if d:
        turn=key(t,(0,0,0,0),(.139,18,-9,5),(.366,58,-24,14),(.612,74,16,10),
             (.825,46,28,19),(1.04,69,-13,3),(1.234,83,3,7),(1.52,64,28,14),(1.841,0,0,0))
        for j,w in [('spine',.13),('chest',.21),('neck',.56),('head',1)]:
            a,r=f[j]
            attach(f,j,orient(d*turn[0]*w,turn[1]*w*.62,d*turn[2]*w)@r)
    ctl=key(t,(0,*neutral[n]),(.145,.041,-.07,1.369,8,6,2),(.304,-.039,-.093,1.66,23,-9,4),
        (.452,-.024,-.037,1.531,15,-6,7),(.773,.03,-.022,1.28,9,5,-3),
        (1.019,-.024,.019,1.477,-6,-4,-7),(1.20,0,.014,1.412,-2,0,0),
        (1.401,0,.169,.907,-26,0,0),(1.579,0,.153,.835,-29,0,0),
        (1.84,.004,-.003,1.029,-6,-4,0),(1.976,*neutral[n]))
    def free(k,s,tr,q):
        if k!=who:return tr,q
        x,y,z,tw,up=key(t,(0,.505,-.02,1.15,4,8),(.205,.409,-.199,1.828,23,-17),
             (.36,.506,-.184,1.751,14,-24),(.568,.331,-.378,1.345,-29,13),
             (.73,.424,-.446,1.20,-19,24),(.906,.666,-.258,1.438,7,15),
             (1.058,.598,.047,1.632,29,-14),(1.205,.522,.24,1.421,-4,0))
        u=fade(t,.007,.181)*(1-fade(t,1.019,1.20))
        return pair(tr,(V(s*x,y,z),orient(-s*30,tw,s*up)@rot(Z,-s*pi/6)),u),mix(q,V(s*.54,.74,-1),u)
    feet={}
    for k,s in sides.items():
        a=.03 if s==1 else .219
        x=.275 if s==1 else .21
        y=-.144 if s==1 else .066
        ret=1.338 if s==1 else 1.583
        feet[k]=step(t,k,(a,*home(k)),(a+.111,.22*s,-.068,.105,19,17*s,5*s),
            (a+.226,x*s,y,0,0,16*s,0),(ret,x*s,y,0,0,16*s,0),
            (ret+.126,.16*s,-.032,.065,12,8*s,5*s),(ret+.26,*home(k)))
    return finish(f,n,ctl,feet,free,spread=.29,flair=.19,elbow=-1.4)
def hurt(n,t):
    keys=[(0,*BASE),(.053,-.008,.044,.898,-3,-5,-8,-6,4,3,9,1,-2),
        (.108,.03,.064,.826,-4,-12,-21,-24,21,12,23,16,-7),
        (.195,-.049,.081,.829,3,12,14,26,-14,-13,-19,-21,10),
        (.302,-.013,.012,.895,6,10,19,34,-7,4,-13,1,6),(.407,*BASE)]
    ctl=key(t,(0,*neutral[n]),(.084,.007,.005,.966,2,1,0),(.184,-.066,.047,1.129,-17,-15,9),
        (.281,.042,-.027,.994,12,12,-4),(.384,-.018,.015,.889,-12,-6,1),(.49,*neutral[n]))
    return finish(skeleton(n,t,keys,.018,inherit=limits(t,.5,.113,.135)),n,ctl,spread=.19)
KNEE=(.008,.035,.472,12,18,26,71,-4,3,-11,10,-1)
def knees(k):return (.169*sides[k],.486,.001,85,6*sides[k],0)
def prayer(n,act,t):
    low=(0,.03,.728,-11,0,0)
    feet={k:foot(k,*knees(k)) for k in sides}
    if act=='open':
        keys=[(0,*KNEE),(.37,-.009,.04,.496,10,15,22,60,-1,-2,3,3,2),
            (.765,-.019,.044,.498,9,14,20,58,1,-3,8,1,2),
            (1.192,-.014,.039,.472,14,20,30,73,4,-4,13,-6,-3),
            (1.7,.021,.037,.466,15,21,31,74,-2,6,-7,11,-1),
            (2.063,*KNEE)]
        ctl=key(t,(.024,*low),(.483,-.008,.021,.781,-5,3,2),(.862,.005,.023,.795,-3,4,3),
            (1.429,.014,.046,.687,-19,-2,-1),(1.778,-.004,.053,.679,-17,-3,-2),(2.18,*low))
    elif act=='killed':
        keys=[(0,*KNEE),(.346,-.009,.038,.495,12,19,27,56,-3,-3,-7,-6,1),
            (.57,-.004,.038,.483,13,20,30,59,-2,-1,-5,2,1),
            (.672,.011,.087,.534,-3,-14,-23,-42,13,8,27,16,-7),
            (.817,.007,.033,.514,4,0,-1,-19,6,4,4,13,-3),
            (.999,.014,.045,.507,1,-5,-12,-17,9,5,11,8,-5),
            (1.161,-.018,.086,.466,19,32,48,83,-7,-7,-19,-7,9),
            (1.334,-.019,.059,.469,16,29,40,78,-3,-4,-2,-1,0),
            (1.488,*KNEE)]
        ctl=key(t,(0,*low),(.459,-.008,.026,.744,-8,2,0),(.611,0,.03,.737,-11,0,0),
            (.75,.048,.006,1.063,13,8,4),(.88,-.017,.034,.958,5,-5,-3),
            (1.062,.013,.032,.99,12,5,0),(1.245,-.007,-.033,.713,-18,-4,2),(1.588,*low))
    else:
        keys=[(0,*KNEE),(.116,-.039,.04,.481,18,24,36,76,-7,-7,-14,-6,5),
              (.294,-.061,.039,.552,12,17,19,37,-17,-9,1,-4,6),
              (.467,.033,-.007,.614,17,25,34,42,-4,12,16,9,-4),
              (.635,.051,.061,.753,13,18,27,46,7,7,9,6,-12),
              (.836,.034,.009,.874,5,7,14,23,5,4,-3,6,4),
              (.951,.008,.018,.928,-1,-5,-7,-12,-5,-2,-17,-8,5),(1.082,*BASE)]
        ctl=key(t,(0,*low),(.157,.012,-.037,.729,-17,4,3),(.358,-.044,-.029,1.043,17,-7,-4),
            (.596,-.009,-.063,1.063,2,6,2),(.886,.016,-.022,1.163,7,6,3),(1.174,*neutral[n]))
        for k,s in sides.items():
            a=.144 if s>0 else .516
            feet[k]=step(t,k,(a,*knees(k)),(a+.131,.235*s,.213,.067,69,16*s,5*s),
              (a+.263,.19*s,-.043,.09,19,11*s,2*s),(a+.382,*home(k)))
    f=skeleton(n,t,keys,.027,inherit=fade(t,.875,1.188) if act=='rise' else 0)
    return finish(f,n,ctl,feet,spread=.26,flair=-.06)

def die(n,t):
    keys=[(0,*BASE),(.182,-.023,.037,.86,3,4,10,21,-11,-5,-39,-8,3),
        (.386,.022,.021,.909,-3,-6,-14,4,-18,4,-57,12,-4),
        (.654,-.014,.061,.858,4,8,13,39,18,-3,62,-9,1),
        (.87,-.039,.025,.903,0,-4,-8,17,16,-9,45,-12,6),
        (1.209,.038,.043,.889,4,8,12,46,-9,8,-37,9,0),
        (1.476,.031,.06,.87,6,10,13,41,4,7,25,4,2),
        (1.733,.026,.098,.814,13,24,30,53,8,6,19,7,-8),
        (1.985,-.032,.134,.604,-7,22,27,43,5,-5,-6,1,8),
        (2.206,-.033,.156,.413,-18,11,18,26,-8,-9,-21,-7,5),
        (2.458,-.031,.132,.151,-29,-8,-7,13,-8,-7,-14,-7,-4),
        (2.575,-.029,.132,.169,-30,-11,-17,9,-3,-3,9,2,1),
        (2.758,-.026,.132,.156,-29,3,11,32,6,4,13,7,-1),
        (3.025,-.026,.132,.156,-29,20,32,56,9,6,27,18,-4),
        (3.456,-.026,.132,.156,-26,41,62,93,-7,1,-22,26,-5),
        (3.703,-.026,.132,.156,-26,39,58,89,-8,0,-20,23,-4),
        (3.85,-.026,.132,.156,-26,41,61,92,-9,1,-22,25,-4)]
    f=skeleton(n,t,keys,.032,inherit=1-fade(t,.013,.29))
    feet={}
    for k,s in sides.items():
        a=1.801 if s==1 else 1.937
        feet[k]=step(t,k,(a,*home(k)),(a+.122,.201*s,-.135,.112,13,18*s,4*s),
               (a+.257,.354*s,-.408,.109,-11,21*s,3*s),
               (a+.423,.231*s,-.578 if s==1 else -.561,0,-21,16*s,0))
    seat=fade(t,1.9,2.307)
    attach(f,'skirt',orient(0,55*seat,0))
    h,r=f['skirt']
    f['skirt']=h+Z*.038*seat,r
    def released(k,s,tr,q):
        tt=t if s<0 else t-.293
        x,y,z,yaw,nod,tilt=key(tt,(.111,.5,.45,1.13,58,0,0),
            (.276,.589,.174,1.274,37,29,-7),(.483,.381,-.356,1.32,-44,21,-24),
            (.702,.328,-.426,1.415,-56,4,-29),
            (1.059,.227,-.55,1.347,-54,-21,-18),(1.35,.189,-.538,1.213,-63,-17,8),
            (1.704,.251,-.561,1.112,-58,-8,-6),(2.033,.51,-.317,.881,-37,16,6),
            (2.321,.56,-.091,.572,1,11,19),(2.52,.533,-.121,.53,-11,3,12))
        v=fade(tt,.147,.364)
        tr=pair(tr,(V(s*x,y,z),orient(yaw*s,nod,s*tilt)@rot(Z,-s*pi/6)),v)
        u=fade(t,2.529+.124*s,3.272+.064*s)
        # One forearm lies above the other. Bring the cheek down on the top sleeve.
        rest=V(-.142*s-.019,-.469+.059*s,.46+.055*s)
        tr=pair(tr,(rest+V(s*.096,-.161,.145)*sin(pi*u),orient(-s*142,2,s*12)@rot(Z,-s*pi/6)),u)
        pole=mix(q,V(.92*s,.35,-.93),v)
        return tr,mix(pole,V(s*1.14,-1.22,.07),u)
    return finish(f,n,neutral[n],feet,released,.19+.85*bump(t,1.55,1.995,2.51),seated=fade(t,1.841,2.242))

# Swing a chain of three in the apron in front of the table. Fixed fulcrum.
roles=['lead','link','hold']
def stage(t,j):
    a=rad(64)*(fade(t,.772,1.048)-fade(t,1.106,1.5))
    arm=1.422+.087*(fade(t,.75,.92)-fade(t,1.11,1.5))
    r=rot(Z,a) if j<2 else I
    return V(1.422,-1.16,0)-(2-j)*arm*r[:,0],r
@lru_cache(1000)
def troupe(t):
    # lead
    body=[(0,*BASE),(.192,-.04,.058,.788,8,12,16,20,-17,-14,-25,-12,8),
        (.387,-.024,.105,.873,-7,-17,-17,-13,-21,-18,-33,-19,16),
        (.472,-.106,.134,.546,11,24,31,41,-32,-29,-56,-27,-6),
        (.727,-.069,.15,.537,11,26,34,46,-29,-26,-58,-29,-8),
        (.755,-.073,.142,.559,14,37,44,36,-24,-21,-25,-18,-11),
        (.848,-.027,.173,1.046,81,94,96,68,-3,0,3,-8,-33),
        (.951,-.008,.184,1.143,88,89,87,65,1,0,7,4,-36),
        (1.045,.019,.191,1.028,71,78,82,77,6,7,14,10,-24),
        (1.176,.074,.086,.796,22,42,56,83,22,16,25,24,21),
        (1.291,.047,.097,.648,9,29,43,67,17,11,15,18,9),
        (1.424,-.029,.016,.758,12,24,27,42,-12,-6,-14,-2,-4),
        (1.55,-.04,.097,.605,21,41,56,68,-11,-9,-18,-11,13),
        (1.712,.016,.033,.852,8,13,20,36,-2,4,-4,7,-5),(1.805,*BASE)]
    bridge=[(0,*BASE),(.219,.087,.048,.801,4,4,6,27,21,13,-26,3,2),
        (.451,.084,.027,.739,5,11,15,22,17,14,-59,21,-11),(.726,.076,.036,.738,4,9,13,25,18,14,-62,19,-13),
        (.824,.032,.069,.921,2,9,12,23,8,-4,-37,-9,7),(.919,.019,.106,.979,11,23,28,34,-8,-9,-26,-11,24),
        (1.059,-.028,.13,.903,14,26,37,53,-16,-13,-39,-16,19),
        (1.216,-.071,.104,.755,19,34,45,66,-21,-18,-53,-21,-7),
        (1.388,.028,.038,.878,12,17,24,27,7,6,-17,9,-9),
        (1.556,.062,.082,.689,16,22,34,41,9,14,-18,7,-3),
        (1.716,-.029,.006,.885,3,8,11,24,-7,-3,-15,-1,3),(1.804,*BASE)]
    brace=[(0,*BASE),(.187,-.046,.014,.854,2,7,13,14,11,-13,-28,-13,11),
        (.432,.079,.029,.732,7,11,16,18,27,22,-53,14,-16),
        (.701,.083,.038,.728,8,12,14,20,29,24,-56,17,-17),
        (.775,.043,.039,.702,4,7,9,9,8,12,-41,9,2),
        (.911,-.05,-.007,.697,12,23,28,19,18,-11,-33,-14,16),
        (1.081,-.052,-.032,.641,21,34,47,48,29,-10,-27,-21,-3),
        (1.266,.002,.041,.766,9,18,27,41,9,3,-29,-2,-6),
        (1.527,.026,.042,.723,11,16,23,16,9,7,-18,6,8),
        (1.706,.01,.006,.881,4,8,9,7,-1,4,-13,6,-1),(1.804,*BASE)]
    cast=[skeleton(6,t,ks,.022,inherit=limits(t,1.9,.225,.223)) for ks in (body,bridge,brace)]
    placements=[stage(t,j) for j in range(3)]
    def reach(j,k):
        a,r=placements[j]
        f=cast[j];attach(f,'arm'+k)
        return a+r@f['arm'+k][0]
    for j in (0,1):
        mid=(reach(j,'L')+reach(j+1,'R'))*.5
        # The middle hand trails the first, then pulls it back.
        y,dz,tw=key(t-.037*(1-j),(0,.147,-.376,-9),(.241,.17,-.144,6),
           (.515,.066,-.155 if j==0 else .156,-27),(.748,.08,-.155 if j==0 else .17,-29),
           (.891,-.024,-.039,19),(1.093,-.066,-.154,27),(1.289,.057,-.226,11),
           (1.527,.095,-.217,8),(1.814,.147,-.376,-9))
        line=placements[j][1]
        g=mid+line@V(0,y,dz)
        for idx,k,s in [(j,'L',1),(j+1,'R',-1)]:
            a,r=placements[idx]
            grip(cast[idx],k,(r.T@(g-a),r.T@line@orient(0,tw)@rot(Z,-s*pi/6)),V(-s*.12,.65,-.95))
    for j in range(3):
        feet={}
        for k,s in sides.items():
            h=home(k)
            if j==2:
                a=.051 if s>0 else .202
                b=1.493 if s>0 else 1.643
                p=(s*.407,.156*s,0,0,29*s,0)
                feet[k]=step(t,k,(a,*h),(a+.092,s*.266,.084*s,.099,17,s*15,2*s),(a+.207,*p),
                    (b,*p),(b+.1,s*.267,.07*s,.082,11,s*19,3*s),(b+.217,*h))
            else:
                start=.047 if s<0 else .218;end=1.58 if s<0 else 1.65
                p=(s*(.286 if j==0 else .305),-.071*s,0,0,s*16,0)
                feet[k]=step(t,k,(start,*h),(start+.098,s*.196,.031,.118,17,11*s,s*2),
                    (start+.204,*p),(.751-.003*s,*p),
                    (.802,s*.201,.19,.149,41,s*13,8*s),
                    (.942,s*.246,1.008-.071*s if j==0 else .368,.93+s*.086 if j==0 else .209+.093*s,76 if j==0 else 36,9*s,s*12),
                    (1.082,s*.21,.896+.041*s if j==0 else .237,.682-.174*s if j==0 else .167-.092*s,60,17*s,9*s),
                    (1.244,s*.287,.363,.187+.056*s,43,9*s,12*s),
                    (1.394,.203*s,.113,.145-.065*s,19,7*s,4*s),(1.508,*p),(end,*p),
                    (end+.098,s*.19,.015,.065,12,s*9,4*s),(end+.214,*h))
        legs(cast[j],feet,.34)
    p=key(t,(0,-.69,.161,1.012,-1,0),(.218,-.577,.208,.733,-2,14),(.41,-.773,.103,1.229,13,-2),
        (.558,-.552,-.341,.451,53,34),(.75,-.536,-.363,.424,55,36),
        (.826,-.411,-.707,.896,68,18),(.934,-.26,-1.054,1.181,85,-6),
        (1.045,-.302,-.996,.893,79,-4),(1.221,-.437,-.615,.471,42,18),
        (1.391,-.613,-.097,.801,11,28),(1.572,-.561,-.332,.676,27,16),(1.879,-.69,.161,1.012,-1,0))
    grip(cast[0],'R',(p[:3],orient(p[3]+30,11,p[4])),V(-.59,.4,-1))
    p=key(t,(0,.69,.161,1.012,-1,0),(.216,.711,.194,1.219,14,-5),(.478,.789,.19,1.528,23,-16),
       (.719,.799,.214,1.534,24,-18),(.908,.675,.198,1.134,8,2),(1.101,.445,.27,.813,9,26),
       (1.377,.647,.242,.948,5,22),(1.612,.72,.234,1.13,0,9),(1.886,.69,.161,1.012,-1,0))
    grip(cast[2],'L',(p[:3],orient(p[3]-30,6,p[4])),V(.05,.51,-1))
    return cast
def raw_move(name,t):
    if name.startswith('fling'):return troupe(t)[roles.index(name[6:])]
    N,act=name.split('-',1);n=int(N)
    if act=='ring':return spin(n,t)
    if act=='ringback':return spin(n,t,-1)
    if act=='close':return close(n,t)
    if act.startswith('count2'):return count(n,t,int(act[-1]))
    if act.startswith('relink'):return relink(n,t,act[7:])
    if act=='hurt':return hurt(n,t)
    if act=='die':return die(n,t)
    return prayer(n,act,t)

def move(name,t):
    f=raw_move(name,t)
    if name.startswith('fling'):return f
    n=int(name[0]);act=name.split('-')[1];L=clips[name]
    if act in ('open','killed'):return f
    # At synchronous exits retain all seventeen non-hand joints of the accepted idle.
    # Only the knot gets a correction, blended out as the arm takes up the load.
    x=0
    if act not in ('rise','ringback'):x=1-fade(t,.011,.106)
    if act!='die':x=max(x,fade(t,L-.106,L-.011))
    if x:
        for j in bones:
            if j.startswith('knot'):continue
            f[j]=pair(f[j],idle[n][j],x) if x<1 else idle[n][j]
        # In the tightest two rings the idle right elbow comes from the other
        # side of the draw. Travel around the chord, keeping the arm flexed.
        if n<=4 and x<1:
            a,r=f['armR'];e,v=f['foreR'];z=f['knotR'][0]
            line=unit(z-a)
            bow=.046*sin(pi*x)*unit(-Z+line*line[2])
            f['armR']=a,swing(e-a,e+bow-a)@r
            f['foreR']=e+bow,swing(z-e,z-e-bow)@v
    return f
