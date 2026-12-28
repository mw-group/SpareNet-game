"""Brush masks in object space, baked into a single sRGB atlas in atlas.py.
All colours in this file are artist-space RGB byte values."""
import numpy as np
from numpy import exp, sin, cos, pi, arctan2, sqrt, maximum as mx, minimum as mn, abs, clip

def sat(t):return clip(t,0.,1.)
def step(a,b,t):
    u=sat((t-a)/(b-a))
    return u*u*(3-2*u)
def bell(x):return exp(-x*x)
def mix(a,b,u):
    a=np.asarray(a,dtype='f')
    return a+(np.asarray(b,dtype='f')-a)*np.asarray(u,dtype='f')[...,None]
def ramp(t,*colors):
    x=sat(t)*(len(colors)-1)
    k=mn(x.astype(np.int32),len(colors)-2)
    cols=np.array(colors,dtype='f')
    return mix(cols[k],cols[k+1],x-k)
def ellipse(u,v,rx,ry):
    return np.hypot(u/rx,v/ry)
def dab(u,v,rx,ry,lean=0,edge=.2):
    return step(1+edge,1-edge,ellipse(u-v*lean,v,rx,ry))
def noise(x,y):
    # Cubic, layered grain. Random taps are locked to the surface.
    i=np.floor(x).astype(np.int32)
    j=np.floor(y).astype(np.int32)
    a=x-i
    b=y-j
    a=a*a*(3-2*a)
    b=b*b*(3-2*b)
    def hash(i,j):
        t=((i*7919+j*10169+11777)&65535).astype('i')
        return (((t*t*47+t*9737)^((t*27773)>>4))&65535)/32767.-1.
    return ((1-b)*((1-a)*hash(i,j)+a*hash(i+1,j))+b*((1-a)*hash(i,j+1)+a*hash(i+1,j+1))).astype('f')
def drag(u,v):
    return noise(u*12,v*72)*.55+noise(u*19,v*143)*.32+noise(u*50,v*261)*.20
def glow(c,t,col=(255,244,158)):
    return mix(c,col,sat(t))
def tint(c,d,values=(1,1,1)):
    return c+d[...,None]*np.asarray(values,dtype='f')

def liner(c,x,y,strokes,amount,ink=(255,246,165)):
    # A curved tapered stroke. Distances and brush sizes in metres.
    d=x*0
    for x0,y0,x1,y1,bend,w,a in strokes:
        dx=x1-x0
        dy=y1-y0
        ll=np.hypot(dx,dy)
        t=sat(((x-x0)*dx+(y-y0)*dy)/(ll*ll))
        h=((y-y0)*dx-(x-x0)*dy)/ll-bend*t*(1-t)*4
        d+=bell(h/(w*(.14+3.25*t*(1-t))+.00001))*step(0,.26,t)*step(1,.58,t)*a
    return glow(c,d*amount,ink)

