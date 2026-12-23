def window():
    p=Part('np-window')
    pane=Part('pane')
    # The rails overhang top and bottom, the rebates meet the single pane.
    def rim(x,y,z,h):return [p.pt(a,y,b) for a,b in [(-x,z),(x,z),(x,h),(-x,h)]]
    last=None
    for k,r in enumerate([rim(.567,-.031,.287,2.052),rim(.575,0,.257,2.073),
                    rim(.714,0,.096,2.255),rim(.714,-.089,.096,2.255),
                    rim(.747,-.109,.124,2.30),rim(.75,-.144,.191,2.262),
                    rim(.719,-.132,.213,2.129),rim(.663,-.091,.222,2.119),
                    rim(.63,-.077,.25,2.088),rim(.598,-.084,.266,2.07)]):
        if k==0:
            front=r
            pane.face([pane.pt(*p.verts[j]) for j in r],'frost')
        else:
            for i in range(4):
                j=(i+1)%4
                tex='trim';co=turn(.04,0,.56,1)
                if i in (1,3):tex='post';co=box()
                elif i==2 and k==6:tex='frieze';co=box(1,0,0,1)
                elif k==2 or k==7:tex='board';co=box(0,.41,1,.61)
                elif k==5:co=turn(.34,0,.89,1)
                p.q(last[i],last[j],r[j],r[i],tex,co)
        last=r
    for i in range(4):
        j=(i+1)%4;p.q(last[i],last[j],front[j],front[i],'trim',turn(.56,0,.85,1))
    # Curtains are tapered, closed cloth forms, with a woven tie painted around each waist.
    for side in [-1,1]:
        for k,(z,outer,inner,v,amp) in enumerate([
            (.016928,.743,.353,0,.032),(.69,.711,.462,.312,.031),
            (.862,.707,.509,.403,.018),(.941,.709,.495,.451,.019),
            (1.32,.725,.373,.618,.033),(1.98,.741,.193,.93,.039),(2.151,.713,.18,1,.029)]):
            r=[]
            for j in range(12):
                u=j/11
                y=-.203-amp*.76*(1 if j%2==0 else -1)-.006*sin(3*pi*u+v)
                if k==0:y-=.008
                if k==6:y+=.023
                x=side*((1-u)*outer+u*inner)
                r.append(p.pt(x,y,z+(.017 if k==0 else .004)*cos(j*2.85+.37) if k!=7 else z))
            for x in [inner+.016,outer-.018]:r.append(p.pt(x*side,-.134 if k==6 else -.155,z))
            if k==0:p.cap(r,'curtain',region=(.1,.01,.85,.06))
            else:
                for j in range(len(r)):
                    m=(j+1)%len(r)
                    a,b=(j/11,m/11) if j<11 else (.93,1) if j==11 else (1,0) if j==12 else (.01,.065)
                    p.q(prev[j],prev[m],r[m],r[j],'curtain',box(a,pv,b,v))
            prev=r;pv=v
        p.cap(r,'curtain',region=(.05,.93,.9,.99))
        lathe(p,[(.664,.029,.16,.01),(.77,.018,.72,.009),(.797,.024,.47,.011),(.838,.013,.9,.009,side*.489,-.235),(.887,.009,.36,.007,side*.509,-.218)],6,'gold',side*.48,-.24)
    add('window',p,pane)
def throat(p,lower,upper,t,lo,hi):
    # Transition a small round ferrule to a scalloped edge without a hidden cap.
    n=len(lower);m=len(upper)
    for j in range(n):
        a=round(j*m/n);b=round((j+1)*m/n)
        loop=[lower[j],lower[(j+1)%n]]+[upper[i%m] for i in range(b,a-1,-1)]
        p.face(loop,t,[(0,lo),(1,lo)]+[((i-a)/(b-a),hi) for i in range(b,a-1,-1)])
