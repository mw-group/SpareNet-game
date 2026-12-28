"""Extra relief for the snow paint only. Distances in metres, from the same
coordinate grid on both sides of every cut. Nothing here displaces the mesh."""
import numpy as np
from numpy import sin, cos, exp, hypot, maximum, minimum
from terrain import bell, s, sat

def scatter(xa,ya,tracks,cloud,drift,fluff,grain,elevation):
    from paint import patch,blur
    px,py=xa[1]-xa[0],ya[1]-ya[0]
    rng=np.random.default_rng(11412)
    rand,choose,normal=rng.uniform,rng.integers,rng.normal
    shape=tracks.shape
    winds=np.zeros(shape,'f')
    spray=np.zeros_like(winds)
    banks=np.zeros_like(winds)
    pits=np.zeros_like(winds)
    # Crumbs have a soft flat underside and slightly broken little domes.
    # Join nearby ones at the base. Vary how deeply they're stuck in the snow.
    def crumb(x,y,w):
        if w<.017:return
        m,dx,dy=patch(xa,ya,x,y,w*1.59)
        p=dx/(w*rand(.87,1.37))
        q=dy/(w*rand(.82,1.1))+p*rand(-.31,.31)
        rr=p*p+q*q
        hill=maximum(0.,1.-rr+.18*grain[m])**1.34
        tip=hill*w*rand(.19,.45)
        spray[m]=maximum(spray[m],tip)+.14*minimum(spray[m],tip)
    def dimple(x,y,w):
        m,dx,dy=patch(xa,ya,x,y,w*1.94)
        p=dx/(rand(.93,1.47)*w)
        q=dy/w+p*rand(-.45,.45)
        r=hypot(p,q)+.053*grain[m]
        pits[m]+=w*rand(.10,.235)*(.215*bell((r-1.05)/.59)-bell(r/1.13))
    # Wind sweeps the top crust into short families of crescent-shaped ridges.
    # A long shallow slope curls over a much shorter lee side, with a fine lip.
    for i in range(356):
        x,y=rand(-20,20),rand(-14,14)
        theta=.15+.32*sin(.42*y-.21*x)+.19*sin(.57*x+.19*y)+normal(0,.13)
        u,v=cos(theta),sin(theta)
        length=rand(.78,2.24)
        width=rand(.13,.43)*length**.48
        bend=rand(-.32,.375)
        power=rand(.09,.24)
        for j in range(choose(1,5)):
            w=width*rand(.73,1.19)
            l=length*rand(.71,1.25)
            m,dx,dy=patch(xa,ya,x,y,1.27*l+.26)
            p=(u*dx+v*dy)/l
            level=elevation[min(ya.searchsorted(y),len(ya)-1),min(xa.searchsorted(x),len(xa)-1)]
            q=(u*dy-v*dx+l*(bend*p*p+.11*p**3)+.29*(elevation[m]-level)
                +w*(.124*drift[m]+.032*fluff[m]+.011*grain[m]))/w
            fall=bell(p)
            curl=q/(.6+.53*fall)
            profile=exp(-curl*curl*(.69+1.74*s((curl+.26)*2.7)))
            lip=bell((curl+.01)/.275)
            skirt=bell((curl-.92)/.65)
            winds[m]+=power*w*fall*(profile+.168*lip-.135*skirt)
            along=normal(0,.42)*l
            step=w*rand(1.03,1.94)
            x+=u*along-v*step
            y+=v*along+u*step
            width*=rand(.59,.92)
            length*=rand(.64,1.03)
            power*=.9
    # Small, mixed groups between the long forms. Some have a depressed
    # centre, others are a pinch of loose snow carried off the drifts.
    for i in range(1370):
        x,y=rand(-20,20),rand(-14,14)
        w=exp(rand(-3.21,-1.84))
        if i%7==0:w*=1.36
        dent=rand()<.53
        if dent:
            dimple(x,y,w*1.19)
        else:
            crumb(x,y,w)
        ang=normal(.19,.64)
        u,v=cos(ang),sin(ang)
        for j in range(choose(2,8)):
            a,b=normal(1.25,1.35)*w,normal(0,1.14)*w
            f=w*rand(.19,.69)
            if dent and rand()<.59:dimple(x+a*u-b*v,y+b*u+a*v,f)
            else:crumb(x+a*u-b*v,y+b*u+a*v,f)

    # Let the smallest isolated grains sink into unbroken powder. Keep the
    # broken crust clearer beside the trails where it was newly kicked up.
    spray*=.61+.17*drift+.18*cloud
    pits*=.71+.21*drift
    # The track mask comes directly from the original splines and paw pass.
    # Follow its outward gradient so the heaps end naturally at junctions.
    soft=blur(tracks,.107,px,py)
    dy,dx=np.gradient(soft,py,px)
    edges=np.argwhere((soft>.22)&(soft<.29)&(dx*dx+dy*dy>1.8))
    for iy,ix in edges[choose(0,len(edges),445)]:
        ang=np.arctan2(dx[iy,ix],-dy[iy,ix])+normal(0,.116)
        u,v=cos(ang),sin(ang)
        shift=rand(.04,.177)
        x,y=xa[ix]-v*shift,ya[iy]+u*shift
        l=rand(.185,.64)
        w=rand(.09,.229)
        m,xx,yy=patch(xa,ya,x,y,l*1.08+w*1.7)
        p=(xx*u+yy*v)/l
        curve=normal(0,.34)
        q=(yy*u-xx*v)/w+curve*p*p+.174*fluff[m]+.064*grain[m]
        h=bell(p)*bell(q/1.59)*w*rand(.135,.336)
        banks[m]=maximum(h,banks[m])+.21*minimum(h,banks[m])
        for k in range(choose(3,12)):
            alpha=rand(-.945,.945)
            beta=normal(0,.48)-curve*alpha*alpha
            r=w*rand(.32,.69)*(1.-.42*abs(alpha))
            a=x+u*l*alpha-v*w*beta
            b=y+v*l*alpha+u*w*beta
            crumb(a,b,r)
            if rand()<.63:crumb(a+normal(0,.093),b+normal(0,.081),r*rand(.26,.66))
    clean=1.-s((tracks-.31)/.54)
    return winds*(1.-tracks),pits*clean,(banks+spray)*clean

