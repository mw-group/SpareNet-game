"""Brush functions used for the single diffuse bake. Values and ramps in sRGB."""
import numpy as np
from math import pi
from numpy import sin,cos,sqrt,abs,exp
from forms import norm
clip=lambda t:np.clip(t,0,1)
def mix(a,b,t):
    t=np.asarray(t)[...,None]
    return a*(1-t)+np.asarray(b)*t
def bell(x,c,w):
    return exp(-((x-c)/w)**2)
def smooth(t):
    t=clip(t)
    return t*t*(3-2*t)
def ramp(a,r):
    return np.stack([np.interp(a,np.linspace(0,1,len(r)),channel) for channel in zip(*r)],-1)
def tile(x):
    return x-np.floor(x)
def noise(x,y):
    def rand(i,j):
        return tile(sin(i*144.173+j*312.831)*4568.4327)*2-1
    i=np.floor(x);j=np.floor(y)
    t=smooth(x-i);s=smooth(y-j)
    return ((1-t)*rand(i,j)+t*rand(i+1,j))*(1-s)+((1-t)*rand(i,j+1)+t*rand(i+1,j+1))*s
def axis(x,w=.01):
    return clip(.5+x/w)
def ridge(x,w=.012):
    return -bell(x,-w,w*.8)*.31 + bell(x,w,w)*.27
def edge(x,width):
    return smooth(1-abs(x/width))
def seg(x,y,x1,y1,x2,y2):
    a=x2-x1;b=y2-y1;t=clip(((x-x1)*a+(y-y1)*b)/(1e-12+a*a+b*b))
    return np.hypot(x-x1-t*a,y-y1-t*b)
def traced(x,y,pts):
    d=np.full_like(x,1e3)
    inside=np.zeros_like(x,bool)
    for a,b in zip(pts,pts[1:]+pts[:1]):
        d=np.minimum(d,seg(x,y,*a,*b))
        inside^=((a[1]>y)!=(b[1]>y))&(x<(y-a[1])*(b[0]-a[0])/(b[1]-a[1]+1e-10)+a[0])
    return np.where(inside,d,-d)
def path(pts):
    out=[np.array(pts[0])]
    for pp in pts[1:]:
        a=out[-1];b=np.array(pp[:2]);c=np.array(pp[2:])
        out.extend([(1-t)**2*a+2*t*(1-t)*b+t*t*c for t in [.2,.4,.6,.8,1]])
    return out

brass=[[44,23,25],[85,42,25],[138,72,31],[192,118,48],[235,165,72],[255,211,121],[255,249,206]]
steel=[[16,15,24],[31,29,40],[52,51,65],[75,78,93],[108,122,138],[164,177,181],[246,232,200]]
wood=[[38,16,24],[70,27,22],[112,47,27],[154,74,37],[200,112,52],[249,177,87]]
wax=[[102,46,28],[148,70,32],[192,100,36],[225,144,56],[248,183,83],[255,210,125],[255,241,181]]
indigo=[[15,17,33],[27,30,47],[38,45,66],[50,64,89],[71,92,123],[107,126,148],[167,166,157]]
linen=[[57,40,37],[93,71,60],[132,112,91],[170,149,121],[202,182,153],[232,215,184],[255,243,213]]
red=[[48,19,27],[96,19,26],[163,35,29],[219,58,31],[255,152,91]]
glass=[[13,66,95],[19,143,171],[28,204,218],[83,240,242],[176,255,254],[249,255,247]]

def relief(rgb,d,z,grain,sz=1):
    # Raised, cut brass. Model the opposing bevels with a gradient on the distance field.
    gy,gx=np.gradient(d)
    mag=np.maximum(np.hypot(gx,gy),1e-7)
    l=(-gy+.34*gx)/mag
    v=.55+z*.1+grain*.06+l*(.24+.18*bell(d,.025,.045)*sz)-.21*bell(d,.0,.021)
    rgb=mix(rgb,[64,32,20],.82*axis(d+.067,.069))
    return mix(rgb,ramp(v,brass),axis(d,.055))
