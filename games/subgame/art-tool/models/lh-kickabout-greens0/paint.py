"""Paint in object space and in tailored panel coordinates. RGB in display values."""
import bpy,numpy as np
from numpy import sin,cos,exp,pi,abs,maximum as mx,minimum as mn,clip,sqrt
def read_picture(filename):
    global src
    im=bpy.data.images.load(str(filename))
    data=np.empty(len(im.pixels),np.float32)
    im.pixels.foreach_get(data)
    src=data.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255.
def sample(u,v):
    u=clip(u,0,src.shape[1]-1.1);v=clip(v,0,src.shape[0]-1.1)
    i=u.astype(int);j=v.astype(int)
    return blend(blend(src[j,i],src[j,i+1],u-i),blend(src[j+1,i],src[j+1,i+1],u-i),v-j)
def sat(t):return clip(t,0,1)
def smooth(a,b,t):
    q=sat((t-a)/(b-a))
    return q*q*(3-2*q)
def blend(a,b,f):
    t=sat(f)[...,None]
    return a*(1-t)+np.array(b)*t
def g(x,w):return exp(-((x/w)**2).clip(0,99))
def band(x,l,r,f):return smooth(l-f,l+f,x)*smooth(r+f,r-f,x)
def dist(x,y,a,b,c,d):
    u,v=c-a,d-b
    t=sat(((x-a)*u+(y-b)*v)/(u*u+v*v))
    return np.hypot(x-a-t*u,y-b-t*v)
def box(x,y,w,h,r):
    a,b=abs(x)-w+r,abs(y)-h+r
    return np.hypot(mx(a,0),mx(b,0))+mn(mx(a,b),0)-r
def tint(color,delta):
    return color+delta[...,None]
def rgb(base,delta):
    return delta[...,None]+np.array(base)
def grain(x,y,z,scale=1):
    a,b,c=x*scale,y*scale,z*scale
    return (.7*sin(.97*a+2.12*b+1.31*c)*sin(1.84*c-1.22*a-.27*b)+.3*sin(2.73*a+1.32*b+2.25*c)
            +.27*sin(.6*a+.76*b-.59*c)*cos(.3*c-.18*b)+.19*cos(.16*a+.05*b-.17*c))
