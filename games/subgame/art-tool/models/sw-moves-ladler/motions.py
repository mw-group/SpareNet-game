"""Animation controls, in the left / forward / up space of refs/acting.py.
Times in the score are frames, distances metres, angles degrees.
"""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'refs'))
from acting import *

lengths=dict(notice=27,pour=81,scoop=57,**{'scoop-empty':57},fill=51,hurt=13.5,**{'hurt-empty':13.5},open=66,killed=48,rise=33,die=84)
attacks={'pour':(33,36.6),'scoop':(24,27.6),'scoop-empty':(24,27.6)}
full=load_pose('holds',0)
bare=load_pose('hollow',0)
skin=body()
disc=milk()
cupidx=np.unique(skin.T[np.isin(skin.labels,['cup','well','base'])])
bottom=-(skin.P[cupidx,2]-B[2]).min()
def base(b):return -np.min((skin.P[cupidx]-B)@b[2])+0.001
def travel(n,t):return sat((t-18)/6)*.5 if n.startswith('scoop') else 0.
def ramp(t,a,b):return smooth((t-a)/(b-a))
def rot(y,p,r=0):return rz(y)@rx(p)@ry(r)
def angles(q):
    return np.degrees([atan2(-q[0,1],q[1,1]),np.arcsin(np.clip(q[2,1],-1,1)),atan2(-q[2,0],q[2,2])])
def interp(a,b,u):
    if u<=0:return a
    if u>=1:return b
    r=a.T@b
    ax=v(r[2,1]-r[1,2],r[0,2]-r[2,0],r[1,0]-r[0,1])
    if mag(ax)<1.e-10:return a
    x,y,z=unit(ax);M=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    ang=atan2(mag(ax),np.trace(r)-1)*u
    return a@(I+sin(ang)*M+(1-cos(ang))*(M@M))
def sample(t,seq):
    # Ease the ends, preserve broken tangents on the explicitly scored hits.
    return curve(t,[(seq[0][0]-1,*seq[0][1:]),*seq,(seq[-1][0]+1,*seq[-1][1:])])
def state(p):
    return (*p.p('hips'),*angles(p.r('hips')),*angles(p.r('chest')),*angles(p.r('head')))
F,E=state(full),state(bare)
# Fork in chest space, then shaft yaw / elevation / lateral sweep, cup pitch / bank.
def grip(p):
    c=p.r('chest').T
    g=Chest+c@(p.p('handle1')-p.p('chest'))
    a=angles(c@p.r('handle1'))
    w=p.r('handle2')
    y=degrees(atan2(-w[0,1],w[1,1]))
    if w[2,2]<0:y=(y%360)-180
    d=degrees(atan2(w[2,1],w[2,2]))
    b=rz(-y)@p.r('bowl')
    return (*g,a[1],a[0],y,d,0,degrees(atan2(b[2,1],b[1,1])),degrees(atan2(-b[0,2],-b[0,0])) if b[0,0]<0 else degrees(atan2(b[0,2],b[0,0])))
GF,GE=grip(full),grip(bare)
def key(frame,h,c,face,hip=(0,0,0)):return (frame,*h,*hip,*c,*face)
def hand(t,z,p,yaw,a,tip=0,bank=0,side=0,x=0,y=.854,wr=0):
    return (t,x,y,z,p,wr,yaw,a,side,tip,bank)
# Cloth and vertebrae trail the pelvis. Hand-authored exceptions at floor contacts.
def body_at(f,t,keys,lag=1,extra=None):
    def at(delay):return sample(t-delay*lag,keys)
    q=at(0);a=at(1);c=at(2);n=at(3);d=at(4)
    hip=rot(*q[3:6])
    spine=rot(*mix(a[3:6],a[6:9],.54))
    ch=rot(*c[6:9])
    spine=interp(spine,ch,.36*ramp(abs(angles(spine.T@ch)[0]),17,27))
    face=rot(*d[9:])
    neck=rot(*mix(n[6:9],n[9:],.56))
    neck=ch@rot(*np.clip(angles(ch.T@neck),[-6,-6,-7],[7,12,8]))
    face=ch@rot(*np.clip(angles(ch.T@face),[-9,-9,-9],[10,21,10]))
    f.trunk(q[:3],hip,spine,ch,neck,face)
    for j,name in enumerate(['smockF','smockB']):
        u=at(3+j)
        y,p,r=u[3:6]
        f.fix(name,rot(y,p+(1 if not j else -1)*(u[2]-q[2])*21,r))
    if extra:extra(f)
def feet(f):
    for k in sides:f.leg(k,plant=True)
