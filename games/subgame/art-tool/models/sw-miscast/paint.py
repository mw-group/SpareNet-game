import numpy as np
from math import pi
def pack(meshes):
    tiles={n:spec for m in meshes for n,spec in m.tiles.items()}
    for scale in np.arange(.94,.72,-.01):
        boxes=[(0,0,1023,1023)]
        result={}
        for n in sorted(tiles,key=lambda i:-np.prod(tiles[i][:2])):
            w,h,st=tiles[n];w=int(w*scale)+10;h=int(h*scale)+10
            fit=[(min(a-w,b-h),max(a-w,b-h),x,y) for x,y,a,b in boxes if w<=a and h<=b]
            if not fit:break
            _,_,x,y=min(fit)
            out=set()
            for i,j,a,b in boxes:
                if x>=i+a or y>=j+b or x+w<=i or y+h<=j:out.add((i,j,a,b));continue
                if i<x:out.add((i,j,x-i,b))
                if j<y:out.add((i,j,a,y-j))
                if i+a>x+w:out.add((x+w,j,i+a-x-w,b))
                if j+b>y+h:out.add((i,y+h,a,j+b-y-h))
            boxes=[r for r in out if not any(i<=r[0] and j<=r[1] and i+a>=r[0]+r[2] and j+b>=r[1]+r[3] and r!=(i,j,a,b) for i,j,a,b in out)]
            result[n]=(x+5,y+5,w-10,h-10)
        if len(tiles)==len(result):
            print('atlas',len(tiles),'tiles, utilization',sum(w*h for x,y,w,h in result.values())/1024**2)
            return result
    raise ValueError('atlas overflow')
def clamp(x):return np.minimum(1,np.maximum(0,x))
def ramp(x,a,b):return clamp((x-a)/(b-a))
def gauss(x,w):return np.exp(-np.square(x/w))
def arch(x,a,b,e=.006):return ramp(x,a-e,a+e)*ramp(x,b+e,b-e)
def noise(g,x,y,fx,fy):
    grid=g.uniform(-1,1,(int(fy)+9,int(fx)+9))
    u=x*fx;v=y*fy
    i=np.floor(u).astype(int);j=np.floor(v).astype(int)
    p=u-i;q=v-j
    p=p*p*(3-2*p);q=q*q*(3-2*q)
    i%=fx;j%=fy;h=(i+1)%fx;k=(j+1)%fy
    return (grid[j,i]*(1-p)+grid[j,h]*p)*(1-q)+(grid[k,i]*(1-p)+grid[k,h]*p)*q
