from workshop import *
from joinery import puncture
def pane(w,h,cx,cz,y,dy,tex='frost',rounding=.035):
    rings=[]
    for b,d in ([(0,0),(.017,.26),(.031,.61),(.038,1)] if w>.4 and y<0 else [(0,0),(.026,1)]):
        rings.append([(x,y+dy*d,z) for x,z,h1 in roundrect(w-b*2,h-b*2,0,rounding-b*.32,cx,cz)])
    skin(rings,[A,G,D],(None,tex),ax=(0,2))
    return rings[0]
@model
def door2():
    outer=[]
    for s in [-1,1]:
        y=.022*s
        boundary=xz(.9,2.3,y,.45,1.15)
        outer.append(boundary)
        openings=[]
        for j in range(3):
            for x in [.265,.635]:
                openings.append(pane(.356,.543,x,.776+j*.559,y,-s*.015))
        # recessed brass pull let into the stile to preserve the thin collision envelope
        handle=[(x,y,z) for x,z,k in roundrect(.063,.261,0,.016,.86,1.038)]
        q=[(.86+(x-.86)*.72,s*.025,1.038+(z-1.038)*.938) for x,y0,z in handle]
        r=[(.86+(x-.86)*.51,s*.011,1.038+(z-1.038)*.605) for x,y0,z in q]
        skin([handle,q,r],[G,B],(None,D),ax=(0,2))
        openings.append(handle)
        openings.append(xz(.742,.298,y,.45,.251))
        h=xz(.685,.24,s*.013,.45,.251)
        reliefwall(openings[-1],h,'crown',ed=T)
        def paintface(p):face(W,p,ax=(0,2),bounds=(0,0,.9,2.3))
        puncture(boundary,openings,paintface)
    band(*outer,[A,P,T,P],wrap=0)
@model
def entrance():
    # Splayed cut stone, split into dressed voussoirs.
    def arch(w,h,y):
        p=[(-w,y,1.99*i/5) for i in range(6)]
        p+=[(-w*cos(i*pi/10),y,1.99+h*sin(i*pi/10)) for i in range(1,10)]
        p+=[(w,y,1.99*i/5) for i in range(5,-1,-1)]
        return p
    a=arch(1.10,.71,-.12)
    b=arch(1.065,.676,-.154)
    c=arch(.888,.506,-.154)
    d=arch(.851,.473,-.119)
    e=arch(.851,.473,-.053)
    j=arch(.851,.473,.099)
    l=arch(1.10,.71,.174)
    for p,q,t in [(a,b,'stone'),(b,c,'stone'),(c,d,'stone'),(d,e,'stone'),(j,l,'stone'),(l,a,'stone')]:
        band(p,q,t,wrap=0,mode=1,closed=False)
    for n in [0,-1]:face('stone',[s[n] for s in [a,b,c,d,e,j,l]],ax=(0,1))
    # joined doors and curved fan over the openings
    for p,y,s in [(e,-.053,-1),(j,.099,1)]:
        face('crown' if s==-1 else A,p[5:16],ax=(0,2))
        holes=[]
        for x in [-.423,.423]:
            holes.append(pane(.457,.521,x,1.624,y,-s*.041,rounding=.092))
            for z,h,t in [(.499,.71,F),(1.197,.205,A)]:
                if s==1 and z>1:continue
                rim=xz(.658,h,y,x,z)
                mid=xz(.614,h-.044,y-.025*s,x,z)
                field=xz(.55,h-.108,y-.012*s,x,z)
                skin([rim,mid,field],[T,U],(None,t),ax=(0,2))
                holes.append(rim)
        holes.append(xz(.033,1.936,y,0,.982))
        reliefwall(holes[-1],xz(.014,1.914,y-s*.017,0,.982),D,ed=D)
        if s<0:
            for x in [-.366,.381]:
                # Strap keepers for the moving bolt
                rows=[]
                for z,y1 in [(.885,y),(.905,-.153),(.939,-.172),(1.012,-.172),(1.044,-.153),(1.065,y)]:
                    rows.append([(x+a*.041,y1+b,z+c) for a,b,c in [(-1,0,0),(1,0,0),(1,.022 if y1!=y else 0,.022 if z<1 else -.022),(-1,.022 if y1!=y else 0,.022 if z<1 else -.022)]])
                skin(rows,'iron')
                holes.extend([rows[0],rows[-1]])
        def timber(tri):
            face('oak',tri,ax=(0,2),bounds=(-.851,0,.851,1.99))
        puncture(p[:6]+p[15:],holes,timber)
    quad(W,e[0],j[0],j[-1],e[-1])
    part('bolt',(.178,-.115,.971))
    # Single chased slide. Integral hanging grip at the right hand side.
    def rod(x,r):return [(x,-.115+y,.971+z) for y,z,k in circ(8,0,r,ang=-pi/8)]
    loops=[rod(x,r) for x,r in [(-.542,.026),(-.508,.026),(.152,.026),(.204,.026),(.518,.026),(.539,.032),]]
    for n,(a,b) in enumerate(zip(loops,loops[1:])):
        band(a,b,('iron',.22,.15,.78,.86) if n not in [0,4] else G,wrap=1,skip=[6] if n==2 else [])
    face('iron',loops[0],ax=(1,2));face('iron',loops[-1],ax=(1,2))
    root=[loops[2][6],loops[3][6],loops[3][7],loops[2][7]]
    skin([root,rect(.036,.028,.891,.178,-.126),rect(.056,.046,.831,.178,-.143),rect(.044,.036,.797,.178,-.146)],['iron','iron',B],(None,'iron'),wrap=1)
