"""Surface paint, in display-referred sRGB. All lighting is part of the colour map."""
import numpy as np
from numpy import sin,cos,pi,exp,sqrt,abs,arctan2
import form
tau=2*pi
def sat(x):return np.clip(x,0,1)
def smooth(x,a=0,b=1):
    t=sat((x-a)/(b-a));return t*t*(3-2*t)
def soft(x,r):return exp(-(x/r)**2)
def col(x):return np.asarray(x)[...,None]
def mix(a,b,k):return np.asarray(a)+(np.asarray(b)-a)*col(sat(k))
def ramp(a,b,c,k):
    return mix(mix(a,b,k*1.85),c,(k-.54)/.46)
def light(a,k,ink=(1,.85,.65)):return a+col(k)*ink
def length(x,y):return np.hypot(x,y)
def dist(x,y,a,b,c,d):
    p=x-a;q=y-b
    t=sat(((c-a)*p+(d-b)*q)/((c-a)**2+(d-b)**2))
    return length(p-(c-a)*t,q-(d-b)*t)
def hash2(x,y):
    f=sin(x*78.43+y*43.13)*43758.5453
    return f-np.floor(f)
def noise(x,y):
    i=np.floor(x);j=np.floor(y);u=smooth(x-i);v=smooth(y-j)
    return ((1-u)*hash2(i,j)+u*hash2(i+1,j))*(1-v)+((1-u)*hash2(i,j+1)+u*hash2(i+1,j+1))*v-.5
def normal(n):return n/np.maximum(.001,np.linalg.norm(n,axis=1,keepdims=True))

def stamp(rgb,x,y,r,wax=False):
    x=x/r;y=y/r
    a=arctan2(y,x)
    d=length(x,y)+(sin(5*a)+sin(8*a))*(.017 if wax else 0)
    rgb=mix(rgb,[50,15,19] if wax else [59,23,10],.67*smooth(length(x-.08,y+.15),1.34,.83))
    lum=sat(.6+y*.43-x*.32+.3*soft(d-.79,.13)-.25*smooth(d,.79,1))
    if wax:
        c=ramp([106,15,23],[198,35,28],[255,111,67],lum)
        c=light(c,37*soft(d-.82,.09)-54*soft(d-.63,.06))
        line=np.minimum(np.minimum(abs(abs(x)-.44)+np.maximum(abs(y)-.285,0),abs(abs(y)-.285)+np.maximum(abs(x)-.44,0)),dist(abs(x),y,.44,.285,0,-.05))
        c=light(c,-82*soft(line,.07)+25*soft(line-.12,.046))
    else:
        c=ramp([95,43,14],[214,131,37],[255,225,111],lum)
    c=light(c,90*soft(length(x+.34,y-.49),.245))
    return mix(rgb,c,smooth(d,1.045,.91))

