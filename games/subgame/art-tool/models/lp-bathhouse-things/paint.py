"""Diffuse-only illustration in chart space. All colour decisions here are sRGB.
Parameter units follow the physical piece (mm), except for a few wrapped bands."""
import numpy as np
from numpy import sin,cos,exp,pi,abs,maximum as mx,minimum as mn
import bpy,os
from form import charts,outline,gripX,gripZ,sections
rng=None
def sat(a):return np.clip(a,0,1)
def mix(a,b,k):
    t=sat(np.asarray(k))[...,None]
    return (1-t)*a+t*np.asarray(b)
def lit(a,l):return a+np.asarray(l)[...,None]
def step(x,aa=1):return sat(.5+x/aa)
def gauss(x):return exp(-x*x)
def dip(x,y):return gauss(x)*gauss(y)
def length(x,y):return np.hypot(x,y)
def grad(x,stops):
    return np.stack([np.interp(x,[z[0] for z in stops],[z[1][channel] for z in stops]) for channel in range(3)],axis=-1)
def rect(x,y,w,h,r):
    X=abs(x)-w+r
    Y=abs(y)-h+r
    return length(mx(X,0),mx(Y,0))+mn(mx(X,Y),0)-r
def noise(x,y):
    # Value noise with independent pigment pools at each scale
    xx=x-x.min()
    yy=y-y.min()
    X=xx.astype('i')
    Y=yy.astype('i')
    dx=xx-X
    dy=yy-Y
    dx*=dx*(3-2*dx)
    dy*=dy*(3-2*dy)
    tile=rng.uniform(-1,1,(int(Y.max())+2,int(X.max())+2))
    return (1-dx)*((1-dy)*tile[Y,X]+dy*tile[Y+1,X])+dx*((1-dy)*tile[Y,X+1]+dy*tile[Y+1,X+1])
def grain(x,y,scale=1):
    # x along the timber, y across, with fine dark annual rings between broader curls
    x=x/scale
    y=y/scale
    m=noise(x/145,y/27)
    trail=y+6*m+2.6*noise(x/66,y/17)+.5*noise(x/24,y/6)
    p=trail*.42+noise(x/52,y/12)
    veil=noise(x/110,trail/5.8)
    ring=(.5+.5*sin(p))**6
    return 8*m+10*veil+8*noise(x/38,trail/2.6)+5*noise(x/13,trail/1.35)-11*ring+3*sin(p+.8)+2.8*noise(x/3,y/1.8)
def fleck(x,y):
    return sat((noise(x,y)-.51)*2.4)
def wear(x,y):
    return fleck(x/11,y/3)*.6+fleck(x/4,y/2)*.45
def seigaiha(x,y,w,rad,pen):
    # Interleaved scallop crests. Mask the bottom of each row with its neighbour.
    t=np.zeros_like(x)
    for j in range(5):
        dx=(x+j*w/2+w/2)%w-w/2
        dy=y-j*w*.235
        r=length(dx,dy)
        strokes=sum(step(pen/2-abs(r-rad+k*rad*.263),pen*.78) for k in range(3))
        t=np.where((r<=rad+pen*.57),sat(strokes),t)
    return t
def brass(x,y,d):
    # Convex button with a rolled rim, painted shine and ambient shadow.
    return grad(y,[(-1.2,(120,51,26)),(-.88,(255,183,66)),(-.36,(255,222,131)),(.25,(230,140,42)),(.68,(170,75,20)),(.96,(255,192,83))])+(
        78*dip((x+.28)/.28,(y+.42)/.23)-38*gauss((d-.97)/.12)+32*gauss((d-.78)/.062))[...,None]
def stud(a,x,y,weight=1):
    d=length(x,y)
    a=mix(a,(33,16,26),.72*gauss(length(x,y-.2)/1.32)*weight)
    a=mix(a,(63,28,24),step(1.08-d,.22)*weight)
    return mix(a,brass(x,y,d),step(.92-d,.16)*weight)
