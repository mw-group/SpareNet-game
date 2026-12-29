def booth():
    begin('booth')
    # rolled plinth, sill, steel corner channel, recessed glazing, flashings
    spec0=[(437,169,6),(432,172,6),(406,172,6),(401,166,5),(400,159,4),(393,159,4),
           (239,159,4),(236,162,4),(229,162,4),(226,159,4),(58,159,4),(38,159,4),
           (33,174,4),(31,183,3),(16,183,3),(12,180,4)]
    rs=[ring(0,0,437-v,w,w,c) for v,w,c in spec0]
    def skin(f,i):
        j=(i//2)%2
        if i%2:return face(f,'petrol')
        if i==4 and row in (5,9):
            return inset(f,9,4,3,0,True)
        proj(f,'bo',lambda p:(216+p[j],437-p[2]))
    def inset(f,ex,ez,depth,j,door=False):
        a,b,c,d=f
        u=(Vector(b)-Vector(a)).normalized();v=Vector((0,0,1))
        n=v.cross(u)
        # rings ordered outside to inside
        def frame(dx,dz,dy):
            return [tuple(Vector(p)+q*u*dx+r*v*dz+n*dy) for p,q,r in zip(f,[1,-1,-1,1],[1,1,-1,-1])]
        F=frame(ex,ez,0);L=frame(ex+1,ez+1,depth);G=frame(ex+6,ez+6,depth+1)
        def paint(pts,i):proj(pts,'bo',lambda p:(216+p[j],437-p[2]))
        band(f,F,paint);band(F,L,'tar');band(L,G,paint)
        if (door or j==1) and row==5:
            proj(G,'bo',lambda p:(196+p[j]*.86,238+(437-p[2]-238)*.63))
        elif door and row==9:
            # solid service door with one narrow security light
            a,b,c,d=G
            left=[a,interp(a,b,.22),interp(d,c,.22),d]
            mid=[left[1],interp(a,b,.78),interp(d,c,.78),left[2]]
            right=[mid[1],b,c,mid[2]]
            for panel in (left,right):face(panel,('bo',146,337,204,244))
            face(mid,('bo',73,222,214,59))
        else:paint(G,0)
    for row,(a,b) in enumerate(zip(rs,rs[1:])):
        for j in range(8):
            f=[a[j],a[(j+1)%8],b[(j+1)%8],b[j]]
            if row in [5,9] and j%2==0:
                inset(f,15 if row==9 else 10,4,6 if row==9 else 3,j//2%2,j==4)
            elif row==11 or row==12:face(f,'tar')
            elif row==14:face(f,'iron')
            else:skin(f,j)
    face(rs[0],'tar')
    # standing seam roof
    top=rs[-1]
    a,b,c,d,e,f,g,h=top
    for i in range(4):
        face([interp(a,b,i/4),interp(a,b,(i+1)/4),interp(f,e,(i+1)/4),interp(f,e,i/4)],'ribs',rect('ribs',0,.15,1,.86))
    face([f,g,h,a],'petrol');face([b,c,d,e],'petrol')
    # deep transaction ledge, folded in at the sides
    levels([ring(0,-176,437-v,w,d,3) for v,w,d in [(239,137,16),(235,144,21),(230,144,21),(228,141,19)]],
           ['tar','trim','iron'],'tar','trim')
    # surface-mounted closer and worn lever at the service entry
    rod((-114,149,180),(-114,166,180),6,'iron',8,(False,True))
    rod((-110,164,180),(-90,164,180),2,'trim',6)
    for h in (67,276,336):
        rod((135,157,h-9),(135,157,h+9),5,'iron',6)
    # rectangular rain hood above service door
    levels([ring(0,169,z,w,d,3) for z,w,d in [(376,146,11),(381,148,16),(384,145,14)]],['petrol','trim'],'tar','petrol')
    finish()
def mesh_panel(x0,x1,z0,z1,y0,y1,k,nx,nz=1):
    for i in range(nx):
        for j in range(nz):
            a=x0+(x1-x0)*i/nx;b=x0+(x1-x0)*(i+1)/nx
            y=y0+(y1-y0)*j/nz;Y=y0+(y1-y0)*(j+1)/nz
            z=z0+(z1-z0)*j/nz;Z=z0+(z1-z0)*(j+1)/nz
            face([(a,Y,Z),(b,Y,Z),(b,y,z),(a,y,z)],k,m=1)
def gate():
    begin('gate')
    # Continuous folded steel. Beaded folds behind a pair of pressed strike rails.
    rows=[(.06,.077,425),(.086,.095,420),(.181,.095,410),(.2,.047,406),
          (1.15,.047,255),(1.172,.086,250),(1.399,.086,211),(1.416,.047,207),
          (2.305,.047,57),(2.332,.095,53),(2.416,.095,37),(2.438,.078,34)]
    def post_tex(pts,i):
        if i in (0,4):proj(pts,'post',lambda p:(470+(p[0]-x)*148,427-p[2]*161))
        else:face(pts,'petrol')
    for x in [-2.411,2.411]:
        levels([ring(x,0,z,w,d,.014) for z,w,d in [(0,.089,.108),(.14,.089,.108),(.16,.078,.096),(2.46,.078,.096),(2.49,.066,.08)]],[post_tex,'iron',post_tex,'trim'],'tar','trim')
    coords=[]
    for i in range(4):
        for j in range(3):
            coords.append((-2.333+(i+j/3)*4.666/4,505+90*j,0 if j%3 else .018))
    coords.append((2.333,775,.018))
    rows.insert(4,(.675,.047,335));rows.insert(9,(1.861,.047,133))
    bands=[]
    for s in [-1,1]:
        grid=[[(x,s*(d+(q if row in [3,4,5,8,9,10] else 0)),z) for x,u,q in coords] for row,(z,d,v) in enumerate(rows)]
        bands.append(grid)
        for row,(a,b) in enumerate(zip(grid,grid[1:])):
            for i in range(len(a)-1):
                u=coords[i][1];v=u+90
                f=[b[i],b[i+1],a[i+1],a[i]]
                if row in (3,4,8,9):
                    inv=1 if row in (4,8) else 0
                    face(f,'ribs',rect('ribs',0,inv,1,1-inv))
                elif row==6:face(f,'ga',rect('ga',u,211,v,248))
                elif row in (1,11):face(f,'post',rect('post',459,65,481,352)[1:]+rect('post',459,65,481,352)[:1])
                elif row in (2,7,10):face(f,'tar')
                else:face(f,'trim')
    for j in [0,-1]:band(bands[0][j],bands[1][j],'trim',False)
    for x in [-2.41,0,2.41]:
        rod((x,0,2.443),(x,-.227,3),.023,'iron',5)
    mesh_panel(-2.41,2.41,2.46,2.99,-.01,-.227,'barb',4)
    finish()
def fence():
    begin('fence')
    for x in (-1.455,1.455):
        rails=[]
        for z,y,r in [(0,0,.045),(.14,0,.045),(.17,0,.034),(2.13,0,.034),(2.6,-.20,.031)]:
            rails.append([(x+r*cos(tau*i/7),y+r*sin(tau*i/7),z) for i in range(7)])
        for i,(a,b) in enumerate(zip(rails,rails[1:])):band(a,b,['tar','trim','iron','iron'][i],split=True)
        face(rails[-1],'trim')
    for z in [.11,2.11]:rod((-1.447,0,z),(1.447,0,z),.028,'iron',6,(False,False))
    mesh_panel(-1.455,1.455,.11,2.11,0,0,'mesh',8,8)
    mesh_panel(-1.455,1.455,2.145,2.59,0,-.2,'barb',3)
    finish()
def barrier():
    begin('barrier-arm')
    # powder-coated pressed housing with deep plinth and rubber cap seam
    cross=[(0,.277,.225,742),(.046,.277,.225,728),(.065,.239,.185,724),(.133,.238,.184,709),
           (.16,.22,.166,697),(1.11,.218,.165,495),(1.126,.21,.16,491),(1.136,.233,.178,489),
           (1.19,.233,.178,479),(1.22,.21,.158,475)]
    rs=[ring(0,0,z,w,d,.021) for z,w,d,v in cross]
    def skin(f,i):
        if i in [0,4]:
            u=535 if i==0 else 525
            face(f,'op',rect('op',u-73,cross[row][3],u+(73 if i==0 else 42),cross[row+1][3]))
        elif i in [2,6]:face(f,('op',493,693,558,551))
        else:face(f,'amber')
    for row,(a,b) in enumerate(zip(rs,rs[1:])):
        band(a,b,('trim' if row<=2 else 'tar' if row==5 else skin))
    proj(rs[-1],'op',lambda p:(519+p[0]*129,617+p[1]*152));face(rs[0],'tar')
    rod((.112,-.165,1.002),(.112,-.187,1.002),.123,'iron',12,(False,False))
    # rectangular boom with capped safety end
    ss=[(.004,.082,.034),(.21,.082,.034),(.255,.073,.027)]
    ss+=[(.255+j*3.435/5,.073-j*.003,.027) for j in range(1,6)];ss+=[(3.723,.047,.02)]
    loops=[[(x,-.216+y,1.002+z) for y,z in [(-w,h),(w,h),(w,-h),(-w,-h)]] for x,h,w in ss]
    for j,(l,r) in enumerate(zip(loops,loops[1:])):
        for i,k in enumerate(['amber','ga','tar','ga']):
            f=[l[i],l[(i+1)%4],r[(i+1)%4],r[i]]
            if j in [0,1,7]:face(f,'trim')
            elif i%2:face(f,k,[uv('ga',x,y) for x,y in [(511,211),(511,248),(754,248),(754,211)]])
            else:face(f,k)
    face(loops[0],'trim');face(loops[-1],'red')
    pivot=[[ (.112+.077*sin(i*tau/12),y,1.002+.077*cos(i*tau/12)) for i in range(12)] for y in (-.25,-.27)]
    band(*pivot,'iron',split=True)
    proj(pivot[1],'op',lambda p:(603+(p[0]-.112)*280,525-(p[2]-1.002)*280))
    finish()
booth()
gate()
fence()
barrier()

def lighthead(x,z,w,tilt,yaw,lit):
    # one casting from recessed reflector through rolled front lip to cooling jacket
    sn=sin(radians(tilt));cs=cos(radians(tilt))
    def local(u,d,v):
        y=d*cs-v*sn
        return (x+(u*cos(yaw)-y*sin(yaw))*w,(u*sin(yaw)+y*cos(yaw))*w,z+(v*cs+d*sn)*w)
    sections=[(-.21,.421,.278,.043),(-.239,.44,.30,.043),(-.24,.49,.352,.054),(-.204,.507,.368,.05),(-.155,.494,.358,.05),(.113,.391,.285,.046),(.165,.325,.232,.03)]
    loops=[];source=[]
    for d,u,v,c in sections:
        xy=ring(0,0,0,u,v,c);loops.append([local(a,d,b) for a,b,_ in xy])
        source.append([uv('fl',219+a*314,586-b*314) for a,b,_ in xy])
    if lit:face(loops[0],'lit',[uv('lit',.5+a/.843,.5-b/.56) for a,b,_ in ring(0,0,0,.421,.278,.043)],2)
    else:face(loops[0],'fl',source[0])
    for j,(a,b) in enumerate(zip(loops,loops[1:])):
        for i in range(8):
            t=(i+1)%8;f=[a[i],a[t],b[t],b[i]]
            if j in (0,1,2):
                face(f,'fl',[source[j][i],source[j][t],source[j+1][t],source[j+1][i]])
            elif j==3:face(f,'tar')
            elif j==4:face(f,('fl',112,462,306,495) if i in (0,4) else 'trim')
            else:face(f,'iron')
    face(loops[-1],'fl',[uv('fl',218+a*254,486-b*54) for a,b,_ in ring(0,0,0,.325,.232,.03)])
    if lit:
        # bridge above casting for the insulated carrying grip
        brace([(-.258,0,z+.15),(-.31,0,z+.249),(-.256,0,z+.29),(.256,0,z+.29),(.31,0,z+.249),(.258,0,z+.15)],.022,.022,'tar')
def brace(path,w,d,k):
    path=list(map(Vector,path))
    rs=[]
    for i,p in enumerate(path):
        l=(p-path[i-1]).normalized() if i else (path[1]-p).normalized()
        r=(path[i+1]-p).normalized() if i<len(path)-1 else l
        v=(l+r).normalized().cross(Vector((0,1,0)))*w
        u=Vector((0,d,0))
        rs.append([p-u-v,p+u-v,p+u+v,p-u+v])
    for a,b in zip(rs,rs[1:]):
        band(a,b,k)
    face(rs[0],'tar');face(rs[-1],'tar')
def lathe(rows,n,colors,cap=False):
    rings=[[(r*cos(i*tau/n),r*sin(i*tau/n),z) for i in range(n)] for r,z in rows]
    for i,(a,b) in enumerate(zip(rings,rings[1:])):band(a,b,colors[i],split=True)
    if cap:face(rings[-1],'trim')
def mast():
    begin('lamp')
    lathe([(.194,0),(.194,.076),(.125,.112),(.118,.49),(.093,.567),(.087,2.46),(.072,2.526),(.062,4.226),(.063,4.285)],8,
          ['tar','iron','petrol','iron','iron','trim','iron','petrol'])
    brace([(-.71,0,4.327),(.71,0,4.327)],.046,.056,'petrol')
    for s in [-1,1]:
        rod((s*.38,0,4.366),(s*.38,0,4.55),.049,'iron',6,(False,False))
        lighthead(s*.38,4.733,.666,-24,s*.207,False)
    finish()
def trouble():
    begin('lamp-work')
    lathe([(.059,.261),(.061,.412),(.03,.464),(.027,.868),(.046,.881),(.046,.956),(.022,.978),(.02,1.118)],8,
          ['tar','iron','amber','iron','tar','iron','iron'])
    for i in range(3):
        a=tau*i/3+pi/2
        def p(t,v):return (cos(a)*t,sin(a)*t,v)
        end=p(.57,.013);b=p(.048,.40)
        d=(Vector(b)-Vector(end)).normalized()
        u=d.orthogonal().normalized();v=d.cross(u)
        lower=[]
        for t,r in [(0,.029),(.118,.029),(.132,.02),(1,.024)]:
            lower.append([Vector(interp(end,b,t))+r*(u*cos(j*tau/6)+v*sin(j*tau/6)) for j in range(6)])
        face(lower[0],'tar')
        for j in range(3):band(lower[j],lower[j+1],['tar','tar','amber'][j],split=True)
        rod(p(.318,.188),p(.046,.288),.009,'iron',4,(False,False))
    brace([(-.356,0,1.47),(-.356,0,1.152),(-.3,0,1.104),(.30,0,1.104),(.356,0,1.152),(.356,0,1.47)],.016,.054,'amber')
    for s in (-1,1):
        rod((s*.26,0,1.41),(s*.39,0,1.41),.033,'iron',7,(False,True))
    lighthead(0,1.41,.59,9,0,True)
    finish()
mast()
trouble()
