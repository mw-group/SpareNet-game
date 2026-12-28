"""The pond, painted with layered washes of ice, frost ferns and hairline fissures."""
import numpy as np, foam
from numpy import sin,cos,sqrt,exp,abs,hypot,maximum,minimum,clip,pi
from paint import F,sat,s,bell,ramp,blur,overlay,noise,patch,glints
from terrain import radius
SPAN=7.53
def pond():
    px=SPAN/1024
    xa=(np.arange(1024,dtype='f')-511.5)*px
    ya=xa
    x,y=xa[None,:],ya[:,None]
    rng=np.random.default_rng(382)
    t=np.arctan2(y,x)
    r=hypot(x,y)
    # Match the actual 56-segment shore
    bank=-foam.shore(t,r)
    edge=maximum(bank,0.)
    cross=.806*x-.592*y+.43
    along=.592*x+.806*y
    pool=noise(x,y,1.53,seed=590)
    wisps=noise(cross,along,.18,1.14,74)
    floc=noise(x,y,.36,seed=62)
    streak=noise(cross,along,.038,1.26,28)
    speck=noise(x,y,.047,seed=38)
    depth=bank+.31*pool+.15*floc+.068*speck
    a=.13+.42*s(depth/2.5)-.37*s((y+1.1)/3.5)+.086*pool+.038*wisps+.041*floc+.026*streak+.03*speck
    a+=.058*sin(2*x-.3*y)
    im=ramp(a,[(-.41,[57,70,152]),(-.19,[63,91,177]),(.045,[53,130,197]),(.24,[46,161,204]),(.44,[64,192,213]),(.6,[106,213,224]),(.88,[183,247,241])])
    # Subsurface ice rafts
    for i in range(22):
        alpha=rng.uniform(-pi,pi)
        d=rng.uniform(2.85,3.6)
        m,xx,yy=patch(xa,ya,d*cos(alpha),d*sin(alpha),1.24)
        u=.72*xx+.694*yy
        v=.72*yy-.694*xx
        q=maximum(maximum(abs(u*.88+v*.22),abs(v*1.35)),abs(u+v)*.74)
        overlay(im[m],[175,239,255],rng.uniform(.09,.24)*s((rng.uniform(.28,.94)-q)/.047))
    # Refracted air, in little constellations
    bubbles=np.zeros_like(bank)
    for i in range(165):
        ax,ay=rng.uniform(-3.4,3.4,2)
        for j in range(rng.integers(2,12)):
            sz=rng.uniform(.012,.045)*(1. if j==0 else .64)
            m,dx,dy=patch(xa,ya,ax,ay,sz*1.56)
            q=hypot(dx,1.15*dy)/sz
            op=(bell(q/1.12)+bell((q-.75)/.34)*(.81-.46*dx/sz))*rng.uniform(.1,.62)
            bubbles[m]=maximum(bubbles[m],op)
            ax+=rng.normal(.031,.106)
            ay+=rng.normal(.01,.083)
    overlay(im,[18,102,172],np.roll(bubbles,4,0)*.75)
    overlay(im,[199,254,255],bubbles)
    # Ink with a tapered nib
    fissure=np.zeros_like(bank)
    scratch=np.zeros_like(bank)
    def stroke(target,p,q,w,w2,alpha):
        l=q-p
        m,xx,yy=patch(xa,ya,*((p+q)*.5),.5*max(abs(l[0]),abs(l[1]))+max(w,w2)+px*2)
        u=xx+.5*l[0]
        v=yy+.5*l[1]
        k=sat((u*l[0]+v*l[1])/(np.dot(l,l)+1.e-12))
        dist=hypot(u-k*l[0],v-k*l[1])
        target[m]=maximum(target[m],sat(.5+((1-k)*w+k*w2-dist)/px)*alpha)
    def vec(angle):
        return np.array((cos(angle),sin(angle)))
    def crack(start,direction,span,size,level=0):
        steps=rng.integers(3,6)
        p=start
        w=size
        for k in range(steps):
            th=direction+rng.uniform(-.7,.7)
            q=p+vec(th)*rng.uniform(.62,1.38)*span/steps
            w2=(1-(k+1)/steps)**.78*size
            stroke(fissure,p,q,w,w2,rng.uniform(.59,.97))
            if level<2 and rng.random()>.5 and k<steps-1:
                crack(q,th+rng.choice([-1,1])*1.04,span*rng.uniform(.28,.56),w*.6,level+1)
            p,w=q,w2
    for a in (.36,.79,1.87,2.79,3.31,4.79,5.3,6.05):
        crack(vec(a)*3.54,a+pi+rng.uniform(-.5,.5),rng.uniform(1.2,2.31),rng.uniform(.007,.016))
    overlay(im,[17,79,132],blur(np.roll(fissure,3,axis=0),.017,px,px)*1.31)
    overlay(im,[202,255,252],fissure)
    # Fine arcs scratched across the surface
    for i in range(14):
        pos=rng.uniform(-2.6,2.6,2)
        ang=rng.uniform(0,pi)
        rr=rng.uniform(1.25,4.62)
        tmax=rng.uniform(.31,1.77)
        cx=pos-vec(ang)*rr
        for j in range(rng.integers(1,4)):
            rr+=rng.uniform(.018,.095)
            t=np.linspace(ang-tmax*.52+rng.uniform(-.13,.29),ang+tmax*.5,49)
            width=rng.uniform(.002,.007)
            opacity=rng.uniform(.25,.85)
            pts=[cx+vec(z)*rr for z in t]
            for k in range(48):
                stroke(scratch,pts[k],pts[k+1],width*sin(pi*k/48),width*sin(pi*(k+1)/48),opacity)
    overlay(im,[207,255,255],scratch)
    # Skewed swathes of sun, warm glints combed along the grain
    ray=cross+.022*floc+.005*speck+.006*streak
    gold=exp(-((along-1.01)/1.21)**2-((ray-.18)/.61)**2)
    overlay(im,[255,198,136],.63*gold)
    mask=gold*0
    for i in range(95):
        center=rng.normal(.17,1.64)
        p=rng.uniform(-2.74,3.35)
        width=rng.uniform(.008,.129)
        strength=rng.uniform(.073,.305)
        band=bell((ray-center)/width)*bell((along-p)/rng.uniform(.51,2.75))
        mask+=strength*band
    overlay(im,[181,254,255],mask)
    ref=bell((ray-.042)/.26)*bell((along-.85)/2.3)+.4*bell((ray-.45)/.071)*bell((along-1.25)/1.72)
    overlay(im,[255,210,152],ref*.89)
    sliver=(bell((ray-.02)/.063)+bell((ray+.14)/.022)+.54*bell((ray-.274)/.031))*bell((along-.97)/1.83)
    overlay(im,[255,252,208],sliver)
    # Six-armed fern frost just under the surface, in groups near the edges
    frost=np.zeros_like(bank)
    def fern(x,y,rad,th,op):
        p=np.array([x,y])
        for a in th+np.arange(6)*pi/3:
            u=p+vec(a)*rad
            stroke(frost,p,u,.026*rad,.009*rad,op)
            for i in range(1,8):
                t=i*.11
                b=p+(u-p)*t
                for side in [-1,1]:
                    end=b+vec(a+.7*side)*rad*min(t*.98,(1-t)*.84)
                    stroke(frost,b,end,.019*rad,.003*rad,op*.95)
                    if i in (3,4,5):
                        c=b+(end-b)*.52
                        tip=c+vec(a+side*1.26)*.11*rad
                        stroke(frost,c,tip,.009*rad,.002*rad,op*.87)
            for w in [-1,1]:
                b=p+(u-p)*.27
                d=p+vec(a+w*pi/6)*rad*.175
                stroke(frost,b,d,rad*.018,.008*rad,op)
    for a,rr,sz in [(-2.01,2.99,.78),(-2.28,3.19,.38),(-.97,3.18,.81),(-.68,2.92,.43),(2.72,3.14,.39),(1.25,3.19,.58),(.15,3.29,.32)]:
        fern(rr*cos(a),rr*sin(a),sz,a,rng.uniform(.55,.84))
    overlay(im,[125,232,249],blur(frost,.039,px,px)*1.35)
    overlay(im,[219,255,255],frost)
    # Occlusion and turquoise rim of light reflected under the snow cap
    shore,_,loop=foam.ruffle(np.arctan2(y,x),-edge)
    shadow=sat((-x*.79-y*.61)*.24+.28)
    foot=.089+.032*loop+.008*speck+.008*floc
    dist=maximum(edge-foot,0.)
    overlay(im,[55,76,145],(.4+.42*shadow)*exp(-dist/(.18+.32*shadow)))
    wet=bell((dist-.105-.021*floc-.014*speck)/.054)
    overlay(im,[147,248,246],.45*wet+.23*exp(-dist/.29)*speck)
    overlay(im,[53,72,138],.77*exp(-dist/.059))
    # Sky reflected through the lightest rime and apricot light on the far ice.
    overlay(im,[173,224,242],.075+.095*exp(-dist/.44))
    overlay(im,[255,185,161],.13*bell((cross+.57)/2.52)*s((along-.27)/2.6))
    im+=(rng.normal(size=r.shape)*1.74+speck*3.8+streak*2.9)[...,None]
    dust=sat((rng.random(r.shape,dtype=F)-.9984)*810)
    glints(im,xa,ya,dust*.7,26,455,.56)
    cap=foam.tonal(shore-.28*(edge/maximum(foot,.01))+.036*speck)
    overlay(cap,[149,196,235],.24*bell((edge+.027)/.094))
    overlay(im,cap,s((foot-edge+.01)/.016))
    return clip(im,0,255).astype('uint8')
