"""Layer the painted elevations, turned edges, cloth patterns and ambient light in atlas space."""
import numpy as np
from numpy import sin,cos,exp,sqrt,abs,maximum as mx,minimum as mn,clip,interp,pi
def sat(a):return clip(a,0,1)
def soft(x,a,b):
    q=sat((x-a)/(b-a))
    return q*q*(3-2*q)
def col(k):return np.asarray(k)[...,None]
def mix(a,b,f):return a+(np.asarray(b)-a)*col(sat(f))
def g(x,r):return exp(-(x/r)**2)
def paint(name,data,img):
    xx,y,t,u,v,nx,ny,nz,ao=data
    # figure space in elevation pixels; normal z is up
    x=abs(xx)
    side=np.sign(xx)
    length=sqrt(nx*nx+ny*ny+nz*nz)
    nx=nx/length;ny=ny/length;nz=nz/length
    def swatch(x,z):
        x,z=np.broadcast_arrays(x-.5,z-.5)
        i=x.astype(int);j=z.astype(int);fx=x-i;fy=z-j
        return mix(mix(img[j,i],img[j,i+1],fx),mix(img[j+1,i],img[j+1,i+1],fx),fy)
    def rgb(r,g,b):return np.tile(np.array([r,g,b],float),(len(x),1))
    def grad(x,*keys):
        return np.stack([interp(x,[a[0] for a in keys],[a[k] for a in keys]) for k in [1,2,3]],1)
    dot=.76*nz-.47*ny-.33*nx
    L= .97+.23*dot+.045*nz
    oc=.65
    grain=1.
    def silver():
        # Distort rear curls around the temples and nape
        a=np.arctan2(x,y+5)
        r=sat(a/1.71)
        top=139-17*r
        bot=261-28*r**4
        h=sat((t-top+6)/(bot-top+6))
        limit=interp(h,[0,.12,.32,.52,.76,.9,1],[116,130,143,142,117,78,13])
        v1=limit*np.sin(r*1.49)
        z=mx(top+5,mn(t,258-27*r**3))
        cc=swatch(1459+side*v1,z)
        temple=swatch(850+mn(89,mx(5, y+80)*.73),clip(131+.52*(t-121),137,155))
        temple=swatch(873+clip((y+56)*.82,-11,59),clip(123+.45*(t-99)+.15*(y+59),134,152))
        cc=mix(cc,temple,soft(a,1.18,1.79)*soft(t,194,140))
        # wisps
        hairphase=a*71+sin(t*.089+a*6)*2.2+sin(t*.05)*1.8
        cc+=col(2.8*sin(hairphase)+1.6*sin(hairphase*2.55))
        return cc*col(.954+.105*dot+.05*nz)
    if name=='cap':
        hot=g(xx+18,65)*g(y+58,56)
        c=rgb(245,161,112)+col(.50+.47*nz)*[5,33,27]+col(hot)*[17,28,24]
        c*=col(1-.15*soft(t,61+.15*(y+90),79+.15*(y+90)))
        c+=col(nx*-6)
        c*=col(1-.12*soft(v,1.48,2))
        oc=.3
    elif name in ['band0','band1']:
        ang=np.arctan2(xx,-y-6)
        ph=ang*11+v*.75
        k=(v-5.55)/2.5
        stripe=soft(np.sin(ph),-.06,.06)
        blue=grad(k,(-1,42,71,142),(-.54,81,145,221),(-.24,94,160,235),(.38,45,92,177),(1,24,39,92))
        silk=grad(k,(-1,190,172,170),(-.54,255,253,239),(-.17,255,249,235),(.44,198,193,200),(1,107,94,122))
        c=mix(blue,silk,stripe)
        c*=col(.925+.087*sin(ph)**2+.04*sin(ph*2)+.05*dot)
        c+=col(2*sin(ph*23+sin(ph*3))+.9*sin(ph*35))
        oc=.54
    elif name in ['tail','knot']:
        c=rgb(236,211,183)*col(1.01+.19*dot+.1*nz)
        if name=='tail':
            c*=col(1-.12*g(v+.2,.2)*soft(x,187,146)+.03*sin(5*v+u))
        else:c*=col(.94+.07*sin((t+y*.6)*.33))
    elif name=='nose':
        # saturated bulb and warm dark nostrils
        fx=xx*.98;fy=t+1
        rad=sqrt((fx/29.5)**2+((fy-187)/20)**2)
        c=swatch(326+fx/mx(1,rad),187+(fy-187)/mx(1,rad))
        c=mix(c,[216,88,49],soft(rad,.95,1.22))
        c=mix(c,swatch(326+xx,t),soft(y,-155,-137)*soft(t,199,185))
        c=mix(c,[155,58,33],soft(t,195,210)*.4)
        c*=col(1+.045*dot)
        oc=.33
    elif name in ['face','hair','earB']:
        xx1=mn(x,94+mx(0,mn(13,(x-94)*.44)))
        limit=interp(t,[102,120,159,186,211,230,242,252,266,276,284,290],[94,101,104,106,108,104,97,88,73,54,34,5])
        xx1=mn(xx1,limit)
        z=clip(t,103,286)
        c=swatch(326+xx1*side,z)
        # shaded cheek and jaw wrapping underneath
        base=grad(t,(103,181,91,55),(128,254,176,117),(166,251,160,109),(202,236,111,70),(224,225,114,69),(251,216,113,72),(285,163,70,44))
        c=mix(c,base,soft(y,-88,-36))
        c*=col(1+.032*dot+.07*mn(nz,0))
        angle=np.arctan2(x,-y-6)
        a=.99+.17*soft(t,125,172)+.022*sin(t*.09)
        end=177+68*soft(y,-48,26)+5*sin(angle*10)
        factor=soft(angle-a,-.012,.024)*soft(t-end,2,-1)
        if name=='earB':
            factor*=soft(x,140,116)
            c=mix(c, rgb(228,107,67)*col(.98+.135*dot),soft(x,113,131))
        c*=col(1-.14*g(t-211,21)*g(y+35,15)*soft(x,95,119))
        if name=='face':
            c=mix(c,swatch(326+xx,t),soft(x,39,28)*soft(t,158,173)*soft(t,213,197))
        c=mix(c,silver(),factor)
        oc=.36
    elif name=='ear':
        q=mx(1,sqrt(u*u+v*v))
        c=swatch(452+u/q*18-v*4,193+v/q*31)
        c*=col(1+.10*dot-.15*soft(y,-15,14)+.085*g(u-.32,.3)*g(v+.69,.36))
        oc=.39
    elif name=='neck':
        c=grad(t,(260,190,92,55),(278,179,83,47),(294,207,116,74),(306,185,90,55))*col(.97+.09*dot)
        c=mix(c,[66,111,171],soft(t-6*soft(y,0,-40),295,298))
    elif name.startswith('shirt') or name.startswith('pants'):
        # Coat and apron share the belly contour. Diverge at the inseam.
        front=soft(y,26,-32)
        r=interp(t,[292,320,361,398,436,466,491,544,590,638,668,689,723],[61,84,90,105,119,122,131,137,141,148,149,131,120])
        xs=x*mn(1,r/mx(x,.01))
        width=interp(t,[290,350,406,435,464,482,546,616,664],[57,77,82,91,111,122,143,151,155])
        a=mn(x*1.02,width+12)
        fx=326+a*side
        z=mx(t,291-9*soft(x,5,34))
        # pull the painted turned-up hem onto the edge of the leg
        h=soft(t,575,660)
        z+=h*(4+3*(x/142)**2)
        z+=19*soft(t,389,448)*soft(t,584,554)*soft(x,119,85)
        z=mn(z,672-10*(x/142)**2)
        f=swatch(fx,z)
        # sleeve border and side cloth, collar, straps transition
        bias=sin(t*.04+x*.03)+.4*sin(t*.14+y*.04)
        shirt=grad(t,(282,72,109,168),(345,110,166,226),(407,95,148,212),(446,95,150,218),(465,53,88,151))
        shirt*=col(1+.12*bias+.16*dot-.08*g(t-418-y*.32,10))
        wool=grad(t,(483,27,34,65),(552,38,46,87),(653,30,37,66),(693,39,44,77),(722,26,29,51))
        wool*=col(L+.084*bias-.09*sin(.17*t+.04*x)*soft(t,641,709))
        ribbon=grad(t,(462,108,67,50),(469,218,177,145),(473,255,229,195),(482,226,201,178),(488,170,118,94),(494,76,48,52))
        sidec=mix(shirt,wool,soft(t,470,481))
        sidec=mix(sidec,ribbon,soft(t,463,469)*soft(t,492,488))
        # use shoulder and seam allowance for blends, reserve the bib 
        f=mix(f,sidec,mx(soft(x-width,1,15)*soft(t,468,450),soft(y,-42,-6)*soft(t,561,446)))
        # don't let the cutout between two trouser legs project through the crotch
        backx=mn(x,interp(t,[280,315,402,471,492,540,595,675,722],[44,85,103,119,120,125,118,120,111]))
        backx=mx(backx,soft(t,576,638)*14)
        b=swatch(1459+side*backx,clip(t,286,725))
        b=mix(b,sidec,soft(y,55,8)*soft(x,81,118))
        b=mix(b,wool*.77,soft(t,588,620)*soft(x,28,5))
        c=mix(b,f,front)
        # indigo side panel and double dash of topstitching
        border=y+15+4*sin(t*.024)
        skirt=soft(t,452,505)*soft(t,671,665)
        indigo=grad(t,(462,26,50,110),(503,41,75,150),(576,32,56,122),(648,47,76,143),(671,26,41,79))*col(1+.105*dot+.043*bias)
        indigo*=col(1-.32*g(border+1,2)+.24*g(border+4,2)+.13*g(border+9,1.1)*soft(sin(.95*t),-.4,.0))
        c=mix(c,indigo,skirt*soft(x,96,124)*soft(y,-63,-35)*soft(border,1,-1))
        c=mix(c,wool,soft(t,672,677)*soft(y,11,-34))
        if name.startswith('pants'):
            inner=soft(x,26,8)*soft(y,-82,-54)*soft(y,48,14)
            c=mix(c,wool*.80,inner)
        # neck facing 
        c=mix(c,shirt,soft(t,314,301)*soft(y,-36,2))
        c*=col(.982+.062*dot)
        oc=.55
        # paint the narrow hem and a crease with a lit lip near the outer skirt
        edge=t-660+6*(x/140)**2
        c*=col(1-.24*g(edge-5,2.9)*soft(y,5,-54)+.085*g(edge,.8)*soft(y,0,-54))
        c*=col(1-.22*g(t-462-y*.12,5)*soft(x,88,117)+.09*g(t-452-y*.12,9)*soft(x,81,111))
        grain=1.25
    elif name=='sleeve':
        q=clip(u,0,4)
        a=interp(q,[0,2,3,4],[126,154,163,169])
        b=interp(q,[0,2,3,4],[351,381,391,399])
        dx=interp(q,[0,2,4],[16,29,32])
        dy=interp(q,[0,2,4],[44,31,32])
        # body colour, with a turned seam and two folds above the cuff
        c=grad(v,(-1,57,91,152),(-.44,76,132,196),(.4,114,173,234),(1,138,187,239))
        q2=(x-130)*.73+(t-355)*.65
        seamline=x*.88-t*.32-1.5
        seamline+=7*g(t-310,38)
        crease=soft(q,0,2.2)
        c*=col(1+.106*dot+.022*sin(y*1.45+x)*.25-.19*g(q-1.74-.62*v,.31)*soft(v,.88,-.35)+.074*g(q-2.3-.7*v,.36)-.17*g(q-4,.43))
        c*=col(1-.18*g(seamline,1.85)+.089*g(seamline-3,2.6)+.053*sin(.27*t+.16*x+.04*y)*crease)
        c*=col(1-.22*soft(t,354,405)*soft(x,157,95)+.079*g(t-326,24)*g(x-141,29))
        grain=1.15
    elif name=='cuff':
        c=grad(u,(4,98,62,59),(5,206,170,144),(6,254,240,217),(6.65,246,223,203),(7,255,244,230),(8,223,188,167),(9,116,63,44))
        c*=col(.945+.122*dot+.075*v+.024*sin(7*u+v*1.52))
    elif name in ['arm','palm','thumb'] or name.startswith('finger'):
        c=grad(t,(397,189,79,44),(434,233,113,65),(466,251,147,83),(497,252,154,93),(531,242,129,77),(566,207,89,52),(591,232,111,71))
        c*=col(.967+.23*dot+.082*nz+.05*nx*side-.052*g(t-494+side*nx*12,4)+.055*g(t-509+side*nx*12,12))
        if name=='arm':c*=col(1-.22*g(u-9,.61)*soft(t,485,455))
        if name.startswith('finger') or name=='thumb':
            if name=='thumb':
                nail=sqrt(((x-246)/8)**2+((t-531)/7.6)**2)
                mask=soft(y,-68,-74)
            else:
                i=int(name[-1])
                nail=sqrt(((y-[-44,-21,2,23][i])/6.8)**2+((t-557-[0,6,3,-7][i])/6.1)**2)
                mask=soft(v,.24,.76)
            c=mix(c,[106,44,21],g(nail-1,.18)*mask*.45)
            c=mix(c,[255,170,118],soft(nail,1.04,.67)*mask*.74)
            c+=col(g(nail-.59,.21)*mask)*[6,12,12]
        oc=.75
    elif name=='roll':
        c=grad(u,(7,27,38,74),(8,55,84,135),(9,115,159,219),(10,106,149,205),(11,73,109,166),(12,29,43,75))
        c*=col(L+.04*sin(.27*t)+.12*g(t-742,11)*g(x-57,32))
        c*=col(1-.24*g(y-3,2.1)+.16*g(y,2))
    elif name=='boots':
        # off-white rubber with a bonded toe cap, warm reflected light
        height=interp(u,[12,13,14,15,16],[764,792,809,821,838])
        c=swatch(912+clip(y*.89,-112,28),height)
        c=mix(c,[244,218,194],.28)
        c*=col(.961+.11*dot+.04*nz-.22*g(u-12,.54)-.11*g(u-16,.19))
        seam=y+48-.23*(t-810)
        c*=col(1-.12*g(seam,2)+.065*g(seam+3,2)-.07*g(y-27,1.5))
        c+=col(g(xx*side-68,28)*g(y+112,25))*[7,10,15]
        c*=col(1-.135*g(t-831,5)-.075*g(y+51,2)*soft(t,798,818)+.07*g(t-822,8))
    elif name=='tread':
        c=grad(t,(833,32,20,28),(841,60,39,41),(844,80,52,51),(856,45,29,36),(862,25,18,28))
        c*=col(1+.15*dot+.08*sin(1.3*(x+y))*soft(t,842,856))
    elif name=='sole':
        r=np.abs(x-64)
        c=rgb(48,30,35)*col(.8+.2*sin(.44*y-.29*r)+.16*sin(.44*y-.29*r+.85))
    else:raise KeyError(name)
    c*=1-col(ao*oc)*[.75,.94,1.]
    # pigment tooth and final saturation
    c=c*1.052-col(c.mean(1))*.052
    noise=np.random.default_rng(724).normal(size=len(x))
    c+=col(grain*(noise*1.5+.95*sin(x*1.64+t*2.53+y*1.13)))
    return clip(c,4,255)
