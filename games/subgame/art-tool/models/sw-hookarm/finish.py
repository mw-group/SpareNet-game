"""Register the face, soft leather flaps and boot wraps to the sewn surface."""
import numpy as np
from numpy import sin,cos,pi,abs,where,interp
from hood import stations

def sat(x):return np.clip(x,0.,1.)
def wash(a,b,t):return a+sat(t)*(b-a)
def edge(d,r,aa=1):return sat(.5+(r-abs(d))/aa)

def inkline(c,dist,h,phase=0,r=4,power=1,bristle=0):
    """A broken brush stroke with long tapering lifts. Width is measured
    around the cross section, not in a frontal projection of it."""
    p=h+phase
    load=.72+.34*sin(p*.071)+.23*cos(p*.123)+.15*sin(p*.039+1)+.045*cos(p*.57)
    k=dist+.65*cos(.073*p)+.36*sin(p*.19)+.27*bristle
    wet=sat(load+.092*bristle)
    footprint=edge(k,r*sat(load+.09),1.15)
    # A single dab split by two groups of bristles, then lifted.
    strand=edge(k-r*.61,.48,.75)*sat(.68-.65*load+bristle*.31)
    pigment=sat(footprint+strand)*sat((wet-.14)*1.13+.09*bristle)
    return wash(c,243+9*bristle,power*pigment)

def portrait(u,v,src,patch,g,dry):
    def section(*ys):return interp(v,stations,ys)
    # Register front painting to chin contour, mouth corners and nose wings.
    a=(u-.5)*20
    j=abs(a)
    def along(*data):
        t=data[0]
        for i,w in enumerate(data[1:]):t=wash(t,w,j-i)
        return t
    cx=section(262,261,262,264,265,264,263,262,261,258,256,255,255)
    px=along(0,
        section(48,49,50,47,45,43,42,45,48,53,52,40,18),
        section(86,89,91,88,89,88,93,96,100,104,98,76,36),
        section(108,112,117,124,128,129,133,136,140,148,137,105,56),
        section(115,127,142,154,168,175,177,181,181,181,160,127,72))
    py=along(
        section(720,666,604,528,490,454,416,374,357,211,142,92,67),
        section(704,653,599,534,493,451,419,396,373,211,145,92,67),
        section(684,640,595,547,512,465,429,407,385,204,148,95,68),
        section(655,610,577,524,501,475,447,423,397,194,152,102,70),
        section(633,582,550,514,490,458,434,419,411,209,169,113,74))
    face=src(cx+np.sign(a)*px,py)
    q=v*250
    h=u*398
    left=a<0
    # Side texture climbs to the central seam at the occiput.
    sx=section(754,780,787,780,771,768,766,763,761,754,747,740,733)
    sx-=section(32,44,51,53,55,57,56,55,55,54,47,34,15)*(j-3.5)
    sy=section(714,626,576,531,491,465,436,407,374,251,174,113,76)
    sy+=(j-4.5)*16*edge(q-140,37,44)
    side=src(sx.clip(558,780),sy)
    bx=1295+np.sign(-a)*section(119,131,143,160,163,168,172,182,185,183,161,116,55)*sin((10-j)*pi/10)
    by=section(694,643,586,531,505,474,452,430,404,278,189,116,71)
    back=src(bx,by)
    c=wash(side,back,sat((j-5.45)*.81))
    c=wash(c,face,sat((3.94-j)/.28))
    # Fit the new drawing to the turn of the lip. The atlas spends extra
    # texels on the cheek return to keep the edge dark at grazing angles.
    jx=[-4,-3.65,-3.13,-2.75,-2.1,-1.72,-1,0,.82,1.02,1.83,2.05,2.77,3.08,3.62,4]
    px=interp(a,jx,[244,260,286,302,327,344,385,429,469,475,514,519,545,558,588,608])
    lip=interp(a,jx,[355,426,401,407,374,385,353,325,361,347,397,356,383,372,420,349])
    tie=181+1.4*cos(1.57*a)
    py=wash(lip+47,lip-3,(q-112)/23)
    py=wash(py,220,(q-135)/(tie-135))
    py-=2.77*np.maximum(q-tie,0)
    # Follow the skived edge and diagonal crease. Reserve the brightest
    # dry brush for the turned-up side of the fold.
    front=patch(np.clip(px,258+sat((py-382)/45)*6,594-sat((py-367)/62)*8),py.clip(60,440))
    front=wash(front,(front-40)*1.24+47,sat((q-127)*.17))
    front+=edge(q-136+.8*dry,1.3,2)*sat(.54+.35*dry+.29*cos(16*a))*where(left,75,53)
    front+=edge(q-135+g,1.1,1.5)*sat(.28+.37*g)*26
    # Darken the turned-under leather, especially where its far corner
    # projects beyond the nose in three-quarter view.
    front*=1-.54*sat((134-q)/5)*sat((j-.4)*2)
    # Carry clean leather around the temple. Preserve the sagittal seam
    # above and below a small tied knot at the back.
    around=10-j
    fx=1645+where(left,around*68,-around*32)
    fx=fx.clip(1545,1870)
    belt=179-4*sat((j-4)/5)+2.3*cos((10-j)*1.13)-.5*sin(2.55*a)
    fy=266-2.62*(q-belt)-9*sat((around-2)/2)
    rear=patch(fx,fy.clip(112,479))
    temple=patch(1113+(j-4)*37,(229-2.8*(q-belt)).clip(74,480))
    # Stay within the leather ground on the left side of the back view.
    covered=wash(temple,rear,sat((j-6.57)/.9))
    c=wash(c,covered,sat((q-112)/11)*sat((196-q)/10)*sat((j-3.43)*4))
    # Shadow of each torn end fades out before the original alar folds.
    shadow=wash(111,121,sat(1.4-j))
    fade=sat((q-shadow)/9)*sat((3.89-j)/.26)*sat((205-q)/11)
    c=wash(c,front,fade)
    # Bundled fibres read as a single fine curved string at game scale.
    d=wash(q-belt,q-tie,sat((4.25-j)*2))
    protect=sat((abs(a-1.37)-.14)*4)*sat((abs(a+8.62)-.24)*3)
    c+=edge(d-.35,.77,1.25)*(38+13*g)*protect
    c-=edge(d+3.6,1.05,1.8)*protect*11
    # Rolled edges of the chin strap travel from the eye tie to the jaw.
    seam=section(1,1.21,3.24,3.38,3.42,3.38,3.34,3.31,3.32,3.3,3.3,3.3,3.3)
    turn=sat((q-21)/19)*sat((121-q)/6)
    border=j-seam-.38
    c=wash(c,20+4*g,turn*edge(border,.089,.1))
    c+=turn*(edge(border+.109,.038,.06)*(48+17*dry)+edge(border+.35,.21,.2)*(15+g*7))
    # Brush turn at the temple and the upper contour.
    rim=(j-4.27)*19.9
    c=inkline(c,rim,q,where(left,18,63),2.85,where(left,.96,.75)*sat((q-161)/50),g)
    # Spread just the first light over the upper plane of the hood.
    c+=sat((q-184)/50)*edge(j-4,1.3,2.4)*where(left,50+9*dry,18+g*5)
    c=inkline(c,250-q,h*.7,20,4.1,.83,g)
    return c