def leg(f,k,y=0,lift=0,angle=0,x=.233,plant=False,pole=None):
    R=rx(angle)
    sole=skin.P[skin.loops['leg'+k][11]]-joint(k,'foot')
    h=-min(sole@R[2])
    f.leg(k,v(sides[k]*x,y,h+lift),R,plant,pole)
def stride(f,t,empty):
    # Author the contacts in world space. Only the file moves backwards.
    lead='R' if empty else 'L'
    back='L' if empty else 'R'
    tr=travel('scoop',t)
    if t<=16.5:leg(f,lead,plant=True)
    elif t>=23:leg(f,lead,.5-tr,plant=True)
    else:
        y,z,p,x=sample(t,[(16.5,0,0,0,.233),(18,.038,.029,-10,.248),(20.6,.31,.109,4,.273),(22,.472,.028,7,.25),(23,.5,0,0,.233)])
        leg(f,lead,y-tr,z,p,x)
    if t<=25:leg(f,back,-tr,plant=True)
    elif t>=39:leg(f,back,plant=True)
    else:
        y,z,p,x=sample(t,[(25,-.5,0,0,.233),(28,-.47,.025,-12,.243),(32,-.25,.04,-18,.284),(36,-.037,.032,-3,.255),(39,0,0,0,.233)])
        leg(f,back,y,z,p,x)
def yoke(f,t,keys,fill=1.,aim=None,droop=0,shorten=1,autofloor=True,twist=0):
    q=sample(t,keys)
    g=f.point('chest',q[:3])
    u=f.r('chest')@rot(q[4],q[3])
    w=rz(q[5])@ry(q[7])@rx(q[6])
    b=rot(q[5],q[8],q[9])
    j=g+u@(.05*D)
    socket=b@(B-(H+L*D))
    reach=(L-.05)*shorten
    centre=j+w@(reach*D)+socket
    if aim is not None:
        goal,strength=aim
        target=mix(centre,goal,strength)
        w=swing(w@D,target-socket-j)@w
        g=target-socket-w@(reach*D)-u@(.05*D)
        j=g+u@(.05*D)
        centre=target
    if autofloor and centre[2]<base(b):
        # Hard limit of the stone. Rotate around the handle junction.
        direction=w@D
        z=np.clip((base(b)-socket[2]-j[2])/reach,-.9999,.9999)
        w=swing(direction,unit(direction*[1,1,0])*sqrt(1-z*z)+Z*z)@w
        centre=j+w@(reach*D)+socket
    if abs(q[9])+abs(twist)>0:
        w=w@rx(-21.157)@ry(q[9]*.76+twist)@rx(21.157)
    f.tool(g,u,w,b,fill>0)
    f.d['bowl']=centre,b
    f.fix('lead',I)
    f.liquid=fill
    f.short=shorten
    if droop:
        f.d['lead']=f.p('lead')+Z*droop,I
def init(f):
    f.short=1.
    f.liquid=1. if f.fill else 0.
    return f
def palettes(f):
    a=f.palette()
    for n,s in [('lead',f.liquid),('handle2',f.short)]:
        i=list(bones).index(n)
        a[i,:,:3]=f.r(n)*s
        a[i,:,3]=f.p(n)-s*f.r(n)@origin(n)
    return a
def vertices(f,m=skin):
    if not hasattr(m,'weights'):m.weights=weights(m)
    return np.einsum('nj,nij->ni',np.column_stack([m.P,np.ones(len(m.P))]),(m.weights@palettes(f).reshape(len(bones),12)).reshape(-1,3,4))

def match(f,p,u):
    # Fade the control deltas at an accepted transition, solving IK again.
    if u<=0:return f
    if u>=1:return init(p)
    def r(n):return interp(f.r(n),p.r(n),u)
    def pos(n):return mix(f.p(n),p.p(n),u)
    f.trunk(pos('hips'),*(r(n) for n in ['hips','spine','chest','neck','head']))
    for n in ['smockF','smockB']:f.fix(n,r(n))
    for k in sides:f.leg(k,pos('foot'+k),r('foot'+k),f.plant[k])
    f.tool(pos('handle1'),r('handle1'),r('handle2'),r('bowl'),f.fill)
    return f

def notice(f,t):
    body_at(f,t,[(0,*F), key(4,(-.018,-.114,.927),(2,-4,1),(1,-6,0)),
        key(14,(.045,-.065,.95),(-25,-2,5),(-32,-9,6),(-8,1,0)),
        key(22,(.033,-.068,.94),(-21,-4,4),(-25,-6,4),(-6,1,0))])
    feet(f)
    yoke(f,t,[(0,*GF),hand(4,.941,-2,-7,-1,y=.81),hand(12,1.032,10,-34,8,x=.02,wr=-5),
       hand(18,1.018,8,-25,6),hand(24,.997,5,-26,4),hand(27,1,6,-26,4.5)])
    return match(f,full,ramp(t,4,0))