def face(base,x,y,z):
    # Eye coordinates follow the cheek rather than a flat projection.
    lon=arctan2(abs(x),-y-.487)
    u=(lon-.536)*.461
    h=z-1.169
    # A touch of warm powder, and a fan of three strokes on each cheek
    a=u-.17
    b=h+.159-.105*a
    blush=ellipse(a,b,.109,.069)
    c=mix(base,(255,117,54),.34*bell(.75*blush))
    c=mix(c,(255,132,70),.63*step(1.13,.82,blush))
    c=mix(c,(255,170,90),.45*bell(blush))
    for i in [-1,0,1]:
        c=glow(c,.74*dab(a-i*.038,b+.004*i*i,.0095,.021-.004*i*i,.48,.13),(255,229,149))
    # Bill crease shadow and reflected warmth
    r=ellipse(x,h+.2,.225,.154)
    c=mix(c,(175,73,15),.56*step(1.32,.93,r)*step(-.65,-.88,y))
    # Raised, softly tapered brow
    t=clip((u+.069)/.173,0,1)
    hh=.196+.020*sin(t*pi)-.024*t
    wid=.018+.003*sin(t*pi)-.014*t**2
    o=(u+.069)-t*.173
    brow=ellipse(o,h-hh,wid+.002,wid)
    c=mix(c,(177,78,10),.32*bell(ellipse(o,h-hh+.012,wid+.012,wid+.009)))
    c=glow(c,.42*bell(ellipse(o,h-hh-.018,wid+.01,wid+.011)),(255,255,189))
    bc=ramp((h-hh+.019)/.04,(126,53,17),(166,76,23),(203,105,29),(239,146,41))
    c=mix(c,bc,step(1.09,.89,brow))
    # Eyelids. The upper line is heavy, the lower one a honey rim.
    uu=(u+h*.012)/.127
    vv=h/.145
    e=np.hypot(uu*(1+.033*vv),vv)
    sh=bell((e-1.01)/.145)
    c=mix(c,(193,105,37),(.31+.22*step(-.4,.5,vv))*sh)
    c=glow(c,.68*bell((e-1.047)/.042)*step(-.08,-.86,vv),(255,240,157))
    c=mix(c,(169,78,28),.5*bell((e-1.064)/.026)*step(.06,.67,vv))
    liner=ramp(.54*vv+.45,(157,71,30),(97,34,21),(68,29,23))
    c=mix(c,liner,step(1.016,.985,e))
    sc=np.hypot(uu*(1+.033*vv),vv+.047)
    cream=ramp(.54*vv+.45,(250,208,167),(255,244,217),(255,251,235),(255,239,211),(227,164,121))
    cream=mix(cream,(187,101,65),.26*step(.73,.964,sc))
    c=mix(c,cream,step(.944,.923,sc))
    # Amber glass iris, pupil, reflected sky and two sizes of catchlight
    iu=(u+.029)/.089
    iv=(h+.014)/.115
    iris=np.hypot(iu,iv)
    angle=arctan2(iv,iu)
    amber=ramp(-iv*.57+.43,(58,28,29),(89,38,25),(132,58,24),(209,107,28),(251,176,47))
    amber=tint(amber,(3*sin(angle*24)+5*cos(angle*17)+6*sin(angle*36))*step(-.13,-.76,iv))
    amber=glow(amber,.66*bell((iris-.784)/.094)*step(-.47,-.86,iv),(255,193,68))
    amber=mix(amber,(67,26,20),step(.822,.947,iris))
    pupil=np.hypot((iu+.021)/.644,(iv-.089)/.723)
    amber=mix(amber,ramp(iv*.75+.47,(63,26,25),(38,19,25),(32,19,24)),step(1.05,.95,pupil))
    amber=glow(amber,.20*dab(iu,iv-.508,.788,.45,.02,.22),(178,151,178))
    amber=glow(amber,.31*bell(ellipse(iu-.35,iv+.63,.266,.101)),(255,210,103))
    c=mix(c,amber,step(1.026,.984,iris)*step(.949,.919,sc))
    for dx,dy,rr in [(-.34,.434,.217),(.326,-.414,.074)]:
        spot=ellipse(iu-dx*np.sign(x),iv-dy,rr,.82*rr)
        c=glow(c,.23*bell(.51*spot),(255,216,157))
        c=glow(c,step(1.07,.87,spot),(255,250,216) if rr>.1 else (255,225,148))
    return c

