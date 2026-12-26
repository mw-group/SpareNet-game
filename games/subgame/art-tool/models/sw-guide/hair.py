"""Hair groom. The part, the outer dome and the trailing lengths are one loft.
Rows follow the fall, columns run around the head from the temples to centre back.
All positions are millimetres. Left and right share the vertices of the part.
"""
from rig import *

def hairweight(k,z):
    nodes=['head']+['hair'+k+str(i) for i in range(1,4)]
    u=max(0,(1570-z)/237)
    def radius(d):
        return .75-d*d if d<.5 else .5*max(0,1.5-d)**2
    if u>=3.5:return {nodes[-1]:1}
    w=[radius(abs(u-j)) for j in range(4)]
    w[0]+=radius(u+1)
    w[-1]+=radius(4-u)
    return lerpw('head',dict(zip(nodes,w)),smooth((1600-z)/210))

def lock_weight(z,u):
    side='R' if u<0 else 'L'
    return lerpw(hairweight('Back',z),hairweight(side,z),smooth((abs(u)-.18)/.8))

# Edges of eight broad sheets. Their raised centres are interpolated below.
# From the brow to the rear crown, then around the cheek and over the ear.
contours=np.array([
[(0,-84.26,1669.684),(0,-78,1681),(0,-68,1693),(0,-55,1702),(0,-41,1709),(0,-25,1714),(0,-8,1717),(0,9,1718),(0,26,1716)],
[(11,-86,1672),(12,-81,1683),(13,-70,1695),(14,-57,1704),(14,-42,1710),(14,-26,1716),(13,-8,1719),(10,12,1720),(0,40,1714)],
[(21,-85,1671),(24,-80,1683),(26,-69,1694),(27,-55,1702),(28,-40,1709),(27,-22,1714),(25,0,1717),(20,27,1716),(0,54,1709)],
[(30,-83,1667),(35,-77,1680),(38,-65,1691),(40,-50,1698),(41,-31,1704),(40,-9,1709),(36,15,1710),(26,41,1708),(0,67,1701)],
[(37,-82,1658),(45,-74,1673),(49,-60,1685),(51,-41,1692),(52,-19,1698),(50,6,1701),(45,31,1701),(32,56,1698),(0,79,1690)],
[(42,-80,1646),(53,-70,1663),(58,-53,1675),(62,-32,1682),(62,-7,1688),(60,19,1691),(52,45,1691),(36,70,1686),(0,90,1676)],
[(46,-78,1633),(59,-65,1650),(66,-46,1662),(71,-22,1671),(72,4,1676),(69,32,1678),(59,60,1676),(40,82,1670),(0,99,1659)],
[(50,-75,1618),(64,-60,1635),(73,-38,1647),(78,-11,1655),(80,16,1658),(76,45,1660),(65,72,1658),(43,94,1650),(0,107,1637)],
[(54,-71,1602),(68,-53,1617),(78,-29,1628),(84,-1,1636),(86,29,1638),(80,58,1638),(68,85,1634),(44,104,1627),(0,112,1613)],
[(58,-65,1586),(72,-45,1598),(82,-18,1607),(88,12,1612),(87,42,1613),(81,71,1610),(69,95,1606),(45,110,1599),(0,118,1585)],
[(62,-56,1567),(75,-34,1575),(84,-5,1581),(89,25,1583),(88,55,1582),(82,83,1579),(69,105,1573),(43,119,1567),(0,126,1554)],
[(65,-44,1545),(76,-20,1548),(84,10,1551),(89,40,1550),(90,69,1548),(83,96,1544),(69,117,1538),(43,130,1534),(0,136,1524)],
[(69,-27,1521),(78,-1,1521),(85,28,1519),(91,57,1516),(92,85,1513),(85,111,1509),(69,131,1503),(40,141,1498),(0,146,1490)],
[(75,-7,1496),(83,19,1493),(91,48,1490),(98,76,1485),(96,102,1480),(89,126,1475),(70,144,1469),(39,154,1463),(0,157,1454)],
[(84,16,1471),(92,42,1465),(104,69,1460),(109,96,1453),(105,121,1446),(95,144,1440),(73,158,1434),(38,165,1428),(0,169,1420)],
[(96,41,1445),(109,65,1436),(120,91,1429),(124,118,1421),(117,142,1413),(101,160,1405),(76,172,1397),(38,177,1389),(0,181,1382)]
],float)
def loft():
    # The ridges are low in the part and increase continuously behind the ears.
    rows=[]
    for i,keys in enumerate(contours):
        row=[]
        for j in range(17):
            p=spline(keys,.5*j)
            if j%2:
                radial=v(p[0],p[1]-7,max(0,p[2]-1620))
                radial=unit(radial)
                lift=smooth(i/3)*(1.35+.53*cos(j*2.6))+smooth((i-7)/8)*(4.9+1.8*sin(j*1.6))
                p+=radial*lift
            row.append(p)
        rows.append(row)
    grid=np.array(rows)
    for it in range(2):
        q=grid.copy()
        q[1:-1]=.17*(grid[:-2]+grid[2:])+.66*grid[1:-1]
        grid=q
    grid[1,14,2]=1720
    # Spend extra sections on the turn away from the part.
    grid=np.array([spline(grid,t) for t in [0,.5,1,1.62,2.28,3,3.7,4.35,5,6,7,8,9,10,11,12,13,14,15]])
    grid[:,:,2]=np.minimum(grid[:,:,2],1720)
    grid[2,14,2]=1720
    return grid

