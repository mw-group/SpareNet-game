# Painted lighting for the unlit renderer. Work in sRGB brush values.
# Each chart has its own local coordinates; the rails measure 1,000 paint units.
import numpy as np
from numpy import sin as sn,cos as cs, exp, sqrt as rt, maximum as mx, minimum as mn, hypot as hyp
from math import pi
def sat(a):return np.clip(a,0,1)
def fade(a,b,x):
    f=sat((x-a)/(b-a));return f*f*(3-2*f)
def band(a,b,x,aa=1):
    return fade(a-aa,a+aa,x)*fade(b+aa,b-aa,x)
def ridge(x,w):return exp(-np.minimum(60,(x/w)**2))
def mix(a,b,f):
    f=sat(f)[...,None];return a*(1-f)+b*f
def color(rgb,f=1):return np.array(rgb,np.float32)*np.asarray(f)[...,None]
def ramp(x,keys):
    return np.stack([np.interp(x,[k[0] for k in keys],[k[1][i] for k in keys]) for i in range(3)],-1).astype('f')
def grad(x,*keys):return np.interp(x,*zip(*keys)).astype('f')
def rect(x,y,w,h,r):
    a=abs(x)-w+r;b=abs(y)-h+r
    return hyp(mx(a,0),mx(b,0))+mn(mx(a,b),0)-r
def noise(x,y,s):
    table=np.random.default_rng(s).uniform(-1,1,size=(256,256)).astype('f')
    a=np.floor(x);b=np.floor(y)
    fx=fade(0,1,x-a);fy=fade(0,1,y-b)
    a=a.astype('i')%255;b=b.astype('i')%255
    return (1-fy)*(table[a,b]*(1-fx)+table[a+1,b]*fx)+fy*(table[a,b+1]*(1-fx)+table[a+1,b+1]*fx)
def n(x,y,i): return noise(x,y,seed+i)
def spice(x,y):
    return n(x*.5,y*.5,1)*.65+n(x*.23,y*.23,2)*.55+n(x*.08,y*.08,3)*.7
def walnut(x,y,flow=1):
    # Cathedral grain with combed filaments, travelling in the direction of the cut.
    u=x+10*n(x/97,y/42,35)
    v=y+flow*(14*n(x/120,y/63,6)+5*n(x/72,y/34,0)+3*n(x/39,y/25,8)+1.2*n(x/16,y/14,9))
    a=v*.55+3*n(u/185,v/18,1)+1.5*n(u/90,v/12,13)+.30*n(u/18,v/5,14)
    cloud=13*n(u/127,v/21,11)+9*n(u/42,v/11,12)+7*n(u/250,v/39,7)
    veins=(3*cs(a)+3*cs(.45*a)+3*cs(1.7*a)-12*fade(.47,.97,sn(a))+9*fade(.7,1,sn(a+.85)))
    pores=6*n(u/24,v/2,18)+3*n(u/10,v/1.1,19)-11*fade(.49,.86,n(u/11,v/2.6,20))
    return (cloud+veins+pores+3*spice(x,y))
def wood(rgb,x,y,amount=1,flow=1):
    grain=walnut(x,y,flow)
    return rgb+color([1,.59,.31],grain*amount)
def patina(x,y):
    return n(x/10,y/10,19)*5+n(x/3,y/3,9)*5+spice(x,y)*7-24*fade(.53,.84,n(x/4,y/4,3))
def brass(x,y,f):
    # Broad reflections in old gold, broken by the fine pits in the casting.
    f=f+patina(x,y)*.002
    return ramp(f,[(0,[57,26,24]),(.20,[103,49,23]),(.38,[162,88,33]),(.58,[206,134,52]),(.75,[241,177,71]),(.91,[255,211,129]),(1.1,[255,246,201])])+color([1,.9,.6],patina(x,y)*.5)