def crest(a,x,y):
    d=length(x,y)
    a=mix(a,(36,11,23),.65*gauss(length(x,y-.17)/1.08))
    a=mix(a,(63,25,24),step(1.04-d,.085))
    g=brass(x,y,d)
    g=lit(g,38*sin(7*x+4*y)*gauss(x/.93))
    a=mix(a,g,step(.99-d,.04))
    a=mix(a,(58,30,35),step(.86-d,.026))
    glaze=grad(y,[(-.85,(18,24,48)),(-.32,(54,73,111)),(.42,(25,33,59)),(.83,(63,66,83))])
    glaze=lit(glaze,14*dip((x+.4)/.4,(y+.48)/.2))
    a=mix(a,glaze,step(.81-d,.045))
    for i,j,r in [(0,0,.32),(-.435,-.34,.145),(.435,-.34,.145),(-.435,.34,.145),(.435,.34,.145)]:
        u=(x-i)*1.27/r
        v=(y-j)/r
        a=mix(a,(12,13,30),step(1.18-length(u,v-.12),.25))
        a=mix(a,grad(v,[(-1,(255,255,241)),(.55,(255,224,153)),(1,(239,168,74))]),step(1-length(u,v),.20))
    return a
def deck(u,v):
    x,y=(u-.5)*1549,(v-.5)*2764
    d=-rect(x,y,774.5,1382,76)
    # Teal stain. Broad, diffuse streaks of light echo the tall hall windows.
    paint=grad(v,[(0,(32,106,119)),(.17,(41,133,144)),(.48,(28,112,131)),(.82,(44,138,149)),(1,(31,109,123))])
    p=grain(y,x,1.75)
    a=lit(paint,.46*p+3*noise(y/16,x/6)+2*noise(x/64,y/110))
    a=lit(a,11*dip((x+366)/340,y/1200)-12*gauss(d/55))
    a=mix(a,(167,233,219),(.135*gauss((x+.2*y-345)/150)+.115*gauss((x+.185*y-550)/63)+.086*gauss((x+.13*y+384)/145))*(.76+.24*cos(y*.006)))
    # A family of scuffed crescents from repeated play
    for h,k,ang,size,dx in [(-432,-675,-.69,85,8),(174,807,-.36,72,7),(530,-103,.8,112,4),(-239,1074,.83,55,8),(369,-1174,1.7,140,5),(-679,190,.78,62,8),(667,473,.4,80,5),(508,603,-.4,36,9),(-372,697,.5,45,8)]:
        xx=(x-h)*cos(ang)+(y-k)*sin(ang)
        yy=(x-h)*sin(ang)-(y-k)*cos(ang)+xx**2/450
        a=lit(a,dip(xx/size,yy/dx)*11+dip((xx+15)/(size*.6),(yy-7)/2.3)*16)
    # Printed wave borders are screened into the wood.
    waves=seigaiha(x,abs(y)-1172,231,132,9)
    a=mix(a,(175,223,205),waves*(.248+.035*noise(x/100,y/105))*(1-gauss(x/19)))
    nick=wear(y,x)*gauss((d-17)/17)+wear(x,y)*gauss((d-20)/21)
    a=mix(a,(226,163,92),nick*.62)
    # Small nicks clustered where the end grain takes paddle knocks.
    dirt=gauss((d-40)/19)*sat(.12+.64*noise(x/50,y/51))
    a=mix(a,(248,192,107),dirt*wear(x/1.5,y)*.78)
    for xx,yy,r in [(-531,1157,52),(238,-1267,33),(661,74,41),(-604,-1110,51),(681,-728,24)]:
        a=lit(a,gauss((length(x-xx,y-yy)-r)/3.7)*sat(.19+.8*noise(x/38,y/35))*13)
    # slightly distressed ivory court lines
    mask=mx(step(12.1-abs(d-25.7),2.3),step(6.8-abs(x),2.1)*step(d-21,3))
    a=lit(a,-14*gauss((d-39)/4)-9*gauss((abs(x)-7.6)/3))
    a=mix(a,lit((255,244,211),p*.46),mask*(1-.18*wear(y,x)))
    a=lit(a,-15*gauss((d-12)/4))
    amber=lit((217,136,65),grain(y+x,d)*1.35+34*gauss((d-4)/5)-54*gauss((d-13.5)/2))
    a=mix(a,amber,step(13.5-d,2.2))
    a=lit(a,-42*dip((abs(x)-775)/42,y/52)-11*dip((abs(x)-765)/106,y/123))
    return a