def shade(tag,a):
    u,v,x,y,z,_,_,_,ao,shade,contact=a.T
    p=a[:,2:5]
    n=normal(a[:,5:8]);nx,ny,nz=n.T
    sun=n@np.array([-.49,-.54,.685])
    spec=n@np.array([-.36,-.8,.48])
    dot=sat(.46+.51*sun)
    bounce=sat(np.sum(normal([0,0,1.29]-p)*n,axis=1))
    rad=length(length(x,y),z-1.29)
    glow=bounce**1.7*soft(np.maximum(rad-.24,0),.27)
    grain=noise(x*90+y*73,z*112-x*19)*8+noise(u*143,v*115)*5
    streak=noise(u*20+sin(v*12)*.38,v*3)*14+noise(u*49+sin(v*21)*.49,v*9)*7
    if tag=='ember':
        # A translucent honey colour: concentrated sunlight through the heart,
        # apricot at the silhouette, bright yellow reflected off the brambles.
        X=abs(x)
        f=sat((1.11-((x/.29)**2+((z-1.294)/.302)**2)**.82)*.98-.31*ao+.25*smooth(y,-.185,.025)*soft(z-1.29,.17))
        f+=.32*soft(y,.142)*soft(z-1.29,.187)
        rgb=ramp([235,105,11],[255,199,38],[255,250,171],f)
        rgb=light(rgb,soft(f-.93,.27)*27+grain*.53+streak*.14,[.3,.48,1])
        face=smooth(y,-.04,-.175)
        blush=soft(length((X-.165)*.74,z-1.269),.038)*face
        rgb=mix(rgb,[255,136,36],blush*.66)
        for h,k,r in [(.142,1.267,.009),(.162,1.282,.011),(.18,1.264,.009),(.162,1.248,.007),(.19,1.29,.006)]:
            d=length(X-h,z-k)
            rgb=mix(rgb,[211,90,14],face*.79*smooth(d,r+.003,r-.003))
        # thick tapering worried eyebrows
        t=sat((X-.052)/.099)
        Z=1.455-.048*t-.010*sin(t*pi)+(x<0)*.004
        d=length((X-.052-t*.099)*.86,z-Z)
        r=.011+.005*sin(pi*t)-.006*t
        rgb=mix(rgb,[223,109,13],face*.74*soft(d,r*2))
        rgb=mix(rgb,mix([60,21,31],[118,44,21],smooth(z,Z-r,Z+r)),face*smooth(d,r+.002,r-.002))
        eye=length((X-.102+(z-1.341)*.18)/.044,(z-1.341)/.061)
        rgb=mix(rgb,[182,76,11],face*.78*soft(eye-.98,.16))
        rgb=mix(rgb,[59,21,27],face*smooth(eye,1.058,.938))
        lip=length(x/.027,(z-1.218)/.029)
        rgb=mix(rgb,[203,80,20],face*.93*soft(lip-1,.20))
        return rgb
    if tag.startswith('eye'):
        X=(u-.5)*2;Y=(v-.5)*2;r=length(X,Y)
        rgb=ramp([26,13,32],[55,21,30],[144,57,19],sat(.31-Y*.59))
        rgb=light(rgb,54*soft(r-.774,.14)*sat(-Y+.095)-22*soft(r-.96,.12))
        rgb=mix(rgb,[173,117,90],soft(length(X+.34,Y-.47),.46)*.44)
        rgb=mix(rgb,[255,255,255],smooth(length((X+.208)*.76,Y-.425),.265,.209))
        rgb=mix(rgb,[255,242,186],smooth(length((X-.28)*.8,Y-.18),.092,.048)*.95)
        return rgb
    if tag=='mouth':
        rgb=mix([60,16,26],[125,32,15],1-v)
        return mix(rgb,[251,116,48],smooth(length((u-.53)*.73,v-.01),.35,.28))
    if tag.startswith(('arm','cane','tail')):
        flow=tau*(u+.046*sin(v*7+.3)+.018*sin(v*17+u*5))
        ridge=sin(flow*3+v*4)*.58+sin(flow*5-1.6)*.32+cos(flow*8+1.2)*.15
        val=.185+.71*dot+.142*ridge-.38*ao
        if tag.startswith('cane'):
            val+=.052-.29*smooth(z,1.44,1.623)-.36*smooth(z,1.088,.965)
        # Long brush streaks and a characteristic double groove along each twist.
        strand=(flow/tau*2+.3+.035*sin(20*v))%1
        groove=soft(strand-.24,.037)
        streak+=noise(u*27+.655*sin(10*v)+.13*sin(17*v),v*7)*24
        streak+=(28*soft(strand-.318,.036)-42*groove)*smooth(sin(v*14+u*12.56),-1,.28)
        if tag.startswith('tail'):val+=.28*smooth(v,.38,.95)-.16*(1-v)
        if tag.startswith('arm'):val+=.14*smooth(v,.42,.94)
        rgb=ramp([38,16,45],[110,33,61],[202,76,80],val)
        rgb=light(rgb,streak+grain+spec.clip(0,1)**12*(34+16*ridge),[1,.56,.47])
        rgb=light(rgb,glow*158*(1-.62*smooth(z,1.104,.973)-.73*smooth(z,1.48,1.632)),[1,.55,.081])
        rgb=light(rgb,24*sat(-ny)*soft(z-1.32,.21)*soft(abs(x)-.26,.06),[1,.48,.28])
        rgb=light(rgb,16*sat(-ny)**2*soft(z-.54,.16),[1,.53,.23])
        rgb=light(rgb,23*soft(sun-.93,.08)*smooth(nz,-.1,.6),[1,.59,.31])
        rgb=light(rgb,soft(nz+.05,.4)*sat(ny)**3*20,[.53,.36,1])
        return mix(rgb,[26,10,36],sat((shade*.51+contact*.45)*(1-glow*.61)))
    if tag.startswith('barb'):
        v=1-2*np.maximum(abs(u-.5),abs(v-.5))
        rgb=ramp([142,54,12],[249,141,13],[255,222,83],.02+dot*.77+v*.39)
        return light(rgb,grain+sat(spec)**6*79-19*soft(v,.14)+33*soft(v-.32,.12))
    if tag=='mantle':
        # Brush passes run down individual folded leaves. Seven spines split off
        # little chevrons which end before the rim.
        f=u*7
        w=(f+.095+.026*sin(v*6))%1-.5
        q=np.floor(f+.095+.026*sin(v*6))
        valley=soft(w+.444,.081)+.44*soft(w-.445,.117)
        rib=soft(w,.038)*.86+soft(w-.043,.08)*.46
        vein=soft(((v-.52*abs(w)+.042*sin(9*w)+.096)% .20)-.1,.016)*soft(abs(w)-.18,.14)
        d=dot*.49+smooth(v,.03,.9)*.45+.079*sin(q*5.23)+.065*soft(w,.202)-.42*valley-.39*ao-.03
        d-=.37*smooth(v,.932,1)
        rgb=ramp([18,52,49],[69,121,54],[188,204,53],d)
        flick=noise(f*17+sin(v*6)*.73,v*3)*17
        rgb=light(rgb,grain+flick+streak*.66+rib*39+vein*39-26*soft(w+.048,.024))
        rgb=light(rgb,54*soft(v-.914,.023)+17*soft(v-.86,.14),[1,.88,.39])
        # pairs of sun-bleached gold flecks
        for i,j,r in [(.227,.762,.027),(.294,.72,.016),(-.153,.53,.022)]:
            rgb=mix(rgb,[244,221,85],smooth(length(w-i,v-j-.073*sin(q*4)),r+.009,r-.007)*.76)
        rgb=light(rgb,noise(48*f+4*w*w+sin(v*18),v*7)*11+soft(v-.72,.24)*smooth(sin(f*22+4*v),-.8,.9)*13)
        return mix(rgb,[11,33,35],.60*shade+.47*contact)
    if tag=='lining':
        rgb=ramp([24,37,40],[52,70,30],[164,166,47],.34+.22*dot+.09*cos(tau*u*7)-.3*ao+.38*soft(v,.17))
        return light(rgb,grain+streak+glow*70)
    if tag.startswith(('sprig','sepal')):
        c,tip,side,r,n0=form.meta[tag]
        w=(p-c)@side/r
        rgb=ramp([23,55,48],[79,123,37],[191,211,53],dot*.66+.45*v-.28*ao)
        return light(rgb,grain+streak+42*soft(w,.125)-20*soft(w-.205,.1))
    if tag.startswith('reveal'):
        rgb=ramp([87,34,15],[157,75,22],[232,153,54],dot*.88+v*.14-ao*.26)
        return light(rgb,grain+37*(soft(v-.94,.13)+soft(v-.04,.1)))
    if tag=='sash':
        c,U,V,N=form.meta[tag]
        h=(p-c)@U;k=(p-c)@V
        d=.51+.28*sin((h-.03)*23+k*26)+.084*cos(k*53-h*42)
        arch=.048*(1-smooth(abs(h-.106),0,.106))
        edge=np.minimum.reduce([h,.212-h,.098+arch-k,k+.136])
        a=np.minimum(abs(abs(h-.106)-.075),abs(abs(h-.106)-.01))
        b=np.minimum.reduce([abs(k+.104),abs(k+.028),abs(k+.009),abs(.066+arch-k)])
        rgb=ramp([107,45,22],[205,117,31],[255,201,79],d)
        rgb=light(rgb,57*soft(edge-.006,.004)-58*soft(edge,.003)+32*soft(np.minimum(a,b),.003)+grain)
        for x0,y0 in [(.016,-.07),(.016,.042),(.197,-.02)]:rgb=stamp(rgb,h-x0,k-y0,.012)
        return rgb
    if tag in ('band','socket'):
        gold=tag!='band'
        d=dot*.75+.23*sat(nz+.2)+.09*sin(u*12*pi)-.3*ao
        rgb=ramp([79,32,15],[190,105,30],[255,209,97],d)
        if not gold:
            rgb=mix(rgb,ramp([37,21,37],[92,51,43],[153,92,57],d),.82*smooth(v,.1,.28)*smooth(v,.87,.72))
        for h in [.17,.82]:
            rgb=light(rgb,66*soft(v-h,.036)-39*soft(v-h+.076,.029))
        rgb=light(rgb,sat(spec)**18*67+glow*52+grain*1.43)
        if tag in ('band','socket'):
            count=12 if tag=='band' else 7
            rgb=stamp(rgb,((u*count+.5)%1-.5)*(1.68/count if tag=='band' else .59/count),(v-(.51 if tag=='band' else .28))*.107,.024 if tag=='band' else .016)
        return mix(rgb,[51,20,22],.47*shade+.3*contact)
    if tag=='crook':
        rgb=ramp([29,21,36],[70,45,46],[144,85,51],dot-ao*.28)
        rgb=light(rgb,grain*2.3+streak+sat(spec)**12*114+24*soft(v-.5,.18))
        return light(rgb,soft((u+.028*sin(v*18))% .25-.13,.017)*smooth(noise(u*28,v*20),-.09,.31)*117+37*soft(v-.092,.015))
    if tag.startswith(('sole','well','neck')):
        d=dot*.37+glow*.26+soft(x,.035)*.17-ao*.28
        rgb=mix([45,16,33],[131,43,42],d)
        return light(rgb,grain-contact*18)
    if tag in ('mail','verso','paperedge'):
        rgb=mix([189,124,63],[255,240,183],.33+.74*v-.31*ao+.22*dot)
        if tag=='paperedge':return rgb
        x=abs(u-.5)
        d=v-.39-.96*x
        if tag=='mail':
            rgb=light(rgb,26*soft(d-.042,.034)-105*soft(d+.016,.028)-36*soft(d+.061,.069))
            rgb=light(rgb,-37*soft(v-.48+x,.022)*(d<-.04))
            rgb=stamp(rgb,(u-.5)*1.54,v-.451,.209,True)
        return light(rgb,grain-50*soft(v,.063))
    if tag=='calyx':return light(mix([79,19,28],[189,23,26],dot),grain)
    if tag=='bloom':
        c,U,V,N=form.meta[tag]
        X=(p-c)@U;Y=(p-c)@V
        a=arctan2(Y,X);r=length(X,Y)/.12
        # Arching scallops picked out in vermilion, with a spiral at the heart.
        d=.24+dot*.58-ao*.4
        d+=.073*sin(a*5+.38)+.07*soft(r-.51,.2)
        for R,freq,off in [(.92,5,.4),(.65,4,2.6),(.37,3,1.1)]:
            # Scalloped lower petal tucked under the next petal at the side.
            phase=(a*freq/tau+off+.13*r)%1
            h=r-R+.18*(phase-.55)**2*4+.083*(phase-.5)
            power=smooth(v,.22,.45)
            d+=power*(.27*soft(h-.085,.107)-.61*soft(h+.012,.046)-.12*soft(h+.042,.12))
        d-=soft(((r-a/tau*.33+.055)%.33)-.165,.047)*smooth(r,.48,.21)*.67
        rgb=ramp([106,11,22],[212,30,36],[255,102,48],d)
        return light(rgb,grain+sat(spec)**12*30+streak*.54+smooth(d,.88,1.16)*26-30*contact)
    raise ValueError(tag)