def wear(x,y,z,wide=1):
    # the occasional gouge along the hand rest
    var=n(x/42,y/13,22)*.58+n(x/16,y/7,23)*.52+n(x/5,y/4,24)*.49+.21*spice(x,y)
    return fade(.04,.39,var+.15-abs(z)*.115/wide)
def cutline(img,y,k,w=2):
    img=mix(img,[42,14,16],ridge(y-k,w)*.94)
    return img+color([114,70,36],ridge(y-k-w*1.4,w*.54)*.79)
def screw(img,x,y,r,angle):
    d=hyp(x,y)
    m=brass(x,y,.52-y*.39/r+x*.21/r+.37*ridge(d-r*.83,1.1)-.36*ridge(d-r*.6,.91))
    m+=color([96,72,41],ridge(hyp(x+r*.17,y+r*.33),r*.42))
    m=mix(m,[70,33,21],ridge(x*sn(angle)+y*cs(angle),1.63)*fade(r*.84,r*.67,d))
    img=mix(img,[59,24,17],fade(r+2.5,r-.1,d))
    return mix(img,m,fade(r+.2,r-.9,d))
def railcolor(u,v):
    x=u*1000;y=v*275
    edge=mn(x,1000-x)
    b=ramp(y,[(0,[30,14,20]),(13,[46,20,21]),(25,[83,35,21]),(31,[56,23,18]),(34,[59,24,23]),(36,[132,59,28]),(39,[196,112,54]),(41,[138,63,30]),
              (55,[111,43,23]),(76,[120,51,26]),(111,[130,55,25]),(126,[140,62,28]),(131,[164,82,37]),
              (137,[198,113,55]),(142,[173,89,39]),(146,[134,56,26]),(155,[88,32,18]),(175,[83,30,21]),(208,[102,40,20]),(218,[142,67,26]),(224,[125,50,20]),(234,[55,19,16]),(241,[30,12,17]),(247,[46,15,17]),(258,[119,50,21]),(264,[67,22,16]),(275,[36,14,19])])
    light=sn(.013*x+.8*seed+.004*y)*.5+.5
    b=wood(b,x,y,1.03,.93)
    b+=color([14,9,4],(light-.5)*1.55)
    b+=color([31,23,16],ridge(x-263-1.9*(y-86),96)*band(34,132,y)+.65*ridge(x-711-1.75*(y-86),42)*band(34,132,y))
    b+=color([79,52,31],ridge(y-138.5,2.4)*(.36+.56*light+.17*n(x/23,y/6,1)))
    b+=color([62,38,24],ridge(y-219,1.8)*(.30+.34*light))
    b+=color([51,32,21],ridge(y-257,1.7))
    b=mix(b,[246,156,74],wear(x,y,y-137,1.18)*.75+wear(x,y,y-218,.55)*.59+wear(x,y,y-39,.47)*.45)
    b+=color([56,44,31],ridge(y-139+.6*n(x/29,y/18,6),1.5)*fade(-.36,.75,n(x/32,y/12,7)+.3))
    b+=color([32,20,18],ridge(x-443+.68*y,50)*ridge(y-102,40))
    b=mix(b,[36,10,16],.14*ridge(y-94,65)+.085*ridge(y-206,45))
    b+=color([52,32,18],wear(x,y,y-138,1.2)*ridge(y-138,2.6))
    # Inlaid brass filaments framing the hardwood and a narrow ebony stringer
    for k in (49,121):
        b=mix(b,[58,18,14],ridge(y-k,2.15))
        b=mix(b,[235,158,68],ridge(y-k-.34,1.05)*(.69+.18*light+.13*n(x/52,y/4,1)))
    b=mix(b,[45,14,19],ridge(y-210,2.1))
    b=mix(b,brass(x,y,.52+.3*light),band(248,254,y,.8))
    # Shell sights with a brass keyline, dark setting and two-tone facets
    for center in (190,500,810):
        a=x-center;c=y-92
        d=abs(a)+abs(c)*.78
        b=mix(b,[49,16,13],fade(15.2,11.7,d)*.87)
        b=mix(b,brass(x,y,.62+.32*sn(c*.19)),fade(12.7,11,d))
        b=mix(b,[92,46,23],fade(10.6,9.3,d))
        shell=color([247,229,183],1+.10*sn((a+c*.6)*.21)+.034*n(x/2,y/4,1)) + color([3,8,15],1-c/10)
        b=mix(b,shell,fade(9.4,7.6,d))
    # Little scuffs in the varnish
    rng=np.random.default_rng(seed+2)
    for a,c,s in zip(rng.uniform(14,986,44),rng.choice([137.,42.,115.,66.,214.],44)+rng.normal(0,7,44),rng.uniform(-1,1.2,44)):
        q=(x-a)*s+(y-c)
        b+=color([55,36,17],(ridge(q,.89)-.76*ridge(q+1.45,.9))*ridge(x-a,rng.uniform(2,8)))
    return mix(b,[35,13,15],.64*ridge(edge,3)+.185*ridge(edge,20))