def insignia(rgb,x,y,grain):
    # Flame, pointed counterform and hanging drop. Only evaluate the local stamp.
    mask=(abs(x)<1.3)&(abs(y)<1.35)
    if not mask.any():return rgb
    i,j=np.where(mask)
    sel=np.s_[max(0,i.min()-2):i.max()+3,max(0,j.min()-2):j.max()+3]
    x,y,grain=x[sel],y[sel],grain[sel]
    x=x+.009*grain
    pts=path([(0,1.15),(-.57,.79,-.36,.39),(-.59,.4,-.58,.69),(-1.1,.04,-.45,-.17),(-.06,-.20,0,-.41),(.16,-.17,.45,-.17),(1.1,.04,.58,.69),(.59,.41,.36,.39),(.48,.73,0,1.15)])
    cut=path([(0,.54),(-.51,.12,0,-.19),(.51,.12,0,.54)])
    drop=path([(0,-.22),(-.04,-.52,-.20,-.77),(-.34,-1.12,0,-1.12),(.34,-1.12,.2,-.77),(.04,-.52,0,-.22)])
    d=np.maximum(np.minimum(traced(x,y,pts),-traced(x,y,cut)),traced(x,y,drop))
    rgb[sel]=relief(rgb[sel],d,y,grain)
    return rgb
def rivet(rgb,x,y,r=1,slot=False,base=brass):
    x=x/r;y=y/r
    d=np.hypot(x,y)
    rgb=mix(rgb,[45,24,21],.92*axis(1.24-d,.26))
    l=.46+y*.30-.12*x+.42*bell(x,-.35,.29)*bell(y,.34,.26)+.32*bell(d,.90,.10)
    if slot:l+=ridge(x*.72+y*.67,.13)*edge(d,.9)*2.5
    return mix(rgb,ramp(l,base),axis(1-d,.18))
def dial(x,y):
    r=np.hypot(x,y)
    a=np.arctan2(x,y)
    grain=noise(x*35,y*35)
    light=.79-.29*r**3+.08*y+.035*grain
    c=ramp(light,[[81,44,33],[178,127,67],[232,198,133],[252,237,191],[255,253,225]])
    c=mix(c,[111,38,24],.86*axis(a-1.04,.02)*axis(2.29-a,.02)*axis(.85-r,.02)*axis(r-.61,.02))
    ink=np.array([48,28,31])
    for i in range(-16,17):
        ang=i*pi/24
        major=i%4==0
        d=seg(x,y,.82*sin(ang),.82*cos(ang),(.59 if major else .71)*sin(ang),(.59 if major else .71)*cos(ang))
        c=mix(c,[255,215,145] if i>=8 else ink,axis((.030 if major else .011)-d,.017))
    for rr,w in [(.86,.016),(.51,.005),(.92,.022)]:
        c=mix(c,ink,axis(w-abs(rr-r),.022))
    c=mix(c,ramp(.29+y*.18+bell(r,.975,.017)*.35,brass),axis(r-.93,.018))
    # pointer with dark offset shadow and a small counterweight
    u=x*.79-y*.613;v=y*.79+x*.613
    h=(.09-.097*v)-abs(u)
    c=mix(c,ink,.66*axis(h+.016,.016)*axis(v+.28,.02)*axis(.81-v,.02))
    c=mix(c,ramp(.47+.25*np.sign(u),red),axis(h,.014)*axis(v+.26,.015)*axis(.80-v,.02))
    c=rivet(c,x,y,.145,False,steel)
    c=rivet(c,x,y,.080,False,red)
    for s in [-1,1]:
        c=mix(c,ink,.65*edge(seg(x,y,s*.11,-.63,s*.35,-.57),.025))
    c=mix(c,ink,axis(.06-abs(x)-abs(y+.63)*.55,.015))
    return c
def energy(x,y,light):
    a=noise(x*3,y*3)
    b=noise(x*6+a,y*5+a)
    c=noise(x*13,y*15+b)
    electric=bell(b+.42*a+.14*c,0,.10)
    return ramp(light+.19*a+.13*b+.05*c+.28*electric,glass)
