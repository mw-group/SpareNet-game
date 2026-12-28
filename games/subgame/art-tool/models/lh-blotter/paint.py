"""Colour painting on the continuous cage, before atlas filtering.
Coordinates are millimetres. Each little stroke, including the slotted screws,
is part of the colour bake. No runtime procedural materials are needed.
"""
import numpy as np
from numpy import sin,cos,exp,abs,sqrt,minimum as mn,maximum as mx,hypot
def clamp(x):return np.clip(x,0,1)
def smooth(x):
    a=clamp(x);return a*a*(3-2*a)
def fade(x,a,b):return smooth((x-a)/(b-a))
def gauss(x,w):return exp(-(x/w)**2)
def box(x,y,a,b,r):
    p=abs(x)-a+r;q=abs(y)-b+r
    return mn(mx(p,q),0)+hypot(mx(p,0),mx(q,0))-r
def seg(x,y,x0,y0,x1,y1):
    a,b=x1-x0,y1-y0
    u=clamp(((x-x0)*a+(y-y0)*b)/(a*a+b*b))
    return hypot(x-x0-a*u,y-y0-b*u)
def mix(a,b,x):return np.asarray(a)+(np.asarray(b)-np.asarray(a))*clamp(np.asarray(x))[...,None]
def val(a,x):return np.array(a)*np.asarray(x)[...,None]
def ramp(x,colors):
    xs,rgb=zip(*colors)
    return np.stack([np.interp(x,xs,c) for c in zip(*rgb)],1)
def inside(d,t=1.5):return fade(d,t,-t)
def polygon(x,y,points):
    s=0;d=1.e5
    for (a,b),(c,e) in zip(points,points[1:]+points[:1]):
        d=mn(d,seg(x,y,a,b,c,e))
        s=s+(((y>b)!=(y>e))&(x<(c-a)*(y-b)/(e-b+1e-8)+a)).astype(int)
    return d*(1-2*(s%2))
navy=(20,32,54)
ice=(182,255,244)
white=(255,254,244)
def screw(c,x,y,r=13):
    d=hypot(x,y)/r
    c=mix(c,(52,46,48),gauss(d,1.18)*.69)
    c=mix(c,(255,255,255),gauss(d-1.06,.15)*clamp(.55-y/r))
    c=mix(c,(48,45,55),inside(d-.94,.12))
    metal=ramp((y-x*.55)/r,[(-1,(234,222,191)),(-.49,(131,121,122)),(-.25,(53,58,67)),(.26,(194,187,170)),(.58,(255,255,255)),(1,(143,127,100))])
    c=mix(c,metal,inside(d-.755,.07))
    return mix(c,(49,47,53),inside(seg(x,y,-r*.31,-r*.29,r*.31,r*.29)-r*.13,.09*r))
def bolt(c,x,y,k=1):
    x=x/k;y=y/k
    d=polygon(x,y,[(3,59),(32,59),(5,10),(40,10),(-21,-59),(-3,-10),(-39,-10)])
    c+=val((0,133,124),gauss(d,12)*.44)
    c=mix(c,mix((20,238,192),(185,255,239),fade(y,-6,59)),inside(d))
    return mix(c,white,gauss(d+3,2.4)*fade(x,20,-35)*.8)