def paint(key,P,N,ST,ao):
    x,y,z=P; nx,ny,nz=N;s,t=ST
    X=abs(x)
    fill=nx*.13-ny*.28+nz*.58
    light=.86+.345*fill+.095*mx(fill,0)**2+.065*nz
    occ=1.-.72*ao
    tex=grain(x,y,z)
    cotton=2.6*tex+1.9*sin(1.28*(x+y)+1.4*z)*cos(1.26*(x+y)-1.38*z)
    base=(light*occ)[:,None]
    def lit(col,contrast=1):
        return col*(base+(1-base)*(1-contrast))+np.array([8,1,5])*((1-base)*1.2)

    if key=='face':
        # fitted front projection, feathered into the sculpt at the jaw and temples
        u=x/1.96
        v=285-(z-1206)/1.96
        # keep the silhouette and fringe of the source drawing out of the paint
        bound=np.interp(v,[100,115,130,143,157,168,179,200,220,240,253,268,277,285],[0,13,30,49,61,67,71,72,72,68,60,44,27,6])
        # wider negative side to include her arched brow
        bound=np.where(u<0,np.interp(v,[105,133,146,154,166,182,219,245,262,275,285],[0,0,15,31,57,70,71,65,50,28,6]),bound)
        col=sample(314+clip(u,-bound,bound),clip(v,132,281))
        flesh=rgb((188,87,50),7*tex*.21+7*(-ny)+5*nz-10*smooth(1310,1210,z))
        blush=g(z-1323,36)*g(X-114,36)
        flesh+=blush[:,None]*[22,-11,-9]
        mask=smooth(-4,5,bound-abs(u))*smooth(282,256,v)*smooth(132,149,v)
        mask*=1-smooth(239,264,v)*smooth(33,57,abs(u))
        mask*=1-smooth(211,231,v)*smooth(62,71,abs(u))
        mask*=1-smooth(171,141,v)*smooth(95,52,col[:,0])*smooth(165,146,v)
        flesh+=(-29*g(z-1210,33)-14*g(X-136,16)+8*g(z-1260,30))[:,None]*[1,.58,.42]
        face=blend(flesh,col,mask)
        # keep both brows clear of the swept fringe
        opposite=sample(314-u,clip(v-3+sin(u*.1)*1.8,147,173))
        brow=smooth(174,167,v)*smooth(0,-9,u)
        face=blend(face,flesh,brow)
        face=blend(face,opposite,brow*band(-u,13,62,4)*smooth(141,151,v)*smooth(65,57,-u))
        face=blend(face,flesh,.75*smooth(63,70,abs(u))*g(v-202,23))
        flash=g(x+91,5.5)*g(z-1393,5.6)+g(x-78,5.6)*g(z-1396,5.8)
        face=blend(face,[255,249,221],flash*1.03)
        # natural cheek and chin bounce; keep whites and painted highlights clear
        face*= (1.01-.13*smooth(108,161,X)-.085*smooth(1260,1200,z)+.03*nx-.14*ao)[:,None]
        face+=g(z-1351,21)[:,None]*g(x,15)[:,None]*[6,4,4]
        fringe=(.40*g(t-8,.55)+.22*g(t-8,.18))
        face=blend(face,[55,19,18],fringe)
        side=smooth(6.74,6.97,abs(s)+.31*g(z-1375,38)+.2*g(z-1260,55))
        return blend(face,[57,24,22],side*.92)
    if key=='throat':
        neck=lit(rgb((172,71,42),tex*1.1+7*t),.82)
        return blend(neck,[42,15,17],smooth(2.13,3.20,abs(s))*smooth(.27,.77,t))
    if key.startswith('ear'):
        q=sin((s-1)*pi*.2)
        skin=rgb((202,84,46),tex+10*q+25*g(t-1.14,.39)-16*g(t,.6))
        skin=blend(skin,[99,30,19],smooth(1.35,2.18,t)*(.87-.35*smooth(2.15,3,t)))
        shell=sample(398+(X-179)/2.15,212-(z-1352)/2.06)
        skin=blend(skin,shell,smooth(.9,1.64,t)*.91)
        return blend(lit(skin,.48),[57,24,22],smooth(.89,.1,t)*.86)
    if key in ('bob','bang'):
        if key=='bob':
            # Dark wavy joins, with different rhythms for the shaft and turned ends
            f=(s/18)
            q=mn(f,1-f)
            length=clip((z-1187)/330,0,1)
            a=2*pi*(s/2.63+.145*sin(5.7*length+1.3*sin(s*.69))+.09*cos(length*10+s*.46))
            phase=a+.5*sin(1.6*a+length*4)+sin(12*length+s*.55)*.33
            curve=1.17*g(length-.31+.087*cos(a),.166)+.58*g(length-.76+.08*cos(a),.16)
            curl=cos(a)*.55+.45*cos(.6*a+length*7)
            bottom=3+9*smooth(1170,1277,z)
            front=smooth(.09,.0,q)
        else:
            # arc from the part to the outer temple
            a=2*pi*(.66*t+.083*s+.215*cos(.7*s+t))
            phase=a+.38*sin(a*1.27)
            curve=.66+.75*g(t-1.26,.49)
            curl=cos(a)*.38+cos(s*.9+t)*.61
            bottom=10
            front=0
        groove=(.5-.5*cos(a))**6
        litstrands=sin(phase*5+.27*sin(phase*7))+.56*cos(phase*8+.4)+.33*cos(phase*13)
        h=(curve*(.86+.47*curl)+.13*litstrands*curve)*.89
        col=rgb((45,18,20),bottom+tex*1.6+4.4*litstrands+4*curl)
        col+=h[:,None]*[51,27,19]
        col=blend(col,[29,12,18],.45*groove+.32*g(t,.28))
        if key=='bob':
            col=blend(col,[47,19,23],.38*front)
            col=blend(col,[128,57,38],smooth(.8,0,t)*g(z-1221,18)*.4)
        if key=='bang':
            col=blend(col,[41,16,18],.42*(g(s-2-.6*t,.55)+g(s+3-.8*t,.57)))
        return lit(col,.87)
    if key in ('straw','under','crown'):
        angle=np.arctan2(x+7,-y-7)
        if key=='straw':
            # band, woven triangles, bevelled edge
            q=np.interp(t,np.arange(8),[0,15,84,153,190,228,288,352])
            r=345-q
        elif key=='under':
            q=np.interp(t,np.arange(4),[0,70,149,163])
            r=q+181
        else:r=np.hypot(x+23,y+7);q=r
        weave=2.7*sin(angle*144+.9*sin(r*.66))*sin(r*1.47)+2.3*tex+2.6*sin(angle*35+q*.45)
        ring=cos(r*.55+.4*sin(angle*5)+.22*sin(angle*27))
        braid=3.8*ring-5*(.5-.5*ring)**7+1.4*cos(q*1.8)
        if key=='under':
            col=rgb([207,134,60],weave+braid+26*smooth(0,3,t))
            return lit(col,.88)
        col=rgb([248,191,84],weave+braid+7*cos(6*angle+.1*r))
        if key=='crown':
            col=rgb([252,200,99],weave+braid-9*g(r-77,7)+10*g(r-70,4))
        else:
            tip=.5+.5*cos(angle*72+q*.46)
            col+=g(t-.88,.4)[:,None]*[10,25,28]
            col=tint(col,-16*g(t-1.26,.08)+6*g(t-1.43,.07)+3*(tip-.5))
            col=blend(col,[143,83,29],.64*g(t-3.04,.29))
            # jade-green triangular repeat (woven above a dark grosgrain ribbon)
            saw=1-abs((angle*16/pi+1)%2-1)
            triangle=band(q,174,179+48*saw,2.0)
            leaf=rgb([135,159,53],tex*4+14*sin(angle*16)+13*saw-15*g(q-184,6))
            col=blend(col,leaf,triangle)
            ribbon=rgb([68,118,45],weave*.52+15*cos(angle*2+.7)+22*g(q-173,9)-15*g(q-183,4)+15*g(q-157,2))
            col=blend(col,ribbon,band(q,154,186,1.6))
        return lit(col,.84)
    if key.startswith('sleeve'):
        # mustard cotton to rolled butter cuff, exposed skin and ribbed glove welt
        a=(s+6)*pi/6
        fold=t+.28*sin(2*a+.2)+.12*cos(a*4+1.7*t)
        wrinkle=-19*g(fold-3.38,.18)+13*g(fold-3.1,.22)-19*g(t-4.84,.4)+10*g(t-3.95,.4)
        wrinkle+=-19*g(t-.35,.12)+12*g(t-.54,.15)-11*g(t-.15,.3)
        wrinkle+=5*sin(a*5+1.6*t)*g(t-3,1.4)
        col=rgb([255,184,39],cotton+wrinkle)
        cuff=rgb([255,222,139],cotton+12*g(t-7.16,.32)-18*g(t-8.16,.15)+10*g(t-8.45,.13)-15*g(t-5.3,.2))
        col=blend(col,cuff,smooth(5.07,5.23,t))
        skin=rgb([197,90,51],tex*1.2+5*sin(a*3)-17*g(t-10,.5)-14*g(t-11.98,.27))
        col=blend(col,skin,smooth(9.85,10,t))
        knit=rgb([194,219,98],cotton+5*cos(a*24)+2*cos(a*48)-27*g(t-12,.6)+11*g(t-13.13,.25)-14*g(t-14.78,.11))
        col=blend(col,knit,smooth(12,12.19,t))
        col+=g(t-1.5,1.6)[:,None]*[0,-4,-7]
        return lit(col)
    if key.startswith(('thumb','digit','palm')):
        col=rgb([50,156,91],cotton+4*sin(x*.087+z*.054)+3*cos(.055*y))
        if key.startswith('palm'):
            col=tint(col,-17*g(t,.39)-6*g(t-.43,.093)+7*g(t-.6,.11))
        if key.startswith('digit'):
            col=tint(col,11*g(t-2.64,.55)-10*g(t-.04,.44)-6*g(t-1.25,.12))
            col=blend(col,[32,101,63],.38*g(s-1,.095))
        return lit(col,1.25)
    if key.startswith('trouser'):
        outside=g(s-5,.13)
        q=t+.27*sin((s-2)*1.1+t*2)+.08*sin(s*4)
        col=rgb([112,65,46],cotton+7*sin(1.88*s+t*.3)-23*outside+8*g(s-5.18,.09))
        col=tint(col,-13*g(q-3.49,.23)+9*g(q-3.88,.38)-14*g(q-5.83,.27)-16*g(t-7,.36))
        col=tint(col,-14*g(z-309-6*sin(s*1.8),9)*smooth(0,1,ny)+9*g(z-323-5*sin(s*2.1),11))
        return bow(lit(col),x,y,z)
    if key.startswith('sole'):
        q=(y-abs(abs(x)-101)*.74)%36
        return rgb([50,30,30],tex*3+8*band(q,7,29,2)-11*g(q-4,4))
    if key.startswith('boot'):
        a=s*pi/5
        col=rgb([180,202,89],cotton+4*sin(a*30)+13*g(t-2.14,.42)-17*g(t-4,.22)-5*g(t-1.31,.11))
        side=s-5
        cap=y+104-.003*(X-101)**2
        leather=rgb([105,60,43],tex*2-12*g(t-5,.48)+16*g(t-7.29,.35))
        leather=tint(leather,-22*g(side,.12)+9*g(side-.18,.08)-23*g(cap,5)+8*g(cap+8,5))
        leather=tint(leather,8*smooth(0,-12,cap)+22*g(y+165,23)*g(z-97,16))
        seam=mx(g(cap+12,1.8)*smooth(-.18,.38,sin((X-101)*.55)),g(side+.24,.04)*smooth(-.18,.35,sin(z*.48)))
        leather=blend(leather,[196,135,76],seam*.8)
        col=blend(col,leather,smooth(4.81,4.98,t))
        welt=rgb([66,36,32],tex*2+17*g(t-9.45,.12)+5*sin(s*pi*6))
        col=blend(col,welt,smooth(9.26,9.48,t))
        return lit(col)
    if key.startswith('rootveg'):
        striation=sin(z*.21+sin(s*2.1)+.061*x)
        col=rgb([255,125,19],tex*2+striation*4+17*cos(s*.9)-12*g(striation+.93,.17)-18*g(t-2.85,.48))
        return lit(col)
    if key.startswith('leaves'):
        col=rgb([117,175,46],tex+7*cos(s*4)+12*g(s-1,.15)-16*g(t,.4))
        return lit(col)
    return cloth(key,P,N,ST,ao,lit,cotton,tex)