def pour(f,t):
    body_at(f,t,[(0,*F),key(5,(.037,-.107,.90),(-6,-6,4),(-9,-9,4),(-3,-4,1)),
        key(16,(-.088,-.122,.886),(65,2,-10),(73,1,-8),(21,-3,-4)),
        key(24,(-.096,-.132,.896),(68,4,-11),(77,2,-10),(22,-2,-4)),
        key(27,(-.105,-.104,.862),(66,1,-9),(70,-3,-9),(18,-7,-4)),
        key(30,(-.038,.053,.814),(37,-7,-5),(27,-8,-6),(5,-9,-2)),
        key(31,(.014,.065,.818),(2,-8,-2),(2,-10,0),(0,-8,0)),
        key(35,(.044,.072,.764),(-8,-19,3),(-7,-13,4),(-3,-13,2)),
        key(42,(.032,.063,.793),(-4,-16,2),(-3,-11,2),(-2,-11,2)),
        key(55,(.03,.05,.78),(-3,-18,2),(-2,-12,1),(-2,-11,2)),
        key(60,(.021,.017,.752),(-4,-21,5),(-6,-16,4),(1,-14,1)),
        key(69,(-.042,-.117,.954),(28,6,-6),(20,0,-4),(9,3,1)),
        key(74,(-.035,-.102,.912),(24,-6,-6),(10,-10,-8),(6,0,0)),(79,*E)])
    feet(f)
    # The fifth frame of the casting arc terminates with the rim on stone.
    h=[(0,*GF),hand(5,.945,-4,-5,0,y=.812),hand(10,.99,5,51,5,wr=0),
       hand(18.6,1.182,31,150,27,wr=0),hand(24.6,1.202,33,153,26,wr=0),
       hand(28,1.18,31,152,23,wr=0),hand(29,1.153,29,146,19,wr=0),
       hand(30,1.118,24,130,12,wr=0),hand(31,1.07,17,102,5,wr=0),
       hand(32,1.046,13,60,1,-10,wr=0),hand(33,1.01,8,0,6,-48,y=.85),
       hand(34.6,1.026,9,-10,10,-63),hand(37,1.13,21,-5,9,-60),
       hand(43,1.087,18,-2,8,-58),hand(57,1.1,19,-2,9,-57),
       hand(61,1.109,16,-5,9,-52),hand(65,1.2,33,3,30,-23),
       hand(70,1.455,69,9,112,103),hand(74,1.58,87,-14,184,184,-6,x=.04,y=.876),
       hand(77,1.523,78,-23,170,170,6,x=.043,y=.88),(81,*GE)]
    a=sample(t,h)
    b=rot(a[5],a[8],a[9])
    cx,cy=sample(t,[(32,0,2.4),(33,0,2.4),(34.7,.262,2.398),(38,.16,2.349),(48,.08,2.335),(57,.065,2.326),(62,.049,2.25)])
    yoke(f,t,h,1-ramp(t,30.6,34.2),(v(cx,cy,base(b)),ramp(t,32,33)*ramp(t,64,58)))
    # Shelf the bowl on a level arc. Raise the centre of the lead to
    # the top of the lip before rolling the meniscus out over the edge.
    pin=ramp(t,15,18.6)*ramp(t,27,24.6)
    if pin:
        shaft=f.r('handle2')@D
        target=mix(shaft[2],(1.385-f.p('handle2')[2]-.054)/(L-.05),pin)
        w=rz(a[5])@rx(degrees(np.arcsin(target)-np.arcsin(D[2])))
        f.tool(f.p('handle1'),f.r('handle1'),w,b)
    lip=ramp(t,14.8,18.6)*ramp(t,29,24.6)
    lift=ramp(t,10,14.8)*ramp(t,31.5,29)
    f.d['lead']=f.p('lead')+lip*(b@v(0,.069,0)+Z*.0357)+Z*.032*lift,I
    return match(f,full if t<40 else bare,ramp(t,5,0) if t<40 else ramp(t,77,81))

