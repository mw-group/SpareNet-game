"""Colour bake. Coordinates in atlas pixels measured from upper left."""
import numpy as np
from math import pi
tiles=dict(
    pipe=(0,0,1024,200), teal=(0,200,384,256), vent=(384,200,192,256),
    steel=(576,200,224,256), gold=(800,200,128,256), wheel=(928,200,96,256),
    scroll=(0,456,224,224), flange=(224,456,176,176), cord=(224,632,176,48),
    reel=(400,456,224,224), instruments=(624,456,272,224),
    gauge=(896,456,128,128), breaker=(896,584,128,96),
    door=(0,680,232,344), panel=(232,680,200,232),
    ochre=(432,680,264,232), duct=(696,680,328,232),
    warning=(232,912,360,54), bed=(232,966,360,58),
    band=(592,912,208,60), oak=(592,972,208,52),
    lip=(800,912,224,60), wire=(800,972,224,52))
pad=5
def uv(t,u,v):
    x,y,w,h=tiles[t]
    return ((x+pad+(w-2*pad)*u)/1024,1-(y+pad+(h-2*pad)*v)/1024)

def sat(v):return np.clip(v,0,1)
def nd(v):return np.asarray(v)[...,None]
def mix(a,b,f):return a+nd(sat(f))*(np.asarray(b)-a)
def col(v):return np.asarray(v,float)
def gauss(d,s):return np.exp(-0.5*(d/s)**2)
def curve(f,stops):return np.interp(f,*zip(*stops))
def band(d,r):return sat(r+.5-abs(d))
def noise(w,h,s,sy=None):
    sy=sy or s
    R=rng.standard_normal((int(h/sy)+3,int(w/s)+3))
    x,y=np.meshgrid(np.arange(w)/s,np.arange(h)/sy)
    i,j=x.astype(int),y.astype(int)
    u,v=x-i,y-j
    u=u*u*(3-2*u)
    v=v*v*(3-2*v)
    return (1-v)*((1-u)*R[j,i]+u*R[j,i+1])+v*((1-u)*R[j+1,i]+u*R[j+1,i+1])

def start(t,base,wear=0.0,edge=0):
    global X,Y,U,V,W,H,im,grain,grit,fine,patina,chips,streak,fog,ed,texture
    a,b,w,h=tiles[t]
    W,H=w-2*pad,h-2*pad
    Y,X=np.mgrid[:H,:W]+.5
    V=Y/H
    U=X/W
    ed=np.minimum.reduce([X,Y,W-X,H-Y])
    grain=rng.standard_normal((H,W))
    fine=noise(W,H,2)
    grit=noise(W,H,5)
    fog=noise(W,H,30)
    streak=noise(W,H,2,40)*.7+noise(W,H,9,75)*.7
    patina=.6*fog+.58*noise(W,H,13)+.4*grit+.26*fine+.15*grain
    chips=.70*patina+.57*grit+.44*fine+.25*grain+.16*streak
    texture=patina*7+streak*3+grain*5+fine*3+grit*2
    im=col(base)+nd(texture)
    if wear: weather(wear,edge)
def add(v):
    global im
    im=im+nd(v)
def mul(v):
    global im
    im=im*nd(v)
def put(b,f):
    global im
    im=mix(im,b,f)
def weather(wear=.75,edge=0):
    global im
    a=chips+wear+edge
    rust=mix(col([48,29,22]),[167,91,43],.5+grit*.23+fog*.13+grain*.13)
    put([98,60,43],sat((a-1.55)*.75)*.52)
    put(col([140,107,81])+nd(grain*13),sat((a-2.42)*6))
    put(rust+nd(grain*8),sat((a-2.68)*7))
    put(col([56,43,35])+nd(grain*9),sat((a-3.44)*3))
    # Thin grazes and exposed primer
    for i in range(int(W*H*wear/920)):
        x=rng.uniform(0,W);y=rng.uniform(0,H);l=rng.uniform(3,25)
        a=rng.normal()*1.6
        dx=X-x;dy=Y-y
        d=dx*np.cos(a)+dy*np.sin(a)
        q=dy*np.cos(a)-dx*np.sin(a)
        z=sat(1-(d/l)**2)*sat(.66+fine*.36)*sat(abs(q)*-1+.88)
        put((196,170,127) if i%3 else (30,22,16),z*.8)

def end(t):
    x,y,w,h=tiles[t]
    out[y:y+h,x:x+w]=np.pad(im,((pad,pad),(pad,pad),(0,0)),'edge')
def rect(x,y,w,h,r=0):
    dx=abs(X-x)-w/2+r;dy=abs(Y-y)-h/2+r
    return np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(np.maximum(dx,dy),0)-r