def head(x,y,z,nx,ny,nz):
    # Dim around the neck, warm on the sides, rich light at the crown.
    a=y+.48
    vz=(z-1.124)/.43
    lx=.56*vz+.28*nz-.16*x-.125*y-.03
    t=.545+.47*lx
    c=ramp(t,(181,81,20),(233,149,33),(255,211,69),(255,235,110),(255,249,169))
    rim=bell((z-.732-.179*(y+.82))/.072)
    c=mix(c,(190,91,22),.46*rim)
    c=glow(c,.24*bell((z-1.37)/.14)*step(.19,.47,abs(x)),(255,248,168))
    # Combed down. Reverse the grain on the rear of the head.
    u=np.hypot(x,a)
    ang=arctan2(x,-a)
    wave=z+.093*cos(2*ang+1.6*vz)*step(.036,.35,u)
    tu=x+.73*a
    tv=a-.61*x+.19*(z-1.15)
    grain=mix_scalar(drag(ang*.445,wave),drag(tu,tv+.3*tu*tu),step(1.35,1.52,z))
    c=tint(c,grain*10,(.35,.74,1))
    c=mix(c,(178,94,16),.58*bell(ellipse(x-.147,y+.30,.117,.111))*step(1.4,1.535,z))
    c=liner(c,x,a,[
        (-.256,-.197,-.034,.038,.046,.010,.5),(-.21,-.231,-.047,.001,.032,.004,.44),
        (-.145,-.294,.012,-.018,.032,.008,.6),(-.085,-.207,.035,-.037,.022,.006,.52),
        (.168,-.188,.056,.008,-.022,.01,.74),(.238,-.168,.063,.024,-.027,.004,.75),
        (.281,-.076,.095,.065,-.031,.009,.75),(.315,-.04,.108,.085,-.019,.004,.47),
        (.311,.068,.119,.131,-.011,.006,.47),(-.272,-.108,-.065,.061,.036,.006,.42)
    ],.74*step(1.372,1.5,z),(255,255,213))
    # Short wavy brush edges on the nape
    u=abs(x)
    g=step(.094,.319,a)
    c=liner(c,u,z,[
        (.025,1.315,.272,1.414,-.023,.014,.39),(.114,1.373,.202,1.396,-.008,.006,.36),
        (.057,1.252,.302,1.343,-.032,.008,.34),(.127,1.268,.275,1.308,-.012,.004,.44),
        (.208,1.238,.427,1.35,-.023,.007,.37),(.28,1.195,.412,1.267,-.012,.011,.25),
        (.325,1.242,.429,1.315,-.01,.005,.28)
    ],g*(1+.2*sin(10*x)))
    c=mix(c,(180,83,12),.32*step(.917,.739,z-.12*(y+.42))*bell((z-.793-.144*(y+.48))/.060))
    return face(c,x,y,z)

def crest(x,y,z,nx,ny,nz,i):
    t=.52+.33*nz-.09*nx-.087*ny+.12*step(2,5,i)
    c=ramp(t,(167,71,14),(218,134,19),(255,194,54),(255,230,83),(255,248,168))
    d=(x-y-.45)*.707
    u=(x+y+.45)*.707
    c=mix(c,(255,242,125),.4*step(1.6,0,i))
    c=glow(c,.49*bell((d+.027-.023*sin(1.4*i))/.009)*step(.12,.83,nz),(255,255,181))
    c=glow(c,.35*bell((d-.025-.019*sin(1.4*i))/.008)*step(.12,.8,nz),(255,249,166))
    c=tint(c,12*drag(u,d+.19*u**2),(.41,.84,1.))
    return mix(head(x,y,z,nx,ny,nz),c,step(.02,1.2,i))
def bill(x,y,z,nx,ny,nz,u,v):
    t=.555+.33*nz-.139*ny-.11*nx
    t-=.19*step(4.2,5,u)
    c=ramp(t,(133,39,15),(191,63,13),(238,93,12),(255,139,22),(255,184,49))
    ridge=bell((v-3.17)/.275)*step(4,2.64,u)
    c=glow(c,ridge*.68,(255,219,105))
    c=mix(c,(137,43,16),.37*step(.57,.02,v))
    c=mix(c,(167,49,12),.53*bell((u-4.33)/.42)*step(2,.32,v))
    c=glow(c,.55*bell(ellipse(x+.051,y+1.153,.088,.014))*step(2,.54,u),(255,230,146))
    # Nostrils follow the sloping culmen.
    a=abs(x)-.073
    b=-y-1.056
    d=ellipse(a-.36*b,b,.016,.028)
    c=glow(c,.62*bell((d-1.26)/.26)*step(-.018,.017,b)*step(2.,1.35,u),(255,216,82))
    c=mix(c,ramp(b*17+.49,(145,46,15),(174,48,9),(206,72,9)),step(1.113,.9,d)*step(2.,1.35,u))
    # lower lip, smile corners and tongue
    c=glow(c,.51*bell((v-4.03)/.235)*step(4.6,6,u),(255,172,48))
    c=mix(c,(153,44,16),.38*step(3.9,5,v))
    q=ellipse(x,z-.896,.148,.093)
    inner=ramp(1-q,(188,61,28),(130,32,19),(74,19,16))
    inner=mix(inner,(86,22,17),.67*step(.91,.97,z))
    tongue=ellipse(x,z-.886+.007*bell(x/.022),.092,.038)
    pink=ramp((z-.873)/.054,(181,39,25),(248,84,50),(255,130,68))
    inner=mix(inner,pink,step(1.13,.88,tongue))
    c=mix(c,(133,40,11),.42*bell((v-4.92)/.24))
    c=glow(c,.46*bell((v-3.63)/.25)*step(5.,7.,u),(255,169,59))
    # dimple and upward sweep of the bill corners
    e=z-(.950+.028*bell((y+.946)/.066))
    c=mix(c,(116,31,12),.84*step(.137,.206,abs(x))*bell(e/.008)*step(-.906,-.962,y)*step(-1.083,-1.025,y))
    c=mix(c,(128,31,8),.48*bell(ellipse(y+.933,z-.979,.019,.011))*step(.176,.204,abs(x)))
    inner=mix(inner,(102,23,15),.5*step(.896,.957,z))
    return mix(c,inner,step(4.88,5.083,v))