def optic(x,y):
    r=np.hypot(x,y)
    z=np.arctan2(y,x)
    lum=.93-.64*r**1.5+.09*sin(6*z+8*r)*r+.24*bell(r,.86,.045)+.3*bell(r,.98,.017)
    rgb=energy(x,y,lum)
    return mix(rgb,[239,255,255],bell(r,.73,.034)*bell(y,.5,.42)*.88)
def disk(style,u,v):
    x,y=2*u-1,2*v-1
    r=np.hypot(x,y)
    a=np.arctan2(x,y)
    if style=='dial':return dial(x,y)
    if style=='lens':return optic(x*.43,y*.43)
    if style=='bead':return ramp(1-.27*r,brass)
    if style=='tip':return ramp(.64-.22*r+.11*y,wax)
    if style=='clothend':return ramp(.18+.08*noise(x*3,y*3),indigo)
    if style in ('pommel','bronze','lockback','silver'):
        rgb=ramp(.31+.15*y+ridge(r-.79,.06)+.19*bell(r,.93,.045)+.047*cos(a*12),steel if style=='silver' else brass)
        if style=='lockback':rgb=insignia(rgb,x*1.7,y*1.82,noise(x*12,y*15))
        return rgb
    return ramp(.01+.095*r,steel)

def fabric(u,v,a,l,grain,cloud,brush):
    t=v*pi*2
    col=.185+.43*l+.033*cloud+.040*brush+.022*grain
    col+=.09*sin(t*5+3*u)*sin(t*2+u)-.16*bell(a,8.1,.45)
    col-=.105*bell(u,.12,.22)
    # broad broken sweeps of cloth folding into binding, then shorter pinched creases
    for k,(at,width,amp,freq,rot) in enumerate([(.26,.047,.031,2,2),(.38,.048,.065,1,5),(.53,.035,.046,2,4),(.60,.024,.03,3,0),(.674,.029,.030,2,1),(.707,.018,.046,1,2),(.753,.027,.036,2,1),(.812,.017,.022,3,3)]):
        f=u-at+amp*sin(freq*t+rot)+.009*sin(5*t-rot)+.003*brush
        g=clip(.43+.59*cos(3*t+k)+.21*sin(5*t+rot))
        col+=g*(.8*ridge(f,width*.63)+.054*bell(f,width,width*1.6))
    seam=abs(v-.19)-.031
    col+=ridge(seam,.004)+.06*edge(seam,.046)
    col+=.14*edge(seam-.011,.004)*smooth(sin(u*278))
    # fine woven twill
    col+=.012*cos(t*110+u*796)
    pleat=sin(t*4+2*u)+.23*sin(t*9+1.2*u)
    col+=.066*pleat*bell(u,.41,.27)+.045*bell(pleat,.83,.21)*bell(u,.43,.18)
    col+=.045*bell(v,.286,.035)*bell(u,.41,.27)
    col+=.053*bell(v,.518,.056)*bell(u,.63,.26)
    col+=.59*ridge(u-.256+.046*sin(t+.42),.005)*bell(v,.5,.6)
    rgb=ramp(col,indigo)
    warm=clip(l-.6)*bell(v,.36,.11)*(.22+brush*.16)*(.14+.86*u)
    rgb=mix(rgb,[255,162,67],warm)
    for k in range(3):
        rgb=rivet(rgb,(u-.77+.052*k)*385,(v-.19)*249,7.2,False)
    t0=a+.12*sin(3*t+.6)+.055*brush
    cuff=.086+.596*l+.04*cloud+.022*grain+.028*brush
    cuff+=ridge(t0-9.54,.20)+.2*bell(t0,9.32,.12)+ridge(t0-11.52,.26)*.8
    cuff+=.19*bell(t0,13.74,.34)-.26*clip((a-14)/1.2)-.16*clip(a-15)
    cuff+=.047*sin(t*5+u*38)+ridge(t0-12.95,.1)*.56
    cuff+=.15*bell(t0,10,.09)*smooth(sin(t*47))
    cuff+=.7*ridge(a-10.31,.11)+.7*ridge(a-13.17,.13)
    rgb=mix(rgb,ramp(cuff,linen),axis(t0-8.90,.24))
    return rgb