def top(u,v,g,dry):
    x=(u-.5)*53
    y=(v-.5)*52
    p=74+g*7+dry*12-x*.95
    p=wash(p,25,edge(x,2.9))
    p=wash(p,143+g*14,edge(x+.4,1.1))
    d=(y+6+.053*x*x)%14-7
    p=wash(p,24,edge(d+1,3.4)*edge(x,9))
    p=wash(p,198+g*12,edge(d,1.8)*edge(x,8))
    return inkline(p,25-np.hypot(x,y),x*2,38,3.9,.9,g)

def boots(u,v,side,original,study,g,dry):
    """The same worn leather sample beneath both alternating wraps.
    All the bands have a painted contact shadow on the downhill edge.
    """
    from shoes import boot
    l=1092*v
    t=2*pi*u
    front=sin(t)
    out=-cos(t)
    def relief(which):
        depths=np.array([[boot(i,(j-1)%12)[which] for j in range(13)] for i in range(7,17)])
        a=u*12
        b=interp(l,[562,597,690,810,855,897,993,1036,1063,1092],np.arange(10))
        i=b.astype(int).clip(0,8)
        j=a.astype(int).clip(0,11)
        return wash(wash(depths[i,j],depths[i,j+1],a-j),wash(depths[i+1,j],depths[i+1,j+1],a-j),b-i)
    z=relief(2)
    p=-relief(1)
    # Broad creases where the pants tuck into the gaiter. Dark unbroken
    # masses above the knee, and a single moving crease over the shin.
    f=interp(l,[0,180,300,372,418,483,530,560],[749,769,790,805,797,816,831,836])
    a=study(265+21*out, f+4*front*cos(.025*l)+3*sin(t*2+side+l/39))
    b=study(1162-22*out, f-4*sin(2*t-l/35))
    cloth=wash(b,a,.5+front*1.5)
    wool=original(265+out*20,814+10*sin(v*52+t*3))*.74+4*dry
    cloth=wash(wool,cloth,sat((l-244)/112))
    cloth=np.minimum(cloth,59)+6*out+4*front+3*dry
    cloth*=.63+.32*sat((l-148)/95)
    cloth+=6*cos(3*t+.009*l)-8*edge(l-373+28*out+12*front,12,13)
    cloth*=1-.59*sat((l-502)/40)
    # Sample the crease direction of the smooth leather first. Deliberately
    # stay clear of the old edges, welt and heel.
    base_y=interp(z,[0,24,52,103,148,192,296,383,420],[985,984,973,951,938,925,896,868,858])
    base_x=379+out*interp(z,[0,90,160,235,400],[19,14,13,12,14])+sat((120-z)/76)*10
    skin=original(base_x,base_y+2*cos(3*t+z*.052))
    skin=wash(skin,original(1157-12*out,base_y-3+2*front),sat(.35-front*2))
    skin=wash(skin,original(761+p*.218,base_y+1),sat((116-z)/57)*sat((abs(out)-.25)*2.3))
    c=np.clip(skin*.77,25,79)+dry*4+front*6+out*7
    c+=4*cos(z*.14+1.8*front-.8*out)
    c-=10*edge(z-123+13*front-9*out,6,11)
    c+=14*edge(z-131+13*front-9*out,5,8)
    def strap(c,d,h,width,value,mask=1):
        d=d+.64*dry
        under=edge(d-3,width+4,4)*mask
        c=wash(c,11+g*4,under*.87)
        f=edge(d,width,2.1)*mask
        strip=value+g*5+dry*7+6*cos(h*9)+11*out+7*front
        strip+=14*edge(d+width*.5,3,6)-13*edge(d-width*.58,4,4)
        strip+=edge(d+width-1.5,1.15,1.85)*(75+24*g)
        strip+=edge(d-width+1.25,1.05,1.7)*(50+14*dry)
        return wash(c,strip,f)
    # Under-wrap and return of the same strip. Crossings are a little
    # off-centre. Their orientation reverses on the opposite leg.
    c=strap(c,l-568+7*out,t,18,50)
    gate=sat((l-578)/15)*sat((827-l)/15)
    for shift,tilt,val in [(713,-194,63),(718,194,81)]:
        d=(l-shift-tilt*(u-.27)+97+side*4+5*sin(t-.5))%194-97
        c=strap(c,d,u*8,18,val,gate)
    c=strap(c,l-596-16*out+7*front,t,16,67)
    c=strap(c,l-811+10*out+4*front,t,15,66)
    c=strap(c,l-851-19*out+13*front,t,16,76)
    # Across the instep. Use the actual boot surface so the diagonal
    # continues down both sides to the sole.
    # Oiled hide along the bend. Painted creases fan across the toe.
    crease=z+out*10+front*6
    c+=sat((105-z)/14)*(10*edge(crease-80,5,7)-17*edge(crease-73,4,4))
    c+=5*dry*sat((100-z)/55)
    c=strap(c,p-.53*z+18*out-56,t,20,76,sat((895-l)/-29))
    c=strap(c,p-.36*z-8*out-123,t,16,72,sat((931-l)/-23))
    c+=18*edge(p-178+6*out,10,9)*sat((z-22)/25)
    c-=14*edge(p-166+8*out,4,7)*sat((z-22)/25)
    vamp=sat((p-149)/32)
    plane=50+6*out-27*(out+.13)**2+7*dry+4*g
    q=z+out*11+dry*2
    toe=plane+30*edge(q-41,12,11)+22*edge(q-61,6,7)
    toe-=10*edge(q-24,6,9)+14*edge(q-54+out*6,3,4)
    toe+=38*edge(q-43+out*4,3,5)*sat(.73+out+.25*dry)
    c=wash(c,toe,vamp)
    c=wash(c,64+9*dry+g*6+10*front,edge(z-15,3,4))
    c+=28*edge(z-18+g,1.7,3)*sat(.6+dry*.32)
    c=wash(c,24+4*g+5*front,sat((14-z)/5))
    c=wash(cloth,c,sat((l-546+5*out-3*front)/4))
    # Edge light slides onto the outside of the vamp and dies at the welt.
    along=l*.445+side*35
    distance=(u-.454)*155+sat((l-857)/187)*9+.95*sin(.024*l)
    glint=sat((988-l)/96)*(.91-.57*edge(l-855,14,12)-.43*edge(l-593,18,25))
    return inkline(c,distance,along,29,2.65,glint,g)
