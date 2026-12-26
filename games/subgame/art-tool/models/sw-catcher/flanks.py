"""Side paintings, in mm on the body and in wrap coordinates on each limb."""
import numpy as np
from numpy import sin,cos,abs,interp,where,minimum,maximum,sign
from pigment import sample,sat

def lerp(a,b,t):
    return a+(b-a)*sat(t)
def soft(a,b,t):
    t=sat((t-a)/(b-a))
    return t*t*(3-2*t)
def hump(x,w):
    return sat(1-abs(x)/w)
def rails(tag,ids):
    # The outside of each limb crosses two atlas islands. A continuous
    # circumferential coordinate gives the same paint to both sides of the cut.
    if tag in ('sleeve','tricep'):
        q=(ids-601)%10-5
        if tag=='tricep':q=abs(q)
        return where(ids>=601,q,0)
    if tag in ('boot','heel'):
        q=(ids-381)%10-5
        return q if tag=='boot' else abs(q)
    if tag in ('mane','lining'):
        root=np.array([372,373,374,375,376,377,378,*range(1287,1280,-1)])
        j=where(ids>=1413,(ids-1413)%14,(ids[:,None]==root).argmax(1))
        return where(j<4,-j,where(j<=7,j-7,minimum(j-7,14-j)))
    return ids*0

