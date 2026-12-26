"""The lamp keeper. Distances in mm, angles in degrees, score in seconds.
The animator's controls are in world space. Solve the four chains against the
lamp, contact on the lock and the two toe targets, then convert to local TR.
"""
from skin import *
durations={'idle':16,'look':10,'up':1.2,'talk':8,'talk2':9,'talk3':9,'nod':1.8,'raise':2.4,'farewell':2.6,'cord':2.4,'sway':2.6,'ground-idle':14,'ground-look':10,'ground-talk':8}
once={'up','nod','raise','farewell','cord','sway'}
farset=['idle','look','talk','farewell','ground-idle','ground-look','ground-talk']
blinks={
'idle':[1.64,5.96,8.91,13.43,13.77], 'look':[1.84,5.31,8.75,9.08],
'talk':[.97,2.68,4.92,5.25,7.61], 'talk2':[1.63,3.24,5.91,8.53],
'talk3':[1.27,3.44,6.11,8.11],'nod':[], 'up':[], 'raise':[1.81],'farewell':[1.93],
'sway':[1.43],'cord':[.99], 'ground-idle':[2.11,5.81,6.19,8.86,11.92]}
# Each phrase has its own attacks, unstressed syllables, closed consonants and releases.
speech={
'talk':[
(.30,0),(.49,.74),(.62,.32),(.82,.93),(1.07,.1),(1.20,.48),(1.32,0),(1.56,.72),(1.74,.19),(1.86,.39),(1.97,.25),(2.16,.65),(2.4,0),
(3,0),(3.21,.55),(3.33,.2),(3.55,1),(3.8,.28),(3.94,.63),(4.06,0),(4.18,.26),(4.33,.16),(4.44,.39),(4.6,0),
(5.4,0),(5.63,.72),(5.8,.23),(5.93,.35),(6.05,0),(6.32,.86),(6.51,.09),(6.67,.41),(6.8,.14),(6.98,.5),(7.2,0)],
'talk2':[
(.4,0),(.55,.62),(.68,.14),(.85,.54),(1,.23),(1.26,.8),(1.44,.07),(1.66,.38),(1.78,0),(1.96,.54),(2.09,.25),(2.32,.95),(2.46,.4),(2.58,.6),(2.8,0),
(3.8,0),(4.03,.71),(4.19,.2),(4.42,.88),(4.61,.28),(4.75,.51),(4.88,.07),(5.08,.31),(5.19,0),(5.37,.57),(5.5,.22),(5.77,.69),(6.,0),
(6.6,0),(6.77,.51),(6.91,.18),(7.12,.81),(7.29,.31),(7.39,.49),(7.62,.03),(7.85,.49),(7.98,.35),(8.2,0)],
'talk3':[
(1.4,0),(1.62,.63),(1.78,.15),(1.98,.77),(2.15,.25),(2.31,.5),(2.43,0),(2.66,.83),(2.91,.22),(3.02,.32),(3.2,0),
(4.,0),(4.21,.61),(4.38,.23),(4.54,.83),(4.81,0),(5.,.41),(5.12,.24),(5.34,.9),(5.54,.11),(5.72,.52),(6.,0)]}
foci={
'look':[(.94,.54,-.14),(2.17,-.8,.4),(3.48,-.19,.19),(3.97,4.12,2.65),(4.56,3.8,2.48),(5,0,0),(6.23,-.75,-.03),(7.95,.51,.29),(9.24,0,0)],
'talk':[(.59,-.75,.1),(1.37,.61,.1),(2.57,.24,.81),(2.96,-.53,-.14),(4.07,.58,.31),(4.87,.08,1.1),(5.42,-.37,-.56),(6.61,.28,.15),(7.39,0,0)],
'talk2':[(.37,.54,.17),(1.48,-.62,.4),(2.89,-2.34,2.75),(3.68,.21,-.31),(4.8,.68,.04),(5.94,-.5,.45),(6.68,.46,-.43),(7.88,0,0)],
'talk3':[(.09,-4.26,1.65),(1.12,-.61,4.55),(2.32,.55,4.43),(3.55,.18,-.8),(4.35,-.76,.09),(5.33,.5,.13),(6.13,-.4,.04),(7.5,.26,-.28),(8.28,0,0)],
'idle':[(1.51,-1,.32),(3.65,.88,-.42),(5.85,0,0),(6.45,-1.38,-.51),(7.8,.61,-.31),(8.56,0,0),(10.21,.61,.81),(11.8,-1.4,0),(13.64,0,0)],
'ground-idle':[(1.38,.52,.74),(3.86,-.43,.2),(6.89,.12,0),(8.64,1.8,1.26),(10.55,-.67,.54),(12.54,0,0)],
'up':[], 'raise':[(.42,.38,-.14),(1.53,-.6,.27),(1.94,0,0)], 'nod':[(.19,.45,.65),(.92,0,0)],
'farewell':[(.11,11.,-.03),(.63,21.,-.55),(1.07,29.,-.3),(1.75,21,1.6),(1.95,0,0)],
'cord':[(.33,.38,.25),(1.67,0,0)],'sway':[(.2,.61,.03),(.88,-1.63,.14),(1.81,0,0)]}
def ease(t,a,b):
    u=(t-a)/(b-a)
    return 0. if u<=0 else 1. if u>=1 else u*u*(3-2*u)