def flesh(data,u,v,p,n,a,l,grain,cloud,brush):
    style=data['style']
    spec=clip(n@norm([.43,-.36,.82]))
    lum=.22+.51*l+.025*cloud+.015*grain+.014*brush
    lum+=.15*spec**6+.16*spec**30+.07*clip(-n[...,1])**5
    if style=='palm':
        lum-=.33*bell(u,0,.16)
        # soft dorsal tendons running from wrist into knuckles
        for y in [.094,.195,.305,.412]:
            x=(v-.25)-(y-.25)*(.38+.62*u)+.011*cloud
            lum+=bell(x,0,.025)*bell(u,.8,.29)*.13-.062*bell(x,-.037,.022)*bell(u,.82,.28)
        lum+=.11*bell(u,.88,.14)*bell(v,.26,.22)+.08*bell(v,.45,.041)*bell(u,.43,.22)
        lum+=.042*sin(v*13*pi+u*6)
        for i0 in [.13,.225,.327,.415]:
            joint=bell(u,.946,.081)*bell(v,i0,.032)
            lum+=joint*.16
            lum+=.135*bell(u,.954,.036)*bell(v,i0+.011,.013)
            lum-=.061*bell(u,.92,.065)*bell(v,i0-.04,.012)
        return ramp(lum,wax)
    thumb=style=='thumb'
    center=0. if thumb else .25
    d=tile(v-center+.5)-.5
    lum+=.18*bell(d,-.022,.078)*bell(u,.53,.48)
    lum+=.10*bell(u,.94,.19)-.07*bell(u,0,.135)
    lum+=.04*bell(d,.12,.025)*bell(u,.61,.31)
    for joint in ([.55] if thumb else [.39,.68]):
        k=u-joint-.03*cos(2*pi*d)+.015*cloud
        lum+=ridge(k,.019)*(.21+.50*bell(abs(d),.48,.15))
        lum+=bell(k,-.056,.042)*bell(d,.035,.12)*.09
    c=ramp(lum,wax)
    # rounded nails painted as thin amber wax with pale crescent and cuticle
    x=(u-.843)/(.125 if thumb else .115)
    y=d/.081
    f=(abs(x)**2.9+abs(y)**2.4)**.38
    c=mix(c,ramp(lum-.174,wax),axis(1.19-f,.21))
    hl=bell(y,-.45,.23)*bell(x,-.12,.86)*.25
    c=mix(c,ramp(lum+.012+hl+.11*bell(f,.91,.125),wax),axis(.99-f,.20))
    return c