def paint(ch,m,x,y,z,nx,ny,nz,ao,u,v):
    X=abs(x)
    key=clamp(.51+.43*nz-.19*nx-.10*ny)
    side=clamp(abs(nx))
    # Narrow reflected softboxes, deliberately painted in local orientation
    shine=gauss(nz-.56,.105)*(.72+.22*cos(6*nx+3*ny))
    rim=gauss(nz+.51,.19)
    high=gauss(nz-.79,.065)*(.66+.33*sin(7*nx-4*ny))
    top=gauss(nz-.93,.085)*gauss(nx+.28,.21)
    stripe=gauss(nx+.48,.115)+gauss(nx-.79,.07)*.7
    spark=stripe*gauss(nz-.55,.46)
    shade=clamp(ao*1.32)
    if m in ('china','rearhead','casing','coat'):
        c=ramp(key,[(0,(114,127,154)),(.29,(176,187,208)),(.51,(227,225,217)),(.76,(252,244,226)),(1,(255,253,245))])
        c+=val((23,25,25),shine+high+spark*.97)+val((6,31,27),rim)
        c+=val((17,12,9),gauss(nz-.19,.29))
        if m=='china':
            a=z-1260
            d=box(x,a,220,148,47)
            c=mix(c,(116,96,86),.69*gauss(d,7))
            c+=val((45,46,49),gauss(d-8,4))
            c=screw(c,X-212,abs(a)-150,12)
        if m=='rearhead':
            a=z-1260
            d=box(x,a,212,151,37)
            c+=val((44,52,53),gauss(d-5,3)+gauss(d+6,3))
            c=mix(c,(76,67,72),gauss(d,3.2))
            for sideZ in [-1,1]:c=screw(c,X-179,a-sideZ*119,15)
            # Recessed cell door, LED charge emblem and twin vents
            d=box(x,a-19,122,86,19)
            c+=val((49,50,52),gauss(d-5,4))
            c=mix(c,(49,56,64),inside(d-1,3))
            c=mix(c,(8,19,34),inside(d+3))
            cell=mix((20,33,51),(49,71,91),clamp(.53+.0036*a-.0019*x))
            cell+=val((18,36,38),gauss(x,62)*gauss(a-16,59))
            cell+=val((14,19,21),gauss(x-.73*a+55,25))
            c=mix(c,cell,inside(d+9))
            c=mix(c,(120,151,173),gauss(d+10,1.6)*.6)
            c=bolt(c,-x,a-19,1.11)
            for s in [-1,1]:c=screw(c,X-100,a-19-63*s,7)
            for g in [-92,-122]:
                d=box(x,a-g,84,10,10)
                c+=val((54,58,58),gauss(d-4,3.6))
                c=mix(c,(88,87,92),inside(d,2))
                c=mix(c,(23,37,51),inside(d+3,2))
        if m=='casing':
            # trim lines round the body of the radio
            d=y-366
            c=mix(c,(130,123,122),gauss(d,3.6)*.8)
            c+=val((45,50,55),gauss(d-6,4))
            radius=hypot(y-239,z-1260)
            c=mix(c,(60,53,55),gauss(radius-94,12)*fade(X,225,275))
            c=mix(c,(58,62,73),gauss(hypot(x,y-240)-54,12)*fade(z,1400,1460))
            sel=fade(X,226,253)
            for i in range(3):
                d=seg(y,z,104+26*i,1128,128+26*i,1160)-6
                c+=val((54,60,64),gauss(d-5,3)*sel)
                c=mix(c,(71,91,105),inside(d,2)*sel)
            for a in [112,335]:
                c=mix(c,screw(c,y-a,z-1389,11),sel)
        if m=='coat':
            for i in (-1,1):c=screw(c,x-155*i,z-936,13)
            for i in range(3):
                d=box(x-87-20*i,z-903,6,17,6)
                c=mix(c,(38,80,99),inside(d-2))
                c=mix(c,(39,218,183),inside(d+1))
            d=box(x,z-774,128,95,26)
            c=mix(c,(113,74,59),inside(d-5)*fade(y,359,392))
            plate=ramp(z,[(670,(213,106,18)),(690,(254,160,30)),(830,(255,190,39)),(851,(255,221,69)),(870,(217,116,23))])
            plate+=val((21,39,65),gauss(d+9,4))
            for zz in (719,753,787,821):
                g=box(x,z-zz,68,7,7)
                plate+=val((29,38,56),gauss(g-4,3))
                plate=mix(plate,(103,66,49),inside(g,2))
            plate=screw(plate,X-101,z-840,10)
            c=mix(c,plate,inside(d)*fade(y,359,392))
            c=mix(c,(73,75,85),gauss(y-261,3.5)*.7)
        return c*val((1,1,1),1-.56*shade)+val((0,1,7),shade)
    if m=='gasket':
        return mix((26,35,50),(124,135,145),gauss(nz-.18,.47)*.69)
    if m=='screen':
        a=z-1260
        d=box(x,a,202,132,42)
        c=mix((10,21,38),(39,60,86),clamp(.48+a/270-x/800))
        c+=val((22,23,28),gauss(x-.66*a+185,40)*fade(a,-86,115))
        c+=val((22,35,45),gauss(d+10,2.5)*.5)
        c=mix(c,(2,12,23),fade(d,-12,4)*.94)
        # glass reflection
        c=mix(c,(226,253,255),.75*gauss(((x+160)*.88+(a-105)*.48),24)*gauss((a-105)*.88-(x+160)*.48,7.8))
        ex=X-101
        ez=a-3
        eye=box(ex,ez,33,55,32)
        brow=seg(ex,a-102+.009*ex*ex-.14*ex,-30,-2,27,0)-6.2
        smile=seg(x,a+89-.0061*x*x,-57,0,57,0)-6.2
        f=mn(eye,mn(brow,smile))
        c+=val((0,93,85),gauss(mx(0,f),17)*.54)
        c=mix(c,(33,219,203),inside(f))
        c=mix(c,(153,255,225),inside(eye+4))
        c=mix(c,(222,255,247),gauss(ex+4,21)*gauss(ez+6,36))
        c=mix(c,white,inside(hypot(x-np.sign(x)*101+6,ez-27)-10,1.5))
        c=mix(c,(145,255,227),inside(smile+3))
        blush=hypot(X-148,(a+70)*1.95)
        c+=val((94,16,29),gauss(blush,34))
        c=mix(c,(255,112,122),inside(blush-23,3))
        return c
    if m in ('gold','ear','glove','gauntlet','brass'):
        c=ramp(key,[(0,(114,54,26)),(.18,(182,81,18)),(.39,(239,126,11)),(.58,(255,177,11)),(.77,(255,207,36)),(1,(255,241,117))])
        c+=val((55,57,103),shine+high+spark)+val((33,25,9),rim)
        if m in ('ear','gold'):
            a=z-1260;r=hypot(y-239,a)
            c+=val((15,39,-8),fade(x,250,328))
            c+=val((6,12,6),gauss(r-31,24))
            c=mix(c,(113,54,22),gauss(X-283,3)*.9)
            c=mix(c,(112,58,26),gauss(X-295,4)*.89)
            c+=val((57,52,99),gauss(X-307,5))
            c=mix(c,(121,59,12),gauss(r-60,4)*.87)
            c+=val((58,45,103),gauss(r-68,3.8)+gauss(r-52,3.8)*fade(a,-25,24))
            c+=val((44,47,131),gauss(r-74,5)*fade(210-y+a,-20,70))
            c+=val((38,46,113),gauss(a-32,28)*gauss(y-215,32))
        if m=='glove':
            q=(200+y)*(-.577)+(z-821)*.817
            d=-(y+200)*.817-(z-821)*.577
            # finger separations on the curved knuckles
            for g in [-26,19]:
                h=q-g-.00066*(X-178)**2-.034*(X-179)
                sel=fade(d,-46,-7)*fade(X,253,232)*fade(X,149,172)
                c=mix(c,(111,46,13),gauss(h,5.2)*sel)
                c+=val((52,57,87),gauss(h-7,4.6)*sel)
            c+=val((18,51,89),gauss(X-215,26)*gauss(d-36,7))
            c=mix(c,(121,59,25),gauss(d+51-.32*(X-87),5)*fade(X,134,99)*fade(q,-55,-16))
            c+=val((73,45,7),gauss(X-137,42)*gauss(d+35,13))
            c=mix(c,(147,68,16),gauss(q-23+.28*(X-120),4)*fade(X,164,128)*fade(d,-88,-60))
        if m=='gauntlet':
            c*=.92
            if 'wrist' in ch:
                c=mix(c,(179,78,14),gauss(v-.13,.08))
                c+=val((34,47,73),gauss(v-.28,.072))
            if 'sleeve' in ch:
                c=mix(c,(108,58,32),gauss(v-.964,.009))
        if m=='brass':
            c+=val((33,42,83),gauss(z-657,10))
        return c*val((1,1,1),1-.52*shade)
    if m=='ruby':
        f=(np.arctan2(y-240,x)*10/6.28318+.5)%1
        c=mix((171,14,33),(255,54,53),fade(z,1635,1689))
        return c+val((46,61,45),f)+val((52,114,99),gauss(z-1684,3.1))+val((51,106,125),fade(z,1690,1724)*(.25+.75*f))
    if m=='lamp':
        p=(X-255)*.982+(y+766)*.118-(z-610)*.128
        q=(y+766+z-610)*.707
        r=hypot(p,q)
        c=ramp(r,[(0,(255,255,247)),(39,(255,254,200)),(51,(255,238,144)),(58,(255,251,226)),(64,(255,208,88)),(72,(238,132,35))])
        return c+val((25,25,77),gauss(p+22,28)*gauss(q-31,9))
    if m in ('hood','well','side','stern','seat'):
        c=ramp(key,[(0,(9,52,71)),(.22,(5,86,94)),(.43,(3,125,123)),(.61,(5,152,142)),(.78,(19,193,170)),(1,(59,207,182))])
        c+=val((75,59,51),shine+high*.66+spark)+val((9,35,30),rim)+val((27,28,20),top)
        c+=val((19,36,39),gauss(nz+.1,.12)*(.5+.5*cos(nx*2.7)))
        c+=val((17,34,30),gauss(nz-.68,.26))
        if m=='seat':
            c=mix(c,(18,56,65),inside(box(x,y-244,219,170,67)))
            c*=val((1,1,1),.65+.35*fade(mx(X-210,abs(y-244)-163),0,45))
        if m=='hood':
            # Centre racing ribbons and the swept crease on each fender
            sel=fade(y,-204,-241)*fade(z,471,531)
            d=box(X-40,y+634,29,339,12)
            stripe=mix((215,185,136),(255,250,212),key+.19)
            c=mix(c,stripe,inside(d)*sel)
            c=mix(c,(251,242,200),gauss(X-81,2.6)*sel*fade(y,-345,-366)*.9)
            c+=val((71,56,50),gauss(X-143+.09*(y+376),8)*sel*.65*fade(y,-826,-634))
            c=mix(c,(0,53,72),gauss(X-154+.09*(y+376),5)*sel*.43*fade(y,-826,-634))
            # lake of reflected colour and the tapered glint along the brow
            c+=val((88,54,40),gauss(X-292-.052*(y+450),19)*gauss(y+481,171)*fade(nz,.25,.80))
            c+=val((46,27,18),gauss(nz-.61,.16)*gauss(z-580,42)*gauss(y+498,174))
            # inset polished grille
            d=box(x,z-423,263,95,54)
            sel=fade(y,-776,-838)
            c=mix(c,(4,44,58),gauss(mx(d,0),12)*sel)
            grille=ramp(d,[(-45,(32,31,42)),(-33,(47,45,52)),(-31,(134,115,99)),(-26,(235,222,186)),(-22,(255,255,245)),(-10,(172,164,161)),(-5,(225,218,210)),(0,(86,91,108))])
            for g in [405,439,473]:
                h=box(x,z-g,224,9,9)
                grille=mix(grille,ramp(z-g,[(-9,(88,81,84)),(-1,(194,185,174)),(5,(255,249,230)),(10,(140,127,122))]),inside(h,2)*inside(d+30))
            c=mix(c,grille,sel*inside(d))
            # headlight rim shadow
            r=hypot(X-255,(y+766+z-610)*.707)
            c=mix(c,(12,51,63),gauss(r-87,8)*fade(r,70,77)*.94)
            c+=val((83,69,51),gauss(r-100,4)*fade(z,580,640))
        # Golden rolled top band and two inset fasteners
        if ch=='dash' or m=='well':
            o=hypot(x,(y+341)*.71)
            c=mix(c,(12,64,75),fade(o,88,37)*.91)
            c=mix(c,(13,47,59),gauss(o-47,4))
            c+=val((39,49,41),gauss(o-58,4))
        if m in ('stern','well','side'):
            d=box((y-758)*.82,z-738,125,54,24)
            c=mix(c,(12,47,61),gauss(d-2,11)*.8)
            gold=ramp(z,[(680,(174,78,18)),(693,(232,123,15)),(717,(255,165,9)),(772,(255,191,14)),(791,(255,223,75))])
            gold+=val((37,51,94),gauss(d+7,5)+gauss(X-334,13)+gauss(z-777,5)*.73)
            gold=mix(gold,(150,64,17),gauss(d+1,3))
            c=mix(c,gold,inside(d,2))
            c=mix(c,screw(c,X-304,z-738,18),fade(y,699,749))
            c=mix(c,screw(c,y-650,z-738,15),fade(X,313,343))
        if m in ('stern','side'):
            # Rear coach lines and a cast wing badge on the battery cover
            s=fade(y,668,724)
            d=box(x,z-521,318,139,48)
            c=mix(c,(4,71,76),gauss(d,4.2)*s*.68)
            c+=val((27,54,50),gauss(d+6,4.3)*s)
            c+=val((30,48,35),gauss(X-280,28)*s*gauss(z-534,114))
            c+=val((18,41,37),gauss(z-613,57)*gauss(x,194)*s)
            for j in range(3):
                h=seg(X,z,58,552-j*26,188-j*34,566-j*29)-7
                c=mix(c,(2,65,69),gauss(h,7)*s)
                c=mix(c,mix((243,152,37),(255,238,155),fade(h,-7,-1)),inside(h)*s)
            r=hypot(x,z-536)
            badge=ramp(r,[(0,(21,51,62)),(54,(24,45,63)),(57,(253,188,56)),(63,(255,210,66)),(69,(255,250,194)),(72,(173,90,17)),(74,(25,66,73))])
            badge=bolt(badge,-x,z-536,.68)
            c=mix(c,badge,inside(r-77,3)*s)
        if m in ('well','side','hood','stern'):
            # tapered inlay along both sides
            a=clamp((y+706)/1250)
            lo=402-7*sin(a*3.14)
            hi=lo+70+35*a
            end=-702+65*(1-clamp((z-lo)/92))**3
            d=box(y-(end+550)/2,z-(lo+hi)/2,(550-end)/2,(hi-lo)/2,17)
            sel=fade(X,312,351)
            c=mix(c,(4,54,66),gauss(mx(d,0),10)*sel)
            gold=ramp((z-lo)/(hi-lo),[(0,(183,86,19)),(.15,(250,142,17)),(.71,(255,179,13)),(.88,(255,215,57)),(1,(245,149,10))])
            gold+=val((35,50,89),gauss(d+8,5))
            gold=mix(gold,(172,70,7),gauss(d+21,3)*.64)
            gold+=val((0,35,71),gauss(d+26,3))
            c=mix(c,gold,inside(d,2)*sel)
            c=mix(c,screw(c,y-496,z-451,13),sel)
            c+=val((26,49,40),gauss(z-574-.041*y,15)*fade(z,518,584)*sel*fade(y,-143,-328))
        c*=val((1,1,1),(1-.62*shade)*(.74+.26*fade(z,361,408)))
        return c
    if m in ('pad','under'):
        base=ramp(z,[(230,(43,40,60)),(248,(35,35,46)),(269,(51,51,64)),(313,(76,77,90)),(348,(57,57,69)),(366,(29,34,44))])
        base+=val((14,19,25),gauss(z-333,5))
        if m=='under':
            d=box(x,y,350,624,65)
            return mix(base,(24,29,41),gauss(d,12))
        # polished stainless end guards
        d=abs(y)-734+.28*mx(X-410,0)
        chrome=ramp(z,[(230,(63,64,81)),(237,(113,124,153)),(247,(233,223,203)),(258,(154,151,156)),(281,(109,116,137)),(293,(95,101,124)),(299,(176,181,191)),(329,(211,218,221)),(336,(255,253,240)),(349,(238,235,225)),(360,(164,169,181)),(365,(99,114,126))])
        chrome+=val((70,65,60),gauss(X-444,22)+gauss(x+.34*(z-300)+221,41)+gauss(nx+.49,.15))
        chrome+=val((52,49,40),gauss(x+.34*(z-300)+280,12))
        chrome*=val((1,1,1),1-.22*gauss(X-478,13)-.24*gauss(z-365,17)*fade(X,410,323))
        chrome=mix(chrome,(55,56,76),gauss(d-4,6)*.86)
        c=mix(base,chrome,fade(d,-4,8))
        c=mix(c,screw(c,X-394,z-300,16),fade(abs(y),814,849))
        c=mix(c,(23,24,36),gauss(z-291,3)*fade(d,-10,-81)*.86)
        c+=val((28,24,25),gauss(z-299,3)*fade(d,-10,-81))
        return c*val((1,1,1),1-.45*shade)
    if m in ('chrome','arm','neck'):
        c=ramp(key,[(0,(50,62,91)),(.31,(82,98,128)),(.39,(148,158,173)),(.52,(100,113,137)),(.67,(168,187,205)),(.85,(235,240,245)),(1,(252,242,222))])
        c+=val((61,58,49),shine+spark+rim)
        if m=='arm':
            g=abs(((v+.008)*8.0)%1-.5)
            c=mix(c,(39,47,67),gauss(g,.066)*.92)
            c+=val((67,61,52),gauss(g-.097,.045))
            c=mix(c,(46,47,65),gauss(v-.165,.021))
        if m=='neck':
            c*=.64
            c=mix(c,(24,38,55),gauss((z%21)-10,3))
        if m=='chrome':
            c=ramp(nx,[(-1,(58,78,99)),(-.62,(121,134,150)),(-.23,(252,251,235)),(.1,(156,169,189)),(.62,(59,71,90)),(1,(167,175,163))])
            c*=val((1,1,1),1-.49*gauss(z-1494,3.5)-.39*gauss(z-1624,6))
            c+=val((33,28,24),gauss(z-1485,5))
        return c*val((1,1,1),1-.55*shade)
    if m in ('column','wheel'):
        c=ramp(key,[(0,(10,14,27)),(.4,(30,31,43)),(.66,(50,47,57)),(.86,(77,75,79)),(1,(97,90,89))])
        c+=val((39,42,47),shine+high+rim+spark)
        if ch=='hub':
            d=hypot(x,(z-821)*.817-(y+200)*.577)
            c=mix(c,(255,190,42),inside(d-24))
        return c*val((1,1,1),1-.41*shade)
    raise ValueError(m)
