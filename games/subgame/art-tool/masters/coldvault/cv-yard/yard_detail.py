def gate_skin(rows):
    rows=rows[:]
    # Fold two corrugated skins into the flush lower, upper and strike rails.
    # Reuse the same corrugation pattern across the rear of the leaf.
    for side in (-1,1):
        loops=[];size=4.666
        for r,(z,d,v) in enumerate(rows):
            folded=r in [3,4,7,8]
            n=34 if folded else 1
            coords=[]
            if folded:
                for j in range(n):
                    ps=[(0,0),(.054,0),(.126,.018),(.87,.018),(.953,0)] if HIGH else [(0,0),(.063,0),(.134,.018),(.861,.018)]
                    for u,off in ps:
                        coords.append((-2.333+(j+u)*size/n,side*(d+off),z))
            if r in (5,6):
                coords=[(-2.333+size*t/5,side*d,z) for t in range(1,5)]
            coords.append((2.333,side*d,z))
            if not folded:coords.insert(0,(-2.333,side*d,z))
            loops.append(coords)
        for r,(a,b) in enumerate(zip(loops,loops[1:])):
            if len(a)!=len(b):
                face(a+b[::-1],'gasket' if r in [5,8] else 'iron')
                continue
            def section(f,i):
                if r in [3,7]:
                    j=i//(5 if HIGH else 4)
                    m=(j+(0 if r==3 else 3))%7
                    proj(f,'corrugation',lambda p:((m+(p[0]+2.333)*34/size-j)/7,(b[0][2]-p[2])/(b[0][2]-a[0][2])))
                elif r==5:proj(f,'hazard',lambda p:((p[0]+2.333)*5/size-i,(1.399-p[2])/.227))
                elif r in [1,9]:face(f,'post',[uv('post',u,v) for u,v in [(461,37),(461,396),(481,396),(481,37)]])
                else:face(f,'trim')
            band(a,b,section,False)
        for x in [-2.273,-.072,.072,2.273]:
            for z in [1.214,1.359]:bolt((x,side*.085,z),(0,side,0),.023)
        for x in [-2.412,2.412]:
            for z in [.075,.291,1.287,2.369]:bolt((x,side*(.107 if z<.1 else .095),z),(0,side,0),.024)
        for x in [-1.17,0,1.17]:
            for z,h in [(.674,.476),(1.861,.446)]:
                extrude((x,side*.042,z),X,Z,(0,side*.032,0),.023,h,.008,'petrol','iron',False)
                for j in [-1,1]:bolt((x,side*.073,z+j*(h-.051)),(0,side,0),.014)
        if side==-1:other=loops
        else:
            for r in [0,-1]:band(loops[r],other[r],'trim',False)
        for x in [-2.10,2.1]:
            extrude((x,side*.092,.108),X,Z,(0,side*.018,0),.11,.053,.014,'iron','gasket',False)
            for xx in [-.068,.068]:bolt((x+xx,side*.109,.106),(0,side,0),.015)
    for x in [-2.10,2.1]:
        turn((x,-.048,.074),Y,[(0,.064),(.01,.074),(.032,.074),(.043,.067),(.054,.074),(.076,.074),(.086,.064)],'iron',18,'bolt','bolt')
    for x in [-2.41,0,2.41]:
        turn((x,0,2.429),(0,-.227,.557),[(0,.043),(.06,.043),(.072,.025),(.585,.023),(.609,.028),(.618,.021)],['iron','trim','iron','iron','trim'],10,end='iron')
        for z in [2.53,2.729,2.91]:
            turn((x,-(z-2.44)*.407,z-.016),(0,-.407,1),[(0,.022),(.008,.036),(.028,.036),(.036,.022)],'galv',10)