def mix_scalar(a,b,t):return a+(b-a)*t

def wing(x,y,z,nx,ny,nz,k,region):
    # Plump leading edge, folded primaries arching towards tail.
    side=nx*np.sign(x)
    v1=z-.431-.86*(y-.478)**2
    v2=z-.231-.84*(y-.32)**2
    arc=z+.35*y-.618*y*y
    val=.426+.287*nz+.15*side-.074*ny+.27*(z-.47)-.042*nx
    val=val-.1*step(.47,.21,z)-.07*step(.24,.63,y)
    c=ramp(val,(138,53,11),(193,85,10),(238,133,17),(255,171,21),(255,211,53),(255,242,120))
    # pale feather tips, articulate the edge with a band of coverts
    grain=drag(y,arc)
    # round gold ends
    a=ellipse(y-.065,z-.579+.247*(y-.15),.319,.124)
    b=ellipse(y+.011,z-.433+.404*(y-.053),.256,.10)
    d=ellipse(y+.088,z-.318+.53*(y+.07),.184,.089)
    r=mn(mn(a,b),d)
    r=mn(r,ellipse(y+.156,z-.357+.87*(y+.123),.20,.155))
    r=mn(r,1.0+(y+.43*(z-.489)+.206)*4.4)
    r=mn(r, .61+step(-.18,.056,y))
    edge=step(.967,1.054,r+.019*grain)
    vert=.54*val+.33+.13*bell((z-.47)/.32)
    cream=ramp(vert,(159,70,14),(220,118,20),(255,173,33),(255,215,76),(255,242,137))
    cream=glow(cream,.25*bell((r-1.11)/.095),(255,247,143))
    c=mix(c,cream,edge*.96)
    c=mix(c,(197,88,13),.178*bell((r-.993)/.033))
    c=glow(c,.29*bell((r-.921)/.036),(255,225,99))
    # shadow painted into the two deep clefts, rolling underneath
    for v,lo,hi in [(v1,.09,.49),(v2,-.076,.33)]:
        t=step(lo,hi,y)
        c=mix(c,(170,71,9),.64*bell((v+.006)/(.017+.016*t))*t)
        c=mix(c,(161,59,8),.46*bell(v/.009)*t)
        c=glow(c,.74*bell((v-.022)/.015)*t,(255,238,120))
        c=glow(c,.31*bell((v+.045)/.015)*t,(255,246,154))
    # A few lit, brush-shaped flecks tracing the curve of each feather.
    for cy,cz,sl,w,slope in [(.477,.536,.015,.131,-.19),(.536,.56,.007,.087,-.14),
                              (.339,.344,.011,.140,-.04),(.443,.366,.006,.078,-.10),
                              (.121,.214,.009,.127,.14),(.087,.236,.005,.09,.16),
                              (-.066,.69,.008,.082,.003),(-.019,.669,.005,.056,.17),
                              (.176,.562,.007,.094,.22),(.074,.435,.007,.068,.36)]:
        u=y-cy
        h=z-cz+u*slope-u*u*.59
        t=dab(h,u,sl,w,0,.3)
        c=glow(c,.43*t,(255,244,147))
    c=liner(c,y,z,[
          (-.287,.538,-.12,.697,.043,.013,.85),(-.295,.502,-.173,.659,.022,.006,.63),
          (-.172,.614,.139,.642,.047,.012,.42),(-.14,.591,.091,.62,.026,.005,.33),
          (-.14,.522,.128,.507,.03,.009,.41),(-.17,.515,.042,.514,.026,.004,.35),
          (-.225,.49,.012,.33,-.054,.009,.46),(-.242,.507,-.058,.339,-.034,.005,.3),
          (.365,.596,.67,.594,-.034,.006,.46),(.312,.319,.583,.391,-.029,.007,.56),
          (.329,.213,.093,.208,.023,.006,.46)
    ],step(.1,.58,side)*.72)
    if region=='axilla':
        return body(x,y,z,nx,ny,nz)
    if region=='inside':
        c=mix(c,(165,67,13),.71*step(-.03,-1.3,k))
        c=mix(c,body(x,y,z,nx,ny,nz),step(-1.45,-2.96,k))
    return tint(c,grain*13,(.27,.77,1.05))