def piece(name,style,w,h):
    g=np.random.default_rng(sum((i+17)*ord(a) for i,a in enumerate(name)))
    u,y=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h)
    kind=style[0]
    wide=kind in ('lid','frame','spout','spindle','web')
    pitch=1 if wide else .53
    def n(x,z,fx,fy):return noise(g,x,z,max(2,int(fx*pitch)),max(2,int(fy*pitch)))
    a=n(u,y,7,8);b=n(u,y,15,13)
    cut=n(u,y,42,26)*.005+n(u,y,85,90)*.002
    x=u+.023*a+.013*b+cut
    v=y+.014*b+.008*a+cut*.63
    wash=n(x,v,10,9)
    grain=n(x+.012*wash,v,24,14)
    stroke=n(x,v+.22*x,49,22)
    bristle=n(x,v,125,36)
    chalk=n(u,y,180,190)
    ob=n(u-.32*y,v,34,20)
    U=u+cut*.66+.006*grain+.006*b;V=y+.005*grain+.003*b+cut*.4
    def dist(c,z=U):return (z-c+.5)%1-.5
    def stripe(c,r,z=U):return gauss(dist(c,z),r)
    def lay(m,val):return C*(1-clamp(m))+val*clamp(m)
    def dotrow(freq,cen,rx,ry,offset=0,alpha=1):
        # Punched through the tool's die. Raised bright burr on one side of a sooty well.
        dx=((u*freq+offset+.5)%1-.5)/rx;dy=(y-cen)/ry
        d=np.hypot(dx,dy)+.046*stroke+.025*chalk
        rim=gauss(d-1.05,.235)
        B=C+(dy*57-dx*22+21)*rim-33*gauss(d,1.34)
        return lay(alpha*ramp(d,1.53,1.36),B*ramp(d,.77,1.04)+(10+10*clamp(-dy)+6*grain)*ramp(d,1.04,.77))
    # Dry broken strokes. The brightest marks are reserved for the arris.
    scuff=clamp(.74+grain*.64+bristle*.59+ob*.3+chalk*.21)
    def paper(mask,amt=1):
        return lay(mask*scuff*amt,248+chalk*6)
    shape=11*a+12*grain+9*ob+4*bristle+6*stroke+3*chalk+9*wash+6*np.sign(stroke+.32*grain)+8*np.sign(ob-.43)+6*np.sign(wash+.2)
    if kind=='end':
        d=np.hypot(u-.5,y-.5)*2
        C=style[1]+.6*shape-21*d+18*gauss(d-.9,.087)
        if style[1]>180:C=style[1]+shape*.15
    # Flat pools of dilute ink over a ground of pale rubbed lead. The smaller
    # bristle marks only catch on the stroke edges, never as white speckle.
    broad=n(x+.02*b,v,6,5)
    sweep=n(x+.015*wash,v-.21*x,31,10)
    dab=n(x-.19*v,v,19,17)
    tint=9*broad+6*wash+4*grain+7*sweep+3*bristle+4*ob+3*chalk
    tint+=7*np.sign(dab+.5*wash-.15)+5*np.sign(sweep+.2*ob)+3*np.sign(grain)
    span=n(u+.02*b,v,8,7)
    scuff=clamp(.64+.78*span+.3*grain+.32*bristle+.21*chalk+.26*sweep)
    # Dry, chisel-ended pulls of the brush following the length of a casting.
    # Lay an occasional transverse stroke on the raised areas of the turning.
    pool=n(u+.02*grain-.11*v,y,14,8)
    long=n(u+.006*grain+.07*y,y,25,6)
    brk=clamp(.69+.59*grain+.3*b+.33*bristle)
    dry=(ramp(long+.26*grain,.15,.36)*18-ramp(pool-.18*grain,-.3,-.51)*20)*brk
    def stud(x,y,r=1):
        dx=x/r;dy=y/r
        D=np.hypot(dx,dy)+.035*grain
        S=C-67*gauss(D-1,.25)-32*gauss(D,1.54)
        S=S+48*gauss(D-1.32,.173)*ramp(dy,-.52,.4)
        return S*(1-ramp(D,.99,.74))+ramp(D,.99,.74)*(150-42*dx+39*dy+58*gauss(dy+.53,.21)+.58*tint)
    def punch(dx,dy,r):
        dx=dx/r;dy=dy/r
        D=np.hypot(dx,dy)+.04*grain+.032*bristle
        S=C-33*gauss(D,1.58)+(dy*44+dx*20+22)*gauss(D-1.14,.243)
        return mixpaint(S,ramp(D,1.06,.73),18+6*dab+11*dy)
    def mixpaint(b,m,a):return b*(1-clamp(m))+a*clamp(m)
    if kind=='frame':
        rail=style[1]
        horiz=rail[-1] in 'TB'
        # Coordinates in millimetres on the front and rear of the moulding.
        hpos=233*u
        d=np.interp(hpos,[0,10,45,54,113,129,158,174,233],[7,0,0,6,65,78,78,66,7])
        z=d+.71*ob+.94*b+.49*stroke
        face=arch(hpos,46,128,2)+arch(hpos,160,242,2)
        front=arch(hpos,45,133,2)
        if horiz:
            along=y*604
            edge=np.minimum(along,604-along)
            faceval=154 if rail=='barT' else 173
            sideval=116 if rail=='barT' else 196
        else:
            along=y*800
            edge=np.minimum(along,800-along)
            faceval=166 if rail=='barL' else 145
            sideval=128 if rail=='barL' else 103
        C=np.interp(hpos,[0,10,43,54,62,100,115,128,158,175,199,229,233],[189,sideval,sideval,195,faceval,faceval-7,125,78,80,136,faceval-10,faceval,189])
        C+=tint*.85+9*broad+5*dab+4*ob+dry*.8
        C-=17*gauss(edge,42)
        if rail=='barT':C-=33*gauss(along-336,180)*ramp(z,68,0)
        if rail=='barB':C+=12*gauss(edge-165,86)
        if horiz:
            # Join the glazing groove around both mitres, including the return
            # along the stile. The cut on the show face continues onto the back.
            seam=edge-z+1.12*grain
            channel=np.minimum(z,edge+.9*ob+.45*grain)
        else:channel=z
        C+=face*(35*gauss(channel-46,3.8)-57*gauss(channel-55,4.5)-25*gauss(channel-57,7.5)+44*gauss(channel-64,3.3))
        C-=29*gauss(hpos-136,5)+24*gauss(hpos-151,3.6)
        C+=17*gauss(channel-15,4.5)-14*gauss(channel-21,2.5)
        if horiz:
            C+=face*(-106*gauss(seam,2.94)+42*gauss(seam-4.2,2.4))
        # Broken reflected rim, confined to the exposed arris.
        C=paper(face*gauss(channel-7,7.2),1.18)
        C=paper(gauss(hpos-11,9)*(.4+.59*arch(y,.05,.72)),.7)
        if horiz:
            # Wrought corner plates, a mitred seam and two countersunk heads.
            A=edge+.62*b
            B=z+.63*grain
            q=np.maximum.reduce([12-A,13-B,np.minimum(B-35,A-35),A+B-122,A-103,B-68])
            q=np.maximum(q,22-A*.59-B*.67)
            C-=face*(47*gauss(q-2,3.1)+28*gauss(q-3,6))
            C=lay(face*ramp(q,1,-.9),86+tint*.63+14*dab+41*gauss(q+3,1.72)-28*gauss(q,1.44)+11*ramp(B,11,34))
            C=stud(A-25,(B-48)+(1-face)*140,6.2)
            C=stud(A-76,(B-24)+(1-face)*140,6.1)
            C=stud(A-26,(B-24)+(1-face)*140,5.7)
            for j in [-2,-1,0,1,2]:
                C=punch(along-302-18*j,d-31+(1-face)*160,5.6)
        else:
            # Corner irons continue over the sliding cheek.
            edge=797*np.minimum(y,1-y)
            C-=32*gauss(edge,7)
            if rail=='barL':
                for center in [170.5,635.5]:
                    dy=along-center+.7*b
                    q=np.maximum.reduce([abs(dy)-20+z*.115,z+abs(dy)*.7-69,z-65])
                    C-=53*face*gauss(q-2,5)
                    C=lay(face*ramp(q,1.6,-.7),83+.78*tint-26*gauss(q,.94)+34*gauss(q+3,2.2)+14*ramp(dy,-10,11))
                    C=stud(z-21,dy+(1-face)*164,6.5)
                    C=stud(z-49,dy+(1-face)*164,5.9)
            else:
                dy=along-432.5+.7*b
                q=np.maximum(abs(dy)-62+.65*abs(z-42),abs(z-42)-17)
                C-=face*54*gauss(q-1.6,4.5)
                C=lay(face*ramp(q,1.6,-1),78+.62*tint+36*gauss(q+3,2.6))
                for j in [0,41,-41]:C=stud(z-42,dy-j+(1-face)*154,11 if j==0 else 5.5)
                C=lay(front*arch(dy,-9,9,2)*ramp(z,44,49),71+.65*tint+52*gauss(dy+6,2))
            for j in [-1,0,1]:C=punch(d-32-15*j,along-739+(1-face)*120,5.0)
    elif kind=='spindle':
        phi=(U+.0625)*2*pi
        # The left side of each ring sinks into the same broad shadow.
        d=y*.58519
        p=d+.0014*grain+.0009*chalk+.001*b
        C=127+34*np.cos(phi-.16)+15*np.cos(2*phi-.73)-1*np.sin(phi)
        C+=14*np.sign(np.cos(phi-.05)+.19*grain+.08*bristle)+tint+7*dab
        C+=np.interp(p,[0,.027,.044,.069,.078,.086,.095,.103,.127,.155,.192,.217,.233,.25,.29,.335,.35,.36,.37,.38,.435,.49,.531,.547,.57,.58,.585],[-66,-26,4,17,-30,12,36,-37,-12,2,18,23,13,-7,-17,-12,20,38,0,-28,8,4,-13,27,41,24,0])
        C+=.87*dry+9+8*pool-13*ramp(np.cos(phi-.28),.63,.9)
        C+=arch(d,.022,.071,.006)*(-18*np.cos(phi*4)+11)
        C-=18*ramp(d,.51,.57)
        C+=19*gauss(p-.571,.0035)
        C+=27*gauss(p-.093,.004)*np.cos(phi)
        C-=36*gauss(p-.545,.0037)+27*gauss(p-.541,.007)
        C+=24*gauss(p-.537,.0026)
        C-=25*gauss(p-.244,.015)
        C+=16*gauss(p-.266,.009)
        for pos in [.074,.104,.345,.377,.536]:
            C-=49*gauss(p-pos,.0029)+25*gauss(p-pos,.0075)
            C+=35*gauss(p-pos-.005,.0032)
        C-=23*gauss(p-.013,.022)
        # Quiet fluting, painted onto the vase. Broad shadows, no drawn outline.
        C+=arch(p,.134,.247,.023)*(-12*np.cos(7*phi+.28*grain)+11*np.cos(3*phi+1.02))
        C=paper((stripe(.944,.055)+stripe(.99,.025))*ramp(wash+.39*grain,-.72,.1),1.)
        C=paper((gauss(p-.094,.006)+gauss(p-.358,.006)+gauss(p-.561,.005))*ramp(np.cos(phi-.39),-.44,.42),.87)
        C=dotrow(16,.084,.239,.0038,.24)
        C=dotrow(15,.971,.223,.005,.42)
        C=dotrow(11,.614,.18,.0031,.42,.7)
    elif kind=='lid':
        phi=U*2*pi
        C=np.interp(V,[0,.06,.126,.17,.24,.275,.31,.341,.371,.405,.417,.45,.466,.48,.55,.65,.692,.74,.764,.79,.814,.872,.921,1],[119,182,158,147,135,116,81,58,108,174,187,135,65,71,123,164,139,62,53,88,158,171,134,176])
        C+=-22*np.cos(phi-.17)-11*np.cos(phi*2+.42)+.93*tint+9*wash+.86*dry
        C-=32*gauss(V-.345,.017)+21*gauss(V-.472,.013)
        C+=28*gauss(V-.074,.018)+24*gauss(V-.259,.01)
        for freq,pos,rx,ry,phase in [(22,.209,.152,.021,.25),(17,.528,.152,.022,.46)]:
            C=stud(((u*freq+phase+.5)%1-.5)/rx,(y-pos)/ry+25*arch(u,.48,.686,.002) if pos<.4 else (y-pos)/ry)
        C=dotrow(21,.096,.128,.016,.22)
        C=paper(gauss(V-.412,.015)+gauss(V-.872,.028)+gauss(V-.632,.051)*arch(u,.29,.47,.06),1.02)
        C=paper(gauss(V-.148,.034)*arch(U,.42,.8,.15),.64)
    elif kind=='spout':
        phi=2*pi*U
        C=133+24*np.cos(phi-.24)+18*np.sin(2*phi+.48)+tint+6*dab+dry
        C+=np.interp(V,[0,.056,.108,.135,.156,.209,.39,.56,.77,.8,.836,.859,.884,.918,1],[-27,0,19,-51,-4,10,12,4,21,-38,28,51,16,-80,-90])
        C=lay(ramp(V,.878,.899),21+tint*.24+16*stripe(.24,.11))
        C=paper(stripe(.51,.055)*arch(v,.185,.782)+stripe(.96,.04)*arch(v,.23,.426),1.06)
        C=paper(gauss(V-.862,.019)+gauss(V-.117,.014))
        C=dotrow(12,.192,.158,.013,.27)
    elif kind in ('hinge','drip','catch','bail','shoe'):
        phi=U*2*pi
        C=(154 if kind=='drip' else 81)+32*np.cos(phi+.85)+24*np.cos(phi*2-.83)+tint*.67
        C+=np.interp(V,[0,.078,.143,.72,.87,1],[-46,-8,16,7,29,2])
        if kind=='hinge':C-=27*gauss(U-.19,.039)+25*gauss(U-.81,.045)
        if kind=='drip':C+=22*ramp(y,.2,.81)
        C=paper(stripe(.858,.07),.86)
        if kind=='shoe':C=stud((u-.625)/.062,(y-.693)/.143)
        if kind in ['bail','catch']:C=dotrow(7,.875,.217,.017 if kind=='bail' else .044,.58)
    elif kind in ('rib','stay','brace','rung','snap'):
        phi=2*pi*(U+.125)
        dark=kind in ('rib','stay','brace')
        C=(72 if dark else 128)+29*np.cos(phi+.23)+16*np.cos(2*phi-.71)+tint*.7
        if dark:
            C+=-25*arch(U,.52,.69,.018)+15*arch(U,.21,.25,.02)
            C=paper(stripe(.826,.082)+stripe(.097,.06),1.15)
            C+=31*arch(U,.87,.958,.02)+.5*dry+6
            ends={'rib':[.016,.258,.461,.882,.98],'stay':[.26,.495,.837,.972],'brace':[]}
            for pos in ends[kind]:
                distY=y-pos
                C=lay(arch(distY,-.016,.016,.004),118+tint*.71+22*np.cos(phi*2)+31*gauss(distY-.009,.003))
                C-=43*gauss(abs(distY)-.017,.0028)
                for off in [.125,.625]:
                    C=stud((u-off)/.087,distY/(.0074 if kind=='rib' else .009))
                C=paper(gauss(distY+.012,.0035),.78)
            C=dotrow(8,.938,.214,.004,.4)
        elif kind=='snap':
            C+=np.interp(u,[0,.12,.24,.36,.48,.62,.745,.79,.85,.92,1],[37,14,2,-10,-49,-13,8,-33,4,11,37])
            C-=29*gauss(y,.091)
            C=paper(stripe(.932,.05)+stripe(.051,.052))
            C=dotrow(11,.756,.22,.018,.5)
        else:
            C+=12+dry-24*gauss(V,.12)-29*gauss(V-.202,.019)-26*gauss(dist(.61),.097)+43*gauss(dist(.845),.072)
            C+=36*gauss(V-.325,.027)
            C=paper(stripe(.103,.062))
            C=dotrow(8,.753,.213,.014,.33)
    elif kind=='web':
        # Raincloth. Substantial seams, pale darning thread and downwards
        # broken folds made with a broad brush. The fabric is darker than lead.
        small=style[2]
        z=np.minimum(u,1-u)/.477
        f=z+.044*grain+.016*bristle+.061*a
        t=y+.04*grain+.033*b+.012*sweep
        shade=n(u-.48*v,v,13,6)
        C=89+tint*.55+9*wash+dry*.64-27*gauss(z,.13)+16*shade
        C+=9*np.sign(shade+.22*ob)+14*gauss(t-.3,.13)
        C-=18*ramp(f,.54,.83)+16*gauss(y-.95,.1)
        for start,ang in [(.005,.48),(.28,.26),(.51,.18),(.82,-.08)]:
            line=y-start-.03*b-.009*grain-ang*(1-z)
            C+=20*gauss(line-.035,.038)-26*gauss(line,.018)-14*gauss(line+.024,.063)
        # Double turned hem along the selvage, including little interrupted stitches.
        S=z+.008*grain+.013*ob
        C=lay(arch(S,.06,.193,.012),123+.74*tint+17*broad)
        C-=45*gauss(S-.21,.018)+36*gauss(S-.045,.011)
        C+=28*gauss(S-.171,.019)
        for pr,bar in [(.112,0),(.25,.51)]:
            d=S-pr+.071*((y*16+bar)%1-.5)
            dot=ramp(np.abs(((y*(10 if small else 15)+bar) % 1)-.5),.342,.235)
            C-=39*dot*gauss(d+.016,.023)
            C=lay(dot*gauss(d,.017),202+.50*tint)
        C+=29*gauss(z-.96,.034)
        C=paper(gauss(z-.993,.037),.54)
        for i in range(4):C=punch((z-.342-.113*i)*w*.477,(y-.911)*h,2.93)
    elif kind=='cord':
        phi=2*pi*U
        C=(60-41*np.sin(phi)+16*np.cos(phi*2+.5)+shape*.7)*.45+15*stripe(.49,.13)
    elif kind=='milk':
        C=245+14*gauss(dist(.752),.166)-77*gauss(dist(.493),.083)+shape*.09+12*y-52*gauss(y,.147)
        C-=27*gauss(dist(.005),.073)*arch(y,.04,.81,.14)+16*ramp(y,.84,1)
    # On the lead keep the shadow floor above ink black, reserving that
    # value for the lip, engraved metalwork, holes and the suspended cord.
    if kind in ('web','spindle','rib','brace','stay','rung','bail'):
        C+=12*ramp(C,92,38)*ramp(C,10,36)
    return np.clip(C,9,255).astype('uint8')