def metalwork(data,u,v,a,i,q,p,n,sn,light,grain,cloud,brush):
    kind=data['style'];key=data['key']
    f=p[...,1];z=p[...,2];x=p[...,0]
    side=abs(n[...,0]);up=n[...,2];back=-n[...,1]
    tags=np.array(data['tags'])[i]
    # warm edge kick, sky reflection and coal-dark bounce line
    bend=.035*cloud+.016*brush+.007*grain
    g=up+bend
    face=.38*up+.37*back+.10*n[...,0]
    broad=bell(g,.59,.22)*.24+bell(g,-.44,.26)*.12
    stripes=bell(g,.705,.043)*.27+bell(g,.41,.030)*.105-.13*bell(g,-.13,.11)+.145*bell(g,-.61,.045)
    reflection=bell(g,.93,.08)*.11+bell(g,.12,.16)*.07
    glint=clip(n@norm([.41,-.52,.75]))**18
    base=.374+face*.47+.092*back**4+.072*abs(back)**4
    base-=.14*clip((up-.78)/.22)
    base+=.023*grain+.036*cloud+.037*brush+glint*.29
    base+=broad+stripes+reflection
    # slightly battered turned ridges
    dj=abs(np.sum(n*sn,-1))
    base+=.13*clip((1-dj)*6)
    base+=.025*noise(u*95,v*12)+.17*clip((noise(u*52+cloud*.1,v*74)+grain*.24-.78)*3)
    if kind in ['drum','double','barrel','lock','fore','stock','handle']:
        xyz=data['xyz']
        d=np.linalg.norm(np.diff(xyz,axis=0),axis=-1).mean(1)
        length=d[i]
        seam=np.minimum(q,1-q)*length
        boundary=np.r_[True,np.array(data['tags'][1:])!=np.array(data['tags'][:-1]),True]
        bound=np.where(q<.5,boundary[i],boundary[i+1])
        base+=bound*(-.24*bell(seam,0,2.4)+.14*bell(seam,3,1.7))
    gold=base+.065*(tags=='gold')-.035*(tags=='bronze')
    if kind in ('barrel','double','drum','vial'):
        # engraved nib lines and little brass lozenges
        band=tags=='gold'
        trim=bell(q,.32,.085)+bell(q,.71,.08)
        gold+=band*(.088*trim-.088*bell(q,.52,.12))
    gray=base-.11+.1*(tags=='silver')-.19*(tags=='black')
    if kind=='double':
        theta=np.arctan2(z-70,abs(x)-32)
        gray+=.055*sin(theta*5)+.07*bell(z,94,2)
        dx=np.minimum(abs(f-122),abs(f-525))
        gray+=.055*sin(.33*dx+.26*(z-76))*edge(z-69,23)*edge(dx,54)
        gray-=.24*clip((15-abs(x))/11)
    if kind=='barrel':
        gray+=.065*np.cos(v*2*pi*8)
        gray+=.15*bell(z,82,1.3)-.12*bell(z,80,1.6)
    if kind=='lock':
        # scallops of six chambers and deep indented cylinder stop cuts
        y=tile(6*v)-.5
        d=np.sqrt((np.maximum(0,abs(f-62)-19)/9)**2+(y/.263)**2)
        gray+=axis(1-d,.11)*(-.29+.2*y)+ridge(d-1,.135)*1.13
        gray+=.14*bell(abs(y),.46,.07)
        gray+=ridge(f-24,1.4)
    if kind in ('rail','metal','guard'):
        gold+=.10*sin(v*8*pi)
        gray+=.115*sin(v*8*pi)
    c=mix(ramp(gold,brass),ramp(gray,steel),np.isin(tags,['steel','silver','black']))
    if 'wood' in data['tags']:
        # Walnut figure follows the sweep of stock, oiled wear, checkered palm pad
        v0=tile(v*2)-.5
        b=v0*17+u*.54+noise(u*3,v*10)*1.2+noise(u*6,v*30)*.17+.29*sin(u*14+v*20)
        woodgrain=sin(b*4.9)+.6*sin(11*b+2)+.36*sin(24*b+cloud)
        value=base*.69+.137+.058*woodgrain+.045*brush
        value-=.21*bell(bell(v0,0,.21)*bell(u,.33,.23),.35,.084)
        if kind=='stock':
            y=abs(v0)-(.142+.026*sin(6*u))
            t=np.maximum(y,np.maximum(.123-u,u-.644))
            value+=ridge(t,.011)*.9+.067*edge(t,.018)
            value+=.065*clip(-t*14)*sin(241*u+v*92)*sin(221*u-v*92)
        if kind=='fore':value+=ridge(abs(v0)-.163,.015)
        c=mix(c,ramp(value,wood),tags=='wood')
    if kind=='drum':
        # Engraved shoulder and flame maker's stamp
        c=insignia(c,(f-1)/29,(z-59)/40,cloud)
        # Wing of the wick on the bell
        X=(f-350)/55
        Y=(z-65)/50
        valid=(abs(X)<1.3)&(abs(Y)<1.5)
        ind=np.where(np.any(valid,axis=0))[0]
        sl=np.s_[:,ind.min()-1:ind.max()+2]
        X,Y=X[sl],Y[sl]
        wing=path([(-.96,.04),(-.48,.07,-.21,.4),(-.19,.18,-.35,.08),(.34,.26,.63,.85),(.92,.14,.39,-.04),(-.12,-.22,-.47,-.19),(.24,-.34,.58,-.15),(.29,-.82,-.41,-.44),(-.82,-.2,-.96,.04)])
        drop=path([(.62,-.22),(.56,-.46,.42,-.72),(.32,-1.05,.62,-1.06),(.9,-1.03,.79,-.73),(.69,-.5,.62,-.22)])
        field=np.maximum(traced(X,Y,wing),traced(X,Y,drop))
        c[sl]=relief(c[sl],field,Y,cloud[sl])
        for yy in [-56,60]:
            for zz in [41,95]:
                c=rivet(c,f-yy,z-zz,4.8)
        lens=optic(x/78,(z-65)/78)
        t=tile((f-96)/35)
        shade=.42+.18*bell(g,.4,.7)+.31*bell(g,.52,.13)+.18*bell(g,-.26,.085)
        core=energy(f/65,z/65,shade)
        loop=clip(1-abs(t-.5)*9)
        core=mix(core,ramp(gray+.09+ridge(t-.52,.05),steel),axis(loop-.25,.23))
        c=mix(c,lens,tags=='litlens')
        c=mix(c,core,tags=='litcore')
    elif kind=='vial':
        shoe=.57+.22*bell(x,34,6)-.12*bell(abs(f),16,6)+.058*cloud
        shoe+=.21*bell(z,141,1.6)-.12*bell(z,144,1.7)
        c=mix(c,ramp(shoe,brass),clip(1-(a-1)*3))
        shade=.42+.13*bell(z,178,17)+.29*bell(x,42,2.9)+.21*bell(x,25,1.5)-.26*bell(z,151,6)-.26*bell(z,201,6)
        core=energy(x/37+f/47,z/51,shade)
        c=mix(c,core,tags=='litvial')
    elif key=='hammer':
        c=mix(c,ramp(.36+light*.38+.04*cloud+.08*cos(u*126),steel),axis(u-.71,.022))
    elif kind=='cable':
        line=.36+.24*light+.22*bell(v,.32,.054)+.21*bell(v,.81,.04)+.03*cloud
        line+=.19*bell(v,.29,.016)+.055*bell(u,.23,.12)
        c=mix(c,ramp(line-.18*bell(u,.015,.05)-.18*bell(u,.89,.06),red),tags=='red')
    elif kind=='stock':
        c=insignia(c,(f+12)/33,(z-40)/35,cloud)
        for yy in (-42,29):c=rivet(c,f-yy,z-31,6,True,steel)
        c=insignia(c,(f+242)/39,np.where(v<.5,v0,-v0)/.19,cloud)
    elif kind=='fore':
        c=rivet(c,f-92,z-12,13,True,steel)
        c=rivet(c,f-124,z-12,6)
    elif kind=='lock':
        c=rivet(c,f+24,z-30,11,True,steel)
        c=insignia(c,(f-122)/15,(z-46)/27,cloud)
    elif kind in ('barrel','double'):
        # paired scribed lines and short feather cuts almost lost in the bluing
        s=(f-558)/75 if kind=='double' else (f-270)/43
        y=abs(z-(70 if kind=='double' else 63))
        stroke=bell(y,15-.04*(s*10)**2,1.45)*edge(s,1)
        c=mix(c,ramp(.47+.07*cloud,brass),stroke*.93)
        rib=bell(y,11,1.4)*edge(s,.86)
        c=mix(c,ramp(.23+.07*cloud,steel),rib*.79)
        if kind=='double':
            c=mix(c,ramp(.43+.11*sin(v*34)+.11*cloud,brass),axis(6-abs(x),2)*axis(z-79,3))
        else:
            c=mix(c,ramp(.38+.13*cloud,steel),axis(4-abs(x),1)*axis(z-76,2))
        t=f-(201 if kind=='barrel' else 109)
        h=z-(63 if kind=='barrel' else 70)
        # etched wings
        y=abs(h)
        lines=np.minimum(seg(t,y,-25,0,19,9),seg(t,y,-20,7,4,11))
        diamond=abs(t+8)*.63+y
        c=mix(c,ramp(.6+.15*cloud+.23*bell(h,6,4),brass),clip(1.42-lines*.68)*.88)
        c=mix(c,ramp(.6+.2*cloud,brass),axis(4-diamond,1.4))
        if kind=='double':
            for yy in [197,455]:
                c=rivet(c,f-yy,z-66,6,True)
    elif kind=='handle':
        c=insignia(c,(v0)/.155,(u-.42)/.25,cloud)
    elif kind=='rail':
        c=rivet(c,(u-.5)*120,(v-.25)*48,4)
    return c