def relief(h,px,py):
    from paint import blur
    # Light arrives from bottom left. Keep a penumbra in the little hollows,
    # and soften the shadow as each speck gets farther from its casting edge.
    y,x=np.gradient(h,py,px)
    diffuse=.8*x+.6*y
    cast=np.zeros_like(h)
    for r in (.027,.049,.077,.126,.188,.265):
        i,j=round(.8*r/px),round(.6*r/py)
        past=h[:-j,:-i]
        cast[j:,i:]=maximum(cast[j:,i:],(past-h[j:,i:]-.128*r)/(.042+.61*r))
    shade=sat(cast+.45*blur(cast,.023,px,py,1))
    cavity=(blur(h,.057,px,py)-h)
    detail=(h-blur(h,.166,px,py))
    key=.58*np.tanh(diffuse*1.74)+1.12*detail
    ao=sat(15.*cavity+1.84*shade)
    sun=sat((diffuse-.055)*1.36-13.4*cavity)
    return key,ao,sun

def comb(x,y,z,cloud,drift,fluff,grain):
    from paint import noise
    # The long strokes bend around the summits, splitting up as the snow
    # rolls over the lip. Each successive scale follows its parent stroke.
    u=.95*x+.28*y
    v=y-.164*x+.564*z+.51*sin(.744*x+.42*y)+.223*sin(x-.423*y)
    gust=noise(u,v,1.68,.62,89)
    sweep=noise(u,v+.125*gust,.936,.254,466)
    v=v+.091*gust+.046*sweep+.03*fluff+.007*grain+.059*drift
    wave=noise(u,v,.63,.148,957)
    brush=noise(u,v+.014*wave,.384,.051,492)
    body=.082*gust+.053*sweep+.044*wave+.015*brush
    crest=wave+.36*sweep+.23*brush
    glimmer=s((crest-.34)/.91)*(.7+.27*cloud)
    fold=s((-crest-.49)/.95)*(.69-.31*cloud)
    return body,glimmer,fold,brush