@model
def lift():
    def course(z,g):
        # Return walls taper around the rounded entrance jambs.
        seq=[(-.75,-.95),(-.9,-.95),(-.95,-.9),(-.95,.89),(-.89,.95)]
        line=seq+[(-x,y) for x,y in seq[::-1]]
        half=[(.75,-.788),(.835-g,-.707),(.835-g,.745-g),(.745-g,.835-g)]
        return [(x,y,z) for x,y in line+half+[(-x,y) for x,y in half[::-1]]]
    rows=[course(z,g) for z,g in [(.063,.03),(.156,.03),(.189,0),(.952,0),(.978,.021),(1.119,.021),(1.143,0),(2.192,0),(2.225,.022),(2.295,.046),(2.323,.057)]]
    # Return the brass rail to both side walls inside the horizontal waist rail.
    arch=[(.814,-.51),(.78,-.51),(.735,-.495),(.703,-.443),(.703,.542),(.693,.616),(.643,.68),(.55,.709)]
    path=arch+[(-x,y) for x,y in arch[::-1]]
    rail=tube([(x,y,1.045) for x,y in path],[.052,.038,.031,.031,.031,.031,.031,.031,.031,.031,.031,.031,.031,.031,.038,.052],8,B,(0,0,1))
    for i,(q,r) in enumerate(zip(rows,rows[1:])):
        t=[T,A,W,G,A,A,W,T,A,T][i]
        special=i in [2,4,6]
        outside=[P,U,F,U,A,U,F,U,P,P,U,A,U,A,U,A,U,P]
        band(q,r,outside if i in [2,6] else t,wrap=0,skip=[11,13,15] if special else [])
        if special:
            for idx in [11,13,15]:
                u=[q[idx],q[idx+1],r[idx+1],r[idx]]
                ax=(0,2) if idx==13 else (1,2)
                if i==4:
                    if idx==13:face(T,u,ax=ax)
                    else:puncture(u,[rail[0] if idx==11 else rail[-1]],lambda p:face(A,p,ax=ax,bounds=(-.707,.978,.724,1.119)),ax)
                else:
                    # Chamfered panels let into a moulded surround
                    a=Vector(u[0]);b=Vector(u[1]);c=Vector(u[2])
                    n=Vector((0,-1,0)) if idx==13 else Vector((-1,0,0) if idx==11 else (1,0,0))
                    def frame(x0,x1,h,rel):
                        return [tuple(a+(b-a)*x+(c-b)*y+rel*n) for x,y in [(x0,h),(x1,h),(x1,1-h),(x0,1-h)]]
                    if idx==13:
                        skin([u,frame(.053,.947,.059,.012),frame(.078,.922,.094,-.012)],[A,T],(None,'mirror' if i==6 else F),ax=ax)
                    else:
                        panels=[frame(a0,b0,.055,0) for a0,b0 in [(.029,.477),(.523,.971)]]
                        puncture(u,panels,lambda p:face(W,p,ax=ax,bounds=(-.707,q[idx][2],.745,r[idx][2])),ax)
                        for v,(a0,b0) in zip(panels,[(.029,.477),(.523,.971)]):
                            reliefwall(v,frame(a0+.015,b0-.015,.084,-.018),'bloom' if i==6 else F,ax)
    floor=rows[0]
    low=course(0,0)[:10]
    band(low,floor[:10],[T,T,T,T,T,T,T,T,T,G],wrap=0)
    face(D,low)
    quad(G,floor[0],floor[9],floor[10],floor[17])
    face('floor',floor[10:])
    ceiling=rows[-1]
    fascia=course(2.456,0)[:10]
    cap=[(x*.971,y*.971,2.5) for x,y,z in fascia]
    band(ceiling[:10],fascia,[T,T,T,T,T,T,T,T,T,L],wrap=0)
    band(fascia,cap,A,wrap=0)
    face(W,cap)
    quad(T,ceiling[0],ceiling[9],ceiling[10],ceiling[17])
    canopy=ceiling[10:]
    ring=roundrect(1.36,1.33,2.355,.159)
    ring=rotation(ring,2)
    band(canopy,ring,T,wrap=0)
    outer=circ(16,2.355,.413)
    puncture(ring,[outer],lambda p:face(F,p,bounds=(-.68,-.665,.68,.665)),(0,1))
    skin([outer,circ(16,2.327,.391),circ(16,2.29,.348)],[B,G],(None,D),wrap=2)
    part('shade',(0,0,2.29),True)
    cap=[circ(16,h,r) for h,r in [(2.282,.309),(2.237,.299),(2.168,.233),(2.132,.131)]]
    face('lamp',cap[0])
    for a,b in zip(cap,cap[1:]):
        for j in range(16):face('lamp',[a[j-1],a[j],b[j],b[j-1]],bounds=(-.31,-.31,.31,.31))
    face('lamp',cap[-1],bounds=(-.31,-.31,.31,.31))