def gild(b,field,x,y,light=0):
    b=mix(b,[44,13,15],fade(3,.55,field)*.86)
    b+=color([77,32,13],ridge(field-3,1.3)*.63)
    gold=brass(x,y,.72+.1*sn(x*.08+y*.03)+light+.20*ridge(field+1.3,1.15))
    return mix(b,gold,fade(.72,-.64,field))
def motif(b,x,y):
    # a fan of rays, a brass sunrise and two sprays of leaves
    a=abs(x)
    d=hyp(x,y)
    theta=np.arctan2(a,-y)
    angle=(theta+.157)%(pi/10)-pi/20
    length=70+10*cs(theta*10)+2*cs(theta*20)
    ray=mx(abs(angle)*d-(4.4-3.7*sat((d-45)/55)),mx(39-d,d-length))
    sun=mx(d-34,y-1)
    shape=mx(mn(ray,sun),y-1)
    curve=-.43*(a-92)-18+.00125*(a-150)**2
    stem=mx(abs(y-curve)-1.4,mx(86-a,a-252))
    for i in range(6):
        cx=97+26*i
        cy=-.43*(cx-92)-18+.00125*(cx-150)**2
        slope=-.43+.0025*(cx-150)
        for sign in (-1,1):
            phi=math.atan(slope)+sign*.49
            ca=math.cos(phi);sa=math.sin(phi)
            p=(a-cx)*ca+(y-cy)*sa
            q=-(a-cx)*sa+(y-cy)*ca
            l=37 if i<5 else 25
            fq=p/l
            leaf=mx(abs(q-sign*2.2*sn(pi*fq))-4.55*sat(sn(pi*sat(fq)))**.78,mx(-p,p-l))
            stem=mn(stem,leaf)
    shape=mn(stem,shape)
    b=gild(b,shape,a,y,.1*cs(5*theta)-.10*sn(d*.15))
    return b
def skirt(u,v):
    x=1000*u;y=v*220
    edge=mn(x,1000-x)
    b=ramp(y,[(0,[34,13,19]),(21,[52,18,19]),(48,[68,24,22]),(96,[92,33,21]),(146,[120,45,19]),(155,[99,31,17]),(160,[68,21,17]),(170,[142,59,24]),(176,[183,85,32]),(180,[119,44,21]),(192,[80,25,17]),(200,[60,19,19]),(220,[35,12,16])])
    au,ar=np.array(arch).T
    ix=np.clip(np.searchsorted(au,u),1,len(arch)-1)
    r0,r1=ar[ix-1],ar[ix]
    t=(y-23)/137
    f=(u-au[ix-1])/(au[ix]-au[ix-1])
    depth=(139-mx(r0,r1))*t+abs(r1-r0)*mx(0,t-np.where(r1>=r0,f,1-f))
    depth=np.where(y<=23,y-23,np.where(y>=160,y-21-np.interp(u,au,ar),depth))
    b=wood(b,x,depth+13*sn(x*.014),.8,1.5)
    b+=color([1,.5,.27],18*cs(x/64)*ridge(y-146,73))
    b+=color([60,44,16],ridge(y-175,2.2))
    b=mix(b,[244,155,74],.56*wear(x,y,y-175))
    b=mix(b,[56,17,14],ridge(y-148,3))
    b=mix(b,brass(x,y,.57+.24*cs(x/91)),ridge(y-148.5,1.9))
    b=cutline(b,y,192)
    b=motif(b,x-500,depth-90)
    b=mix(b,[40,14,18],.28*ridge(y-17,44))
    b=mix(b,[34,12,18],.44*ridge(edge,16)+.31*ridge(edge,4))
    return b