def nightlamp():
    p=Part('np-nightlamp')
    g=Part('shade',lit=1)
    body=lathe(p,[(0,.079,.09),(.021,.075,.31),(.033,.066,.96),(.048,.031,.05),(.093,.043,.49),(.139,.028,.33),(.173,.016,.91),(.204,.029,.06)],8,top=False)
    rows=[(.222,.124,0),(.299,.104,.42),(.367,.066,.83),(.392,.034,1)]
    # scallops with a rolled, piped edge
    old=[g.pt(*p.verts[l]) for l in body[-1]]
    for k,(z,rad,v) in enumerate(rows,1):
        r=[g.pt(sin((i-.5)*pi/6)*rad,-cos((i-.5)*pi/6)*rad,z+(.011*(-1)**i if k==1 else 0)) for i in range(12)]
        if k>1:g.band(old,r,'lamp',ov,v,4)
        else:throat(g,old,r,'opal',.08,.35)
        old=r;ov=v
    tip=ring(g,6,0,0,.419,.014,.014)
    for j in range(6):
        g.face([r[j*2],r[j*2+1],r[(j*2+2)%12],tip[(j+1)%6],tip[j]],'gold',[(.1,.11),(.32,.11),(.55,.11),(.55,.94),(.1,.94)])
    g.cap(tip,'gold',region=(.11,.55,.91,.8))
    add('nightlamp',p,g)
def sconce():
    p=Part('np-sconce')
    g=Part('shade',lit=1)
    # Oval wall plate swept out in -Y
    for k,(y,w,h,v) in enumerate([(0,.077,.05,.08),(-.016,.09,.091,.67),(-.03,.076,.081,.9),(-.046,.033,.044,.23)]):
        if not k:h=.081
        r=[p.pt(w*sin(j*pi/6),y,h*cos(j*pi/6)) for j in range(12)]
        if k:p.band(old,r,'gold',ov,v)
        else:p.cap(r,'gold',(0,2),(.05,.1,.85,.36))
        ov=v;old=r
    p.cap(r,'gold',(0,2),(.04,.33,.91,.69))
    bracket=sweep(p,[(0,-.046,-.012,.021,.16),(0,-.082,-.067,.017,.61),(0,-.119,-.148,.015,.29),(0,-.142,-.126,.014,.5),(0,-.149,-.07,.015,.84),(0,-.149,-.042,.037,.3),(0,-.149,-.023,.043,.8)],6,top=False)
    for i in bracket[0]:
        x,y,z=p.verts[i];p.verts[i]=(x,-.046,z)
    recess(p,r,[bracket[0]])
    old=[g.pt(*p.verts[l]) for l in bracket[-1]]
    for k,(z,rad,v) in enumerate([(.007,.049,.18),(.089,.048,.57),(.142,.071,.9),(.134,.056,.74),(.079,.037,.44)]):
        r=[g.pt(rad*sin(i*pi/5),-.149-rad*cos(i*pi/5),z+(.018*(-1)**i if k in (2,3) else 0)) for i in range(10)]
        if k:g.band(old,r,'opal',ov,v,5)
        else:throat(g,old,r,'opal',.01,.18)
        old=r;ov=v
    g.cap(old,'opal')
    add('sconce',p,g)