def hold(t,a,b,c,d):
    return ease(t,a,b)-ease(t,c,d)
def curve(t,keys):
    a,x=keys[0]
    for b,y in keys[1:]:
        if t<=b:return mix(x,y,ease(t,a,b))
        a,x=b,y
    return x
def blendR(A,B,x):
    if x<=0:return A
    if x>=1:return B
    Q=A.T@B
    axis=v(Q[2,1]-Q[1,2],Q[0,2]-Q[2,0],Q[1,0]-Q[0,1])
    return A@rot(axis,x*math.degrees(math.acos(max(-1,min(1,(np.trace(Q)-1)*.5)))))
def R(x=0,y=0,z=0):
    return rot(Z,z)@rot(Y,y)@rot(X,x)
class Beat:
    def __init__(self,name,t):
        self.name=name;self.ground=name.startswith('ground')
        self.n='ground-idle' if name=='ground-idle' else name.removeprefix('ground-')
        self.loop=name not in once;self.T=durations[name]
        self.t=t%self.T if self.loop else t
        self.step=0 if self.loop else self.T
    def wave(self,period,phase=0,delay=0):
        t=self.t
        if self.loop:
            period=self.T/min(int(self.T/3),max(math.ceil(self.T/7),round(self.T/period)))
        else:
            # Pass through the held pose at each cut. Leave time in the middle for drift.
            t=self.T*(.149*sin(2*pi*self.t/self.T)+.061*sin(phase*6+delay*2)*(1-cos(2*pi*self.t/self.T)))
        return sin(2*pi*((t-delay)/period+phase))
    def bow(self,d=0):
        n=self.n;t=self.t-d
        if n=='idle':return 1-hold(t,6,7.22,8.5,9.88)
        if n=='ground-idle' or n=='cord':return 1
        if n=='up':return 1-ease(t,.2,.80)
        if n=='farewell':return ease(t,1.84,2.54)
        return 0
    def up(self,d=0):
        return hold(self.t-d,.2,1.1,1.6,2.4) if self.n=='raise' else 0
    def lean(self,d=0):
        if self.n!='sway':return 0
        return curve(self.t-d,[(.00,0),(.70,1),(1.1,.84),(1.84,-.173),(2.52,0)])
    def catch(self,d=0):
        if self.n!='cord':return 0
        return curve(self.t-d,[(0,0),(.6,1),(.87,.96),(1.75,-.084),(2.2,0)])
    def nod(self,d=0):
        return curve(self.t-d,[(.29,0),(.715,1),(1.14,0),(1.34,-.08),(1.72,0)]) if self.n=='nod' else 0
    def free(self,d=0):
        if self.n=='talk2':return hold(self.t-d,.60,2,3.62,6.5)
        if self.n=='talk3':return hold(self.t-d,6.2,7.08,7.34,8.2)
        return 0
    def hairtouch(self,d=0):
        return hold(self.t-d,6.69,7.28,7.35,7.97) if self.n=='talk3' else 0
    def head(self,d=0):
        n=self.n;w=self.wave;t=self.t-d
        if self.loop:t%=self.T
        pitch=-1.82+.47*w(5.2,.11,d)
        yaw=.58*w(6.5,0,d)
        tilt=4+.29*w(5,0,d)
        if n=='look':
            tilt-=7*hold(t,5.48,6.76,7.8,9.66)
            yaw+=1.42*hold(t,4.16,4.76,5.18,5.85)
        elif n in speech:
            if n=='talk':
                pitch+=curve(t,[(0,0),(.67,-1.21),(1.8,1.44),(2.66,.88),(3.48,-2.33),(4.61,.94),(5.32,.57),(6.24,-1.61),(7.08,1.55),(8,0)])
                yaw+=1.33*w(6.8,0,d)
                tilt+=curve(t,[(0,0),(1.95,-1.44),(3.73,-5.37),(5.43,-4.93),(7.26,-.26),(8,0)])
            if n=='talk2':
                tilt-=5.65*hold(t,.38,2.16,3.74,5.98)
                yaw-=2.53*hold(t,.7,2.51,3.64,6.54)
                pitch+=curve(t,[(0,0),(.74,-1.4),(2.76,1.43),(4.39,-2.27),(5.8,.92),(6.6,-.45),(7.46,-2.27),(8.41,.78),(9,0)])
            if n=='talk3':
                yaw-=3.47*hold(t,.27,1.32,2.81,4.66)
                pitch+=curve(t,[(0,0),(.74,-.38),(1.8,1.6),(2.33,1),(3.4,1.56),(4.38,-2.03),(5.76,-.19),(7.32,-1.2),(9,0)])
                tilt-=5.53*hold(t,.5,1.82,4.52,6.88)
        elif n=='ground-idle':pitch+=8*hold(t,8.77,9.57,10.29,11.71)
        elif n=='farewell':
            yaw+=25*hold(t,.3,1.4,1.71,2.54)
            tilt-=3*hold(t,.36,1.31,1.8,2.41)
        elif n=='up':pitch-=.82*hold(t,.47,.81,.83,1.16)
        pitch+=9*self.nod(d)-1.7*self.up(d+.025)
        tilt+=4.95*self.lean(d+.13)
        bow=self.bow(d)
        return v(pitch+21.52*bow,tilt-3.28*bow,yaw-1.03*bow)
    def face(self,p):
        t=self.t;n=self.n
        H=p.d['head'][1]
        ax,ay=0.,0.
        for start,u,w in foci[n]:
            if start>t:break
            x=ease(t,start,start+.082)
            ax,ay=mix(ax,u,x),mix(ay,w,x)
        b=self.bow()
        light=b
        if n=='up':light=1-ease(t,.10,.18)
        if n=='idle':light=1-hold(t,5.87,5.97,8.47,8.57)
        if n=='farewell':light=ease(t,1.86,2.04)
        # Aim world-space at the player's eyes. On the way up the gaze leads the chin.
        pitch,tilt,yaw=self.head()
        eye=p.transform('head',v(0,-63,1601))
        dx=math.degrees(math.atan2(-eye[0],eye[1]+2000))
        dy=math.degrees(math.atan2(eye[2]-1650,eye[1]+2000))
        if n=='idle':dy-=.9*(1-b)
        if n in speech or n=='look':
            ax=min(4.55,max(-4.55,ax+dx));ay=min(4.7,max(-4.7,ay+dy))
        else:
            ax+=dx*(1-light);ay+=dy*(1-light)
        gx=min(8.1,max(-8.1,ax-yaw*(1-light)))
        gy=min(9.5,max(-8.,ay-pitch*(1-light)+8*light))
        # Follow the lower lids through the acknowledgment and avoid
        # exposing the lower rim of the eyeball before the head catches up.
        if n=='nod':gy+=7.6*self.nod(-.051)
        if n=='up':gy=max(gy,-2.3-3.8*ease(t,.33,.69))
        if n=='idle':gy=max(gy,-3.6)
        lid=.065+.466*b+.438*self.nod(.015)
        if n=='up':lid=.065+.466*(1-ease(t,.078,.264))
        if n=='idle':lid=.065+.466*(1-hold(t,5.94,6.32,8.53,9.6))
        if n=='talk3':lid+=.21*hold(t,.16,1.36,3.49,3.74)
        if n=='ground-idle':lid+=.12*hold(t,8.62,9.3,10.25,10.81)
        blink=sum(hold(t,a,a+.067,a+.087,a+.18) for a in blinks[n])
        lid=mix(lid,.999,blink)
        syllable=curve(t,speech[n]) if n in speech else 0
        brow=.35*b+.12*self.wave(5,.11)
        smile=.51-.41*b
        if n=='talk':brow+=1.19*hold(t,2.81,3.4,3.81,4.73)
        if n=='talk2':brow+=.87*hold(t,3.56,4.17,4.5,5.44)
        if n=='talk3':
            smile=.22+1.01*hold(t,3.89,5.56,6.16,8.)
            brow+=.53*hold(t,3.45,4.19,4.5,5.37)
        for k,s in sides.items():
            E=H@R(gy,0,gx-s*(.84+.54*light))
            if n in speech or n=='look':
                sight=-E[:,1];dist=math.degrees(math.acos(-sight[1]))
                if dist>4.9:E=rot(np.cross(sight,-Y),dist-4.9)@E
            p.child('eye'+k,E)
            p.child('lid'+k,offset=H@v(0,-1.04*lid,-8.445*lid))
            p.child('brow'+k,H@R(0,s*(3.2*b+.75*brow)),H@v(0,0,brow*(1+.08*s)))
        p.child('jaw',H@R(4.4*syllable),H@v(0,1.16*syllable,-.46*syllable))
        p.child('smile',offset=H@v(0,.12*smile-.2*syllable,1.32*smile-1.13*syllable))
    def body(self,p):
        t=self.t;n=self.n;w=self.wave
        stand=self.ground
        breath=lambda d:w(5,.015,d)+.106*w(2.5,-.2,d)
        amp=.36 if stand else 1
        weight=0
        if stand:
            weight=1-2*hold(t,.416*self.T,.54*self.T,.829*self.T,.98*self.T)
        hips=v(amp*6*w(6,.025)+weight*23+52*self.catch()+77*self.lean(.2),
               amp*3.31*w(5,.38)+5*self.catch(),(-106.2+1.37*weight**2 if stand else -1.6)+29*self.catch()-9*self.lean(.17))
        pitch,tilt,yaw=self.head()
        def twist(d):
            return .56-6*self.bow(d)+1.02*amp*w(6.35,-.08,d)+.28*self.head(d)[2]+1.61*self.free(d)
        hip=R(.21*breath(.35),1.28*amp*w(5.81,.01)-1.97*weight+7*self.lean(0)+1.31*self.catch(),.46*twist(.22))
        p.d['hips']=bones['hips'][1]+hips,hip
        p.child('spine',R(.55*breath(.11)+6.32*self.up(.01),amp*1.47*w(6,.24,.1)+17*self.lean(.034)+2.62*self.catch(.05)+.9*weight,.73*twist(.19)))
        p.child('chest',R(1.12*self.bow(.19)-.63*breath(.18)+9.86*self.up(.058)+.124*(pitch+1-20*self.bow())+.61*self.nod(.1),
                          .58*amp*w(5.6,.28,.25)+.23*tilt+20.94*self.lean(.048)+3.91*self.catch(.07)+1.07*weight,twist(.157)),
                v(0,-2*breath(.18),2.64*breath(.2)))
        p.child('neck',R(.284*pitch+14.35*self.up(.075),.43*tilt+9.53*self.lean(.096)+1.72*self.catch(.126),.52*yaw),
                v(0,-4.5*self.up(),.92*breath(.23)))
        p.child('head',R(pitch,tilt,yaw))
        self.face(p)
        p.child('knot',hip@R(-1.9*self.catch(.21),.58*w(4.6,0,.13)*amp-6*self.lean(.19),-1.2*self.catch()))
        for k,s in sides.items():
            lift=self.up(-.036)
            move=self.free(.02) if s<0 else 0
            h=move if n=='talk3' else 0
            p.child('shoulder'+k,p.d['chest'][1]@R(0,-s*(3.1*lift+4.2*h),-s*(1.95*lift+move*2.22)),
                  v(9*h,-4*lift-1.62*breath(.24)+20.47*h,1.65*breath(.245)+1.1*lift+4.21*h))
        # Hold one rigid coordinate system for glass, wrists and all resting phalanges.
        z=twist(.26)
        U=self.up()
        F=self.lean(.107);a=self.catch(.172)
        orient=R(.41*amp*w(5.21,.22,.29)-1.12*U,.44*amp*w(6.47,.15,.35)+10.55*F+1.1*a,z)
        loc=p.d['spine'][0]+R(0,18*F,z)@v(0,-348,77)+v(2.88*amp*w(6,.37,.26)+19*F+7*a,-2.35*breath(.34)-42*U-22*sin(U*pi),2.26*breath(.35)+153*U-9*self.catch(.09)+9*a)
        p.d['lamp']=loc,orient
        p.child('flame')
    def leg(self,p,k,s):
        t=self.t;w=self.wave
        h=p.transform('hips',bones['leg'+k][1])
        if self.ground:
            B=v(47*s,11*s,56*foot_scale)
            Q=rot(Z,6*s)@ankle_rot.T
        else:
            # Maintain the tip, not the ankle, as the anchor for a slowly turning foot.
            cross=.5+.5*w(6,-.16,.28)
            if self.n=='idle':cross=.5+.5*w(8,-.17,.36)
            f=self.lean(.39)
            Q=R(-1.7+1.22*w(4.53,.14*s,.36)+1.23*self.catch(.28),
                s*(3.79+.85*w(6,.15*s,.22)+1.88*cross)-6.11*f-2.12*self.catch(.32),
                s*(-9.62-1.76*w(4.9,.14,.32))+1.7*f)
            target=v(s*(11.44-12.86*cross),s*(7.23+6.64*cross),2.33+1.61*w(6,.18*s,.44))
            end=foot_scale*ankle_rot@v(-21*s,-171,-42)
            B=target-Q@end
        # Pole in front. Overreach taken up along the hidden thigh, never by the sole.
        K0=bones['shin'+k][1];H0=bones['leg'+k][1];B0=bones['foot'+k][1]
        a=np.linalg.norm(H0-K0);b=np.linalg.norm(K0-B0)
        D=unit(B-h);length=np.linalg.norm(h-B)
        q=(length*length+a*a-b*b)/(2*length)
        deficit=a*a-q*q
        depth=math.sqrt(.5*(deficit+math.hypot(deficit,280))+9**2)
        K=h+q*D+depth*attached(v(.14*s,-1,0),D)
        p.d['leg'+k]=(h,basis(K-h,X)@basis(K0-H0,X).T)
        p.d['shin'+k]=(K,basis(B-K,X)@basis(B0-K0,X).T)
        p.d['foot'+k]=(B,Q)
    def arm(self,p,k,s):
        n=self.n;t=self.t;w=self.wave
        A=p.transform('shoulder'+k,bones['arm'+k][1])
        W=p.transform('lamp',v(102*s,-303.8,1163))
        Q=p.d['lamp'][1]@basis(v(-.54*s,-.842,0),Z)@hand_frame(s).T
        hg=self.free() if s<0 else 0
        touch=hg if n=='talk3' else 0
        give=hg if n=='talk2' else 0
        if give:
            # Carry an empty weight. Elbow opens a little first, then the palm turns.
            x=curve(t,[(1.91,0),(2.36,-14),(3.09,12),(3.59,0)])
            dest=v(-259+x*.39,-396+12*w(4,.37),1202+x)
            W=mix(W,dest,give)+v(-52,10,-26)*sin(pi*give)
            roll=hold(t,.83,2.18,3.64,6.08)
            hand=basis(v(-.21,-1,.09+x*.006),v(-1,.05,.07+x*.006))@hand_frame(s).T
            Q=blendR(Q,hand,roll)
        if touch:
            # Stay outside the lantern on both strokes. Slide up the side of the temple.
            a=hold(t,6.72,7.36,7.44,7.88)
            destination=p.transform('head',v(-221+23*a,-168+12*a,1361+30*a))
            W=mix(W,destination,touch)+v(-32,-71,1)*sin(pi*touch)
            hand=R(-13.65,-3.94,-6.8)@p.d['head'][1]@basis(v(.86-.07*a,.57,1.01),v(-.31,.45,.9))@hand_frame(s).T
            Q=blendR(Q,hand,hold(t,6.48,7.16,7.31,8.05))
        pole=v(s*(.43+.089*self.up(-.079)+.45*touch+.02*give),.5-.76*touch,-1)
        E=ik(A,W,p.d['chest'][1]@pole)
        U=unit(E-A);F=unit(W-E)
        D=hand_frame(s)[:,0];out=hand_frame(s)[:,1]
        AR=basis(U,p.d['chest'][1]@-Y)@basis(D,-Y).T
        FR=basis(F,Z+.04*X*s+.33*touch*X+1.28*touch*Y)@basis(D,out).T
        if n=='sway' and s==1:FR=rot(F,-16*self.lean(.036))@FR
        if n=='raise' and s<0:FR=rot(F,-8.5*self.up())@FR
        if give:FR=blendR(FR,basis(F,Q@out)@basis(D,out).T,.035*give)
        if touch:
            AR=rot(U,-7.9*touch)@AR
            FR=rot(F,10.38*touch)@FR
        p.d['arm'+k]=(A,AR);p.d['fore'+k]=(E,FR);p.d['hand'+k]=(W,Q)
        for f in ['thumb','index','fingers']:
            D=I
            if s<0 and n=='idle' and f=='thumb':
                D=R(9.28*hold(t,11.77,12.27,12.36,13.01),-3.17*hold(t,11.85,12.41,12.5,13.12))
            if hg:
                relax=ease(hg,0,.056)*self.free(.067 if f=='thumb' else .106 if f=='index' else .132)
                if f=='thumb':D=R((38*give+16*touch),-35*give-8*touch,-48*touch)
                else:
                    turn=(-8.1 if f=='index' else -5.55)*relax+1.12*sin(t*3)*give
                    D=rot(Q@out,turn)
            p.child(f+k,D@Q)
        # First pivot at the wrist fold, second at the long free fall.
        a=E+(142-8*self.up(.107)+8*touch)*F-12.72*touch*X-20*touch*Y
        lag=self.free(.27) if s<0 else 0
        side=.34 if self.ground else 1.
        for j in [1,2]:
            amp=1 if j==1 else 1.44
            delay=.21+(j-1)*.135
            angle=(18 if j==1 else 28 if s<0 else 10) if not self.ground else (4 if j==1 else 1)
            period=4.7 if s<0 else 6.4
            theta=-s*angle+amp*side*(1.98*w(period,.2*s,delay)+.39*w(3.5,.12,delay))
            theta+=self.lean(.045)*11.4+3*self.catch(delay)+.92*self.nod(delay)
            theta-=s*(self.up(delay)*4-5*self.up(.04))
            twist=-108*s+math.degrees(atan2(p.d['lamp'][1][1,0],p.d['lamp'][1][0,0]))
            tilt=(1.47*w(period,.45*s,delay)+.58*w(3.87,.25,delay))*side
            tilt+=3.38*self.up(delay)-16*self.up(.02)
            if s<0 and n=='talk2':
                twist-=26*hg+2*lag;theta-=4*lag
                tilt+=7*hg-7*lag
            if s<0 and n=='talk3':
                twist-=23*hg;theta+=18*hg-7*lag
                tilt+=7*lag-33*hg
            Qs=rot(X,tilt)@rot(Y,theta)@rot(Z,twist)
            name='sleeve'+k+str(j)
            if j==1:p.d[name]=(a,Qs)
            else:p.child(name,Qs)
    def cloth(self,p):
        w=self.wave;t=self.t;n=self.n;land=self.ground
        amp=.062 if land else 1.
        for k in hairbase:
            period={'R':5.51,'L':3.89,'Back':6.73}[k]
            phase={'R':.06,'L':.34,'Back':.64}[k]
            for i in range(3):
                d=.21+i*.115
                pitch,tilt,yaw=self.head(d)
                a={'Back':[9,8,3],'L':[9,6,0],'R':[17,11,-1]}[k][i] if not land else 0
                b={'Back':[16,23,14],'R':[29,35,19],'L':[4,13,16]}[k][i] if not land else 0
                x=a+amp*((1.72+i*.25)*w(period,phase,d)+.51*w(4.15,phase+.11,d))
                y=b+amp*((2.27+i*.67)*w(period,phase+.24,d)+.45*w(3.62,phase,d))
                x+=amp*((pitch-4)*.12+4.8*self.up(d)+2.47*self.catch(d))
                y+=amp*(.49*tilt+2.91*self.catch(d)+[10.71,6.3,2.8][i]*self.lean(d))
                z=(.64-.16*i)*yaw
                if k=='L':
                    if not i:
                        x-=9.5*self.bow()+16.2*hold(t,.2,1.18,1.98,2.54)*(n=='farewell')
                    if i==1:x+=4*self.bow()+13.1*hold(t,.3,1.24,2.04,2.57)*(n=='farewell')
                    x+=(24.3,4.0,-2.6)[i]*self.up(.053+.107*i)
                    y-=2.18*self.up()
                    if land:x+=2.15
                if k=='R':
                    z-=5.6*self.hairtouch(d-.15)
                    y+=7.4*self.hairtouch(d)
                    x+=4.1*self.hairtouch(d)
                # A loose lock billows into her fingertips before they put it back.
                drift=hold(t,5.66,7.13,7.27,8.44) if k=='R' and n=='talk3' and i==0 else 0
                p.child('hair'+k+str(i+1),R(x,y,z),drift*v(-22,-73,0))
        drift=self.lean(.21)*8+2.26*self.catch(.13)
        p.child('skirt1',R(amp*.94*w(6.16,.12,.15),amp*(4.12+1.27*w(6.16,.37,.17))+drift,.86*amp*w(6.16,.3,.24)))
        for k,(period,phase) in zip(skirtbase,[(3.8,.21),(6.3,.35),(4.81,.49),(5.32,.04)]):
            side={'L':-4,'R':18,'Front':9,'Back':9}[k]
            x=amp*(5.9+1.65*w(period,phase,.36))
            y=amp*(side+2.24*w(period,phase+.24,.36))+3.68*self.lean(.39)+3.92*self.catch(.37)
            # Once her weight returns the side pleats turn in and the
            # long back scallop settles to the floor behind her heels.
            drop=0
            if land:
                turn,drop={'Front':(-1,28),'Back':(0,21.4),'R':(-3,23),'L':(5,36)}[k]
                y+=turn-.25
            p.child('skirt'+k+'2',R(x,y,amp*1.63*w(period,phase+.43,.38)),-drop*Z)
        p.child('sash1',R((1 if land else -5)+amp*1.51*w(4.54,.23,.15),
                           (-7 if land else -96)+amp*2.53*w(4.54,.51,.16)+9.87*self.lean(.19)-3.14*self.catch(.21)))
        for k in 'AB':
            period,phase=(4.18,.37) if k=='A' else (6.33,.56)
            for j,angle in enumerate([105,139] if k=='A' else [92,123]):
                d=.265+.113*j
                x=((-7 if not j else -11) if land else -15)+amp*2.37*w(period,phase+.25,d)
                y=((-9 if not j else 5) if land else -angle)+amp*(3.16+j)*w(period,phase,d)
                y+=6.32*self.lean(d)-6.73*self.catch(d)
                off=O
                if land:
                    # The rest ribbons have a rising, bowed profile. Draw their
                    # controls down the back fold so the seal hangs under the tie.
                    drape={'A':[(-9,4,-46,-57,-56),(9,-17,-8,-102,-174)],
                           'B':[(-15,-6,-35,-66,-70),(4,-4,-17,-81,-142)]}
                    a,b,u,v0,h=drape[k][j]
                    x+=a-(-7 if not j else -11);y+=b-(-9 if not j else 5)
                    off=v(u,v0,h)
                p.child('sash'+k+str(j+2),R(x,y,amp*1.76*w(period,phase+.1,d)),off)
    def solve(self):
        p=Pose()
        self.body(p)
        for k,s in sides.items():
            self.leg(p,k,s);self.arm(p,k,s)
        self.cloth(p)
        return p
def key(name,t):
    p=Beat(name,t).solve()
    if name in once:
        T=durations[name]
        start,end={'up':('idle','look'),'farewell':('look','idle'),'cord':('idle','idle')}.get(name,('look','look'))
        r=t/T
        if t<.19 or T-t<.54:
            other=Beat(start if r<.5 else end,0).solve()
            f=ease(t,0,.19) if r<.5 else ease(T-t,0,.21)
            for n in bones:
                a,A=p.d[n];b,B=other.d[n]
                alpha=ease(T-t,0,.54) if n.startswith('hair') and r>.5 else f
                p.d[n]=mix(b,a,alpha),blendR(B,A,alpha)
            if f==0:return other
            for k,s in sides.items():
                wrist=p.transform('lamp',v(102*s,-303.8,1163))
                hand=p.d['lamp'][1]@basis(v(-.54*s,-.842,0),Z)@hand_frame(s).T
                p.d['hand'+k]=wrist,hand
                for j in ['index','fingers','thumb']:p.child(j+k)
    return p