def post(u,v):
    x=u*630;y=293+497*v
    a=u*(2*pi)
    # Turned stock, ground shadow, and the shadows cast by each bead
    b=ramp(y,[(293,[33,12,18]),(308,[54,17,16]),(312,[97,37,20]),(322,[99,34,19]),(328,[65,21,17]),
              (338,[37,12,15]),(353,[54,17,19]),(360,[85,29,18]),(367,[156,63,24]),(373,[110,34,20]),
              (384,[45,13,15]),(388,[65,21,15]),(407,[132,53,23]),(423,[158,66,30]),(440,[127,46,19]),
              (502,[99,34,17]),(592,[75,27,19]),(625,[44,13,18]),(657,[37,11,14]),(678,[58,18,14]),
              (711,[101,38,18]),(733,[96,30,18]),(755,[42,13,17]),(790,[25,10,16])])
    side=.36*cs(a-pi+.29)+.34*sn(4*a-.5)+.25*sn(2*a+1.8)-.34*cs(a+.54)
    glint=.71*ridge(cs(a-.02)+.934,.091)+.36*ridge(sn(a+.26)-.98,.18)+.5*ridge(sn(a-.2)+.98,.16)
    b=wood(b,y,x,.75,.86)
    b+=color([28,14,9],side)
    b+=color([64,34,17],glint*(.38+.5*ridge(y-424,27)+.6*ridge(y-715,22)))
    for k,m in [(312,60),(366,97),(388,37),(423,68),(627,51),(721,32)]:
        b+=color([m,m*.61,m*.36],ridge(y-k,2.1 if k!=423 else 6.7)*(.31+glint))
    b=cutline(b,y,334,2)
    b=cutline(b,y,355,2)
    # Ten carved reeds, visually tapering as they meet the bead
    dx=((x+31.5)%63)-31.5
    w=26*rt(sat((y-396)/36))*rt(sat((625-y)/34))
    flute=mx(abs(dx)-w,mx(396-y,y-625))
    m=fade(2,-2,flute)
    b=mix(b,[43,12,15],(1-m)*band(393,630,y,9)*(.40+.56*ridge(flute-3,4)))
    b+=color([115,62,30],ridge(flute+2.7,2)*(.6-.27*sn(dx*.1))*m)
    b+=color([90,49,30],ridge(dx+10,5)*(.11+glint+.17*sn(y*.02))*m)
    b+=color([84,64,40],ridge(dx+5,10)*ridge(y-425,13)*(.26+glint))
    b+=color([67,46,20],ridge(dx+8,2.5)*ridge(y-429,32)*glint)
    b+=color([50,27,9],wear(x,y,y-315,.9))
    # Brass anklet and bell-shaped ferrule
    mirror=.12*sn(4*a+.8)+.09*cs(9*a)+.09*cs(6*a+y*.025)+.05*sn(12*a)+.37*glint
    f=grad(y,(625,.12),(631,.46),(636,.96),(641,.60),(652,.40),(655,.63),(659,.25),(664,.10),
           (738,.14),(743,.53),(748,.99),(752,.69),(757,.31),(762,.21),(765,.61),(776,.41),(780,.63),(785,.24),(790,.02))
    k=brass(x,y,f+mirror-.36*ridge(y-759,1.5)-.23*ridge(y-642,1.3))
    b=mix(b,k,band(629,664,y)+fade(738,741,y))
    b=mix(b,[29,12,15],.72*fade(775,790,y)+.52*fade(310,295,y))
    # The centre of the frame occludes the overhead pool light.
    inside=fade(-.48,.89,cs(a-.46))
    b=mix(b,[22,9,16],.59*inside+.12*ridge(y-550,152)+.12*ridge(y-345,53))
    b+=color([64,34,18],ridge(y-425,3.1)*ridge(dx+6,7)*glint)
    b+=color([38,25,12],ridge(y-366,1.4)*glint)
    b=mix(b,[18,9,16],.44*fade(752,789,y))
    return b
