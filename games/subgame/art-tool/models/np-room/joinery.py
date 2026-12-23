def seat():
    p=Part('np-seat')
    r,layer=cabinet_base(p,.432,.433,.342,.049,[(.284,.98,.49),(.204,.76,.23),(.052,.58,-.21),(0,.69,.51)],.012)
    b=layer(r,.44,.438,.408,'frieze','trim')
    # seat opening and back mortise share this top edge
    l=p.pt(-.171,.173,.408);h=p.pt(.171,.173,.408)
    p.face([b[5],b[6],b[7],h],'board')
    p.face([b[8],b[9],b[10],l],'board')
    q=b[:6]+[h,l]+b[10:]
    old=q
    for k,(sz,z) in enumerate([(.987,.44),(.947,.478),(.73,.491)]):
        new=[]
        for j in q:
            x,y,_=p.verts[j]
            new.append(p.pt(x*sz,(y+.023)*sz-.023,z-.008*abs(y/.22*x/.22)))
        if k==0:p.band(old,new,'rose',.015,.08)
        else:
            for j in range(len(new)):
                m=(j+1)%len(new)
                points=[old[j],old[m],new[m],new[j]]
                p.face(points,'rose',[(.5+p.verts[i][0]/.455,.5+(p.verts[i][1]+.023)/.408) for i in points])
        old=new
    p.cap(old,'rose',region=(.146,.146,.854,.854))
    prev=([l,h],[b[8],b[7]])
    for k,(z,w,y,rise) in enumerate([(.475,.174,.222,0),(.54,.158,.211,0),(.79,.195,.244,.033),(.822,.19,.252,.065),(.851,.176,.254,.069)]):
        full=[]
        for side in range(2):
            yy=y+(side-.5)*.043
            row=[]
            for i,u in enumerate([-1,-.83,-.47,0,.47,.83,1]):
                row.append(p.pt(w*u,yy-(.003 if k==0 else .022)*u*u-(.007 if not side and k==2 and abs(u)<.8 else 0),z+rise*(1-u*u)))
            full.append(row)
            a=prev[side]
            if len(a)==2:
                p.face([a[1],a[0]]+row,'board',(box()[:2]+[(1-i/6,1) for i in range(7)]))
            else:
                for j in range(6):
                    tex='post' if j in (0,5) else 'rose' if k==2 and not side else 'board'
                    uv0=box() if tex=='post' else box(max(0,(j-1)/4),0,min(1,j/4),1)
                    if k==1 or k==4:tex='trim';uv0=turn(.04,j/6,.74,(j+1)/6)
                    elif k==3:tex='frieze';uv0=box(j/6,0,(j+1)/6,1)
                    p.q(a[j],a[j+1],row[j+1],row[j],tex,uv0)
        for j in (0,-1):p.q(prev[0][j],prev[1][j],full[1][j],full[0][j],'post')
        prev=full
    for j in range(6):p.q(full[0][j],full[0][j+1],full[1][j+1],full[1][j],'trim',turn(.27,j/6,.72,(j+1)/6))
    for i,(x,y,z) in enumerate(p.verts):p.verts[i]=(x,y-.025,z)
    add('seat',p)

def frame():
    p=Part('np-frame')
    # Return at a 200 mm plaster wall, flowing over a pair of mitres.
    profile=[(0,-.112),(.012,-.127),(.031,-.127),(.043,-.119),(.083,-.119),(.095,-.134),(.111,-.134),(.12,-.122),(.12,-.1),(.031,-.1),(.031,.1),(.12,.1),(.12,.122),(.111,.134),(.095,.134),(.083,.119),(.043,.119),(.031,.127),(.012,.127),(0,.112)]
    for k in range(4):
        r=[p.pt((.5+x)*(-1 if k<2 else 1),y,2.12+x if k in (1,2) else 0) for x,y in profile]
        if k:
            for i,(x,y) in enumerate(profile):
                j=(i+1)%len(profile)
                x1,y1=profile[j]
                if i==19:tex='board';co=box(.15,.11,.33,.86)
                elif i in (8,9,10):tex='inner';co=box()
                else:
                    tex='trim';co=box(x/.12,0,x1/.12 if x1!=x else .91,1)
                p.q(prev[i],prev[j],r[j],r[i],tex,co)
        if k==0 or k==3:p.cap(r,'inner')
        prev=r
    add('frame',p)