def fence_post(x):
    rows=[(0,0,.045),(.035,0,.045),(.051,0,.04),(.174,0,.04),(.193,0,.032),(2.105,0,.032),(2.15,-.005,.032),(2.17,-.01,.032),(2.565,-.19,.031),(2.584,-.196,.036),(2.595,-.20,.032),(2.6,-.2,.027)]
    n=sides(14)
    levels([[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z) for i in range(n)] for z,y,r in rows],['tar','iron','iron','trim','galv','iron','iron','iron','iron','trim','galv'],'tar','galv')
    for z in [.109,2.11]:
        turn((x,0,z-.044),Z,[(0,.038),(.009,.051),(.079,.051),(.088,.038)],'iron',12)
        bolt((x,-.049,z),F,.022)
    for z in [.43,1.13,1.83]:
        turn((x,0,z-.016),Z,[(0,.028),(.007,.044),(.029,.044),(.036,.028)],'trim',10)
        bolt((x,-.042,z),F,.014)
    for z in [2.21,2.357,2.52]:
        turn((x,-(z-2.18)*.45-.01,z-.011),(0,-.45,1),[(0,.027),(.008,.043),(.025,.043),(.033,.027)],'galv',10)
def barrier_detail():
    for side in [-1,1]:
        for z in [.308,.975]:
            turn((-.194,side*.166,z-.061),Z,[(0,.016),(.009,.02),(.055,.02),(.059,.015),(.065,.015),(.07,.02),(.115,.02),(.12,.016)],'iron',10,'galv','galv')
        flange((-.089,side*.163,.932),X,Z,.076,.127,.018,(0,side,0),.019,'amber','iron',n=2)
        for i in range(4):
            extrude((-.089,.162*side,.855+.051*i),X,Z,(0,side*.023,-.013),.062,.012,.009,'amber','iron',False)
        for x in [-.19,.19]:
            bolt((x,side*.162,.19),(0,side,0),.014)
    for x in [-.204,.204]:
        for y in [-.201,.201]:bolt((x,y,.044),Z,.014)
    turn((.112,-.265,1.002),F,[(0,.061),(.013,.064),(.02,.056),(.025,.045),(.027,.041),(.032,.032)],['iron','trim','patina','iron','galv'],24,end='bolt')
    for x in [.204]:bolt((x,-.248,1.002),F,.014)
    extrude((3.668,-.238,1.002),X,Z,(0,-.016,0),.032,.042,.009,'red','iron',False)
def booth_detail():
    # pressure bars on wired glazing, wet sill with bolted lugs, external louvers
    for u,n in [(X,F),(Y,X),(Y,(-1,0,0)),(X,Y)]:
        U=Vector(u);N=Vector(n);V=Vector(Z);door=n==Y
        width=81 if door else 136
        pos=N*151+V*295
        flange(pos,u,Z,width,79,6,n,8,'petrol','iron',n=3)
        if not door:
            extrude(N*150+V*295,u,Z,N*12,5.5,76,2.1,'petrol','iron',False)
            for z in [224,362]:bolt(N*161+V*z,n,2.3)
        for x in [-148,148]:
            extrude(U*x+N*157+V*219,u,Z,N*7,5.6,179,2.7,'petrol','iron',False)
            for z in [50,200,367]:bolt(U*x+N*163+V*z,n,2.7)
        for z in [51,377]:
            extrude(N*157+V*z,u,Z,N*6,139,3.9,1.7,'petrol','iron',False)
        if not door:
            for x in [-124,0,124]:
                bar(U*x+N*161+V*185,U*x+N*(186 if n==F else 165)+V*200,2.75,'iron',8)
                extrude(U*x+N*153+V*183,u,Z,N*8,5,13,2,'petrol','iron',False)
                bolt(U*x+N*160.6+V*175,n,3.3)
        for x in range(-160,161,40):
            bolt(U*x+N*182+V*413,n,2.15)
    flange((0,-154,73),X,Z,46,23,4,F,9,'iron','galv',n=3)
    for z in [58,65,72,79,86]:
        extrude((0,-153,z),X,Z,(0,-10,-2),41.5,1.8,1.35,'galv','iron',False)
    for x in [-42,42]:
        for z in [55,91]:bolt((x,-163,z),F,2.2)
    # drain ribs, lock plate, hinges and conduit back to the service box
    for x in range(-150,151,30):
        extrude((x,0,424),X,Y,(0,0,4.8),3.5,175,2.6,'petrol','iron',False)
    flange((0,151,211),X,Z,130,148,6,Y,13,'petrol','iron',n=4)
    extrude((-113,154,171),X,Z,(0,8,0),9,24,4,'iron','petrol',False)
    bolt((-114,162,158),Y,4)
    extrude((78,154,127),X,Z,(0,18,0),23,31,3,'petrol','iron',False)
    for x in [60,96]:
        for z in [102,152]:bolt((x,172,z),Y,2.4)
    pathpipe([(78,163,101),(78,163,76),(79,164,64),(91,165,57),(110,165,57),(123,165,50),(124,165,31)],2.7,'iron',10)
    for z in [67,276,336]:
        for x in [123,146]:
            extrude((x,154,z),X,Z,(0,13,0),9,7,2,'galv','iron',False)
            bolt((x,166,z),Y,3.3)