def relief(d,k=1,s=1):
    v,u=np.gradient(d)
    add(k*(v+.35*u)*54*gauss(d,s))
def seam(d,k=1):
    add(k*(-16*gauss(d,5)-57*gauss(d,1)+32*gauss(d-2,.72)+14*gauss(d+1.7,.65)))
def rim(d,w=1.0):
    add(20*gauss(d,w)-23*gauss(d-1.7*w,w*1.2))
def bolts(x,y,r,hex=True):
    dx=X-x;dy=Y-y
    d=np.hypot(dx,dy)
    a=np.arctan2(dy,dx)
    put([31,18,13],gauss(d,1.8*r)*.6)
    put([13,10,9],sat(1.32*r+1-np.hypot(dx-.17*r,dy-.45*r))*.95)
    put(col([113,91,66])+nd(-np.sin(a)*42+grain*14),sat(1.32*r+.5-d))
    put([20,17,15],sat(1.11*r+.5-d))
    f=d*np.cos((a+.32)%(pi/3)-pi/6) if hex else d
    put(col([119,106,90])+nd(-np.sin(a)*62+grain*8),sat(r+.35-f))
    put(col([90,78,65])+nd(grain*10+fine*7+grit*12),sat(r*.73+.5-f))
    if not hex:put([22,20,20],band(dx+.4*dy,.68)*sat(.68*r-d))
def corners(x,y,w,h,r=3):
    for i in [-1,1]:
        for j in [-1,1]:bolts(x+w*i*.5,y+h*j*.5,r)
def grille(x,y,w,h,n):
    d=rect(x,y,w,h,4)
    seam(d-2);relief(d-3,-.65)
    p=h/n
    t=(Y-y+h/2)%p
    v=curve(t/p,[(0,-9),(.33,-5),(.66,1),(.75,24),(.84,35),(.9,82),(1,32)])
    b=col([23,22,20])+nd(v+grain*3+patina*3)
    put(b*nd(.55+.45*sat(-d/8)),.5-d)
def dial(x,y,r,theta,full=True):
    dx=X-x;dy=Y-y;d=np.hypot(dx,dy)/r
    a=np.arctan2(dx,-dy)
    put([14,12,10],sat(1.18-d)*2.8)
    put([12,11,10],sat((1.02-d)*r))
    c=curve(d,[(0,0),(.75,0),(.82,-55),(.86,-44),(.88,-13),(.91,53),(.95,-8),(.97,-48),(1,-64)])
    put(col([100,85,66])+nd(c+np.cos(a)*50+grain*7),sat((1-d)*r))
    put(col([210,194,156])+nd(4*grain+4*grit-46*gauss(d-.80,.13)+dy*.28),sat((.81-d)*r))
    put([54,42,29],band((d-.61)*r,.55)*(abs(a)<2.37))
    put([153,50,29],sat((.7-d)*r)*sat((d-.57)*r)*(a>1.43)*(a<2.39))
    step=pi/40
    for s,l,t in [(step,.62,.45),(step*5,.52,.96)]:
        put([47,39,31],band(((a+s/2)%s-s/2)*r*d,t)*sat((.72-d)*r)*sat((d-l)*r)*(abs(a)<2.39))
    for i in [-1,1]:
        put([63,53,46],sat(r*(.035-np.hypot(dx/r-i*.32,dy/r-.43))))
    da=dx*np.cos(theta)+dy*np.sin(theta)
    db=dx*np.sin(theta)-dy*np.cos(theta)
    put([88,70,50],band(da-1,r*.021)*sat(db+r*.23)*sat(r*.67-db)*.65)
    put([40,30,26],band(da,r*.024-.019*db)*sat(db+r*.23)*sat(r*.70-db))
    put([47,38,33],sat((.116-d)*r))
    put([152,127,85],sat((.067-d)*r))
    put([196,225,223],.23*sat((.79-d)*r)*sat((-dy-dx*.26)/r*5-.85))