def side(tag,c,rim,actual,rail,v,concept,ink):
    X,Y,Z=actual.T*1000
    pigment0,light0=c.copy(),rim.copy()
    ax=abs(X)
    s=sign(X)
    offset=s*83
    def grain(u,v,w,h,k=0):
        return sample(ink,(u/w+k+offset+240)%510,(v/h+113+k)%510)
    # A brush with a full belly and a taper to a few interrupted bristles.
    # Distances across each stroke are measured on the surface.
    def glint(u,t,width=11,shift=0):
        u=u+shift
        run=grain(u,t,45,48,32)
        drag=grain(u,t,5,48,51)
        tip=grain(u,t,2.9,14,43)
        core=soft(width+4,width-2,abs(u+run*4+1.9*drag)+1.25*tip)
        pressure=sat(.34+.65*run+.30*drag+.21*tip+.33*sin(.074*t+s*3+1.17))
        return core*pressure

    if tag in ('sleeve','tricep'):
        q=rail
        radius=interp(Z,[430,550,670,800,970,1070,1180,1280,1380,1490],
                         [57,48,52,68,86,69,56,74,92,107])
        a=q*radius*.613
        t=interp(Z,[1080,1190,1280,1370,1450,1500,1540],[393,343,301,264,232,205,182])
        t=lerp(v,t,soft(1090,1175,Z))
        w=grain(a,Z,21,86)
        line=grain(a,Z,4.2,39,29)
        fibre=grain(a,Z,3,14)
        brush=6*w+4*line+3*fibre
        # The deltoid, the two planes of the upper arm and the hollow
        # at the elbow are taken from the profile in the painted turnaround.
        cx=interp(t,[170,200,234,268,308,344,371,401],[909,905,898,895,891,889,888,890])
        span=interp(t,[170,200,230,262,298,316,352,380,400],[12,27,35,26,26,22,18,20,19])
        u=cx+span*q*.56
        pigment=sample(concept,u,t)
        skin=where(pigment<68,116+.37*pigment,pigment)
        skin=skin*1.03+brush*.77-9-14*s-10*q-13*soft(.55,1.6,abs(q))
        skin+=13*hump(q+.5+sin(Z*.019)*.27,.57)-11*hump(q-.63+.32*sin(Z*.027),.24)
        # Follow individual edges of the sheet over the meridian. Each
        # strip starts at the height of the painted hem on the front study.
        near=[391,416,438,460,482,494,512,537,552,565,584,598,608,620,634,648,661,676]
        far=[390,402,412,429,446,465,475,497,510,528,542,558,583,599,607,619,634,644,658,674]
        bias=[-7,-15,-6,10,9,14,4,-5,-8,3,8,7,3,-4,-4,-7,-5,-4]
        cross=[-5,-3,8,8,9,-6,-5,-11,-6,-3,7,7,8,3,-4,-4,-7,-6,-7,-5]
        linen=np.zeros_like(c)
        lap=np.zeros_like(c)
        qmid=sat(1-(q/1.74)**2)
        for direction,marks,curve in [(1,near,bias),(-1,far,cross)]:
            for j,(value,bend) in enumerate(zip(marks,curve)):
                lip=value+bend*qmid+q*qmid*(4.1*sin(2.66*j+direction))
                d=t-lip+fibre*.18+line*.32+.54*grain(a,t,27,7,31)
                if not j:
                    join=d
                    layer=142+0*d
                    seam=0*d
                else:
                    # shadows cast by the overlapping edge, with the edge itself
                    # catching light only on the out-facing turns
                    seam=maximum(seam,hump(d-1.5,4.6))
                    strength=[1,.9,.55,.76,1,.82,.58][j%7]
                    layer-=strength*(51*hump(d,1.55)+24*hump(d-1,5))
                    layer+=strength*(25*hump(d+1.36,1.05)+9*hump(d+3.5,4.5))
                tone=148+14*sin(2.81*j)+6*cos(t*.27+q*1.15+j)+7*grain(a,t,28,5)
                tone+=6*grain(a,t,14,1.8,6)+4*w+4*fibre+6*line
                tone+=11*hump(q+.52,.9)-7*abs(q)-10*s-7*q+9*sat((t-560)/102)
                tone-=32*hump(d-1,4.6)
                layer=lerp(layer,tone,soft(.44,2.15,d))
            lap=where(s==direction,seam,lap)
            linen=where(s==direction,layer,linen)
            edge=join if direction>0 else where(s>0,edge,join)
        bare=lerp(skin,linen,soft(-.63,1.2,edge))
        bare+=18*hump(edge-1.5,1.2)-36*hump(edge+1.2,3.6)
        # End of the dark torn shoulder cap.
        rag=1491-15*q*q+10*w+5*line+8*sin(a*.119)+6*sin(a*.041+.5)
        paint=lerp(bare,minimum(c,50+brush)+3*line,soft(-5,6,Z-rag))
        paint-=16*hump(t-672,3.4)
        paint-=28*hump(Z-rag+7,12)
        paint+=16*hump(Z-rag-5,7)
        region=soft(1.69,1.28,abs(q))*soft(1552,1513,Z)*soft(255,304,ax)
        c=lerp(c,paint,region)
        # Follow the rising shoulder in the same stroke as the bare arm.
        high=soft(1495,1550,Z)
        across=lerp(a,Y,high)
        drop=lerp(Z,1450+360-ax,high)
        base=lerp(radius*.52,7,high)
        u=across+base+5*sin(drop*.024)
        arc=glint(u,drop+27,10)*.88
        mask=soft(2.45,1.97,abs(q))*soft(1582,1512,Z)*soft(219,272,ax)
        shoulder=soft(1420,1510,Z)
        arc=lerp(arc,glint(Y,ax,11,10),shoulder)
        mask=maximum(mask,shoulder*soft(113,181,ax))
        # Echo the bristle shapes on the original front, never stamping
        # the broad projected patch over the grazing angles.
        front=soft(18,8,abs(u))*soft(4,-17,across)
        arc=maximum(arc*.91,front*rim*.72)
        rim=lerp(rim,arc,mask)
        rim*=1-.85*soft(2.45,3.58,abs(q))*soft(1520,1400,Z)
        # Carry the graphite grain from the front up across the shoulder.
        peak=soft(1430,1515,Z)*soft(86,154,ax)
        ridge=hump(Y+13+.21*(Z-1560)+w*3,49)
        c+=peak*(ridge*15+brush*.8-5)
        if tag=='sleeve':
            # Retain front-facing washes, including the original edge of
            # the linen, as soon as the surface turns towards the viewer.
            face=lerp(soft(-.72,-1.31,q),soft(-6,-33,Y),shoulder)
            c=lerp(c,pigment0,face)
            front=lerp(soft(-1.18,-1.75,q),soft(-22,-43,Y),shoulder)
            rim=lerp(rim,light0,front)
            rim=maximum(rim,.60*light0*soft(-3,-13,Y)*shoulder*soft(-30,-21,Y))
        if tag=='tricep':
            rim*=1-.8*soft(1.8,3,q)
        # Creases interrupt the grazing light, exposing the dark turn
        # of the cloth beneath the overlying band.
        rim*=1-soft(1115,1020,Z)*(.71*lap+.08)*soft(1.93,1.27,abs(q))
        rim*=1-.56*hump(Z-1102,45)
        # Catch the ridge of a few strips, then lift the brush clear.
        cuts=maximum(hump(Z-906,64),hump(Z-635,79))
        rim*=1-.85*cuts*soft(1.9,1.2,abs(q))
        if tag=='sleeve':
            c=lerp(c,193+brush,soft(26,11,abs(u))*light0*.61*soft(1510,1460,Z))
        # Across the deltoid the stroke turns to run along the ridge.
        glancing=soft(1452,1535,Z)*soft(98,135,ax)
        edge=glint(Y,ax+65,12,12)*.87
        edge=maximum(edge,light0*soft(16,8,abs(Y+12)))
        rim=lerp(rim,edge,glancing)
        rim*=1-.72*hump(ax-191,31)*glancing
        if tag=='sleeve':
            c=lerp(c,pigment0,soft(-12,-39,Y)*glancing)
            rim=maximum(rim,light0*soft(-36,-21,Y)*soft(-5,-18,Y)*glancing*.84)
    elif tag in ('boot','heel'):
        # Worn leather and linen share a single profile projection.
        q=rail
        a=q*34
        w=grain(a,Z,25,43)
        line=grain(a,Z,5,23)
        fibre=grain(a,Z,3,11,21)
        brush=w*5+3*line+3*fibre
        u=interp(Z,[170,210,290,370,450],[928,928,919,912,903])+q*11.35
        layer=sample(concept,u,772-(Z-189)*.39)
        layer=layer*.90+brush-9*s-4*q
        layer*=.53+.47*sat((449-Z)/75)
        # The instep rolls into a plain dark quarter. Follow the topline
        # and the welt, without projecting the ground onto the toe.
        shaft=sample(concept,918+q*13,773+.422*(185-Z))
        leather=where(shaft>100,42+w*5,shaft)*.86+brush*.74-5*s
        quarter=37+brush*.79-5*s-9*hump(Z-35,16)
        quarter+=13*hump(Z-51+.09*Y+3*w,12)
        cap=Y+139-.31*(Z-33)+3*w
        quarter+=8*soft(5,-3,cap)-19*hump(cap,5)+13*hump(cap+5,4)
        leather=lerp(leather,quarter,soft(-36,-82,Y))
        leather=lerp(leather,18+brush*.6,soft(25,18,Z))
        leather+=hump(Z-23+2*w,4)*16
        leather=lerp(leather,30+brush*.54,soft(173,181,Z))
        side=lerp(leather,layer,soft(186,191,Z+3*line))
        mask=soft(2.04,1.42,abs(q))
        c=lerp(c,side,mask)
        arc=glint(q*32,Z+92,10,34+4*sin(.046*Z))*soft(77,153,Z)
        # Leave the face of the boot and medial light as painted.
        rim=lerp(rim,arc,soft(2.57,1.76,abs(q)))
        # The inside of the opposite boot is also visible from three quarters.
        medial=soft(3.76,4.59,abs(q))
        c=lerp(c,side*.83,medial)
        rim*=1-.84*medial
        rim*=1-.83*soft(192,133,Z)*soft(-2.46,-1.9,q)
        if tag=='boot':
            face=soft(-.92,-1.55,q)*soft(-4.64,-3.92,q)
            rim=lerp(rim,light0,face*soft(-1.6,-2.21,q)*soft(-4,-3.3,q))
            c=lerp(c,pigment0,face)
        rim*=1-.88*soft(2.9,3.78,abs(q))*soft(210,155,Z)
        rim*=1-.79*soft(65,26,Z)
        if tag=='boot':
            # Short return of the light at the cuff only.
            rim=maximum(rim,light0*hump(q+1.36,.45)*soft(160,216,Z)*.88)
    elif tag in ('bib','back'):
        width=interp(Z,[385,650,859,1020,1220,1390],[68,98,107,86,53,58])
        a=Y-12
        w=grain(a,Z,21,91,61)
        fibre=grain(a,Z,4,48,16)
        inkline=grain(a,Z,2.6,14)
        brush=6*w+4*fibre+3*inkline
        # Broad folds splay out from the knot. The narrowest edge is the
        # turned-under fabric between the two larger panels.
        fan=(a-12*sin(Z*.011+.3*s)+w*2)/width
        fan=fan+soft(1160,1260,Z)*.49*sin(Z*.018)
        grey=32+brush*.62-4*s-4*fan
        for pos,rise,fall in [(-.92,18,.4),(-.37,29,.35),(.32,23,.53),(.98,13,.36)]:
            f=fan-pos
            grey+=rise*hump(f,fall)-24*hump(f-.21,.25)
        wash=sample(concept,1426+fan*14,621+(635-Z)*.173)
        grey+=.56*(minimum(wash,76)-40)+brush*.56
        grey+=6*grain(a,Z,8,33,37)-8*hump(fan-.19,.1)
        grey-=11*soft(1250,1395,Z)
        grey+=hump(Z-503-10*w,72)*11
        # The rear part of the sash passes beneath the hanging apron.
        knot=1126-.28*(a+35)+5*w
        d=(Z-knot)
        silk=108+brush+22*hump(d-16,19)-48*hump(d+5,22)-10*fan-6*s
        grey=lerp(grey,silk,soft(38,32,abs(d)+2*fibre))
        grey-=hump(d+43,13)*16
        # Short oblique ridges leaving the tied corners.
        tab=soft(-.14,-.85,fan)*soft(661,939,Z)*soft(1119,1065,Z)
        grey=lerp(grey,95+brush-35*hump(fan+.69+.26*sin(.013*Z),.21),tab)
        amount=soft(1.44,.51,abs(a)/width)*soft(1444,1355,Z)
        c=lerp(c,grey,amount)
        # Single skip of the brush down the side of the skirt.
        # The apron is hitched forward at the corners. Trace the actual
        # fold running up to each knot, rather than the UV seam behind it.
        fold=interp(Z,[410,540,675,746,878,978,1035,1060,1120,1180,1270,1370],
                      [26,31,60,82,95,114,121,85,34,19,21,25])
        u=Y+fold+5*sin(Z*.024)
        # The folded lip doubles back inside the knot. Keep it in shadow.
        u=lerp(u,a+width*.56+8*sin(Z*.016),soft(728,902,Z))
        new=glint(u,Z,12)*soft(1370,1270,Z)
        new=maximum(new,soft(19,8,abs(u))*rim*.88)
        new*=.60+.40*sat(.38+grain(a,Z,6,31,10))
        new*=1-.65*hump(Z-1090,68)
        rim=lerp(rim,new,soft(1490,1360,Z))
        if tag=='bib':
            face=soft(-.38,-.82,a/width)*soft(1435,1340,Z)
            c=lerp(c,pigment0,face)
            rim=maximum(rim,light0*face*soft(15,8,abs(u)))
            # Softer dry pigment under the highest light on the fold.
            c=lerp(c,153+brush,soft(27,11,abs(u))*light0*.54*soft(1400,1370,Z))
            pocket=soft(220,171,ax)*soft(1145,1100,Z)*soft(730,860,Z)
            c=lerp(c,pigment0,pocket)
            rim=lerp(rim,light0,pocket)
    if tag in ('mane','lining','back','templeR','templeL','bib'):
        # One lock runs all the way from the temple across the root seam,
        # follows the side of the neck and turns under towards the ends.
        t=interp(Z,[1005,1142,1252,1370,1530,1670,1762,1828,1908],[380,344,301,251,192,136,100,77,47])
        u=909+Y*.35+soft(1635,1470,Z)*5
        u+=soft(1540,1190,Z)*(Y-192)*.125
        u+=soft(1230,1040,Z)*((Y-241)*.44-8)
        u=maximum(u,interp(t,[40,61,76,92,124,145,185,250,325,380],[948,932,916,921,923,937,953,962,968,974]))
        u=minimum(u,interp(t,[44,60,73,102,152,190,280,330,380],[967,980,992,995,1006,1008,1017,1012,1004]))
        w=grain(u,t,7,44)
        line=grain(u,t,1.9,18)
        lock=sample(concept,u,t)
        lock=where(lock>189,48,lock)
        lock=lock*.97+w*4+line*4-3
        if tag in ('mane','lining'):
            q=rail
            keep=soft(1.06,1.97,q)
            shade=soft(-.15,-1.25,q)
            c=lerp(c,(1-.51*shade)*lock,1-keep)
            # Taper the old rear highlights off before the root of the hair.
            c=lerp(c,lock,.84*soft(1760,1810,Z)*soft(23,63,ax))
            # Lay the crown across the flattened top of the fall.
            root=sample(concept,1438+X*.434,57+(1840-Z)*.44)+w*4+line*3
            c=lerp(c,root-6,soft(1720,1800,Z)*soft(1.,1.66,q))
            c=lerp(c,root-6,soft(154,204,Y)*soft(1770,1820,Z))
            rim=glint(q*52,Z,10,-4)*.74*soft(1315,1535,Z)*soft(1720,1675,Z)
            c=lerp(c,29+line*4+w*5,soft(1.17,.15,q)*soft(1640,1740,Z)*soft(1800,1750,Z)*.64)
            c=lerp(c,34+line*5+w*6,soft(1625,1700,Z)*soft(1760,1710,Z)*hump(q,.86)*.59)
            if tag=='lining':
                c=lerp(c,pigment0,soft(1670,1710,Z)*soft(1775,1740,Z)*.58)
                rim=lerp(rim,light0,soft(1600,1660,Z)*soft(1750,1710,Z)*.68)
        else:
            cover=soft(1610,1651,Z)*soft(23,58,Y)
            if tag.startswith('temple'):
                cover=soft(32,67,Y)*soft(1904,1850,Z)
            if tag=='bib':cover*=soft(1750,1824,Z)
            root=sample(concept,1438+X*.434,57+(1840-Z)*.44)+w*4+line*3
            lock=lerp(lock,root-6,soft(156,196,Y)*soft(1790,1830,Z)*soft(1890,1853,Z))
            c=lerp(c,lock,cover)
            if tag.startswith('temple'):
                c=lerp(c,root-6,soft(153,190,Y)*soft(1881,1845,Z))
            rim*=1-cover
            if tag=='back':
                rim*=1-soft(1615,1690,Z)*.84
                c=lerp(c,39+w*5+line*3,soft(75,138,Y)*soft(1792,1755,Z)*soft(1660,1710,Z))
        if tag in ('bib','back'):
            crest=soft(106,155,ax)*soft(1560,1610,Z)
            rim=lerp(rim,maximum(glint(Y,ax+65,12,12)*.94,light0*soft(16,8,abs(Y+12))),crest)
    return c,rim