def heat_sink(local,lit):
    # Tapered cast fins descend into the stepped rear jacket
    for j in range(-5,6):
        x=j*.059
        A=[(x-.012,.073,-.244),(x-.012,.073,.244),(x-.012,.212,.194),(x-.012,.236,.167),(x-.012,.236,-.165),(x-.012,.214,-.189)]
        a=[local(*p) for p in A];b=[local(x+.012,y,z) for _,y,z in A]
        levels([a,b],['galv'],'iron','iron')
    for x in [-.441,.441]:
        for z in [-.303,.303]:
            d=Vector(local(x,-.28,z))-Vector(local(x,-.2,z))
            bolt(local(x,-.239,z),d,.022 if lit else .018)
    if lit:
        for x in [-.321,0,.321]:
            pathpipe([local(x,-.22,.336),local(x,-.275,.302),local(x,-.292,.251),local(x,-.292,-.25),local(x,-.271,-.30),local(x,-.219,-.332)],.006,'iron',6)
        for z in [-.174,.174]:
            pathpipe([local(x,d,z) for x,d in [(-.475,-.20),(-.438,-.269),(-.394,-.277),(.394,-.277),(.438,-.269),(.475,-.20)]],.006,'iron',6)
def mast_bits():
    for i in range(6):
        a=(i+.5)*pi/3
        bolt((.149*cos(a),.149*sin(a),.092),Z,.021)
    for x in [-.38,.38]:
        turn((x,0,4.364),Z,[(0,.074),(.032,.074),(.044,.051)],'iron',12)
        for t in [-1,1]:bolt((x+t*.145,-.056,4.33),F,.021)
    for z,r in [(2.49,.091),(.51,.128)]:
        turn((0,0,z-.03),Z,[(0,r-.023),(.016,r+.016),(.054,r+.016),(.066,r-.023)],'galv',12)
    extrude((0,-.09,.326),X,Z,(0,-.045,0),.064,.1,.021,'petrol','iron',False)
    for z in [.25,.4]:bolt((0,-.134,z),F,.014)
def trouble_bits():
    for s in [-1,1]:
        turn((s*.369,0,1.41),(s,0,0),[(0,.043),(.009,.047),(.033,.047),(.044,.038),(.046,.024)],['galv','grip','rubber','iron'],14,end='bolt')
    turn((-.19,0,1.7),X,[(0,.034),(.016,.036),(.028,.03),(.352,.03),(.364,.036),(.38,.034)],['iron','tar','grip','tar','iron'],16,'iron','iron')
    turn((0,-.04,.918),F,[(0,.015),(.03,.013),(.04,.027),(.056,.026),(.063,.017)],['galv','iron','grip','iron'],12,end='bolt')
    # Power cable from rear gland to clipped lead down the standard
    pathpipe([(.128,.095,1.33),(.131,.173,1.325),(.129,.214,1.305),(.115,.241,1.26),(.094,.236,1.18),(.06,.177,1.078),(.02,.078,1.028),(0,.064,.97),(0,.039,.78),(0,.04,.64),(.046,.052,.52),(.091,.067,.39),(.11,.119,.32),(.118,.236,.20),(.125,.366,.085),(.15,.43,.028)],.009,'rubber',8)
    for i in range(3):
        a=tau*i/3+pi/2;d=Vector((cos(a),sin(a),0));u=d.cross(Vector(Z))
        p=d*.074+Vector((0,0,.381))
        for s in [-1,1]:bolt(p+s*u*.039,u*s,.013)
        turn(p-d*.057,d,[(0,.045),(.038,.045),(.05,.041)],'iron',10)
