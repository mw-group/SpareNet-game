# Neck band, shoulder yoke, plate carrier, belt and seat. Holes left for the sleeves.
def torsoW(v):
    return chain(v,[(178,'neck'),(211,'chest2'),(393,'chest2'),(402,'chest'),(409,'spine'),(415,'hips')])
# v, half breadth, front/back extents, profile exponent, atlas row, circumferential samples
bodydef=[
 (184,32,727,818,.98,6,24),(177,41,724,821,.93,16,24),(182,44,722,822,.91,21,24),
 (200,43,724,821,.90,36,24),(205,46,721,824,.91,42,24),
 (201,68,718,832,.94,60,24),(217,91,711,842,.8,79,24),
 (243,90,703,844,.71,103,24),(276,87,691,841,.63,133,24),(309,87,685,838,.61,162,24),
 (333,85,686,834,.62,184,24),(357,85,685,833,.63,206,24),
 (392,84,685,830,.61,235,24),(400,81,687,828,.64,243,24),
 (404,76,696,819,.76,250,24),(410,82,686,823,.80,258,40),
 (417,83,684,823,.8,267,40),(428,84,685,824,.8,276,40),(433,84,685,825,.8,281,40),(439,85,685,826,.8,289,40),(443,85,692,825,.8,297,40),
 (451,92,692,830,.85,305,40),(467,99,691,837,.86,317,24),
 (495,105,692,842,.92,339,24),(531,109,699,837,.94,363,24)]
torso=[]
for h,(v,rx,yf,yb,p,tv,n) in enumerate(bodydef):
    rr=[]
    for i,s,c in circle(n):
        j=min(i,n-i)
        if 6<h<10 and 4<j<8:
            rr.append(None)
            continue
        x=rx*sp(s,p);y=(yf+yb)/2-(yb-yf)/2*sp(c,p);z=v
        if h<5:
            z+=max(c,0)*(21,23,24,20,23)[h]-max(-c,0)*5
        elif h==5:
            z+=29*max(c,0)**2+3*abs(s)
        elif h==6:
            z+=19*max(c,0)**4+5*abs(s)
        elif h==7:
            z+=4*c
        if 6<=h<=10 and 4<=j<=8:
            # seam around armhole
            x=sp(s,0)*([92,81,77,76,86][h-6]-abs(j-6)*4)
            y=[730,748,771,795,813][j-4]+[0,-3,-6,-6,-7][h-6]
            z=[(231,222,216,220,230),(249,)*5,(276,)*5,(307,)*5,(323,329,336,329,323)][h-6][j-4]
        if 10<=h<=13:
            y+=max(c,0)*(-3 if j<=2 else 1)
            z+=2*s*s
        if 15<=h<=21:
            # The bellows of each leather pouch rise directly out of the belt
            amount=(.26,.96,1.05,.91,.88,.80,.21)[h-15]
            if j in (4,5,6,9,10,11,14,15,16):
                x+=s*24*amount;y-=c*25*amount
                z+=(-8,-9,-2,1,5,10,10)[h-15]+(5 if j in (9,10,11) else 0)
            elif j in (0,1,2) and h<20:
                y-=4
        if h>=22:
            y+=5*sp(c,1)*gauss(x/13)*(h-21)
            z+=5*abs(c)*(h-22)
        rr.append(pt(x,y,z,torsoW(v),s,c))
    if h:
        if len(torso[-1])==n:
            stitch(torso[-1],rr,(6,506),bodydef[h-1][5],tv,'body',skip=[4,5,6,7,16,17,18,19] if 6<h<=10 else [])
        else: bridge(torso[-1],rr,(6,506),bodydef[h-1][5],tv,'body')
    torso.append(rr)