def blade(u,v,name):
    x=(u-.5)*164
    z=202.2-v*164.2
    # Closest point to the carved edge
    d=np.full_like(x,500)
    for (a,b),(c,e) in zip(outline,outline[1:]):
        t=sat(((abs(x)-a)*(c-a)+(z-b)*(e-b))/((c-a)**2+(e-b)**2))
        d=mn(d,length(abs(x)-a-t*(c-a),z-b-t*(e-b)))
    shades={
      'red':[(0,(241,69,53)),(.32,(223,45,42)),(.73,(196,30,37)),(1,(143,30,37))],
      'blue':[(0,(66,125,230)),(.32,(46,91,198)),(.73,(38,73,167)),(1,(24,41,111))],
      'black':[(0,(68,61,72)),(.35,(50,45,57)),(.68,(39,33,44)),(1,(27,23,35))]}
    a=grad(v,shades[name])
    a=lit(a,noise(x/6,z/6)*2.3+noise(x/.62,z/.62)*5+noise(x/1.6,z/1.6)*2)
    a=lit(a,-16*gauss(d/9)+10*gauss((d-8)/13)*sat(x/60)+19*dip((x+39)/38,(z-164)/26))
    a=mix(a,(255,230,196),.085*dip((x+31)/54,(z-169)/49))
    # fine embossed rubber with broken highlights
    period=1.93
    ys=z/period
    xs=x/period+np.floor(ys)*.5
    q=length((xs%1)-.5,(ys%1)-.42)
    a=lit(a,12*gauss((q-.27)/.095)-2.85+noise(x/.53,z/.5)*3)
    wave=seigaiha(x+43,75-z-.205*(x+28)-.0024*(x+17)**2,49,28,1.85)
    a=mix(a,(255,236,201) if name!='blue' else (189,223,255),wave*.33*sat((z-39)/10))
    for xx,zz,r in [(41,93,6.55),(50,105.5,3.25),(53,88,2.78)]:
        h=(x-xx)/r
        k=(zz-z)/r
        a=mix(a,(25,12,32),.36*step(1.06-length(h,k-.12),.17))
        a=mix(a,grad(k,[(-1,(255,252,228)),(.4,(255,222,164)),(1,(243,170,97))]),step(1-length(h,k),.14))
        a=lit(a,30*dip((h+.37)/.25,(k+.45)/.17))
    # rolled perimeter, thin glint of maple on the outside of the rubber
    sheen=sat(.47-x*.006+(z-122)*.004)
    # break up the edge of the coloured rubber and the screenprint
    a=lit(a,gauss((d-4)/2)*wear(x*5,z*5)*28)
    a=lit(a,(33*sheen-23)*gauss((d-2.3)/1.7)+36*(sheen+.25)*gauss((d-3.25)/.85))
    a=mix(a,(77,35,36),step(1.77-d,.50)*.92)
    a=mix(a,lit((247,183,100),36*sheen-21*gauss((d-1.4)/.45)),step(1.3-d,.33))
    # shallow arched seat above the handle
    s=z-39.8+.00145*x*x
    a=lit(a,-28*gauss((s-1.05)/1.9)-17*gauss(s/6))
    a=mix(a,lit((248,175,83),grain(z,x,.36)+35*gauss((s+.6)/.6)),step(-s,.5))
    return a
def grip(u,v):
    z=38-v*106
    w=np.interp(z,gripZ[::-1],gripX[::-1])
    # Recover the actual x on each triangle, so the inlaid crest stays circular.
    xs=np.array(sections())[:,:11,0]
    i=(u*10).astype('i')
    j=np.searchsorted(-np.array(gripZ),-z)-1
    dx=u*10-i
    dy=(z-np.array(gripZ)[j])/(np.array(gripZ)[j+1]-np.array(gripZ)[j])
    x=(1-mx(dx,dy))*xs[j,i]+mn(dx,dy)*xs[j+1,i+1]+mx(0,dx-dy)*xs[j,i+1]+mx(0,dy-dx)*xs[j+1,i]
    x=np.sign(x)*mn(abs(x),1.03*w)
    y=x*(.83+.17*15/w)
    a=grad(abs(u-.5),[(0,(237,161,75)),(.12,(252,189,101)),(.205,(241,165,70)),(.32,(207,121,47)),(.395,(162,76,38)),(.49,(113,48,32))])
    p=grain(z,y,.27)
    a=lit(a,p*1.32+4*sin(x*3+sin(z*.13)))
    a=lit(a,19*gauss((u-.27)/.058)+18*gauss((u-.81)/.04)+11*gauss((z+49)/11))
    plain=a.copy()
    # stained inlaid stripe
    a=mix(a,lit((142,60,31),p),step(3.9-abs(x),.27))
    a=mix(a,lit((255,226,138),p),step(3.51-abs(x),.2))
    a=mix(a,lit((130,37,25),p),step(2.89-abs(x),.23))
    a=mix(a,lit((212,52,31),p*.81+16*gauss((x+1)/.52)),step(2.38-abs(x),.22))
    a=mix(a,plain,step(z-22,1.7))
    rim=gauss((z+57)/5)
    a=lit(a,21*rim-54*gauss((z+69)/7)+16*gauss((z-37)/1.05))
    a=lit(a,-19*gauss((z-32)/3.2)*sat((abs(x)-11)/12))
    a=crest(a,x/14.2,(24.4-z)/11.3)
    return a