def cap(u,v,C):
    x=u*300-116 if C else u*232-116
    y=184-v*(300 if C else 109)
    a=x-47 if C else x
    q=y-(47 if C else 91)
    r=66 if C else 64
    arc=hyp(a,q)-r
    # outer perimeter of the solid brass horseshoe
    edge=130-hyp(mx(x-43,0),mx(y-43,0)) if C else 173-y
    cut=mn(116+x,116+y) if C else 116-abs(x)
    hemi=mn(y-75,x-75) if C else y-75
    if C:hemi=mx(y-75,x-75)
    t=(x+.65*y)
    f=.57+.12*sn(t*.053)+.1*sn(x*.032+y*.009)+.08*sn(.086*x-.052*y)+.06*ridge(edge-5,13)
    f+=.24*ridge(t-57,13)+.3*ridge(t-204,18)+.23*ridge(t-127,6)
    f-=.18*ridge(edge-28,18)
    f+=.28*ridge(edge,4.7)+.05*ridge(edge-18,4)
    f+=.23*ridge(cut-5,2)-.36*ridge(cut,3.2)
    f-=.41*ridge(hemi-3,5)
    f-=.42*ridge(arc-14,3.8)
    f+=.34*ridge(arc-8,2.7)+.25*ridge(arc-20,1.6)
    b=brass(x,y,f)
    b=cutline(b,edge,9,1.5)
    b=mix(b,[42,16,17],fade(7,2.5,arc))
    b+=color([77,37,15],ridge(arc-3,1.5))
    b=mix(b,[62,21,16],fade(2,-.5,cut))
    b+=color([43,31,17],wear(t,edge,edge,1.62))
    # corner engraving in a double fillet
    if C:
        for a,q,angle in [(-85,126,.35),(126,-85,-.57)]:
            b=screw(b,x-a,y-q,10.5,angle)
        cx=(x-y)*.7071;cy=(x+y-229)*.7071
        star=(abs(cx)**.68+abs(cy)**.68)**(1/.68)
        b=mix(b,[109,52,21],ridge(star-24,2.3)*.73)
        b=mix(b,[78,29,19],fade(14,9,star)*.84)
        b=mix(b,[255,227,151],fade(8,4,star))
    else:
        for a,angle in [(-89,.84),(89,-1.2)]:
            b=screw(b,x-a,y-129,9.5,angle)
    # Carry the reflected band across the join to the outside bevel.
    return mix(b,[247,199,113],.86*fade(4,0,edge)*fade(1,4,cut))
