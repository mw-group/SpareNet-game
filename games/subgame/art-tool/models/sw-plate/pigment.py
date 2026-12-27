"""Wet washes, dry edges and marks in developed sheet coordinates. Scalar values in sRGB."""
from form import *
def clip(q):return np.clip(q,0,1)
def soft(q):
 q=clip(q);return q*q*(3-2*q)
def bell(x,w):return np.exp(-np.square(x/w))
def sample(a,x,y):
 i=np.floor(x).astype(int);j=np.floor(y).astype(int);u=x-i;v=y-j
 i=np.minimum(np.maximum(i,0),a.shape[1]-2);j=np.minimum(np.maximum(j,0),a.shape[0]-2)
 return mix(mix(a[j,i],a[j,i+1],u),mix(a[j+1,i],a[j+1,i+1],u),v)
class Brush:
 def __init__(b,tag,seed,concept,scale=2):
    b.key=tag
    b.rng=rng=np.random.default_rng(seed)
    _,_,w,h=charts[tag];b.w=w;b.h=h;b.scale=scale
    b.y,b.x=y,x=(np.mgrid[:scale*h,:scale*w]+.5)/scale
    b.u=x/w;b.v=y/h
    def noise(rx,ry,tilt=0):
        X=(x+y*tilt)/rx;Y=y/ry
        X-=X.min()
        return sample(rng.standard_normal((int(Y.max()+3),int(X.max()+3))),X,Y)
    b.grain=noise(.94,1.3)
    b.dry=noise(1.3,6,-.11)*.76+.43*b.grain
    b.fiber=noise(2.4,16,.29)
    b.wash=noise(9,27,-.07)
    b.rub=noise(6,4,.4)
    b.waver=noise(4,11,.22)+b.grain*.3
    b.drag=noise(13,1.4,-.15)*.75+b.grain*.32
    # Mix pigment samples from six broad, unmarked passages of the concept painting.
    b.paint=0
    for p,(left,top,W,H) in enumerate([(231,230,69,86),(253,57,45,61),(227,455,65,77),(235,577,74,69),(1165,233,35,72),(1250,570,50,59)]):
        X=x*.95+y*rng.uniform(-.4,.4)+b.wash*1.8
        Y=y*1.06-x*.31
        c=sample(concept,left+abs((X+seed*21)%(2*W)-W),top+abs((Y+seed*18)%(2*H)-H))
        b.paint+=.89*np.clip(c-np.mean(c),-27,27)*(.35 if p!=1 else .63)
    b.paint+=b.fiber*3.9+b.grain*2.7+b.dry*2.3+b.wash*6+b.rub*4
    # Directional scumbles. Broken facets within broad planes of wash.
    b.chalk=noise(4.2,19,.37)
    b.clot=noise(8.7,13,-.58)
    b.cross=noise(18,3.9,-.48)
    b.flake=soft(.20+(b.chalk+.36*b.rub+.27*b.grain)*2)
    b.paint=b.paint*.57+8*(b.flake-.4)+11*(soft(b.clot*3.9+.6)-.46)+6*(soft(.25+b.cross*4)-.5)
    b.paint+=3*b.grain+3*b.dry+2*b.fiber
    # Wide, flat brushes loaded lightly with opaque grey. The angle and
    # chisel edge vary at each lift, like the dry work on the original painting.
    sc=np.zeros_like(x)
    strokes=np.random.default_rng(seed+401)
    for _ in range(round(w*h/87)):
        X=strokes.uniform(-4,w+9)
        Y=strokes.uniform(-21,h+1)
        ln=strokes.uniform(7,29)
        radius=strokes.uniform(1.1,6.8)
        tilt=strokes.uniform(-.58,.47)
        if strokes.random()<.19:tilt*=3
        a=max(0,int((X+min(0,ln*tilt)-radius-5)*scale))
        c=max(0,int((Y-4)*scale))
        e=int((X+max(0,ln*tilt)+radius+5)*scale)
        f=max(0,int((Y+ln+6)*scale))
        ix=np.s_[c:f,a:e]
        v=y[ix]-Y;u=x[ix]-X-v*tilt
        t=v+u*strokes.uniform(-1,.92)+.7*b.dry[ix]
        edge=radius*(1-v/ln*strokes.uniform(-.3,.8))-abs(u)+.57*b.grain[ix]+.52*b.dry[ix]
        alpha=soft(np.minimum(edge+.3,np.minimum(t,ln-t)))*soft(1.13+.42*b.dry[ix]+.49*b.fiber[ix])
        sc[ix]=mix(sc[ix],strokes.uniform(-21,23),alpha*.92)
    b.paint=b.paint*.63+sc*1.14
    b.A=np.full_like(x,74.)+b.paint
 def glaze(b,mask,tone):
    b.A=mix(b.A,tone,clip(mask))
 def rim(b,d,width,strength=1):
    # d measures distance inward from a rubbed corner.
    cut=width-d+b.waver*1.64+b.grain*.82
    b.glaze(soft(.55+cut*.16)*strength*.59,174+b.paint)
    b.glaze(soft(.3+cut*.7)*soft(1.35+b.rub*.65+b.fiber*.38+b.grain*.39)*strength,237+b.paint*.63)
 def lap(b,place,edge=1,depth=1):
    d=b.y-place*b.h+b.grain*.33+b.dry*.49+b.waver*.6
    b.glaze(soft((d+1)/1.8)*soft(1.1-d/(19*depth)+b.dry*.23)*.82,15+b.paint*.26)
    b.glaze(soft(d+1.2)*soft(4.5*depth-d+.88*b.dry),14+.28*b.paint)
    b.glaze(soft(1.2-abs(d+.64)),19+b.paint*.32)
    b.glaze(soft(1.1-abs(d+2.65)*.68+b.grain*.45)*soft(.24+b.wash*.72+b.rub*.45+b.grain*.5)*edge,213+b.paint*.75)
    b.glaze(soft(1.18-abs(d+4)*.42)*.26,149+b.paint)
 def stroke(b,ax,ay,dx,dy,width,col,opacity=1,rough=.24):
    # a single tapered brushstroke, local bounds for small stitches
    r=width*2+3;ss=b.scale
    a=max(0,int((min(ax,ax+dx)-r)*ss));c=max(0,int((min(ay,ay+dy)-r)*ss))
    e=int((max(ax,ax+dx)+r)*ss)+1;f=int((max(ay,ay+dy)+r)*ss)+1
    if min(e,f)<0:return
    ii=np.s_[c:f,a:e]
    x=b.x[ii]-ax;y=b.y[ii]-ay
    l=clip((x*dx+y*dy)/(dx*dx+dy*dy+.0001))
    d=np.hypot(x-l*dx,y-l*dy)
    b.A[ii]=mix(b.A[ii],col+b.grain[ii]*4,opacity*soft(width*(1-.17*l)+.6-d+rough*b.grain[ii]))
 def incision(b,x1,x2,y):
    # isolated, broken gouges. No alphabet, glyphs or atlas tiles.
    rng=b.rng
    n=rng.integers(2,4)
    drift=rng.uniform(-.12,.09)
    for i in range(n):
        t=(i+rng.uniform(.1,.85))/n
        ax=mix(x1,x2,t);ay=y+(ax-x1)*drift+rng.uniform(-1.8,1.8)
        dx=rng.uniform(3.2,7.8);dy=rng.uniform(-6,4)
        if i%3==1:dx+=3.4;dy*=.33
        r=rng.uniform(.67,1.35)
        b.stroke(ax-.26,ay+1.57,dx,dy,r,173,.67,.49)
        b.stroke(ax,ay,dx,dy,r,29,.77,.32)
 def stitch(b,x,y,angle,len0=12,w=2.25):
    dx=len0*cos(angle);dy=len0*sin(angle);x-=dx/2;y-=dy/2
    for a,c in [(x,y),(x+dx,y+dy)]:
        b.stroke(a,c+.77,0,.2,w+1.58,142,.73)
        b.stroke(a,c,0,.3,w+1.24,10)
    b.stroke(x+.8,y+1.45,dx,dy,w+1.44,14,.76)
    b.stroke(x,y,dx,dy,w+.45,10)
    b.stroke(x+.5,y-.6,dx*.89,dy*.89,w*.62,36,.94)
    b.stroke(x+1,y-1.2,dx*.63,dy*.63,.51,87,.81)
 def cord(b,dist,length,width):
    r=dist/width
    u=length/(width*1.68)+.5*r+.09*r*r+b.grain*.012
    lobe=np.cos((u%1-.5)*pi)
    profile=1-r*r
    mask=soft((profile+.25*(lobe-.5))*.45*width+.3)
    b.glaze(soft(1.74-abs(r-.27))*.92,8+.15*b.paint)
    b.glaze(mask,9+clip(profile)*lobe*(28+15*bell(r+.4,.39))+3.6*b.dry+3*b.grain+
       16*bell(u%1-.3,.055)*bell(r+.34,.55)+14*bell(r+.82,.09)*lobe)
 def lower(b,place,inside,scale=1):
    # Dark thickness, pooled shadow with a broken edge and the paper tooth on the lip.
    d=(b.v-place)*b.h+.33*b.grain+.35*b.waver
    a=(inside-place)*b.h
    b.glaze(soft(d+1)*soft((a+12*scale-d+b.clot*3)/(10*scale))*.89,20+.32*b.paint)
    b.glaze(soft(d+.95)*soft(a+.4-d),16+b.paint*.23)
    b.glaze(soft(1.42-abs(d+.85)*1.15+b.dry*.4),29+b.paint*.55)
    b.glaze(soft(1.27-abs(d+1.9)*.92+b.grain*.43)*soft(.33+b.wash*.38+b.clot*.69+b.rub*.35),144+b.paint*.83)
    b.glaze(soft(1.4-abs(d+1.8)*1.2+b.grain*.57)*soft(-.33+b.rub*.75+b.wash*.5),192+b.paint*.58)
 def chips(b,c,span,strength=1):
    layer=soft(.4+.74*b.wash+.59*b.rub+.47*b.grain+.43*b.chalk)
    b.glaze(soft(1-(abs(c)+b.waver*1.2-span)*.79)*strength*layer,202+.9*b.paint)
    b.glaze(soft(.46-(abs(c)+b.dry*1.7-span*.46))*strength*layer,242+b.paint*.55)
 def plane(b,tones):
    return np.interp(b.u+.004*b.waver+.003*b.dry,*zip(*tones))
 def coat(b,B):
    from cutlead import parts
    u,v,w,h=b.u,b.v,b.w,b.h;x=b.x;y=b.y
    rng=b.rng
    b.A=80+b.paint
    # Seams are in developed coordinates to follow the physical steps on each pattern.
    courses=[(.035,.173,.185),(.185,.35,.363),(.363,.50,.512),(.575,.71,.724),(.724,.831,.844),(.844,.981,1.)]
    for row,(top,btm,inside) in enumerate(courses):
        cuts,step=parts[B][row]
        cut=np.array(cuts)/20
        slopes=rng.uniform(-.09,.09,len(cuts))
        def seam(i):return cut[i]*w+(y-(top+btm)*h*.5)*slopes[i]+b.waver*.49+b.grain*.24
        scope=(v>=top)&(v<=btm)
        for i in range(len(cuts)-1):
            lo=seam(i);hi=seam(i+1)
            take=scope&(x>=lo if i else True)&(x<hi if i<len(cuts)-2 else True)
            heart=B>0 and row==1 and i==1
            face=([85,68,80,94,77,84] if B==1 else [93,80,69,85,83,76])[row]
            face+=rng.uniform(-14,12)
            # Uneven light across the width of the beaten sheet.
            d=(x-lo)/(hi-lo).clip(5)
            q=(v-top)/(btm-top)
            patch=soft(.4+3*(d-.29+.35*q+.095*b.clot))
            shade=face+b.paint+8*patch-5
            shade+=soft(2.7*(q-.37)+.6*b.wash)*6
            shade-=soft((.3-q)*3.31+.27*b.chalk)*22
            shade-=soft((abs(u-.5)-.282)*9)*13
            if row<3:shade-=soft((abs(u-.5)-.225)*8)*23
            if heart:shade=179+.86*b.paint-18*soft((.17-q)*6+.29*b.dry)-11*d
            b.glaze(take,shade)
            if not heart:
                if row>0:
                    left=max(.09 if row<3 else .066,cut[i]+.032)
                    right=min(.85 if row<3 else .92,cut[i+1]-.052)
                    if right>left:
                        start=left+rng.uniform(.03,.76)*max(0,right-left-.13)
                        end=min(right,start+rng.uniform(.076,.137))
                        y0=h*mix(top,btm,rng.uniform(.39,.83))
                        b.incision(w*start,w*end,y0)
                elif B>0:b.incision(w*(.24 if i==0 else .62),w*(.356 if i==0 else .72),h*(.133 if i==0 else .15))
                else:b.incision(w*.31,w*.4,h*.128)
            if i:
                l=x-lo
                b.glaze(soft(1-abs(l-4)/12)*scope*.73,24+.52*b.paint)
                b.glaze(soft(1.35-abs(l+2.55)*.65)*soft(.39+b.fiber+.39*b.dry)*scope,148+b.paint)
                b.glaze(soft(2.13-abs(l)*.89+.31*b.grain)*scope,19+.25*b.paint)
                yy=top*h+11+rng.random()*8
                while yy<btm*h-5:
                    b.stitch(cut[i]*w+(yy-(top+btm)*h*.5)*slopes[i],yy,rng.uniform(-.47,.46),rng.uniform(9,14),1.76)
                    yy+=rng.uniform(17,26)
    # Shadow of the hood falling over the collar.
    b.glaze(soft((.044-v)*83),99+b.paint)
    b.glaze(soft((.126+.012*b.clot-v)*16)*soft((.247-abs(u-.5))*8),19+b.paint*.49)
    if B<0:
        b.glaze(soft((.205-v)*13)*soft((.116-abs(u-.48+.013*b.chalk))*12),21+.53*b.paint)
    b.glaze(soft((.12-v)*20)*soft((abs(u-.5)-.288)*17),144+b.paint)
    b.chips((v-.078)*h,4,soft((abs(u-.5)-.287)*14))
    for row,(top,btm,inside) in enumerate(courses):
        if row!=2:b.lower(btm,inside,1 if row<3 else .83)
    for sign in [-1,1]:
        for i,a in enumerate([.146,.218,.296,.339]):
            b.stitch((.5+sign*(.28+.36*(a-.16)))*w,a*h,sign*(.27+.18*sin(i*4)),12,2)
    if B<0:
        for s in [-1,1]:
            dx=x-w*.50-s*(y-122)*1.17+3*np.sin(y*.033+s)
            length=(y-122)*1.55+dx*.63*s
            A=b.A.copy();b.cord(dx/1.41,length,8.2)
            b.A=mix(A,b.A,soft((v-.074)*33)*soft((.539-v)*31))
    if B>0:
        b.glaze(soft((v-.601)*25)*soft(1.42-abs(u-.499)*143+.26*b.dry),23+b.paint*.5)
    b.glaze(soft((v-.471)*32)*soft((.631-v)*17),19+.38*b.paint)
    if B<0:
        b.chips((v-.46)*h+1.4*b.wash,2.6,soft((abs(u-.5)-.39)*26)*.68)
    for i in range(2):b.cord(y-(.523+.032*i)*h+1.68*np.sin(u*12+B+i*.55),x*(-1 if i else 1),7.55)
    b.glaze(soft((v-.581)*16)*soft((abs(u-.5)-.432)*25)*.68,26+.49*b.paint)
    b.chips(np.minimum(x,w-x)-(38 if B>0 else 53)-2*b.wash,3.2,soft((v-.6)*12)*soft(.35+.79*b.clot+.33*b.rub))
    for a in [.701,.82,.97]:
        b.chips((v-a)*h+b.dry,1.65,soft(.13+.75*b.clot)*soft((abs(u-.5)-.144)*3.5)*.61)
    # Catch the actual corners of the side flanges.
    for y0 in [.655,.772,.89,.935]:
        vy=(v-y0)*h+1.6*b.wash
        b.chips(np.minimum(x,w-x)-(39 if B>0 else 26)+b.fiber+vy*.34,3.6,soft(.96-abs(vy)*.135+.33*b.clot)*.89)
    # Wiped dark streaks just below the two upper laps
    if B<0:
        for x0,y0,dx,dy,r in [(.413,.716,2,22,2.2),(.421,.718,-1,12,1.4),(.459,.718,2,10,1.7),(.377,.72,-3,11,1.6),(.67,.847,1,14,1.1)]:
            b.stroke(w*x0,h*y0,dx,dy,r,24,.83,.64)
 def head(b,front):
    u,v,w,h=b.u,b.v,b.w,b.h
    q=u-.5;f=abs(q+b.waver*.004+b.grain*.001+.012*np.sin(v*5.7+1)*v)
    if front:
        # Planar folds either side of the heavy centre ridge. No ink round the cut holes.
        tone=np.interp(f,[0,.014,.057,.072,.127,.18,.232,.252,.303,.322,.38,.45,.5],[114,99,90,76,74,84,98,80,43,50,72,64,69])
    else:
        tone=np.interp(f,[0,.013,.04,.06,.097,.13,.16,.222,.26,.31,.36,.4,.5],[108,94,74,31,25,44,77,94,79,42,48,76,70])
        tone+=soft(.92-abs(f-.015)*38+.32*b.chalk)*9
    b.A=.93*tone+4+.92*b.paint
    edge=soft(.85-abs(f-.252)*14+.26*b.dry)
    b.glaze(edge*soft((v-.36)*4)*soft((.787-v)*53)*.72,108+b.paint)
    b.glaze(soft((.65-v)*6)*soft((v-.18)*8)*soft(1-abs(f-.292-.049*(.65-v))*39+.21*b.chalk)*.85,48+.64*b.paint)
    b.A-=soft((.35-v)*5+.33*b.chalk)*12
    b.A-=soft((v-.64)*4+.4*b.wash)*10
    b.A+=soft(-q*9)*soft((.3-v)*5)*25
    if not front:
        b.glaze(soft((v-.41)*6)*soft((.759-v)*31)*soft(1-abs(f-.092)*27+.22*b.fiber),20+.43*b.paint)
        b.glaze(soft((v-.39)*3)*soft((.77-v)*13)*soft(1-abs(f-.23)*17+.38*b.clot)*.41,116+b.paint)
    b.glaze(soft((.16-v)*9)*soft(.8+.31*b.wash+.34*b.rub),134+b.paint)
    b.rim((v-.023)*h,4+8*soft(-q*6+.1),.97)
    b.chips((f-.373)*w+v*22-7,2.9,soft((.31-v)*9)*.6)
    b.chips((f-.328)*w-2*b.clot,3.3,soft((.71-v)*9)*soft(.04+b.clot*.71)*.66)
    b.chips((f-.455)*w+1.3*b.wash,2.2,soft((.32-v)*17)*.54)
    b.chips((v-.76)*h,2.4,soft(1-abs(f-.234)*11)*.74)
    b.chips((v-.069)*h,2.7,.86)
    b.chips((f-.451)*w-2*b.clot,2.2,soft((.8-v)*25)*soft(.05+b.wash*.87+b.rub*.33)*.66)
    if not front:
        b.glaze(soft((v-.728)*12)*soft(1-abs(f-.108)*12),33+.53*b.paint)
        b.glaze(soft((v-.78)*18)*soft(1-abs(f-.019)*26),92+b.paint)
    b.glaze(soft((v-.79)*132),17+.31*b.paint)
    b.glaze(soft((v-.83)*37),12+.18*b.paint)
    b.chips((v-.769)*h,1.5,.42)
    b.chips((f-.399)*w+1.7*b.waver,2.2,soft((.42-v)*12)*soft(.28+b.clot*.85)*.58)
    if front:
        b.glaze(soft(1-abs(f-.033)*37+.25*b.fiber)*soft((v-.265)*3)*soft((.77-v)*26),99+b.paint)
    else:
        b.glaze(soft(1-abs(f-.05+.045*(v-.56))*36+.2*b.fiber)*soft((v-.13)*9)*soft((.77-v)*19)*.83,46+b.paint*.64)
        b.chips((v-.71+.32*(f-.086))*h,2.24,soft(1-abs(f-.21)*12)*.5)
 def shoulder(b):
    x,y,u,v,w,h=b.x,b.y,b.u,b.v,b.w,b.h
    b.A=b.plane([(0,28),(.128,27),(.16,48),(.22,74),(.3,79),(.343,91),(.41,103),(.425,114),(.5,112),(.565,109),(.586,92),(.71,81),(.776,69),(.82,49),(.89,32),(1,24)])+b.paint
    b.A-=soft((v-.46)*14)*15
    b.glaze(soft((.11-v)*20+.4*b.clot),53+.85*b.paint)
    b.glaze(soft((abs(u-.5)-.335)*20+.2*b.grain),21+.46*b.paint)
    b.glaze(soft((.46-v)*42)*soft((.107-abs(u-.489))*25+.32*b.waver),104+b.paint)
    b.chips((u-.435)*w+np.sin(v*9)*2,3.8,soft((.45-v)*43)*soft((v-.111)*34)*(.42+.48*soft((.3-v)*14)))
    b.chips((u-.566)*w+1.3*b.wash,3.8,soft((.44-v)*43)*soft((v-.123)*32)*(.37+.55*soft((.28-v)*24)))
    b.rim((abs(u-.5)-.052)*w,6,soft((.43-v)*39)*soft((v-.098)*32)*.12)
    b.glaze(soft((.464-v)*36)*soft((abs(u-.5)-.218)*14+.14*b.rub),41+.68*b.paint)
    b.glaze(soft((.11-v)*33)*soft((.125-abs(u-.5))*21+.38*b.waver),102+b.paint)
    b.chips((v-.114)*h-4*b.wash,2.63,soft((.13-abs(u-.5))*13))
    b.chips((u-.365)*w+v*9,1.98,soft((.4-v)*19)*soft(.12+b.clot)*.58)
    b.chips((u-.626)*w-v*9,1.98,soft((.4-v)*19)*soft(.12+b.clot)*.59)
    # The exposed high corner gets a stroke across the grain.
    b.chips((v-.219)*h+1.3*b.chalk+np.abs(u-.5)*29,3.9,soft((.127-abs(u-.5))*12))
    for t in [.25,.737]:
        b.incision(w*(t-.026),w*(t+.081),h*(.307 if t>.5 else .294))
        for i in range(2):b.stitch((t+(i-1)*.062)*w,(.162-.038*i)*h,-1.31+.15*i,6,1.5)
    for k,l in [(.451,.521),(.674,.742),(.949,1)]:b.lower(k,l,.44)
    for p in [.602,.849]:
        b.chips((u-.428)*w,2.48,soft(1-abs(v-p)*12))
        b.chips((u-.588)*w,2.1,soft(1-abs(v-p)*13))
 def metal(b,arm):
    x,y,u,v,w,h=b.x,b.y,b.u,b.v,b.w,b.h
    b.A=b.plane([(0,42),(.115,55),(.19,76),(.265,89),(.31,77),(.369,69),(.391,81),(.449,89),(.467,95),(.56,88),(.599,69),(.73,81),(.833,57),(.89,43),(1,41)])+b.paint
    if arm:
        b.glaze(soft((.18-v)*23),22+b.paint*.44)
        b.glaze(soft((.36-v)*31)*soft((v-.17)*22)*.65,77+b.paint)
        b.chips((v-.221)*h-3*b.clot,2.02,soft(1-abs(u-.422)*7)*.6)
        b.lower(.349,.39,.57)
        start=.39;end=.816
        b.lower(end,.86,.53)
        b.glaze(soft((v-.854)*89),22+b.paint*.42)
        t=(u-.5)*2*pi
        fold=((v-.86)*24+.28*np.cos(t+.5))%1
        b.glaze(soft((v-.865)*105),144+13*np.cos(t)-13*np.cos(2*t)+.74*b.paint-61*bell(fold,.16))
    else:
        start=.575;end=.964
        b.glaze(soft((.404-v)*40),21+b.paint*.37)
        b.glaze(soft((v-.379)*34)*soft((.531-v)*25),57+b.paint*.7)
        d=(v-.503)*h+1.6*b.wash+1.5*b.dry
        # Abraded around both sides of the knee, fading into the dark hollow at the back.
        wear=soft((11.5-abs(d))*.123+.26*b.dry)*soft(1.1-1.19*bell(u-.747,.126))
        b.glaze(wear,166+b.paint)
        b.chips((v-.498)*h+2*b.clot,3.3,wear)
        b.lower(.55,.574,.86);b.lower(.964,1,.5)
    for cx in ([.39,.855] if arm else [.635]):
        dx=x-w*cx-1.8*np.sin(v*9)-b.waver*.47
        mask=soft((v-start-.005)*54)*soft((end-v)*59)
        b.glaze(mask*soft(1.15-abs(dx-2)*.13)*.7,21+b.paint*.5)
        b.glaze(mask*soft(1.73-abs(dx)),18+.24*b.paint)
        for a in np.arange(start+.08,end-.023,.139 if arm else .119):
            b.stitch(cx*w+1.8*sin(a*9),a*h,b.rng.uniform(-.49,.42),9,1.89)
    edge=soft((v-start)*23)*soft((end-v)*52)
    b.chips(x-w*.516+1.3*b.wash,2.7,edge*soft(.03+b.rub*.69+b.clot*.86)*.51)
    b.chips(x-w*.464+1.1*b.clot,2.25,edge*soft(.01+b.chalk*.82+b.wash*.64)*.48)
    if not arm:
        b.glaze(soft((v-.465)*61)*soft((.546-v)*68)*bell(u-.75,.119)*.85,97+b.paint)
        b.chips((v-.517)*h+2*b.chalk,2.6,soft((abs(u-.74)-.052)*14)*.78)
    # Small groups of dry swipes on the turning edge. Leave the broad
    # planes in reserve so the rim doesn't reflect like a tube.
    for k,f in enumerate(([.12,.35,.81] if arm else [.084,.26,.76,.92])):
        line=mix(start,end,f)
        d=(v-line)*h+1.25*b.wash
        touch=soft(1-abs(d)*.114+.21*b.dry)
        b.chips((u-.556)*w+2*b.clot+d*.28,3.68,touch*.98)
        b.chips((u-.446)*w+1.6*b.chalk-d*.16,2.55,touch*.71)
    b.chips(y-(start+.059)*h+b.wash*2,2.1,soft(1-abs(u-.43)*6+.72*b.wash)*.45)
 def shoe(b):
    x,y,u,v,w,h=b.x,b.y,b.u,b.v,b.w,b.h
    t=(u-.25)*pi*2
    b.A=45+b.paint*.84+7*np.cos(t)
    b.glaze(soft((v-.32)*14)*soft((.55-v)*12),56+.78*b.paint+5*np.cos(t)-8*np.sin(47*v-2*np.sin(t)))
    edge=.495+.027*np.cos(2*t)+.007*b.waver
    toe=soft((v-edge)*75)*soft((np.cos(t)-.06)*7)
    b.glaze(toe,94+b.paint+9*np.cos(3*t)-19*soft((v-.61)*16))
    b.glaze(soft(1.2-abs(v-edge)*73)*soft((np.cos(t)-.07)*7),24+b.paint*.36)
    b.chips(y-h*(edge+.056),2.43,toe*.5)
    b.glaze(soft((v-.736)*71),18+b.paint*.34+14*bell(v-.807,.036))
 def eye(b):
    b.A=7+.064*b.paint