def scoop(f,t,empty):
    s=-1 if empty else 1
    stand=E if empty else F;g=GE if empty else GF
    h0=bare if empty else full
    high=((-18,13,21),(-14,0,13),(-6,2,8)) if empty else ((2,14,0),(0,2,1),(1,4,0))
    body_at(f,t,[(0,*stand),
      key(3,(-.026,-.117,.873),(8 if empty else 0,-6,-5),(7,-7,-3),(1,-4,-3)),
      key(7.6,(.072 if empty else 0,-.104,.973),*high),
      key(16.4,(.078 if empty else -.007,-.112,.966),*( ((-21,15,22),(-16,-1,14),(-7,2,9)) if empty else ((2,16,0),(0,1,0),(1,5,0)) )),
      key(19,(s*.034,-.134,.897),(0,10,6 if empty else 0),(0,-2,4),(s*3,-5,0)),
      key(22,(s*.04,-.267,.762),(0,-7,0),(0,-11,0),(s*6,-9,0)),
      key(25,(s*.078,-.401 if empty else -.34,.703 if empty else .709),(-s*7,-17,s*7),(-s*9,-20,s*7),(s*6,-17,s*3)),
      key(30,(s*.072,-.278 if empty else -.245,.728 if empty else .732),(-s*4,-14,s*5),(-s*5,-16,s*6),(s*5,-12,s*3)),
      key(37,(s*.045,-.219 if empty else -.187,.727),(-s*4,-17,s*5),(-s*4,-19,s*7),(s*3,-16,s*2)),
      key(44,(s*.018,-.122,.792),(-s*6,-9,s*2),(-s*5,-14,s*4),(s*4,-7,s*2)),
      key(49,(-.019,-.105,.955),((26 if empty else 2),5,-4),(4,0,-5),(6,2,-2)),
      key(52,(-.021,-.091,.913),((25 if empty else 1),-4,-4),(4,-7,-4),(6,-2,-2)),
      (55,*stand)])
    stride(f,t,empty)
    f.fix('smockF',f.r('smockF')@rx((36 if empty else 26)*ramp(t,18,24)*ramp(t,45,37)))
    if empty:
        h=[(0,*g),hand(4,1.51,78,-23,171,171,-5,0,.04,.87),
          hand(9.6,1.586,89,-18,129,129,40,33,.032,.88),
          hand(17.4,1.60,91,-19,127,127,47,36,.03,.88),
          hand(20,1.573,86,-17,123,123,52,34,.03,.88),
          hand(21,1.53,79,-13,115,113,61,28,.025,.88),
          hand(22,1.43,65,-7,95,85,72,17,.012,.879),
          hand(23,1.26,40,-2,59,38,84,7),
          hand(24,1.077,18,0,4,0,90),
          hand(26,1.222,33,10,21,-9,109),hand(30,1.176,31,8,15,-6,99),
          hand(38,1.18,31,8,14,-5,94),hand(44,1.14,26,11,16,-5,84),
          hand(48,1.4,57,9,87,78,49,y=.905),hand(51,1.58,86,-12,181,181,-9,0,.04,.88),
          hand(54,1.53,78,-24,169,169,7,0,.05,.88),(57,*g)]
    else:
        h=[(0,*g),hand(2, .973,3,1,2),hand(6,1.275,45,0,55,58,y=.88),
          hand(9.6,1.572,87,0,135,156,y=.878),hand(17.4,1.587,89,0,137,158,y=.878),
          hand(20,1.565,86,0,134,155,y=.878),hand(21,1.54,81,0,126,145,y=.88),
          hand(22,1.453,69,0,104,119,y=.88),hand(23,1.294,45,0,64,54),
          hand(24,1.065,17,0,3),hand(26,1.18,32,-2,19),hand(30,1.149,26,-3,11),
          hand(39,1.17,29,-3,13),hand(44,1.137,24,-2,8),
          hand(50,1.01,8,1,4),hand(53,.953,1,1,-1,y=.82),(57,*g)]
    a=sample(t,h);b=rot(a[5],a[8],a[9])
    cx,cy=sample(t,[(24,0,2),(26.5,-.26 if empty else .063,2.105),(32,-.211 if empty else .112,2.127),(39,-.24 if empty else .14,2.164),(45,-.21 if empty else .132,2.173)])
    yoke(f,t,h,float(not empty),(v(cx,cy,base(b)),ramp(t,23,24)*ramp(t,45,39)),
         -.011*ramp(t,24,29)*ramp(t,57,47))
    return match(f,h0,ramp(t,3,0) if t<26 else ramp(t,53,57))

def score(n,t):
    f=init(Pose())
    if n.startswith('scoop'):return scoop(f,t,n.endswith('empty'))
    if n.startswith('hurt'):return hurt(f,t,n.endswith('empty'))
    return globals()[n](f,t)