def casing(u,v,C):
    l=549 if C else 232
    x=(u-.5)*l;y=v*143
    a=abs(x)
    t=x*.065
    f=.55+.14*sn(t-1)+.08*cs(.11*x)+.3*ridge(sn(t-1)-.92,.13)
    f+=grad(y,(0,.32),(7,.38),(12,.15),(19,-.06),(29,-.18),(41,-.24),(95,-.13),(104,.03),(113,-.28),(143,-.5))
    f+=.24*ridge(y-9,2)-.32*ridge(y-32,2.5)+.10*ridge(y-37,2.3)
    f+=.27*ridge(y-21,2)*n(x/26,y/9,21)
    b=brass(x,y,f)
    b+=color([59,43,22],wear(x,y,y-12))
    b=mix(b,[247,199,113],.87*fade(5,0,y))
    # brushed saddle-leather cuff like a shaped escutcheon
    w=137 if C else 74
    base=38
    curve=base+10*(a/w)**3
    d=mx(mn(rect(x,y-137,w,106,24),y*-1+curve),curve-y)
    d=mx(abs(x)-w,curve-y)
    d=mx(d,rect(x,y-(base+107),w,107,20))
    # brass tabs end a little below each pin, sweeps up at either end
    yend=52+41*fade(w+58,w+5,a)
    if not C:yend=80+19*fade(106,83,a)
    boundary=mx(d,yend-y)
    leather=ramp(y,[(0,[49,16,15]),(36,[60,18,13]),(46,[106,39,17]),(66,[151,63,27]),(93,[123,43,19]),(102,[103,29,14]),(113,[66,21,15]),(121,[41,12,16]),(135,[74,22,15]),(143,[29,10,17])])
    leather+=color([1,.62,.28],9*spice(x,y)+7*n(x/16,y/17,2)+15*n(x/31,y/43,8)+23*cs(x*.044)+26*ridge(x+13,37))
    leather+=color([39,23,15],ridge(y-57,9)*(.6+.3*cs(t)))
    leather-=color([76,37,19],ridge(d+2,6))
    leather=mix(leather,[49,14,16],fade(1,-1,mn(116-y,-d-7))*.72)
    # individual hand-stitched loops with dark punctures
    stitch=rect(x,y-59,w-14,34,23)
    phase=np.arctan2(mx(abs(y-59)-11,0),mx(a-w+37,0))
    along=mn(a,w-37)+23*(pi/2-phase)+mn(abs(y-59),11)
    lobe=abs((along+5)%10-5)
    leather=mix(leather,[50,18,13],ridge(stitch,2.7)*.9)
    leather=mix(leather,[248,175,78],ridge(stitch-.2,1.6)*fade(4.7,2.4,lobe))
    leather-=color([54,24,16],ridge(y-104,2))
    leather+=color([47,31,16],ridge(y-99,2.4))
    leather+=color([1,.6,.4],10*spice(x*1.25,y*.9)+8*n(x/6,y/12,13))
    leather=mix(leather,[41,13,15],.41*fade(w*.28,w,a)+.27*fade(85,126,y)+.12*ridge(y-43,12))
    # Hot-stamped lozenge on the pocket leather
    stamp=abs(x)*.71+abs(y-65)
    leather+=color([1,.65,.32],65*ridge(stamp-14,1.3)-68*ridge(stamp-11.8,1.95)-54*fade(8,5,stamp)+48*ridge(stamp-6.8,1))
    leather+=color([46,29,18],ridge(y-51,3)*ridge(x+33,12))
    leather+=color([46,29,18],ridge(abs(x)-43,7)*ridge(y-62,23))
    b=mix(b,[37,13,15],ridge(y-yend,3))
    b+=color([131,73,26],ridge(y-yend+4,2))
    woodback=wood(color([81,26,16]),x,y,.7)
    woodback+=color([112,54,16],ridge(y-126,5))
    woodback=mix(woodback,[30,10,14],.9*fade(125,143,y))
    b=mix(b,woodback,fade(yend,yend+3,y))
    b=mix(b,[37,11,14],ridge(d,4)*.86)
    b+=color([144,84,26],ridge(d-5,2))
    b=mix(b,leather,fade(.1,-1.2,d))
    b=screw(b,a-w-17,y-64,6,.85)
    b=mix(b,[41,12,16],.79*ridge(a-l*.5,3))
    return b