def door():
    p=Part('np-door')
    # Shallow relief hardware keeps the swept envelope within the specified 50 mm.
    rim=panel(p,.48,-.013,1.05,.96,2.10,.026,'door','door',.008)
    for side in [-1,1]:
        holes=[]
        def relief(x,z,rx,rz,n,tex,dep=.012,expo=1):
            rings=[]
            for off,sc,lum in [(0,1,.08),(dep,.872,.95)]:
                r=[p.pt(x+rx*sp(sin(2*pi*j/n),expo)*sc,side*(.013+off),z+rz*sp(cos(2*pi*j/n),expo)*sc) for j in range(n)]
                if rings:p.band(rings[-1],r,'gold',.08,.82)
                rings.append(r)
            holes.append(rings[0])
            if tex:p.cap(r,tex,(0,2),(.08,.29,.8,.77) if tex=='gold' else (0,0,1,1))
        if side==-1:relief(.48,1.63,.103,.054,18,'gold')
        profile=[(.85,1.131),(.89,1.131),(.91,1.108),(.91,.926),(.892,.903),(.848,.903),(.83,.926),(.83,1.034),
                 (.809,1.039),(.741,1.035),(.717,1.041),(.714,1.06),(.73,1.071),(.762,1.069),(.83,1.067),(.83,1.108)]
        r=[p.pt(x,side*.013,z) for x,z in profile]
        holes.append(r)
        u=[p.pt(x+(.87-x)*.103 if i<8 or i>=14 else x+.004,side*.025,z+(.024*(1.017-z) if i<8 or i>=14 else .19*(1.054-z))) for i,(x,z) in enumerate(profile)]
        p.band(r,u,'gold',.02,.62)
        lever=u[7:15]
        hub=[p.pt(x,side*.025,z) for x,z in [(.856,1.075),(.885,1.076),(.895,1.055),(.884,1.037),(.86,1.031)]]
        p.cap(lever+hub,'gold',(0,2),(.03,.18,.88,.97))
        rest=u[:8]+list(reversed(hub))+u[14:]
        p.cap(rest,'plate',(0,2))
        recess(p,rim[-1 if side<0 else 0],holes)
    add('door',p)
def mirror():
    p=Part('np-mirror')
    g=Part('glass')
    # Independent looking glass seats inside a rebated frame, back closed.
    def arch(w,y,b,h,r):
        return [p.pt(w*x,y,z) for x,z in [(-1,b+.039),(-.83,b),(.83,b),(1,b+.039),(1,h-r),(.86,h-.58*r),(.48,h-.21*r),(0,h),(-.48,h-.21*r),(-.86,h-.58*r),(-1,h-r)]]
    back=arch(.259,.031,.234,1.724,.153)
    edge=arch(.27,-.012,.224,1.75,.154)
    front=arch(.248,-.037,.246,1.727,.14)
    inner=arch(.215,-.037,.288,1.582,.093)
    lip=arch(.201,-.018,.301,1.562,.091)
    p.cap(back,'side',(0,2))
    for k,(r,a) in enumerate([(back,edge),(edge,front),(front,inner),(inner,lip)]):
        for j in range(11):
            i=(j+1)%11
            tex='trim';u=turn(.03,0,.32,1)
            if k==1:u=turn(.38,0,.81,1)
            elif k==2:
                tex='frieze' if 4<=j<10 else 'post'
                u=box(1-(j-4)/6,0,1-(j-3)/6,1) if tex=='frieze' else box()
            elif k==3:u=turn(.48,0,.07,1)
            p.q(r[j],r[i],a[i],a[j],tex,u)
    g.cap([g.pt(*p.verts[i]) for i in lip],'silver',(0,2))
    # Carved trestles, joined by a low bowed stretcher.
    rails=[]
    for s in [-1,1]:
        for k,(z,dx,dy) in enumerate([(.116,.033,.061),(.207,.037,.043),(.292,.022,.024),(.996,.029,.031),(1.071,.024,.024)]):
            r=[p.pt(s*.308+dx*i,dy*j,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            if k==0:
                legs=[]
                for sign in [-1,1]:
                    pairs=[]
                    for y,b,d in [(-.196,.066,.039),(-.25,0,.042),(-.192,0,.038),(-.142,.04,.032),(0,.069,.031),(.142,.04,.032),(.192,0,.038),(.25,0,.042),(.196,.066,.039)]:
                        pairs.append(p.pt(s*.308+sign*d,y,b))
                    pairs=[r[0 if sign==-1 else 1]]+pairs+[r[3 if sign==-1 else 2]]
                    p.cap(pairs,'board',(1,2),(.18,.22,.89,.62))
                    legs.append(pairs)
                for a,b,c,d in zip(legs[0],legs[1],legs[1][1:],legs[0][1:]):p.q(a,b,c,d,'post')
            else:
                for j in range(4):
                    i=(j+1)%4
                    if k==3 and j==(1 if s<0 else 3):upright=[prev[j],prev[i],r[i],r[j]]
                    if k==1 and j==(1 if s<0 else 3):
                        rails.append([prev[1],prev[2],r[2],r[1]] if s<0 else [prev[0],prev[3],r[3],r[0]])
                    else:p.q(prev[j],prev[i],r[i],r[j],'post')
            prev=r
        p.cap(r,'board')
        # Cut the two mortises, then bridge them with the pivot.
        pin=sweep(p,[(s*.265,.006,.963,.014),(s*.282,.006,.963,.014)],4,seed=(0,0,1),top=False)
        for v in pin[0]:
            x,y,z=p.verts[v]
            p.verts[v]=(s*(.27-.011*(y+.012)/.043),y,z)
        for v in pin[1]:
            x,y,z=p.verts[v]
            p.verts[v]=(s*(.308-.022-.007*(z-.292)/.704),y,z)
        j=3 if s==1 else 10
        recess(p,[back[j],back[(j+1)%11],edge[(j+1)%11],edge[j]],[pin[0]],(1,2))
        recess(p,upright,[pin[1]],(1,2))
    a,b=rails
    p.q(a[0],a[3],b[3],b[0],'frieze',[(0,0),(0,1),(1,1),(1,0)])
    for j in range(3):p.q(a[j],a[j+1],b[j+1],b[j],'trim')
    add('mirror',p,g)
