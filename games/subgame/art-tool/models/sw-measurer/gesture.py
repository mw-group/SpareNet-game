"""The surveyor's controls. Coordinates in mm, her left, forwards, up."""
import sys
sys.path.append('refs')
from rig import *
from math import pi
sides={'R':-1,'L':1}
lengths=dict(talk=120,stay=180,pull=66,flinch=36)
scale=.912
# Use hero markers in the sculpt space.
M=np.diag([-1.,1.,1.])
P0={n:1000*M@p for n,(_,p,b) in bones.items()}
P0.update(cape1=v(0,-130,1420),cape2=v(0,-160,1050),skirtF=v(0,110,980),skirtB=v(0,-120,980))
names=list(P0)
def frame(a,b,c):
    return axes(a,b)@axes(*c).T
def rotation(x,y,z): return yaw(x)@pitch(y)@lean(z)
corrections={}
payout={}
elbows={}
def anim(name,t):
    if t>=lengths[name]-1 or t<=1:t=0
    f={}
    def param(k,d=0):
        return curve(t-d,k)
    h=v(0,0,345)
    base=(-3,37,7)
    gaze=(-4,-20,4)
    L=v(0,300,20)
    R=v(-178,372,212)
    sight=fl=pin=count=swing=0
    if name=='talk':
        a=[(0,*base),(6,*base),(21,-1,35,7),(46,-1.6,36,6),(53,-1.5,36,6),(69,-4,40,7.5),(79,-4,39,7.2),(99,-2,36,7),(115,*base),(120,*base)]
        b=[(0,*gaze),(5,*gaze),(19,1,-25,0),(27,0,-23,1),(48,1,-21,1),(57,3,-19,2),(67,-7,34,7),(73,-8,31,6),(83,-6,29,5),(99,-3,-23,3),(107,-3,-21,4),(115,*gaze),(120,*gaze)]
        count=param([(0,0),(9,0),(13,1),(16,.2),(19,.7),(25,0),(33,0),(38,.7),(42,0),(94,0),(100,1),(106,0),(120,0)])[0]
    if name=='stay':
        a=[(0,*base),(5,*base),(31,-5,39,8),(42,-4,38.5,8),(64,-4,38,8),(87,-7,45,9),(97,-7,44,9),(125,-6,44,9),(146,-2,39,7),(157,-4,39,8),(174,*base),(180,*base)]
        b=[(0,*gaze),(6,*gaze),(28,-10,39,5),(39,-9,37,5),(62,-8,36,4),(83,-7,30,1),(96,-7,32,2),(113,-8,33,2),(129,-11,36,3),(144,-10,40,6),(150,-10,38,6),(171,-3,-21,3),(177,*gaze),(180,*gaze)]
        y,pin=param([(0,300,0),(13,300,0),(32,409,0),(37,405,.4),(42,405,1),(53,405,.85),(62,405,0),(68,412,0),(87,529,0),(93,525,.6),(102,525,1),(111,525,.5),(123,525,0),(143,401,0),(149,405,.7),(155,405,.95),(161,402,0),(176,300,0),(180,300,0)])
        L=v(0,y,20+np.interp(y,[300,335,372,416,450,460,494,528],[0,0,20,20,13,14,20,20]))
        count=param([(0,0),(41,0),(45,1),(51,0),(90,0),(96,1),(99,.3),(105,.9),(110,0),(146,0),(151,1),(157,0)])[0]
    if name=='flinch':
        a=[(0,*base),(2,-1,38,7),(6,6,34,0),(10,3,37,5),(15,-6,42,9),(19,-5,41,8),(29,-2,36,6.5),(34,*base),(36,*base)]
        b=[(0,*gaze),(3,-6,-17,3),(7,19,-8,-11),(10,13,2,-5),(15,-11,42,6),(19,-10,38,7),(22,-9,37,6),(30,-1,-24,3),(34,*gaze),(36,*gaze)]
        fl=param([(0,0),(3,0),(8,1),(14,-.13),(21,0),(36,0)])[0]
        R+=fl*v(-3,9,6)
    if name=='pull':
        a=[(0,*base),(5,-5,41,8),(12,-5,39,7),(26,3,23,1),(35,4,24,1),(41,3,24,1),(56,-4,41,8),(60,-4,39,7),(65,*base),(66,*base)]
        b=[(0,*gaze),(7,-7,28,6),(11,-8,25,7),(24,-8,7,5),(30,-12,6,7),(37,14,4,8),(42,14,5,8),(53,-7,33,2),(57,-8,30,4),(64,-4,-21,4),(66,*gaze)]
        L=param([(0,*L),(8,*L),(9,4,310,63),(10,7,343,110),(13,29,504,218),(19,65,667,571),(27,204,501,909),(32,197,507,892),(40,201,509,893),(47,98,640,676),(54,29,505,223),(57,7,343,110),(58,4,310,63),(59,*L),(66,*L)])
        R=param([(0,*R),(8,*R),(13,-142,510,244),(20,-159,648,598),(26,-211,490,888),(31,-205,510,873),(39,-208,514,875),(46,-164,633,694),(53,-142,515,248),(59,*R),(64,*R),(66,*R)])
        L+=v(0,0,44)*smooth((t-19)/8)*smooth((47-t)/7)
        R+=v(0,0,44)*smooth((t-19)/8)*smooth((47-t)/7)
        # Set the same length of cord between her hands throughout the lift.
        active=smooth((t-8)/4)*smooth((59-t)/4)
        sighted=smooth((t-19)/8)*smooth((47-t)/7)
        L[0]+=active*(54-13*smooth((t-14)/6)*smooth((53-t)/6))-sighted*106
        L[1]+=sighted*28
        R[1]+=sighted*26
        R[0]=mix(R[0],L[0]-np.sqrt(max(0,(274-7*sighted)**2-norm((R-L)[1:])**2)),active)
        sight=param([(0,0),(8,0),(13,.25),(19,.59),(26,1),(40,1),(47,.69),(54,.25),(59,0),(66,0)])[0]
    # Nested controls lead the shoulder blades, neck, and gaze by a few frames.
    def put(n,p,r):f[n]=(p,r)
    put('root',O,I)
    c=param(a,1)
    pitch0=rotation(-2,15,1)
    hip=pitch0
    sp=rotation(*(param(a)*[.63,.82,.67]))
    chest=rotation(*c)
    look=rotation(*param(b))
    neck=rotation(*(param(a,1)*.52+param(b)*.48))
    put('hips',h,hip)
    def child(n,p,r):
        put(n,f[p][0]+f[p][1]@(P0[n]-P0[p])*scale,r)
    child('spine','hips',sp);child('chest','spine',chest)
    child('neck','chest',neck)
    child('head','neck',look)
    # Steady the chin as she silently mouths each number.
    put('head',f['head'][0]+neck@v(0,35,-43)+look@Z*count*4,look)
    child('back','chest',chest);child('belt','hips',hip)
    child('cape1','chest',sp@pitch((param(a,3)[1]-c[1])*.8))
    child('cape2','cape1',hip@pitch((param(a,5)[1]-c[1])*.7))
    child('skirtF','hips',hip@pitch((param(a,3)[1]-37)*.22))
    child('skirtB','hips',hip@lean((param(a,4)[0]+3)*.34))
    for k,s in sides.items():
        A=h+hip@(X*s*84.82)
        if k=='R':
            K=v(-184,299,61)
            ankle=v(-141,-108,88)
            shoe=yaw(-4)@pitch(145)
        else:
            K=v(287,322,482)
            ankle=v(265,382,102)
            shoe=yaw(15)
        for n,u,w,r in [('leg',A,K,Y),('shin',K,ankle,Y if s==1 else -Z)]:
            d=P0[('shin' if n=='leg' else 'foot')+k]-P0[n+k]
            mat=frame(w-u,r,(d,Y))
            if n=='leg' and s>0:mat=yaw(28)@frame(yaw(-28)@(w-u),Z,(d,Y))
            put(n+k,u,mat)
        put('foot'+k,ankle,shoe);child('toe'+k,'foot'+k,shoe)
        sh='shoulder'+k
        U='arm'+k;F='fore'+k;H='hand'+k
        reach= (16 if s==1 else 4) +sight*10
        rot=chest@yaw(-reach*s)@lean((15 if s==1 else 6)*s*(1-sight))
        child(sh,'chest',rot);child(U,sh,rot)
        A=f[U][0]+(v(5,58,-23) if s==1 else v(-14,2,0))*(1-sight)
        g=L if s==1 else R
        # Long axes of the hands. A pinched thumb and a hooked block of four fingers.
        dr=unit(mix(v(-.18,.27,-1) if s==1 else v(.26,.62,-1),v(-s*.12,.29,.98),sight))
        wide=unit(mix(v(1,.13,.03) if s==1 else v(.97,.3,.08),v(.9,-.17,.23),sight))
        ww=unit(wide-dr*(wide@dr))
        across=unit(np.cross(ww,dr))
        wrist=g-dr*(118+6*(1-sight))-across*1
        if s==1:wrist+=v(5.4,0,0)*(1-sight)+v(10,0,6)*sat((L[2]-20)/17)*(1-sight)
        else:wrist+=v(0,.6,0)*(1-sight)
        if name=='pull':
            if k=='L':
                wrist+=v(-16,1,1)*smooth((t-8)/3)*smooth((59-t)/3)*(1-smooth((sight-.24)/.19))
            else:
                wrist-=v(0,25,0)*smooth((sight-.16)/.32)
        pole=v(.59*s,-.96,-.65)
        if s==1:pole=v(-.29,.83,-.15)
        pole=mix(pole,v(.36*s if s<0 else -.18,.18,-1),sight)
        if s==1 and name=='pull':
            pole=mix(pole,v(-.60,-.40,-1),smooth(sight/.135)*smooth((1-sight)/.51))
            if sight>.01:
                # The pole is guided out beyond the raised knee.
                d=unit(wrist-A)
                side=unit(X-d*d[0])
                normal=unit(np.cross(side,d))
                angle=pi*mix(.12,.392,smooth(sight/.55))
                pole=mix(pole,-side*cos(angle)-normal*sin(angle),smooth(sight/.045)*smooth((1-sight)/.31))
        B,aim,ru,rf=ik(A,wrist,pole,287.33,243.5)
        err=norm(aim-wrist)
        if err>1:
            # The clavicle protracts as the hand reaches for the ground.
            shift=(wrist-aim)*.86
            A+=shift
            B,aim,ru,rf=ik(A,wrist,pole,287.33,243.5)
        if name=='pull' and k=='L':
            B+=v(57,29,6)*smooth((t-7)/4)*smooth((18-t)/5)*smooth((60-t)/4)
            B+=v(57,29,6)*smooth((60-t)/4)*smooth((t-49)/5)
        if (name,t,k) in elbows:B=elbows[name,t,k]
        for n,start,end in ((U,A,B),(F,B,wrist)):
            d=P0[F if n==U else H]-P0[n]

            r=frame(end-start,X,(d,X))
            put(n,start,r)
        hand=frame(dr,across,(P0['fingers'+k]-P0[H],Y))
        put(H,wrist,hand)
        child('fingers'+k,H,hand@pitch((pin*9 if k=='L' else 0)+sight*13))
    # Independent frames carry the short working span.
    if name=="stay":L=v(0,300,20)
    if name=="pull":L+=v(25*sight,0,0)
    tangent=unit(L-R)
    for k,g in [('L',L),('R',R)]:
        rr=axes(tangent,Y)
        if k=='L':
            if name!='pull' or t<=8 or t>=59:rr=axes(v(178,-72,-192),Y)
            rr=rr@yaw(-61)
        put('grip'+k,g,rr)
    if (name,t) in corrections:
        for n,shift in corrections[name,t].items():put(n,f[n][0]+shift,f[n][1])
    if payout:
        f.update(payout[t if name=='pull' else 0])
        if name=='flinch':f['gripR']=(f['gripR'][0]+fl*v(-3,9,6),f['gripR'][1])
    return f
def filter_elbows():
    # Damp changes of pole near the straight-arm singularity, keeping contacts locked.
    for name,d in lengths.items():
        keys=[anim(name,t) for t in range(d+1)]
        for k in 'RL':
            path=np.array([p['fore'+k][0] for p in keys])
            for t in range(2,d-1):
                width=min(4,t-1,d-1-t)
                radii=np.arange(-width,width+1)
                ww=np.exp(-.5*(radii/(1.44 if k=='L' else .96))**2)
                elbows[name,t,k]=(ww/ww.sum())@path[t+radii]
filter_elbows()
initial=anim('talk',0)
def delta(f,n):
    p,r=f[n];q,s=initial[n]
    return p,r@s.T,q
if __name__=='__main__':
    for n,(p,r) in initial.items():print(n,np.round(p,1))
    for name,d in lengths.items():
        for t in range(0,d+1,4):
            f=anim(name,t)
            print(name,t,*[round(norm(f['arm'+k][0]-f['shoulder'+k][0])) for k in 'LR'],f['head'][0].round())