def hair(m,body):
    m.tag='lock';m.locks=[];m.groom={};m.boundary={}
    grid=loft()
    seam={}
    for k,s in sides.items():
        rows=[]
        for i,section in enumerate(grid):
            row=[]
            for j,(x,y,z) in enumerate(section):
                # A small asymmetric movement in the free edge, kept out of the part.
                A=sin(j*1.5+.34*i)*smooth((i-1)/6)*smooth((16-j)/4)
                p=v(s*x+1.65*A,y+s*2.2*A,z-.91*s*A)
                if i==j==0:p=body.pos(body.hairline[k][0]).copy()
                if i==0 or j==16:
                    if (i,j) not in seam:seam[i,j]=m.add(p,lock_weight(z,0))
                    a=seam[i,j]
                else:a=m.add(p,lock_weight(z,s*(1-j/16)))
                row.append(uv(a,525+30.5*j,382+255*i/(len(grid)-1)))
            if i:m.band(rows[-1],row)
            rows.append(row)
        m.groom[k]=rows
        # Turn the leading edge back to the actual hairline on the portrait.
        # No underlying hemisphere or horizontal seam at the base of the skull.
        m.tag='roots'
        arc=[rows[0][0]]+[m.add(body.pos(a),body.w[a[0]]) for a in body.hairline[k][1:11]]
        m.boundary[k]=arc
        edge=remap([r[0] for r in rows[:13]],845,723,58,False)
        inner=remap(arc,845,752,29,False)
        m.band(edge[:6],inner[:8])
        m.band(edge[5:7],inner[7:10])
        m.face(inner[9],edge[6],inner[10])
        # Roll the leading edge into the shadow. Only the visible return is
        # needed beyond this point; the portrait is already dark underneath.
        fold=[(47,-70,1655),(51,-68,1645),(54.5,-65,1632),
              (58,-59,1618),(61.5,-51,1604),(63,-43,1585)]
        inside=[inner[10]]+remap([m.add(v(s*x,y,z),'head') for x,y,z in fold],877,752,26,False)
        m.band(edge[6:],inside)
        m.tag='lock'
    m.snapshot('part to shoulders')
    lengths(m)
    polish(m)
    m.snapshot('to tips')
    dress(m)
    wisps(m)