def body(x,y,z,nx,ny,nz):
    ax=abs(x)
    # Golden mantle, apricot reflected light below.
    t=.518+.312*nz+.20*(z-.45)-.091*nx-.09*ny
    c=ramp(t,(126,55,26),(190,85,17),(232,132,21),(255,180,24),(255,213,44),(255,231,88))
    c=glow(c,.25*bell((z-.005)/.056),(255,172,73))
    # shadow of chin and the roots of both wings
    collar=z-.71-.207*(y+.64)
    shade=bell(ellipse(x,y+.43,.461,.5))*step(.31,.78,z)
    c=mix(c,(165,67,14),.75*shade)
    c=mix(c,(129,47,11),.36*bell(collar/.093)*step(.316,-.386,y))
    c=mix(c,(152,58,15),.33*bell(ellipse(x,y+.056,.37,.157))*step(.71,.852,z))
    dist=ellipse(y-.055,z-.421+.115*y,.5,.311)
    wing_ao=step(.322,.548,ax)*step(1.38,.53,dist)
    c=mix(c,(142,58,10),.42*wing_ao)
    c=mix(c,(138,52,10),step(.28,.54,ax)*.31*step(1.13,.86,dist)*step(.12,.48,z))
    c=mix(c,(126,47,10),.53*bell(ellipse(y+.128,z-.547,.253,.178))*step(.30,.54,ax))
    # Five tufts of light down on the breast
    a=ax
    height=z+.067-.22*a
    r=ellipse(a,height-.489,.094,.127)
    r=mn(r,ellipse(a-.157+.24*(height-.507),height-.496,.084,.105))
    r=mn(r,ellipse(a-.284+.31*(height-.516),height-.521,.07,.103))
    r=mn(r,ellipse(a,height-.675,.375,.241))
    v=step(-.34,-.665,y)*step(.746,.526,z)
    tuft=mix(c,(255,233,102),.785-.5*shade)
    fuzz=drag(z,x+.52*x*z)
    c=mix(c,tuft,step(1.056,.858,r+.022*fuzz)*v)
    c=glow(c,v*.34*bell((r-.878)/.076),(255,248,149))
    c=liner(c,a,z,[(.024,.552,.007,.349,-.013,.007,.76),(.041,.496,.02,.37,-.017,.005,.7),(.115,.523,.171,.391,.009,.007,.51),(.084,.495,.139,.388,-.003,.004,.5),(.216,.57,.295,.429,.012,.006,.56)],v)
    # Back and upturned tail, pale tips taper into the ochre rump.
    cross=z-.61*(y-.72)
    hr=z+.45*(y-.83)
    a=ellipse(x,hr-.728,.098,.337)
    b=ellipse(ax-.110+.435*(hr-.562),hr-.562,.079,.154)
    d=ellipse(ax-.172+.687*(hr-.552),hr-.548,.063,.099)
    tips=mn(mn(a,b),d)
    tips=mn(tips,1+(.58-hr)*6.5)
    tips=mn(tips,1+(.673-z)*13.)
    tip=step(.533,.802,y)
    lit=step(1.061,.904,tips)*tip
    pale=ramp(t*.61+.18+.266*step(.49,.927,z),(191,89,19),(243,151,31),(255,207,61),(255,235,106),(255,251,171))
    c=mix(c,pale,lit)
    c=mix(c,(170,65,14),.12*tip*bell((tips-1.053)/.115))
    c=glow(c,.38*tip*bell((tips-.863)/.085),(255,246,137))
    # Honey flecks and arcs, laid to follow the arch of the saddle
    c=liner(c,ax,y,[
         (.026,.106,.238,.392,.048,.012,.39),(.083,.196,.302,.412,.021,.005,.3),
         (.106,.16,.283,.331,.023,.015,.36),(.194,.187,.345,.293,.014,.006,.35),
         (.253,.28,.357,.319,.015,.006,.42),(.223,.376,.37,.389,.015,.009,.32),
         (.011,.319,.134,.51,.02,.009,.39),(.086,.394,.222,.516,.016,.009,.56),
         (.096,.478,.209,.552,.014,.008,.52),(.266,.403,.324,.426,.008,.006,.46)
    ],step(.511,.757,z),(255,238,106))
    c=liner(c,ax,y,[
        (.014,.613,.046,.86,-.007,.009,.58),(.02,.732,.061,.884,-.012,.006,.62),
        (.085,.599,.119,.813,-.016,.009,.54),(.108,.657,.131,.782,-.008,.004,.59),
        (.138,.649,.173,.795,-.018,.007,.52)
    ],step(.623,.704,z),(255,255,187))
    c=liner(c,ax,hr,[
        (.026,.868,.036,.449,-.018,.008,.61),(.016,.778,.014,.406,-.011,.004,.57),
        (.046,.649,.148,.424,.003,.009,.55),(.052,.567,.118,.45,-.013,.004,.45),
        (.096,.635,.21,.457,.006,.006,.56)
    ],tip)
    c=mix(c,(192,103,16),tip*.36*bell((ax-.095+.18*(hr-.434))/.012)*bell((hr-.455)/.093))
    # flows down the back and gathers at the curled tail
    g1=drag(z,x-.29*x*z+.048*sin(y*5+z*4))
    g2=drag(y,x-.21*x*y+.127*x*sin(y*7)+.092*z)
    g=mix_scalar(g1,g2,step(.47,.695,z))
    g=mix_scalar(g,drag(hr,x*(1+.71*hr)),tip)
    return tint(c,g*10,(.46,.83,.93))