report('torso')
# The same inner arch forms the crotch of both trousers.
crotch=[torso[-1][12]]+[pt(0,y,z,'hips',0,c) for y,z,c in [(805,544,-.45),(765,548,0),(732,546,.45)]]+[torso[-1][0]]
def lower(d):
    a=side(d);leg='leg1'+a;shin='leg2'+a;foot='foot'+a
    top=[torso[-1][(i*d)%24] for i in range(13)]+crotch[1:4]
    top=top[3:]+top[:3]
    rec=(6,267) if d==1 else (277,538)
    prev=top;uv=374
    # height, centre line, width, front, rear, exponent, atlas v
    sections=[
     (557,56,54,698,828,.86,400),(580,59,51,699,823,.88,421),
     (611,62,48,703,819,.86,448),(633,64,47,706,817,.83,470),
     (645,64,42,708,814,.91,483),(655,64,45,707,820,.92,495),
     (667,65,42,710,819,.95,507),(674,66,36,718,814,.91,518),
     (686,68,38,713,813,.88,531),(702,69,40,710,816,.91,547),
     (730,72,39,710,824,.87,574),(754,74,37,719,830,.91,598),
     (768,76,40,728,832,.86,614),(791,78,44,731,835,.95,636),
     (810,80,43,730,833,.94,655),(820,81,39,738,826,.87,668),
     (829,82,43,733,833,.92,680),(840,84,41,741,827,.92,693),
     (848,85,42,742,833,.91,706),(860,86,36,754,824,.82,720),
     (865,86,29,759,817,.91,729),(874,87,28,758,820,.89,740),
     (895,87,25,760,816,.92,763),(917,88,24,753,818,.85,787),
     (930,89,26,744,818,.85,802),(942,90,28,730,821,.85,820),
     (955,91,30,708,822,.85,841),(962,92,31,685,823,.75,864),
     (968,93,32,675,824,.65,885),(979,93,33,671,825,.61,907),
     (983,93,33,670,825,.63,920),(987,93,34,668,827,.63,931),
     (1000,93,34,668,827,.62,951),(1004,93,32,671,825,.62,959)]
    for h,(v,xc,rx,yf,yb,p,tv) in enumerate(sections):
        rr=[]
        for i,s,c in circle(16):
            j=min(i,16-i)
            x=xc+rx*sp(s,p)
            y=(yf+yb)/2-(yb-yf)/2*sp(c,p)
            z=v
            if v<668:
                fold=sin(3.7*i+1+h*2.45+d)*2+sin(2*i-h*3.54)*1.6
                x+=s*fold;y-=c*fold
                z+=sin(2*i+1.5*h)*2+(-2 if h%2 else 2)*s
                if 2<=i<=6 and h<=3:
                    x+=(5,13,14,10)[h]*(.55 if i in [2,6] else 1)
                    if d<0:
                        x+=(7 if i in [3,4,5] else -4)+(5 if h==0 else 0)
                        if i in (3,4,5): y=762-57*math.cos(i*pi/8)
            if 667<=v<=768:
                # knee shell rolls under into the pad, with a higher crown
                bulge={667:0,674:2,686:10,702:13,730:12,754:9,768:1}[v]
                if j<=3:
                    y-=bulge*(.62 if j==3 else 1)
                    x+=s*bulge*(.67 if j==3 else .42)
                z+=((j-1)*3.5 if j<=3 else 3)*(1 if v<=702 else -1)
            if 768<v<866:
                fold=2.4*sin(i*2.6+.8*h)+1.4*sin(i-1.2*h*d)
                x+=s*fold;y-=c*fold
                z+=sin(1.8*i+h*.57)*3.4+sin(h*1.71+d*.4)*5*s
            if v>=874:
                f=smooth((v-931)/36)
                x+=max(0,775-y)*.091
                x-=s*(4.6*gauss((y-759)/29)+5*max(-c,0))*f
                if v>=968:
                    z-=max(0,c)**10*(3 if v<984 else 6)
                    if v>=987:z-=gauss((y-756)/19)*(3 if v==987 else 8)
            w=chain(z,[(527,'hips'),(585,leg),(645,leg),(688,shin),(847,shin),(900,foot)])
            if v>942:w=mix(foot,'toe'+a,smooth((732-y)/42)*smooth((z-945)/28))
            rr.append(pt(x*d,y,z,w,s,c))
        stitch(prev,rr,rec,uv,tv,'leg'+a,seam=12)
        uv=tv;prev=rr
    # Isolated sole chart
    for i in range(16):
        f=rr[i],rr[(i+1)%16]
        if i==0:cen=pt(94*d,744,997,foot,0,0)
        f=(*f,cen)
        patch(f,[(x*d*.70+(42 if d>0 else 142),968+(y-666)*.295) for k in f for x,y,v in [verts[k]]],'sole')