def paint():
    global out,rng,im
    out=np.zeros((1024,1024,3))
    rng=np.random.default_rng(141714)
    for t,b,g,w in [('pipe',[141,56,39],1,.78),('teal',[50,97,99],1,.73),('steel',[95,96,91],1.5,.43),('gold',[197,130,49],1.3,.66),('wheel',[176,43,28],1.0,.48)]:
        start(t,b)
        a=V
        if t=='pipe':
            add(2*noise(W,H,90,3))
        # zonal skylight, grazing light and bounced light from the floor
        weather(w,.14*gauss(U-.02,.11)+.22*gauss(U-.98,.09))
        mul(curve(a,[(0,1.15),(.15,1.06),(.28,.98),(.51,.81),(.8,.425),(.9,.43),(1,.36)]))
        add(g*(32*gauss(a-.246,.065)+19*gauss(a-.23,.025)+7*gauss(a-.87,.046)))
        if t=='pipe':
            put(col([49,46,43])+nd(.86*texture+streak*2+6*fog),.965*sat((V-.499)*8))
            add(-11*gauss(V-.97,.09))
            add(-17*gauss(np.minimum(U,1-U),.018))
        if t=='teal':
            add(4*noise(W,H,1.8,1.5)-4*gauss(V-.24,.036))
        end(t)
    start('vent',[53,99,99]);weather(.67,gauss(ed,4))
    mul(.98-.49*V)
    for y in [60,186]:
        grille(W/2,y,W-23,98,8)
        corners(W/2,y,W-10,108,2.6)
    seam(Y-H/2,.86)
    end('vent')
    for t in ['flange','scroll']:
        start(t,[106,89,74] if t=='flange' else [54,100,100])
        dx=X-W/2;dy=Y-H/2
        r=W/2;d=np.hypot(dx,dy);u=d/r;a=np.arctan2(dy,dx)
        weather(.66,gauss(u-.92,.12)*.55)
        if t=='scroll':
            mul(.88-.25*dy/r)
            m=abs(np.sin(5*a))*d/5
            mask=sat((.76-u)*r)*sat((u-.18)*r)
            add(mask*(-24-20*gauss(m-6,4)+51*sat(5-m)+35*gauss(m-4,1)*np.cos(a*10)))
            seam(d-r*.76);rim(d-r*.72);seam(d-r*.29);rim(d-r*.25)
            add(-28*gauss(u-.33,.1))
        else:
            put([21,17,15],sat((.72-u)*r))
            seam(d-r*.69);rim(d-r*.73)
        seam(d-r*.977);rim(d-r*.95)
        for i in range(12 if t=='flange' else 16):
            f=2*pi*i/(12 if t=='flange' else 16)
            bolts(r+.853*r*cos(f),r+.853*r*sin(f),.061*r)
        end(t)
    start('reel',[163,118,73])
    # The timber disc is mirrored about two saw cuts
    n=noise(W,H,1.1,36)*6+noise(W,H,3,72)*12
    p=X+2*noise(W,H,22,130)+.6*grit
    add(n+4*np.cos(p*2.5)+noise(W,H,41,150)*9)
    d=np.hypot(X,Y)
    for x in [0,54,105,152,197]:
        seam(X-x-.17*grit,.8)
    for x,y in [(33,69),(134,48),(71,162)]:
        r=np.hypot(X-x,(Y-y)*.37)+fine*.4
        add(-52*gauss(r,3)+np.cos(r*3)*11*gauss(r,9))
    mul((.59+.41*sat(d/110))*(1-.21*gauss(d-210,16)))
    for r in [203,208]:seam(d-r,.58)
    put(col([75,65,55])+nd(texture),sat(63-d))
    seam(d-63);rim(d-59);seam(d-40)
    for a in [.39,1.18]:bolts(49*cos(a),49*sin(a),6)
    for a in [.39,1.18,.7854]:bolts(153*cos(a),153*sin(a),7)
    for a in [.16,.52,.86,1.25,1.45]:bolts(193*cos(a),193*sin(a),2.7,False)
    end('reel')
    start('gauge',[33,31,30]);dial(W/2,H/2,58,.57);end('gauge')
    start('instruments',[67,76,71]);weather(.28,.7*gauss(ed,7))
    add(-28*gauss(ed,5));seam(ed-2)
    corners(W/2,H/2,W-17,H-17,3)
    for i in range(2):
        x=71+i*120
        dial(x,60,49,[-1.01,.3][i])
        d=rect(x,129,106,27,3)
        seam(d);put(col([31,31,29])+nd(texture*.43),.5-d)
        for k in range(4):
            led(x+24*k-36,129,8,(i+k)%4)
    for k in range(7):
        x=k*33+32
        d=rect(x,175,23,41,3)
        seam(d); put(col([33,32,29])+nd(texture*.47),.5-d)
        dy=6 if k in (2,5,6) else -6
        d=rect(x,175+dy,16,22,2)
        put(col([163,55,28] if k==2 else [121,113,95])+nd(grain*5-(Y-175-dy)*4),.5-d)
        relief(d,-.7)
    end('instruments')
    start('breaker',[48,47,40],.37);seam(ed-3)
    corners(59,43,100,67,3)
    for k in range(3):
        led(34+k*25,17,7,k)
    d=rect(59,51,65,36,4)
    seam(d);put([15,14,13],.5-d)
    d=rect(59,44,54,19,3)
    put(col([147,52,34])+nd(6*grain+3*(44-Y)),.5-d);relief(d,-1.2)
    end('breaker')
    start('door',[101,124,113]);weather(.38,gauss(ed-4,5))
    mul(1.05-.35*V);seam(ed-4);rim(ed-8)
    corners(W/2,H/2,W-30,H-32,2.5)
    grille(111,269,143,62,6)
    for y in [66,251]:
        d=rect(12,y,15,37,3)
        put(col([65,68,61])+nd(texture+np.sin(X*.8)*17),.5-d)
        seam(d,.52)
    d=rect(193,170,22,63,5)
    seam(d);put([31,31,29],.5-d)
    d=rect(193,160,12,38,4)
    put(col([148,132,109])+nd(20*np.sin(X*.45)+grain*8),.5-d);relief(d,-1)
    lid=rect(106,84,143,94,4)
    seam(lid);add(-10*sat(-lid))
    x,y=106,83
    dial(x-31,y,32,-.41)
    for i in range(3):led(x+31,y-21+i*21,8,i)
    corners(x,y,128,78,2.2)
    # chipped empty enamel tag
    d=rect(104,151,80,18,1)
    put(col([194,179,144])+nd(texture),sat(.5-d-patina*1.2)*.88)
    bolts(70,151,2,False);bolts(138,151,2,False)
    mul(1-.22*gauss(H-Y,35))
    end('door')
    for t,b in [('panel',[76,99,96]),('ochre',[189,123,37]),('duct',[128,130,124])]:
        start(t,b)
        if t=='duct':
            add(noise(W,H,2,2)*6+noise(W,H,23,2)*2)
            for k in [1,-1]:
                v=(V-.5+k*(U-.5))*H
                add((14*np.sign(v)*gauss(v,33)+14*np.sign(v)*gauss(v,2)))
        weather(.64 if t=='ochre' else .29,1.3*gauss(ed-4,6))
        mul(1.1-.22*V-.23*gauss(ed,9))
        if t!='duct':
            # Rust, rain streaks and dust wash down the plate from the upper corners.
            rain=gauss(Y,65)*(sat(streak-1.2)*.60+sat(1.1*patina-1.0)*.5)
            put(col([83,48,29])+nd(grain*7),rain*.82)
            add(-24*gauss(Y-H,23)-17*gauss(ed-6,5))
            weather(.25,.92*gauss(ed,9)+.68*gauss(Y-H,17))
        seam(ed-3,.72);rim(ed-6,.85)
        corners(W/2,H/2,W-25,H-24,3.9 if t!='duct' else 2.7)
        end(t)
    for t in ['warning','bed','band','lip','oak','wire','cord']:
        start(t,dict(warning=[211,142,40],bed=[74,68,65],band=[76,93,90],lip=[95,85,74],
                     oak=[152,105,61],wire=[38,36,32],cord=[139,82,45])[t])
        if t=='warning':
            put(col([33,33,32])+nd(texture),sat(18-abs(((X+Y*.9+3)%70)-35)))
        if t=='oak':
            add(noise(W,H,42,1)*10)
            for x in [104]:seam(X-x-grit*.25,.67)
        if t=='wire':
            f=Y%14
            add(curve(f,[(0,-28),(1,-21),(4,25),(5,36),(7,8),(11,-7),(14,-24)])-texture*.57)
        elif t=='cord':
            mul(.6+.6*gauss(V-.4,.25));add(47*gauss(V-.29,.085))
        else:
            d=np.minimum(Y,H-Y)
            weather(.8,gauss(d,3))
            mul(1.08-.40*V)
            add(-28*gauss(d,3));rim(Y-3,.86);rim(Y-H+4,.74)
            if t=='lip':
                seam(Y-H/2,1.1);rim(Y-H/2+3)
            if t in ['band','bed']:
                for x in np.arange(W/8,W,W/4):bolts(x,H/2,5.3)
        end(t)
    return out

from math import sin,cos
def led(x,y,r,k):
    d=np.hypot(X-x,Y-y)
    put([20,19,17],sat(r+1-d))
    add(92*gauss(d-r+1,.9))
    c=[[176,45,22],[209,128,32],[41,117,89],[67,61,51]][k]
    put(col(c)+nd((y-Y)*6+grain*5),sat(r-1.6-d))
    add(111*gauss(np.hypot(X-x+1,Y-y+2),1.38))