# Longer middle sections support both the back silhouette and the side falls.
# Each row below the shoulder gives the valley coordinates followed by the
# drop. The centre ridge of each sheet rolls away from its neighbours.
lower_contours=np.array([
[(113,61),(128,85),(143,111),(142,138),(131,161),(111,179),(81,191),(40,195),(0,196)],
[(131,75),(149,99),(164,129),(158,157),(143,179),(119,196),(84,209),(40,214),(0,212)],
[(146,80),(166,106),(182,141),(172,174),(154,194),(125,208),(85,219),(41,224),(0,218)],
[(155,79),(177,106),(195,146),(183,182),(160,201),(127,214),(84,224),(43,226),(0,224)],
[(158,76),(181,104),(201,147),(190,184),(161,202),(125,217),(82,227),(44,231),(0,232)],
[(155,76),(180,105),(199,151),(188,185),(158,207),(120,222),(80,233),(43,240),(0,243)],
[(149,80),(177,112),(193,158),(181,193),(151,214),(116,234),(79,245),(43,251),(0,252)],
[(151,90),(180,122),(191,169),(176,205),(147,225),(116,247),(83,256),(43,262),(0,263)],
[(158,102),(190,135),(198,181),(176,217),(150,234),(117,254),(82,264),(42,270),(0,275)],
[(173,114),(205,153),(212,192),(182,225),(157,241),(121,257),(83,270),(39,283),(0,290)],
[(186,128),(217,166),(223,201),(194,231),(165,246),(125,264),(85,281),(38,298),(0,302)],
[(192,146),(222,182),(226,216),(203,240),(171,254),(126,275),(84,296),(40,309),(0,312)],
[(190,164),(220,198),(222,229),(208,251),(173,265),(125,288),(83,304),(44,316),(0,320)]
],float)

def lengths(m):
    ends={'L':[1030,862,969,830,886,646,783,610],
          'R':[1006,877,941,772,869,691,848,739]}
    # The middle four locks remain connected to one another until the hips.
    splits=[2,3,4,5,6,7,7,7]
    N=[8,10,9,11,9,12,10,13]
    shared={}
    for k,s in sides.items():
        rows=m.groom[k]
        for n in range(8):
            strips=[r[2*n:2*n+3] for r in rows]
            prev=remap(strips[-1],525+33.5*n,190,33.5,False)
            for i in range(1,N[n]+1):
                t=i/N[n]
                row=lower_contours[i-1]
                a,c=row[n:n+2]
                center=(a+c)/2
                u=unit(c-a)
                turn=smooth((i-splits[n])/max(N[n]-splits[n],1))
                # Slight twist, lift and separation at the tips.
                bend=turn*(.18*sin(n*3.6+s))
                u=cos(bend)*u+sin(bend)*v(-u[1],u[0])
                normal=v(u[1],-u[0])
                wave=sin(3.6*turn+n*2.84+s*.74)
                center+=turn*(normal*wave*(17 if n!=5 else 9)+u*sin(n*3.74+s)*10)
                # A shared breeze turns the ends. Let the dark points run
                # out at different lengths and with slightly different bows.
                if i>splits[n] and n!=4:
                    center[0]+=s*(20+6*s)*smooth(t)**4*smooth((n+2)/5)
                height=mix(m.pos(prev[1])[2],ends[k][n],1/(N[n]-i+1))
                y=190+175*t
                def vertex(p,j):
                    f=n+.5*j
                    weight=lock_weight(p[2],s*(1-mix(f,n+.5,smooth((i-splits[n])/2))/8))
                    index=k,i,2*n+j
                    if f==8:index='middle',i,16
                    if i<=splits[n] and index in shared:out=shared[index]
                    else:
                        out=m.add(p*v(s,1,1),weight)
                        if i<=splits[n]:shared[index]=out
                    return uv(out,525+33.5*f,y)
                if i==N[n]:
                    tip=vertex(v(*center,height),1)
                    m.fan(prev,tip);strips.append([tip])
                    break
                w=.5*np.linalg.norm(c-a)*(1-.65*sqrt(turn)-.25*turn)
                lift=(11.5+2*sin(n*1.7))*(1-.53*turn)
                zbase=1444-8*n-[0,48,105,167,235,304,375,448,521,594,667,740,813,886][i]
                height=mix(zbase,height,smooth((i-splits[n]+1)/2.))
                q=[vertex(v(*(center+d),height+z*(1-turn)),j)
                   for j,(d,z) in enumerate([(-w*u,4),(lift*normal,0),(w*u,-4)])]
                m.band(prev,q)
                if i>splits[n]:
                    m.face(prev[0],q[0],q[2],prev[2])
                strips.append(q)
                prev=q
            m.locks.append(strips)