def ply(u,v):
    a=grad(u,[(0,(118,56,34)),(.05,(255,199,118)),(.24,(236,157,79)),(.27,(153,71,42)),(.31,(255,222,157)),(.47,(245,187,97)),(.51,(124,64,36)),(.55,(249,198,114)),(.71,(255,224,150)),(.75,(156,75,35)),(.8,(235,156,84)),(.96,(255,199,116)),(1,(101,53,39))])
    return lit(a,grain(v*228,u*11,.2)*.89+11*sin(v*11)-12)
def leg(u,v):
    s=u*496
    z=(1-v)*693
    k=np.interp(s,[0,12,24,74,124,136,148,198,248,260,272,322,372,384,396,446,496],
                [12,29,15,5,-6,-24,-29,-40,-46,-54,-48,-40,-26,-8,-5,-2,12])
    local=(s-24)%124
    e=mn(abs(local-100),mn(local,124-local))
    wood=grain(z,s,.63)
    a=grad(z,[(0,(156,69,37)),(129,(191,98,44)),(239,(214,124,53)),(380,(221,134,59)),(520,(185,99,43)),(558,(166,74,36)),(585,(202,108,45)),(640,(182,88,38)),(680,(135,60,34)),(693,(80,31,27))])
    a=lit(a,wood*1.32+k+16*gauss((local-15)/21)-15*gauss((local-96)/22))
    a=lit(a,22*gauss(e/3.4)+13*gauss((z-342)/66)*gauss((s-461)/29))
    a=lit(a,-30*gauss((z-551)/8)+30*gauss((z-561)/6)-31*gauss((z-556)/3.3))
    a=lit(a,-38*gauss((z-98)/12)-47*gauss((z-695)/28))
    a=lit(a,-25*gauss((z-220)/90)*gauss((s-312)/85))
    a=mix(a,(255,205,124),wear(z,s)*gauss(e/7)*.64)
    # shadow of the beam and haunch on the inside of the leg
    hood=sat((s-120)/55)*sat((394-s)/52)
    a=mix(a,(72,25,19),.44*hood*sat((z-298)/116))
    a=mix(a,(98,41,20),.79*gauss((z-410)/21)*hood)
    a=lit(a,-45*gauss((z-210)/56)*gauss((s-325)/68))
    a=lit(a,9*dip((s-60)/13,(z-358)/122)+6*dip((s-461)/19,(z-279)/111))
    # Clear little pin heads distinguish pegs from the dark bracket around each foot
    for h in (74,446):
        a=stud(a,(s-h)/13,(608-z)/14)
    foot=grad(z,[(0,(25,18,30)),(14,(44,32,40)),(28,(32,32,51)),(68,(45,54,78)),(90,(24,22,34)),(103,(23,20,37))])
    shine=23*gauss((local-12)/12)+12*gauss((local-94)/8)+24*gauss(e/3.6)
    foot=lit(foot,.6*k+shine+.23*wood)
    for h,w in [(12,6.3),(86,8)]:
        foot=mix(foot,(26,14,26),step(w+4-abs(z-h),2.4))
        trim=grad((z-h)/w,[(-1,(143,64,28)),(-.59,(218,117,40)),(.8,(255,207,87)),(.98,(255,243,158))])
        foot=mix(foot,lit(trim,k+shine+wood*.24),step(w-abs(z-h),2))
    for h in (74,198,322,446): foot=stud(foot,(s-h)/9.3,(48-z)/10)
    return mix(a,foot,step(97-z,2.4))