def water(x,y,z,t):
    a=arctan2(x,y)
    h=t+.053*sin(7*a+.34)+.024*sin(13*a+1.83)
    c=ramp(h,(90,186,195),(132,219,224),(182,238,235),(142,216,219),(116,207,213))
    c=glow(c,.74*bell((h-.54)/.129),(238,255,250))
    c=glow(c,.82*bell((h-.175)/.051)*step(.06,.41,cos(6*a+1.3)),(247,255,253))
    c=glow(c,.91*bell((h-.804)/.034)*step(-.37,.6,cos(5*a-.4)),(248,255,250))
    return c

def colour(data,tag):
    x,y,z,nx,ny,nz,u,v=data.T
    norm=1/mx(.01,np.sqrt(nx*nx+ny*ny+nz*nz))
    args=x,y,z,nx*norm,ny*norm,nz*norm
    if tag=='head':c=head(*args)
    if tag=='crest':c=crest(*args,v)
    if tag=='neck':c=mix(body(*args),head(*args),step(0,1,v))
    if tag in ('body','tail'):c=body(*args)
    if tag in ('inside','outer','axilla'):c=wing(*args,u,tag)
    if tag in ('mouth','bill'):c=bill(*args,u,v)
    if tag=='wake':return water(x,y,z,v)
    dry=noise((x-y)*56,z*68+y*39)*1.8+noise(148*x+z*68,y*144-z*127)*1.2
    return clip(tint(c,dry),0,255)