def animate(n,t):
    if n in ('scoop','scoop-empty','hurt','hurt-empty'):
        # Closed clips have identical, zero-speed joining tangents.
        if t<=.08:t=0.
        if lengths[n]-t<=.080001:t=lengths[n]
    f=score(n,t)
    if n in attacks:
        hit=attacks[n][0]
        if hit-1<t<hit:
            # Broken tangent on the last downswing. Keep accelerating until
            # the instant of impact. The shock is taken up in the arms.
            a,b=score(n,hit-1),score(n,hit)
            u=t-hit+1
            c=f.r('chest')
            def handpos(p):return p.r('chest').T@(p.p('handle1')-p.p('chest'))
            g=f.p('chest')+c@mix(handpos(a),handpos(b),u)
            w=interp(a.r('handle2'),b.r('handle2'),u*(.74+.26*u) if n!="pour" else .82*u+.18*u**5)
            r=interp(a.r('bowl'),b.r('bowl'),u*(.74+.26*u) if n!="pour" else .82*u+.18*u**5)
            f.tool(g,f.r('handle1'),w,r,f.fill)
    # The liquid is a single flat disc with a rolled edge. During an
    # inversion contract its footprint to the horizontal chord in the bowl.
    if n=='scoop':
        k=mag(f.r('bowl')[2,:2])
        if k>1.e-6:
            f.d['lead']=f.p('lead')-f.r('bowl')@Z*(.051*k),I
    return f

def leadscale(n,t,f):
    # Scale components in the local bone basis. Its Y axis is vertical.
    size=np.full(3,float(f.liquid))
    # A small inset leaves room for the rotated twenty-sided rim.
    if f.fill:
        weight=ramp(t,.08,2.0)
        if n in ['scoop','hurt','fill']:weight*=ramp(t,lengths[n]-.08,lengths[n]-2)
        inset=.022
        if n=='fill':inset+=.018*ramp(t,39,33)
        if n=='scoop':inset+=.011*ramp(t,24,28)*ramp(t,55,47)
        size*=v(1-inset*weight,1,1-inset*weight)
    if n=='scoop':
        k=mag(f.r('bowl')[2,:2])
        size*=v(1-.16*k,1,1-.69*k)
    elif n=='pour':
        k=ramp(t,14.8,18.6)*ramp(t,29,24.6)
        size*=v(1+.06*k,1+5.1*k,1+.073*k)
    return size

def fill(f,t):
    # The empty tool comes down off the right shoulder in a diagonal arc.
    # The scoop moves across the pool on the inside of the kneeling leg.
    # Compress the last part of the draw, keep the bowl almost still
    # for the meniscus to settle, and only then raise it.
    now=t
    t=sample(t,[(0,0),(4,4),(16.5,16.5),(23,23.8),(28,30.7),(32,31.18),(39,39),(45,45),(51,51)])[0] if 16.5<t<39 else t
    body_at(f,t,[(0,*E),
       key(4,(.042,-.075,.913),(26,1,3),(15,-2,4),(8,-2,1)),
       key(11,(.052,-.137,.717),(47,-7,1),(39,-12,3),(13,-5,0)),
       key(15,(.025,-.191,.6),(40,-9,0),(34,-16,5),(16,-7,-1)),
       key(24,(-.024,-.125,.595),(32,-11,-1),(25,-16,-1),(13,-8,-2)),
       key(32,(-.041,-.093,.601),(15,-9,-4),(9,-14,-4),(5,-5,-2)),
       key(38,(-.012,-.083,.63),(2,0,-2),(2,-5,-3),(0,-3,0)),
       key(43,(.042,-.124,.737),(-4,1,1),(-2,-6,-1),(-1,-3,1)),
       key(47,(.032,-.079,.932),(-4,-3,2),(-4,-6,2),(-2,-1,1)),
       key(48.5,(.008,-.088,.958),(-1,1,2),(-2,2,2),(-1,0,1)),(50,*F)])
    kl=ramp(t,3,12)*ramp(t,49,43)
    f.leg('L',plant=t<=3 or t>=12 and t<=43 or t>=49,pt=v(.233+.06*kl,.26*kl,.12+.095*sin(kl*pi)),pole=v(.17+.18*kl,1,0))
    y,h,p,x=sample(t,[(4,0,0,0,.233),(8,-.121,.068,-25,.256),
       (13,-.457,.026,-73,.274),(16,-.59,0,-84,.295),(40,-.59,0,-84,.295),
       (43,-.43,.047,-61,.295),(46,-.118,.058,-23,.258),(48,0,0,0,.233)])
    leg(f,'R',y,h,p,x,t<=4 or t>=48,pole=v(-.25,1,-.15))
    k=ramp(t,6,16)*ramp(t,48,40)
    f.fix('smockB',f.r('smockB')@rx(-52*ramp(t,5,14)*ramp(t,48,40)))
    f.fix('smockF',f.r('smockF')@rx(54*k))
    f.d['smockB']=f.p('smockB')+k*v(0,.045,.012),f.r('smockB')
    h=[(0,*GE),hand(3,1.56,83,-19,179,179,-4,x=.045,y=.876),
       hand(7,1.415,60,-11,114,126,2,y=.89),
       hand(11,1.214,32,-22,23,24),hand(14,1.102,19,-40,-16,-21),
       hand(16.5,1.242,32,-74.0,-18,-36,y=.885),hand(22,1.202,28,-57,-18,-28,y=.881),
       hand(27,1.096,21,-42,-23,-12),hand(30,1.128,24,-31,-23,-6),
       hand(33,1.15,25,-21,-21,-4),hand(39,1.21,32,1,-5),
       hand(43,1.166,26,2,-1),hand(47,1.02,11,0,-2),
       hand(49,.963,2,0,-2,y=.829),(51,*GF)]
    # Set the socket to the waterline while it traverses the pool.
    a=sample(t,h)
    g=f.point('chest',a[:3])
    b=rot(a[5],a[8],a[9])
    j=g+f.r('chest')@rx(a[3])@(.05*D)
    sk=b@(B-(H+L*D))
    drop=sample(t,[(14,-.248),(16.5,-.35),(19,-.351),(24,-.332),
        (28,-.275),(31,-.205),(33,-.164),(39,.382),(42,.446)])[0]
    hor=sqrt(max(0,(L-.05)**2-(drop-j[2]-sk[2])**2))
    goal=j+sk+hor*(rz(a[5])@Y);goal[2]=drop
    yoke(f,t,h,ramp(now,29.96,30),(goal,ramp(t,12,16.5)*ramp(t,44,39)),autofloor=False,twist=-44*ramp(t,11,16)*ramp(t,27,19))
    return match(f,bare if t<25 else full,ramp(t,4,0) if t<25 else ramp(t,48,51))