def apron(u,v,long):
    extent=1083 if long else 586
    x=(u-.5)*2*extent
    z=693-v*281
    tip=extent-abs(x)
    curl=grain(x,z,.77)
    a=grad(z,[(552,(97,41,27)),(565,(159,68,34)),(578,(138,59,30)),(632,(115,46,26)),(666,(92,38,27)),(693,(50,20,25))])
    a=lit(a,curl*.83-32*gauss((tip-15)/39)+15*gauss((z-565)/6)-13*gauss((z-583)/6))
    # nested rules with curved corners
    frame=rect(x,z-618,extent-61,39,10)
    a=lit(a,-26*gauss((frame+2)/5)+9*gauss((frame-5)/4.3))
    a=mix(a,lit((241,158,62),curl*.51+15*sin(x*.017)+17*sin(x*.003)),step(3.35-abs(frame),2.7)*.89)
    a=lit(a,8*dip(x/212,(z-622)/47))
    # scooped haunch at the end of the apron
    arc=np.interp(tip,[0,34,100,192,350],[412,484,536,555,555])
    b=lit((189,96,42),grain(tip,z-arc,.53)-28*gauss((tip-8)/14)-31*gauss((z-553)/14)+27*gauss((z-arc-8)/6))
    b=lit(b,-28*gauss((z-arc)/5)+18*gauss((z-arc-18)/4))
    b=lit(b,-28*gauss((tip-4)/12)*sat((515-z)/51))
    a=mix(a,b,step(555-z,2))
    if long:a=crest(a,x/87,(616-z)/56.5)
    return a
def rim(u,v):
    # One long apron side and one end per repeat
    s=u*(2*1395+2*787.5-4*89+pi*89)
    y=v*69
    a=grad(v,[(0,(225,150,66)),(.07,(255,188,95)),(.16,(255,198,107)),(.22,(209,118,42)),(.37,(202,102,39)),(.62,(186,83,33)),(.78,(176,80,32)),(.84,(217,129,48)),(.90,(135,58,29)),(1,(92,39,27))])
    p=grain(s,y,.93)
    a=lit(a,1.13*p+9*sin(s*.013)+6*sin(s*.04))
    a=lit(a,23*gauss((y-12)/2.1)-19*gauss((y-17)/2.6)+25*gauss((y-55)/1.7))
    a=lit(a,-15*gauss((y-46)/2.3)+13*gauss((y-49)/2))
    for corner in (70,1605):
        a=lit(a,32*gauss((s-corner)/34)+13*gauss((s-corner)/92)-9*gauss((s-corner-77)/18))
    a=mix(a,(255,222,145),wear(s,y)*(.6*gauss((y-12)/6)+.4*gauss((y-55)/6)))
    speck=wear(s*.42,y*.72)
    a=mix(a,(253,202,102),speck*.53*gauss((y-15)/9))
    for loc,height,wid,depth in [(152,24,20,2.2),(811,43,39,2.3),(1218,26,45,1.68),(1540,19,36,2.7),(1533,27,17,1.9),(1832,39,22,1.85),(2117,25,52,2.1),(3247,18,36,2.6),(3733,26,28,1.7),(4043,44,12,2.2)]:
        X=(s-loc)/wid
        H=(y-height+X*2)/depth
        a=lit(a,gauss(X)*(-48*gauss(H)+57*gauss(H-1.7)))
    for xx,yy,w,d in [(343,15,28,4),(375,15,11,3),(1442,16,15,5),(1680,50,38,3),(2313,12,24,4),(2721,18,42,3.5),(3571,14,33,5),(3712,48,27,2.7),(3945,20,17,3)]:
        e=abs((y-yy)/d+.4*sin(s*.31))+abs(s-xx)/w
        a=mix(a,(121,49,27),.6*step(1.14-e,.58))
        a=mix(a,(255,223,147),.95*step(.84-e,.59))
    return lit(a,-52*gauss((s-2987)/57))