def paint(meshes,rects):
    atlas=np.full((1024,1024),61,np.uint8)
    for m in meshes:
        for n,(_,_,st) in m.tiles.items():
            x,y,w,h=rects[n]
            p=piece(n,st,w,h)
            atlas[y-5:y+h+5,x-5:x+w+5]=np.pad(p,5,mode='edge')
    # Carry the wash on the kettle over the eight sides of the spout
    # opening. The raised collar begins beyond this uninterrupted patch.
    x,y,w,h=rects['ewer']
    i,j,a,b=rects['lid']
    t,l=np.meshgrid((np.arange(w)+.5)*8/w,(np.arange(h)+.5)/h)
    u=np.interp(t,np.arange(9),[7,6,6,6,7,8,8,8,7])/12
    v=np.interp(t,np.arange(9),[.108,.108,.192,.273,.273,.273,.192,.108,.108])
    q=ramp(l,0,.105)
    u=u*(1-q)+q*7/12
    v=v*(1-q)+q*.192
    wash=atlas[j+(v*b).astype(int),i+(u*a).astype(int)].astype(float)
    old=atlas[y:y+h,x:x+w].astype(float)
    f=ramp(q,.24,.94)
    line=gauss(l-.102,.009)
    shade=gauss(l-.083,.018)
    ring=wash*(1-f)+f*old+27*line-42*shade
    atlas[y-5:y+h+5,x-5:x+w+5]=np.pad(np.clip(ring,10,247).astype('uint8'),5,mode='edge')
    return atlas