def hurt(f,t,empty):
    if empty:
        body_at(f,t,[(0,*E),
           key(2,(.052,-.174,.89),(-4,9,16),(-8,14,18),(-5,1,8)),
           key(4.4,(.115,-.115,.833),(-16,-7,18),(-16,-15,17),(-7,-4,11)),
           key(7,(.035,-.045,.805),(13,-17,6),(12,-20,2),(4,-9,4)),
           key(10,(-.052,-.118,.943),(29,1,-8),(23,-3,-9),(10,1,-3)),(12,*E)],.58)
        feet(f)
        yoke(f,t,[(0,*GE),hand(3,1.5,75,-17,168,168,-8,x=.03,y=.882),
           hand(5,1.628,94,10,146,152,-28,-28,.018,.885),
           hand(8,1.418,62,8,106,120,-20,-17,.03,.896),
           hand(11,1.595,86,-22,177,177,6,x=.041,y=.875),(13.5,*GE)],0)
    else:
        body_at(f,t,[(0,*F),
          key(2.3,(-.055,-.167,.885),(18,-16,-9),(23,-22,-12),(8,-12,-4)),
          key(4.9,(-.083,-.132,.774),(31,-28,-9),(35,-35,-10),(14,-17,-6)),
          key(7.7,(-.069,-.129,.794),(28,-24,-6),(32,-31,-10),(12,-16,-5)),
          key(10.6,(.017,-.076,.91),(5,-6,1),(5,-11,0),(1,-6,0)),(12,*F)],.62)
        feet(f)
        f.fix('smockF',f.r('smockF')@rx(30*ramp(t,0,4)*ramp(t,12,7)))
        yoke(f,t,[(0,*GF),hand(3,1.056,13,6,4),hand(6,1.24,34,27,20,y=.883),
          hand(8,1.238,35,25,18,y=.88),hand(11,1.067,13,8,7),(13.5,*GF)])
    return match(f,bare if empty else full,max(ramp(t,2,0),ramp(t,11,13.5)))