def rail(u,v):
    x=(u-.5)*2262
    # lower face, bevel, outward face, bevel, top face, back bevel, inner face, lower bevel
    k=np.interp(v*8,[0,.8,1,1.15,2,2.4,2.96,3.2,4,4.35,4.94,5.1,6,6.6,7.18,7.96],[-46,-41,-22,8,0,4,22,40,48,35,13,5,-24,-27,-40,-46])
    p=grain(x,v*192,.76)*1.25
    a=lit((164,75,37),k*1.23+p-68*gauss((abs(x)-1121)/82)+6*sin(x*.009))
    a=lit(a,24*gauss((v-.399)/.022)-18*gauss((v-.367)/.012)+12*gauss((v-.261)/.018))
    a=lit(a,-17*gauss((abs(x)-1065)/5.2)+16*gauss((abs(x)-1058)/4))
    return a
def post(u,v):
    u=u+.0625
    z=915-v*210
    k=9*sin(2*pi*u*3)+16*sin(2*pi*u*5)-14*cos(2*pi*u)
    k+=21*gauss(((u*8)%1-.09)/.1)+6*noise(u*50,z/14)
    a=grad(z,[(705,(25,19,34)),(719,(49,48,66)),(749,(32,32,52)),(764,(68,75,98)),(773,(43,46,67)),(840,(44,44,64)),(862,(21,15,30))])
    a=lit(a,k-24*gauss((z-769)/3.1)+25*gauss((z-748)/2.6))
    a=stud(a,(u-.5)/.058,(727-z)/10)
    a=stud(a,(u-.5)/.035,(821-z)/4.5)
    gold=grad(z,[(858,(63,25,26)),(865,(255,186,53)),(869,(145,66,23)),(875,(83,31,17)),(881,(186,91,21)),(895,(254,167,35)),(904,(255,203,82)),(915,(255,219,124))])
    gold=lit(gold,k*.68+22*gauss((z-881)/2)+52*dip((u-.409)/.078,(z-901)/6)+59*dip((u-.436)/.031,(z-900)/4))
    return mix(a,gold,step(z-860,1.5))

def paint(name,u,v):
    if name in ('red','blue','black'):return blade(u,v,name)
    if name in ('long','short'):return apron(u,v,name=='long')
    if name=='butt':
        a=lit((170,83,42),grain(u*20,v*16,.2)+9*sin(v*27))
        return mix(a,(155,40,20),step(.137-abs(u-.5),.045))
    if name=='bracket':return lit((37,27,44),10*sin(u*4))
    if name=='cap':return lit((255,221,122),12*sin(u*5))
    if name=='sole':return lit((52,30,31),noise(u*13,v*13)*7)
    if name=='shadow':return lit((83,39,28),grain(u*2130,v*280)-31*gauss(v/.19))
    if name=='cove':
        a=lit((103,43,22),grain(u*1460,v*86,.8)+28*gauss((v-.97)/.04))
        a=lit(a,-12*gauss((v-.12)/.11)+9*gauss((u-.09)/.06))
        return mix(a,(98,41,20),.88*gauss(u/.057))
    if name=='under':
        x=abs(u-.5)*1575
        y=abs(v-.5)*2790
        d=mx(x-640,y-1137)
        return lit((89,47,34),grain(2790*v,1575*u,2)-39*gauss(d/95)+8*gauss((d-195)/34))
    return globals()[name](u,v)
def bake():
    global rng
    rng=np.random.default_rng(2031)
    out=np.full((1024,1024,3),80,'f')
    for name,(x,y,w,h) in charts.items():
        ss=2 if name=='deck' else 3
        v,u=np.mgrid[0:h*ss,0:w*ss]
        color=paint(name,(u+.5)/(w*ss),(v+.5)/(h*ss))
        arr=np.clip(color,0,255).reshape(h,ss,w,ss,3).mean((1,3))
        out[y-6:y+h+6,x-6:x+w+6]=np.pad(arr,((6,6),(6,6),(0,0)),mode='edge')
    img=bpy.data.images.new('Bathhouse',width=1024,height=1024,alpha=False)
    px=np.ones((1024,1024,4),'f')
    px[:,:,:3]=out[::-1]/255.
    img.pixels.foreach_set(px.ravel())
    img.update()
    img.filepath_raw=os.path.abspath('tmp/Bathhouse.jpg')
    img.file_format='JPEG'
    img.save(quality=100)