def bow(c,x,y,z):
    # painted binding, looped knot and tails from the turnaround
    u=1234-x*.585
    v=489-(z-688)*.65
    cut=band(v,473,606,3)*band(u,1180,1289,2)*smooth(45,75,y)
    image=sample(u,v)
    mask=smooth(85,141,image[:,0])*smooth(56,92,image[:,1])*cut
    p=blend(c,[47,19,18],cut*smooth(85,125,image[:,0])*.5)
    return blend(p,image,mask)

def cloth(key,P,N,ST,ao,lit,cotton,tex):
    x,y,z=P;nx,ny,nz=N;s,t=ST
    X=abs(x)
    def stitch(col,d,l):
        k=smooth(-.52,.24,cos(.53*l))
        col=blend(col,[83,34,15],g(d+1,2.6)*k*.82)
        return blend(col,[255,199,112],g(d,1.55)*k*.96)
    if key.startswith('lining'):
        return lit(rgb([124,62,29],cotton),.78)
    if key.startswith('apron'):
        # Split patch pocket, turned edges and golden thread
        u=abs(s)*.5
        col=rgb([174,89,40],cotton*1.36+5*sin(x*.072+.011*z)-15*g(u,.065)+12*g(u-.09,.05))
        d=mn(1-u,(z-433)/180)*180
        col=tint(col,-17*g(d-8,3)+11*g(d-15,4)+9*g(d,3)-10*g(z-695,16))
        col=stitch(col,d-11,z+X)
        D=box((u-.425)*171,z-573,58,79,18)
        col=blend(col,[76,32,18],g(D-6,9)*.7)
        pocket=rgb([189,102,47],cotton*1.2-11*g(D,5)+22*g(D+4,3)-17*g(z-633,2.4)+11*g(z-637,2))
        col=blend(col,pocket,smooth(2,-2,D))
        col=stitch(col,D+10,X+z)
        # golden wheat embroidery, repeated on the bakery team's work clothes
        if key=='apron-1':
            U=(x+81)*.88-(z-570)*.48
            Z=(x+81)*.48+(z-570)*.88
            stalk=dist(U,Z,0,-43,0,35)
            col=blend(col,[98,38,14],g(stalk,5)*.9)
            col=blend(col,[240,160,64],g(stalk,2.8))
            for dz in [-14,0,14,28]:
                u0=abs(U) if dz<28 else U
                v0=Z-dz
                radius=np.hypot((u0-(8 if dz<28 else 0)-(.49 if dz<28 else 0)*v0)/6.5,v0/10.8)
                col=blend(col,[100,46,20],smooth(1.7,1.05,radius))
                col=blend(col,rgb([253,171,53],v0*3+25*g(radius,.42)),smooth(1.18,.85,radius))
        else:
            fleck=grain(x,y,z,.09)+.76*grain(x,y,z,.22)+.41*tex
            flour=smooth(-.45,.9,fleck)*g(z-473-.38*x,49)*g(x-85,93)
            col=blend(col,[252,201,139],flour*.48)
        return lit(col)
    # shirt
    q=z-757-13*sin(x*.027+.023*y+.6)-5*sin(x*.06)
    folds=12*g(q,10)-19*g(q+20,9)+6*sin(.035*x+.028*y+z*.012)
    folds+=-10*g(z-(953+.23*x+30*sin(x*.022)),10)*g(x+126,55)
    col=rgb([255,173,21],cotton+folds+8*sin(x*.032+z*.03)*g(z-832,150))
    strap=X-78+.075*(z-1030)
    apron=rgb([162,80,37],cotton*1.54+6*sin(.057*x-.013*z)+8*g(z-955,59))
    bib=box(x,z-854,105,153,14)
    slit=(z-x*.94-903)
    apron=tint(apron,-17*g(slit,8)+20*g(slit-11,7)-24*g(bib,5)+14*g(bib+7,4)-11*g(1000-z,14))
    apron=stitch(apron,bib+14,z+X)
    # Apron suspender, brass fittings
    D=abs(strap)-17
    susp=rgb([149,71,35],cotton+9*g(D+6,2)-18*g(D,3)+13*g(z-1075,22))
    susp=stitch(susp,D+6,z)
    suspMask=smooth(2,-2,D)*smooth(990,1000,z)
    brass=box(strap,z-1019,22,17,8)
    buckle=rgb([240,157,51],tex*2+26*sin(z*.22)+17*cos(strap*.36))
    front=smooth(0,-20,y)
    back=smooth(0,30,y)
    col=blend(col,[134,67,22],front*.58*g(mn(D+mx(1000-z,0),bib)-2,9))
    col=blend(col,susp,suspMask*front)
    col=blend(col,apron,front*smooth(2,-2,bib))
    col=blend(col,buckle,front*band(brass,-7,0,2))
    stud=box(strap,z-998,14,22,8)
    col=blend(col,susp,front*smooth(1,-1,stud))
    col=blend(col,buckle,front*g(np.hypot(strap,z-989),6))
    # V and soft folded collar 
    v=z-1082-X*1.38
    col=blend(col,[180,76,41],smooth(0,4,v)*front)
    lower=mx(1094-.3*X-z,1082-.6*(X-62)-z)
    collar=mx(mx(lower,X-95+(z-1109)*.4),v)
    col=blend(col,[145,71,23],g(collar-5,8)*front*.58)
    point=rgb([255,203,59],cotton-15*g(collar,3)+18*g(collar+6,4))
    col=blend(col,point,mx(smooth(2,-2,collar)*front,smooth(10.62,10.87,t)*(1-front)))
    col=blend(col,[248,201,95],g(np.hypot(x,z-1036),5)*front)
    col=blend(col,rgb([190,87,50],tex*1.7),smooth(12.82,13.01,t))
    col=blend(col,rgb([122,74,48],cotton),smooth(2,1.4,t))
    belt=rgb([211,140,71],cotton+12*g(t-2.8,.14)-22*g(t-2.14,.17))
    col=blend(col,belt,band(t,1.93,3.05,.08))
    # back bow and its tails, painted across adjoining panels
    col=tint(col,back*(-14*g(z-1072,3)+9*g(z-1077,3)))
    # small raised welt holding the carrot
    D=box(x-61,z-740,39,19,7)
    col=blend(col,[88,37,15],front*g(D-2,4)*.88)
    col=blend(col,rgb([188,99,45],cotton+12*g(D+4,3)),front*smooth(2,-2,D))
    col=blend(col,stitch(col,D+6,X+z),front)
    return bow(lit(col),x,y,z)