# These are continuous ends. The same keys are used on either side of a cut.
SIT=key(0,(-.025,-.601,.316),(13,20,-7),(7,38,-9),(2,7,-4))[1:]
DROP=key(0,(-.067,-.641,.339),(16,8,-7),(21,-6,-15),(6,8,-6))[1:]
GSEAT=hand(0,.923,-4,103,5,1,89,y=.797)[1:]
GFALL=hand(0,.963,1,94,6,0,91,y=.827)[1:]
def seat(f,t,a,h,k,ground,spill=0,lag=1):
    body_at(f,t,a,lag)
    f.d['hips']=(f.p('hips')+k*v(.017,-.008,.069),f.r('hips'))
    for n in ['spine','chest','neck','head']:f.fix(n,f.r(n))
    for side,sign in sides.items():
        leg(f,side,0,0,0,plant=True,pole=v(sign*(.17+.60*k),1,k*.43))
    f.fix('smockB',interp(f.r('smockB'),rot(0,-30,0),k))
    f.fix('smockF',interp(f.r('smockF'),rot(0,55,-3),k))
    f.d['smockB']=f.p('smockB')+k*v(0,.225,.162),f.r('smockB')
    # Give the sword a clear path to the sternum as the hood recoils.
    u=sample(t,h).copy()
    lower=.143*ground*ramp(angles(f.r('chest'))[1],11,26)
    u[1:4]-=lower*v(.86,1,86)
    g=f.point('chest',u[:3])
    b=rot(u[5],u[8],u[9])
    j=g+f.r('chest')@rx(u[3])@(.05*D)
    sk=b@(B-(H+L*D))
    drop=base(b)
    hor=sqrt(max(0,(L-.05)**2-(drop-j[2]-sk[2])**2))
    goal=j+sk+hor*(rz(u[5])@Y);goal[2]=drop
    yoke(f,t,[(t,*u)],spill,(goal,ground))

def open(f,t):
    seat(f,t,[(0,*F),key(3,(.024,-.064,.903),(-3,-8,1),(-4,-10,0),(-3,-4,0)),
       key(8,(-.05,-.304,.841),(15,17,-7),(8,19,-9),(5,4,-4)),
       key(13,(-.061,-.527,.565),(26,24,-9),(18,29,-11),(8,7,-5)),
       key(16,(-.053,-.626,.306),(18,32,-7),(14,47,-13),(3,8,-5)),
       key(19,(-.04,-.613,.355),(14,28,-10),(12,45,-11),(1,7,-5)),
       key(24,(-.027,-.603,.312),(9,10,-6),(5,21,-8),(1,6,-3)),
       key(32,(-.024,-.601,.316),(13,21,-8),(6,41,-10),(2,7,-4)),
       key(44,(-.026,-.602,.315),(14,16,-7),(8,35,-8),(2,7,-4)),
       key(54,(-.025,-.601,.316),(13,19,-7),(7,39,-9),(2,7,-4)),
       (62,*SIT)],
       [(0,*GF),hand(5,1.051,10,9,11),hand(9,1.064,13,42,3,0,7),
        hand(13,.987,3,85,-9,0,45,y=.824),hand(16,.96,1,105,-5,2,82,y=.82),
        hand(19,.933,-3,111,9,-3,101,y=.807),hand(23,.93,-3,102,5,0,83,y=.807),
        hand(28,.949,0,104,6,2,92,y=.816),hand(39,.924,-4,103,5,1,88,y=.8),
        (54,*GSEAT)],ramp(t,8,16),ramp(t,13,16),1-ramp(t,9,15))
    return match(f,full,ramp(t,4,0))

def killed(f,t):
    seat(f,t,[(0,*SIT),key(11,(-.02,-.598,.323),(12,16,-6),(6,34,-7),(2,7,-4)),
       key(16,(-.017,-.595,.32),(10,15,-6),(5,31,-8),(2,7,-4)),
       key(18,(-.04,-.645,.327),(17,35,-12),(11,49,-17),(4,12,-6)),
       key(21,(-.044,-.626,.32),(14,28,-8),(9,45,-12),(4,8,-5)),
       key(24,(-.045,-.632,.323),(15,30,-9),(10,47,-13),(4,9,-5)),
       key(31.5,(-.046,-.633,.319),(15,29,-10),(10,46,-14),(4,9,-5)),
       key(35,(-.045,-.594,.321),(11,12,-8),(8,23,-11),(2,6,-4)),
       key(39.5,(-.077,-.635,.34),(16,5,-8),(25,-13,-16),(7,7,-6)),
       key(43,(-.067,-.64,.344),(18,8,-8),(22,-2,-14),(6,8,-6)),
       (45.5,*DROP)],
       [(0,*GSEAT),hand(16,.929,-3,102,6,1,89,y=.8),hand(20,.931,-3,99,4,1,94,y=.808),
        hand(24,.941,-2,100,4,1,92,y=.812),hand(32,.939,-2,100,4,1,92,y=.812),
        hand(36,.95,0,109,7,0,86,y=.819),hand(41,.97,2,89,8,0,99,y=.83),
        hand(44,.962,1,95,6,0,89,y=.827),(48,*GFALL)],1,1,lag=.53)
    return f