def paint(concept,original):
 atlas=np.zeros((768,768))
 for i,(tag,(x,y,w,h)) in enumerate(charts.items()):
    b=Brush(tag,i+163,concept)
    if tag in ['chest','back']:b.coat(1 if tag=='chest' else -1)
    elif tag in ['veil','fold']:b.head(tag=='veil')
    elif tag=='crown':b.A=165-38*b.u+b.paint*1.1+24*b.rub
    elif tag.startswith('eye'):b.eye()
    elif tag.startswith('yoke'):b.shoulder()
    elif tag.startswith('bracer'):b.metal(True)
    elif tag.startswith('post'):b.metal(False)
    elif tag.startswith('shoe'):b.shoe()
    elif tag.startswith(('hand','palm')):
        idx=0 if tag[-1]=='R' else 442
        lo,hi=(240,432) if tag.startswith('hand') else (432,442)
        ref=hero.mesh(2);uv=ref['TEXCOORD_0'][ref['f'][idx+lo:idx+hi]].astype(float)*len(original)
        U,V=uv.min((0,1));dx,dy=np.ptp(uv,axis=(0,1))
        b.A=sample(original,U+b.u*dx-.5,V+b.v*dy-.5)*1.06
    else:b.A=21+b.paint*.34
    area=b.A.reshape(h,2,w,2).mean((1,3))
    atlas[y-5:y+h+5,x-5:x+w+5]=np.pad(area,5,mode='edge')
 atlas=np.clip(atlas,7,248);q=clip((atlas-6)/122)
 return np.uint8(np.stack([atlas+6*q,atlas+.25*q,atlas-4*q],2))
if __name__=='__main__':
 from PIL import Image
 import io
 a=np.asarray(Image.open('concept.png').convert('L')).astype(float)
 b=np.asarray(Image.open(io.BytesIO(hero.raw(hero.g['images'][0]['bufferView']))).convert('L')).astype(float)
 Image.fromarray(paint(a,b)).save('tmp/ink.jpg',quality=96,subsampling=0)