def dress(m):
    # Carry the cheek lock forward of the broad side fall. The upper ear
    # disappears beneath the arch, the ear lobe is in its cast shadow.
    for k,s in sides.items():
        rows=m.groom[k]
        for i,row in enumerate(rows):
            for j,a in enumerate(row):
                x,y,z=m.pos(a)
                if i==0 or j==16:continue
                side=gauss((j-4)/3.8)*gauss((i-12.5)/3.45)
                side+=.55*gauss((j-6)/3.4)*gauss((i-10.2)/2.5)
                y+=8.5*side
                x+=s*side*(3.1+1.1*sin(j-.31*s))
                if j==0:x+=s*(1+s)*gauss((i-11)/2.1)
                m.p[a[0]]=v(x,y,z-side)
        # The short split follows the ear instead of the latitude of the skull.
        arch=[(69,-47,1610),(72,-27,1591),(68,-1,1575),
              (67,11,1557),(79,24,1538),(86,34,1518),(97,46,1487)]
        free=[(81,-31,1589),(85,-8,1574),(87,9,1555),(87,20,1536)]
        mapping={}
        for i,(x,y,z) in enumerate(arch,11):
            a=rows[i][2]
            if 12<=i<=15:
                x2,y2,z2=free[i-12]
                mapping[a[0]]=m.add(v(x2*s,y2,z2),m.w[a[0]])[0]
            m.p[a[0]]=v(s*x,y,z)
        facing={r[j][0] for r in rows[11:17] for j in [3,4]}
        for f in m.f:
            if set(f)&facing:f[:]=[mapping.get(v,v) for v in f]
        for j in (1,3,4,5,6):
            for i in range(10,19):
                a=rows[i][j]
                f=gauss((i-13.8)/2.2)
                dx,dy=[(0,0),(-4,12),(0,0),(2,15),(1,10),(0,6),(0,2)][j]
                m.p[a[0]]+=v(s*dx,dy,0)*f
    # Lift the hairline like a turned brush at the part.
    for k,s in sides.items():
        for i,r in enumerate(m.groom[k]):
            for j,a in enumerate(r):
                p=m.pos(a)
                if i>0 and j<16:
                    p[1]-=gauss((j-1)/3)*gauss((i-5)/4.5)*2.2
                    p[2]+=gauss(j/2)*gauss((i-4)/3.2)*2.1
    frames=[pose(k) for k in ['rest','lamp','you','give','stand']]
    for r in m.locks:
        fair(m,[[row[len(row)//2][0]] for row in r],frames)
    # Freeze the exact height after the final curvature correction.
    lift=1720-max(q[2] for q in m.p)
    for p in m.p:p[2]+=lift*smooth((p[2]-1682)/36)

def wisps(m):
    m.tag='cut'
    for k,s in sides.items():
        def trail(points,angle,width,col,N,side):
            ids=[]
            for i in range(N+1):
                t=i/N
                p=spline(points,t*(len(points)-1))
                if col in (1,2) and s>0:
                    p[0]-=(39 if col==1 else 61)*smooth((1540-p[2])/262)
                if col==0:
                    p[0]+=.9*s*sin(t*5.3)+1.1
                    if N==8:p[0]+=3.6*t+2.1*sin(t*5.8)
                a=radians(spline(angle,t*(len(angle)-1)))
                D=spline(width,t*(len(width)-1))*v(cos(a),sin(a),0)
                w=lock_weight(p[2],s*side)
                if col in (1,2):w=lerpw('head',w,smooth((1570-p[2])/326))
                row=[m.add((p+D*d)*v(s,1,1),w,(6+64*col+52*j,7+498*t)) for j,d in enumerate((-1,1))]
                if i:m.band(prev,row)
                ids.append([v[0] for v in row])
                prev=row
            fair(m,ids,frames)
            # Keep the bundles close to the shoulders as the head bows.
            # A second pass on the two boundaries smooths both silhouettes.
            for j in [0,1]:fair(m,[[row[j]] for row in ids],frames)
        frames=[pose(name) for name in ('rest','lamp','you','give','stand')]
        trail([(18,-83,1676),(31,-84,1659),(42,-84,1634),(49,-79,1611),
               (56,-70,1587),(62,-57,1564),(67,-43,1538),(76,-32,1512)],
              [28,42,41,27],[5,10,14,13,10],0,15,1)
        trail([(57,-66,1652),(75,-46,1612),(88,-6,1574),(97,31,1539),(114,59,1493),
               (141,81,1435),(194,98,1354),(217,112,1291),(211,126,1223),(190,140,1152),
               (193,147,1084),(218,145,1014),(255,141,959)],
              [57,51,18,-17],[8,18,22,17,13],1,16,1)
        trail([(78,48,1542),(113,73,1482),(179,84,1413),(226,99,1315),(243,119,1239),
               (244,151,1160),(236,170,1080),(245,175,977),(262,179,903),
               (252,174,852),(218,166,813)],
              [20,2,-15],[6,16,24,30,21],2,14,1)
        # Fine loose strands turn forward over each shoulder.
        trail([(57,-64,1595),(62,-56,1568),(67,-48,1540),(70,-41,1511),
               (74,-40,1483),(83,-46,1456),(99,-59,1435),(121,-75,1419)],
              [42,19,-26,-39],[4,8,11,14],0,8,.96)
        trail([(85,119,1413),(128,153,1346),(152,190,1268),(156,221,1180),(135,247,1106),
               (92,264,1011),(36,296,919),(24,304,812),(62,269,724),(56,258,654),(43,230,603)],
              [26,3,-32],[11,23,34,36,26],3,9,.8)

def paint_hair(img,m):
    # Use one continuous set of brush coordinates on both halves of the atlas.
    # The broad crown receives the larger field and the lengths the narrower one.
    picture=xyz_img('refs/guide-face.jpg')
    def paint(x,y,w,h,dx,dy,sx,sy,base):
        J,I=np.mgrid[y:y+h,x:x+w]
        u=(I+.5-dx)/sx
        t=(J+.5-dy)/sy+base
        rng=np.random.default_rng(807)
        # t=0 at the part, 1 at the shoulder, 2 at the very tip.
        shade=34+3.6*np.cos(u*3.4+.63*t)+2.5*np.sin(6*u-1.2*t)
        shade+=2.2*np.cos(t*12+u*2)+2*np.cos(8.2*u+1.14*t)
        turn=.20+.20*np.sin(.35*u+.27)+.026*np.cos(1.7*u)
        gleam=gauss((t-turn)/.13)
        shade+=gleam*(15+5*np.cos(3.8*u))
        shade+=gauss((t-1.27+.08*np.cos(u*2))/.31)*(7+3*np.sin(u*4))
        # Scattered reed strokes, soft at either end. No periodic strand comb.
        for j in range(256):
            a=rng.uniform(-.1,8.1)
            c=rng.uniform(-.2,2.2)
            w0=rng.uniform(.009,.064)
            span=rng.uniform(.14,.78)
            q=u-a+rng.uniform(-.067,.067)*np.sin(rng.uniform(2,5)*t+.79*j)
            q+=rng.uniform(-.064,.064)*(t-c)
            ink=rng.uniform(-13,14)
            shade+=ink*gauss(q/w0)*gauss((t-c)/span)*(.88+.47*gleam)
        # Broken highlights along the two outermost turns.
        for j in range(66):
            a=rng.uniform(.3,4.7)
            c=rng.choice([.27,.71,1.31])+rng.uniform(-.14,.18)
            fade=gauss((t-c)/rng.uniform(.023,.13))
            q=u-a+.038*np.sin(5*t+j*1.8)
            shade+=rng.uniform(5,29)*gauss(q/rng.uniform(.007,.027))*fade
        shade+=rng.normal(0,2.28,u.shape)*(1+.9*gleam)
        # A broken edge light, disappearing before the ends.
        rim=gauss((u-3.26+.12*np.sin(6*t))/.18)*gauss((t-.6)/.22)
        shade+=rim*(12+rng.normal(0,4,u.shape))
        shade=mix(shade,34+3*np.sin(t*9),.71*smooth((u-7.6)/.39))
        # Broken drybrush grouped round the outer arc. Keep a quiet deep
        # underneath on the inside return, and scatter the tips of the brush.
        texture=sample(picture,410+61*np.cos(u*.82)+35*np.sin(3.7*t+u*.33),
                        12+np.mod(301*t-38*u+135,191))[...,0]
        shade+=(np.clip(texture,22,72)-41)*(.27+.15*gleam)*smooth((7.4-u)/2.5)
        for j in range(114):
            a=rng.uniform(.05,7.92)
            c=rng.choice([.32,.51,.67,1.16])+rng.uniform(-.15,.15)
            w0=rng.uniform(.008,.037)
            q=u-a+.038*np.sin(4.5*t+j)+rng.uniform(-.44,.45)*(t-c)
            dry=.74+rng.normal(0,.29,u.shape)
            shade+=dry*gauss(q/w0)*gauss((t-c)/rng.uniform(.016,.11))*rng.uniform(-8,28)
        shade+=gauss((u-2.92-.14*np.sin(5*t))/.13)*gauss((t-.55)/.29)*7
        # Let the sheen die under the temple fold, with a single broken warm edge.
        occlusion=gauss((u-.64)/.61)*gauss((t-.78)/.22)
        shade=mix(shade,31+6*gauss((u-.43)/.14),.65*occlusion)
        shade=mix(shade,33.5+1.5*np.cos(7*t),.79*smooth((u-7.58)/.41))
        shade+=gauss((u-1.78+.12*np.sin(4*t))/.032)*gauss((t-.64)/.19)*(11+rng.normal(0,4,u.shape))
        col=np.clip(shade,19,85)[...,None]*v(1.036,.965,.932)
        return col
    img[379:641,522:1016]=paint(522,379,494,262,525,382,61,255,0.)
    img[186:369,521:798]=paint(521,186,277,183,525,190,33.5,175,1.)
    def touch(x,y,z,i,j):
        col=img[j,i]
        a=abs(x)/.302
        u=(i+.5-525)/61
        t=(j+.5-382)/255
        root=np.interp(u,[0,1,2,3,4,5,6,7,8],[113,89,66,41,19,1,-20,-33,-47])
        src=sample(picture,256+1.07*a,np.maximum(2,root+.00125*a*a+.028*a))
        src=np.minimum(src,v(79,72,68))
        col=blend(col,src,.74*smooth((116-a)/87)*smooth((6-u)/3))
        # Broken brush over the brow. Follow the arcing fall on the reference
        # and feather out before the foreshortened edge of the temple.
        projection=sample(picture,256+1.05*a,120-(z-1669.68)/.302+.20*(y+84))
        dry=np.maximum(19,np.minimum(projection,v(78,72,67)))
        tint=smooth((a-35)/81)*smooth((1661-z+74)/31)*smooth((z-1608)/46)
        col=blend(col,dry,tint*smooth((-y-20)/47)*.56)
        q=a+1.05*np.sin(16*u)+.63*np.cos(27*u)
        # Warm grey thread of exposed scalp fades away on top, before the rear fall.
        light=gauss(q/3.3)*(.74+.16*np.sin(32*u)+.13*np.cos(113*u))
        col=blend(col,v(179,147,121),light*smooth((7-u)/2.6))
        col+=v(16,13,10)*(gauss((q-8)/10)*smooth((6.4-u)/2.9))[:,None]
        # The hairline is painted across the turned edge and the temple with
        # the portrait's registration rather than a second horizontal brush.
        from portrait import fringe
        root=fringe(picture,a,np.maximum(16,662-(z-1506)/.302),1140+y/.302)
        return blend(col,root,smooth((1.34-u)/1.33)*smooth((z-1610)/46))
    bake_faces(m,'lock',lambda x,y,z,i,j:blend(img[j,i],touch(x,y,z,i,j),((j>380)&(j<640)).astype(float)),img)
    from portrait import fringe
    def underneath(x,y,z,i,j):
        a=np.abs(x)/.302
        return blend(fringe(picture,a,662-(z-1506)/.302,1140+y/.302),v(34,30,28),smooth((1654-z)/25))
    bake_faces(m,'roots',underneath,img)
    # Carry the roots out into the gutter. The central part crosses the UV
    # edge exactly and bilinear texture filtering needs its colour on both sides.
    img[379:382,525:1013]=img[382:383,525:1013]
    img[379:638,522:525]=img[379:638,525:526]
    # A cast shadow in the narrow gap under the cheek panel. The portrait
    # and its hairline retain the approved colours.
    u,t=pixels(667,6,68,98)
    img[6:104,667:735]*=(.48+.34*gauss((t-.77)/.17)*gauss((u-.41)/.47))[...,None]
    return cuts()

def cuts():
    cut=np.zeros((512,256,4))
    rng=np.random.default_rng(118)
    for j in range(4):
        u,t=pixels(j*64,0,64,512)
        region=cut[:,64*j:64*(j+1)]
        region[:,:,:3]=v(43,38,35)
        for i in range([14,8,6,10][j]):
            width=rng.uniform(.72,.98) if j==0 else rng.uniform(.56,1.12)
            x=rng.uniform(-16,16)+rng.uniform(-6,6)*np.sin(t*rng.uniform(4,6)+rng.uniform(0,6))
            x+=rng.uniform(-1.1,1.1)*np.sin(t*8+i)
            life=rng.uniform(.52,.998)
            if not j:
                x=.78*x+3-9*t+7*np.sin(i+4*t)+2*np.sin(3*i+t*7)
                life=rng.uniform(.34,.89)
            if j:
                x=x*(.52+.56*t)+3*np.sin(5*t+.9*i)
                life=rng.uniform(.75,1.03)
            amt=sat(width*(1-.49*t)+.49-np.abs(u*64-32-x))*smooth((life-t)*13)*smooth(28*t)
            ink=v(51,45,42)+rng.uniform(-10,19)
            if j and i%4==0:ink=v(69,61,56) if j>1 else v(61,55,50)
            if not j:
                ink=v(58,49,43)+rng.uniform(-9,13)
                ink=ink+v(56,45,39)*(smooth((6-x)/19)*smooth(t/.42))[...,None]
            if j:
                ink=blend(v(37,34,32),ink,smooth(t/.42)*.8)
            else:
                ink=blend(v(39,35,33),ink,smooth(t/.21))
            visible=amt>region[:,:,3]/255
            region[visible,:3]=ink[visible];region[visible,3]=255*amt[visible]
    return cut


def polish(m):
    # Soften the turn over each shoulder in the head and hair frames. Fair the
    # longitudinal curves, preserving the cross section and shared valleys.
    positions=np.array(m.p)
    for _ in range(4):
        steps=np.zeros_like(positions)
        mass=np.zeros(len(positions))
        for lock in m.locks:
            for col in range(3):
                ids=[r[min(len(r)-1,col)][0] for r in lock]
                p=positions[ids]
                d=np.diff(p,axis=0)
                t=np.linalg.norm(d,axis=1)
                alpha=t[:-1]/(t[:-1]+t[1:])
                weight=np.interp(np.arange(1,len(p)-1),[1,9,12,18,20,22,27],[.08,.08,.16,.59,.48,.225,.16])
                delta=(p[2:]-p[:-2])*alpha[:,None]+p[:-2]-p[1:-1]
                steps[ids[1:-1]]+=weight[:,None]*delta
                mass[ids[1:-1]]+=1
        positions+=steps/np.maximum(1,mass)[:,None]
    m.p=list(positions)
    # Ease the ridge of each brush stroke in all animated poses together.
    frames=[pose(k) for k in ['rest','lamp','you','give','stand']]
    for r in m.locks:
        fair(m,[[row[len(row)//2][0]] for row in r],frames)



def fair(m,ids,frames):
    # Limit changes of heading on the centreline. Each correction is
    # pulled back through the actual skin matrices, leaving width untouched.
    x=np.array([np.mean([m.p[i] for i in row],0) for row in ids])
    w=[m.w[row[0]] for row in ids]
    R=np.array([[sum(a*f.d[n][1] for n,a in b.items()) for b in w] for f in frames])
    d=np.array([[sum(a*f.delta(n) for n,a in b.items()) for b in w] for f in frames])
    y=x.copy()
    for it in range(80):
        q=np.einsum('fnij,nj->fni',R,y)+d
        u=np.diff(q,axis=1)
        norm=np.linalg.norm(u,axis=2,keepdims=True)
        u/=norm
        offset=u[:,1:]-u[:,:-1]
        ang=np.linalg.norm(offset,axis=2,keepdims=True)
        if ang.max()<.253:break
        amount=np.maximum(0,ang-.212)/np.maximum(ang,1.e-6)
        delta=offset*amount*np.minimum(norm[:,1:],norm[:,:-1])*.36
        y[1:-1]+=np.einsum('fnij,fni->nj',R[:,1:-1],delta)/np.maximum(1.,(amount>0).sum(0))
    for row,vv in zip(ids,y-x):
        for i in row:m.p[i]+=vv