def rise(f,t):
    seat(f,t,[(0,*DROP),
       key(5,(-.054,-.596,.344),(11,7,-6),(14,-8,-10),(5,7,-4)),
       key(10,(.031,-.444,.494),(6,-6,8),(4,-12,9),(1,0,5)),
       key(15,(.071,-.232,.664),(0,-15,11),(-3,-17,12),(-1,-4,4)),
       key(21,(-.029,-.103,.934),(22,3,-7),(14,-1,-7),(5,2,-2)),
       key(25,(-.051,-.122,.902),(30,-4,-8),(20,-11,-9),(8,-2,-4)),
       key(28,(-.028,-.082,.952),(19,-1,-4),(13,-3,-5),(4,1,-1)),(31,*E)],
       [(0,*GFALL),hand(5,.99,4,94,5,-1,90,y=.835),hand(9,1.143,23,69,22,-4,75),
        hand(13,1.246,38,38,27,6,42),hand(18,1.38,54,3,67,61,16,y=.889),
        hand(23,1.59,89,-16,181,181,-8,x=.042,y=.88),
        hand(27,1.51,78,-25,167,167,8,x=.039,y=.879),
        hand(30,1.56,84,-18,179,179,-4,x=.043,y=.876),(33,*GE)],
        ramp(t,17,6),ramp(t,11,6))
    return match(f,bare,ramp(t,29,33))

def die(f,t):
    body_at(f,t,[(0,*F),key(6,(.041,-.089,.93),(-4,1,3),(-5,-2,3),(-1,0,1)),
       key(16,(.091,-.101,.78),(-6,-7,8),(-4,-11,8),(-5,-3,5)),
       key(23,(.046,-.088,.769),(-3,-10,5),(-2,-15,3),(-4,-5,3)),
       key(30,(-.025,-.038,.622),(3,-15,-2),(3,-20,-3),(1,-8,-1)),
       key(39,(-.012,-.022,.599),(1,-19,-1),(2,-25,-3),(1,-10,-1)),
       key(47,(-.006,-.018,.591),(0,-23,0),(0,-30,-1),(0,-14,0)),
       key(54,(0,-.016,.595),(0,-22,0),(0,-28,0),(0,-14,0)),
       key(64,(0,-.01,.569),(0,-41,0),(0,-47,0),(0,-30,0)),
       key(71,(-.0022,-.0047,.5479),(0,-65,0),(0,-75,0),(0,-48,0))])
    pull=ramp(t,25,69)
    f.fix('spine',interp(f.r('spine'),rx(-39),pull))
    f.fix('chest',f.r('chest'))
    f.fix('neck',interp(f.r('neck'),rx(-70),ramp(t,67,74)))
    f.fix('head',interp(f.r('head'),rx(-75),ramp(t,68,75)))
    for k,s in sides.items():
        a=3 if s<0 else 18
        y,h,p,x=sample(t,[(a,0,0,0,.233),(a+5,-.165,.013,-14,.275),
           (a+10,-.521,.021,-56,.293),(a+15,-.665,.011 if s>0 else .002,-85,.272)])
        leg(f,k,y,h,p,x,t<=a or t>=a+15,pole=mix(v(.17*s,1,0),v(.2*s,.88,-.38),ramp(t,a,a+15)))
    f.fix('smockB',interp(f.r('smockB'),rx(-71),ramp(t,14,32)))
    f.fix('smockF',interp(f.r('smockF'),rx(-86),ramp(t,27,53)))
    h=[(0,*GF),hand(9,1.014,8,-3,4),hand(18,1.124,21,-5,7),
       hand(25,1.187,31,-2,13),hand(31,1.22,35,1,16,y=.865),
       hand(39,1.204,35,1,16,y=.86),hand(49,1.192,31,0,17,y=.842),
       hand(57,1.215,35,0,18,y=.843),hand(64,1.237,42,0,23,y=.826),
       hand(71,1.205,50,0,29,y=.77)]
    # Draw in the fused shaft under the cowl, without changing the bowl
    # or its socket. Retreat ends just as the pointed hem reaches the rim.
    a=sample(t,h)
    g=f.point('chest',a[:3]);u=f.r('chest')@rot(a[4],a[3])
    j=g+u@(.05*D)
    x,y,z=sample(t,[(29,-.072,2.1,.396),(36,-.05,1.963,.252),
       (44,-.023,1.792,base(I)),(51,-.015,1.691,base(I)),(58,0,1.529,base(I)),
       (66,0,1.192,base(I)),(72,0,1.045,base(I))])
    k=ramp(t,24,34)
    initial=j+rot(a[5],a[6])@((L-.05)*D)+rz(a[5])@(B-H-L*D)
    l=mag(mix(initial,v(x,y,z),k)-j-rot(a[5],0)@(B-H-L*D))/(L-.05)
    yoke(f,t,h,1,(mix(initial,v(x,y,z),k),1),shorten=l)
    return match(f,full,ramp(t,6,0))