for d in [1,-1]:lower(d)
report('boots')
def sleeve(d):
    a=side(d);arm='arm1'+a;fore='arm2'+a;hand='hand'+a
    # walk the cutout from the front, over the shoulder and back to the armpit
    edge=[(8,4),(7,4),(6,4),(6,5),(6,6),(6,7),(6,8),(7,8),(8,8),(9,8),(10,8),(10,7),(10,6),(10,5),(10,4),(9,4)]
    prev=[torso[k][j*d%24] for k,j in edge]
    rec=(548,778) if d>0 else (788,1018)
    uv=374
    specs=[(101,775,279,18,47,50,402),(113,778,294,26,45,39,424),
       (126,780,326,32,41,18,457),(134,782,350,31,39,13,479),
       (142,783,367,35,41,12,504),(146,781,378,30,37,12,518),
       (152,778,391,33,37,11,532),(157,773,402,30,35,10,546),
       (169,763,425,29,34,9,568),(176,756,439,31,36,10,586),
       (182,752,449,27,31,10,603),(184,749,456,28,31,10,616),
       (185,746,464,20,25,8,634),(189,742,469,19,25,7,648),
       (196,736,486,18,24,5,673),(196,735,491,16,22,4,686),
       (197,734,495,18,22,3,698)]
    for h,(xc,yc,v,r,dep,tilt,tv) in enumerate(specs):
        rr=[]
        for i,s,c in circle(16):
            j=min(i,16-i)
            amp=0 if h>=12 or h<=1 else 1
            fold=(sin(h*2.81+i*1.5)+.54*sin(i*2.62+h*d))*2.65*amp
            x=xc+s*(r+fold)
            y=yc-c*(dep+fold)
            z=v-tilt*s+fold*.75
            if h==0:x+=8*max(s,0)**2 + 8*max(0,-s)**2
            if h==1:x+=6*max(s,0)**2 + 5*max(0,-s)**2
            if h<2:z+=max(-s,0)**3*(12 if not h else 14)
            if h in (1,2) and s>.6:x+=4
            if h==2:z+=max(-s,0)*7
            if h>=6:z-=c*min(10,(h-6)*1.36)
            if h>=12:x-=c*1.4
            if h<3:w=chain(h,[(-.8,'chest2'),(.7,'clavicle'+a),(2.5,arm)])
            else:w=chain(v,[(340,arm),(374,fore),(465,fore),(500,hand)])
            rr.append(pt(x*d,y,z,w,s,c))
        stitch(prev,rr,rec,uv,tv,'sleeve'+a,seam=12)
        prev=rr;uv=tv
    # articulated glove with radial thumb and individual fingers
    rec=(548,666) if d>0 else (676,794)
    rings=[]
    for h,(xc,yc,v,rx,ry,tv) in enumerate([(198,733,503,17,22,708),(199,731,511,19,26,726),(200,730,525,19,28,754),(201,730,535,16,28,772),(200,730,543,12,27,796)]):
        rr=[]
        for i,s,c in circle(12):
            t=sp(c,.78) if h<4 else (1,.98,.5,0,-.5,-.98,-1,-.98,-.5,0,.5,.98)[i]
            x=xc+rx*sp(s,.60)+3*t
            if h in [1,2] and i in (9,10,11):
                zoff=(3 if h==1 else 5)
                x-=3
            else:zoff=0
            z=v-3*s-t*(9-h)+zoff*(1 if h==2 else -1)
            y=yc-ry*t
            rr.append(pt(x*d,y,z,hand,s,c))
        if not h:bridge(prev,rr,rec,708,715,'glove'+a)
        else:stitch(rings[-1],rr,rec,715 if h==1 else specsV,tv,'glove'+a,skip=[9,10] if h==2 else [])
        specsV=tv;rings.append(rr)
    web=[rr[0]]+[pt(d*x,y,z,hand,0,0) for x,y,z in [(202,717,541),(200,730,544),(199,743,546)]]+[rr[6]]
    for f in range(5):
        offset=548+47*(f+(5 if d<0 else 0))
        region=(offset,offset+37)
        if f==4:
            prev=[rings[1][11],rings[2][11],rings[2][10],rings[2][9],rings[1][9],rings[1][10]]
            # thumb axis leans towards the viewer, then falls down
            profile=[(174,705,523,10.6),(171,699,535,8.9),(174,696,548,8),(177,695,554,6.4)]
            b='thumb'
        else:
            prev=[web[f],rr[1+f],rr[2+f],web[f+1],rr[10-f],rr[11-f]]
            b='index' if not f else 'fingers'
            k=(.94,1,.89,.69)[f]
            profile=[(200+4-f*2+u*k,710+13.2*f-y,541+2.2*f+z*k,r) for u,y,z,r in [(1,0,12,6.9),(-4,1,24,6.6),(-10,2,35,6.4),(-17,4,41,5.9)]]
        for h,(xc,yc,v,r) in enumerate(profile):
            ring=[]
            for j,s,c in circle(6):
                if f<4:
                    # front -> outer -> rear -> inner
                    tilt=[.12,.50,.73,.84][h]
                    x=xc+r*s*1.29*(1-tilt**2)**.5;y=yc-r*c*.91;z=v+r*s*tilt*1.23
                else:
                    x=xc+r*(s*.86+c*.50);y=yc+r*(s*.5-c*.86);z=v+(x-xc)*[.58,.21,.0,-.13][h]
                w=mix(hand,b+'1'+a,.68) if not h else mix(b+'1'+a,b+'2'+a,[0,.19,.8,1][h])
                ring.append(pt(d*x,y,z,w,s,c))
            stitch(prev,ring,region,806+14*h,820+14*h,'mitt'+a,seam=4)
            prev=ring
        p=pt(d*(xc+(2 if f==4 else -3)),yc-1,v+2.4,w,0,0)
        tip(ring,p,region,862,871,'mitt'+a,seam=4)
for d in (1,-1):sleeve(d)
report('hands')