def neck(u,v,C):
    x=(u-.5)*(549 if C else 232);y=v*220
    w=274.5 if C else 116
    edge=w-abs(x)
    b=ramp(y,[(0,[27,10,16]),(38,[52,17,18]),(109,[90,29,19]),(157,[116,43,21]),(168,[139,54,22]),(178,[150,67,32]),(195,[78,22,14]),(220,[37,12,17])])
    b=wood(b,x,y,.67,1.43)
    b+=color([36,22,11],ridge(y-175,4)+ridge(x+20,40)*ridge(y-146,51))
    # bevel of the recessed panel
    d=rect(x,y-58,w-19,92,14)
    b+=color([85,43,20],ridge(d+3,2.8)-.68*ridge(d-2,3.5))
    b-=color([36,19,12],ridge(d+15,6))
    b+=color([86,58,22],ridge(d+15,1.5))
    b=mix(b,[37,12,16],.78*ridge(edge,5))
    b+=color([61,39,23],ridge(edge-9,3))
    b=cutline(b,y,191)
    if C:
        b+=color([43,18,7],ridge(abs(x)-155,48))
        for j in [-1,1]:
            b=cutline(b,j*x,119,3)
            b+=color([84,41,15],ridge(j*x-129,2.6))
    # a small diamond cut into the burl
    b=gild(b,abs(x)+.69*abs(y-86)-12,x,y)
    b+=color([76,40,17],ridge(abs(x)+.82*abs(y-86)-25,1.9))
    return b
def inner(name,u,v):
    a=u*200;b=v*240
    if name.startswith('wall'):
        x=v*440;y=u*102
        rgb=ramp(y,[(0,[17,10,15]),(26,[32,15,18]),(43,[30,14,17]),(70,[46,23,21]),(97,[63,32,26]),(102,[32,17,21])])
        return rgb+color([1,.66,.54],spice(x,y)*4+7*n(x/24,y/44,2)+15*ridge(y-96,1.8))
    if name=='cup':
        r=hyp(u-.5,v-.5)*2
        return color([10,7,13])+color([10,5,5],r**3)+color([1,1,1],spice(a,b)*2)
    if name=='sole':return color([30,15,18],.45+.37*hyp(u-.5,v-.5))+color([1,1,1],spice(a,b)*3)
    if name=='low':
        return wood(ramp(v,[(0,[35,12,17]),(.07,[27,10,15]),(.25,[23,10,14]),(.35,[44,14,17]),(.73,[45,18,18]),(.76,[29,12,15]),(.83,[64,26,19]),(1,[55,20,16])]),a*3,b,.32)
    return wood(color([39,15,17]),a,b,.34)
def paint(name,u,v):
    if name=='rail':return railcolor(u,v)
    if name=='skirt':return skirt(u,v)
    if name=='post':return post(u,v)
    if name.startswith('top'):return cap(u,v,name=='topC')
    if name.startswith('case'):return casing(u,v,name=='caseC')
    if name.startswith('neck'):return neck(u,v,name=='neckC')
    return inner(name,u,v)
def texture(sampling):
    global seed
    result=np.zeros((1024,1024,3),np.float32)+[49,18,15]
    pad=5
    for i,(name,(x,y,w,h)) in enumerate(atlas.items()):
        seed=136+i*7
        name=name[:-1]
        v,u=np.mgrid[:(h+pad*2)*sampling,:(w+pad*2)*sampling].astype('f')
        u=((u+.5)/sampling-pad)/w
        v=((v+.5)/sampling-pad)/h
        rgb=paint(name,u,v)
        result[y-pad:y+h+pad,x-pad:x+w+pad]=rgb.reshape(h+pad*2,sampling,w+pad*2,sampling,3).mean((1,3))
    assert np.isfinite(result).all()
    # Compensate for the additional bilinear sampling of the atlas at runtime.
    lo=result
    for axis in (0,1):
        lo=(np.roll(lo,1,axis)+np.roll(lo,-1,axis)+2*lo)*.25
    return np.clip(result+.63*(result-lo),2,255).astype('f')