def vase():
    p=Part('np-vase')
    # slip decorated foot, belly and rolled lip
    for k,(z,r,v) in enumerate([(0,.062,.04),(.023,.066,.77),(.158,.085,.69),(.21,.046,.98),(.24,.055,.36),(.246,.038,.91)]):
        a=ring(p,8,0,0,z,r,r,1,0)
        if k:
            if k in (1,5):p.band(old,a,'gold',ov,v)
            elif k==4:p.band(old,a,'china',.31,.86)
            else:p.band(old,a,'sprig',0 if k==2 else ov,v,2,2)
        else:p.cap(a,'gold')
        ov=v;old=a
    p.cap(a,'inner')
    mouth=a;sockets=[]
    for idx,(x,y,z,rad) in enumerate([(-.091,-.057,.399,.087),(.091,-.087,.378,.09),(.016,.087,.468,.092)]):
        start=(x*.19,y*.19,.246,.011)
        stem=sweep(p,[start,(x*.84,y*.84,z-.81*rad,.010)],3,'post',top=False)
        for i in stem[0]+stem[1]:
            xx,yy,zz=p.verts[i]
            p.verts[i]=(xx,yy,.246 if i in stem[0] else z-.81*rad)
        sockets.append(stem[0])
        # Staggered overlapping florets, each head has a slightly different silhouette.
        for k,(level,scale) in enumerate([(-.81,.63),(-.28,1),(.42,.946),(.863,.54)]):
            a=[p.pt(x+rad*scale*sin((i+.25*(k%2)+idx*.3)*2*pi/5),y-rad*scale*cos((i+.25*(k%2)+idx*.3)*2*pi/5),z+rad*(level+(.085 if k else 0)*cos(3.05*i+k*1.7+idx))) for i in range(5)]
            if k:p.band(old,a,'petals',(k-1)*.33,k*.33,5)
            else:
                p.cap(a,'petals',region=(.2,.04,.87,.46))
                recess(p,a,[stem[1]],(0,1))
            old=a
        p.cap(a,'petals',region=(.1,.36,.92,.98))
    recess(p,mouth,sockets,(0,1))
    add('vase',p)
def basin():
    p=Part('np-basin')
    rows=[(0,.128,.116,.04),(.036,.118,.103,.74),
          (.105,.088,.083,0),(.49,.081,.078,1),(.534,.121,.107,.34),
          (.557,.143,.108,.22),(.594,.237,.177,.36),(.684,.289,.222,.76),
          (.712,.30,.24,.46),(.749,.296,.239,.97),(.749,.249,.164,.91),
          (.68,.211,.133,.65),(.623,.123,.077,.21)]
    for i,(z,w,d,v) in enumerate(rows):
        r=ring(p,12,0,0 if i<10 else -.037,z,w,d,.88 if i<6 else .54)
        if i==0:p.cap(r,'gold')
        elif i==3:p.band(old,r,'sprig',0,1,2,3)
        elif i==1:p.band(old,r,'gold',.03,.85)
        elif i>10:
            uvnew=[(.5+p.verts[j][0]/.5,.5+(p.verts[j][1]+.037)/.33) for j in r]
            uvold=[(.5+p.verts[j][0]/.5,.5+(p.verts[j][1]+.037)/.33) for j in old]
            for j in range(12):
                k=(j+1)%12
                p.q(old[j],old[k],r[k],r[j],'bowl',[uvold[j],uvold[k],uvnew[k],uvnew[j]])
        else:p.band(old,r,'china',(.15 if i in (2,4,7) else .78 if i==2 else ov),v,1,3)
        if i==10:deck=p.faces[-7:-5]
        old=r;ov=v
    p.face(old,'bowl',uvnew)
    for x in [-.138,.138]:
        knobs=lathe(p,[(.749,.029,.09),(.768,.027,.87),(.783,.021,.27),(.811,.019,.58),(.843,.042,.51,.018),(.86,.034,.93,.014)],6,'gold',x,.17,base=False,off=-.5)
        recess(p,deck[0 if x>0 else 1],[knobs[0]],(0,1))
        # Flow the spout directly out of the front facet of the tap.
        r=[knobs[2][0],knobs[2][1],knobs[3][1],knobs[3][0]]
        j=next(i for i,f in enumerate(p.faces) if set(f)==set(r))
        del p.faces[j],p.uvs[j]
        for y,z,dy,dz,rad,v in [(.089,.801,-.004,.012,.014,.89),(.062,.773,-.012,.003,.013,.17)]:
            a=[p.pt(x+i*rad,y+k*dy,z+k*dz) for i,k in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            p.band(r,a,'gold',.34 if dz>.01 else .89,v)
            r=a
        p.cap(r,'gold',region=(.14,.01,.64,.11))
    add('basin',p)
