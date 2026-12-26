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

TIP_MM=5.8
TAPER_MM=48

def wisps(m):
    """Two temple strokes and three trailing ends. All dimensions in mm."""
    m.tag='cut'
    m.strand_lengths=[]
    # Lay a shallow turn across the fall. Two connected facets give each
    # stroke a silhouette even looking along either of its edges.
    frames=[pose(name) for name in ('rest','lamp','you','give','stand')]
    def stroke(lane,keys,n,side,turn):
        # Sample in arc length, reserving extra stations for the tip.
        curve=np.array([spline(keys,t) for t in np.linspace(0,len(keys)-1,221)])
        distance=np.r_[0,np.cumsum(np.linalg.norm(np.diff(curve,axis=0),axis=1))]
        tip=[TAPER_MM,27,TIP_MM,0] if lane<2 else [TAPER_MM,TIP_MM,0]
        trunk=np.linspace(0,distance[-1]-TAPER_MM,n+1-len(tip),endpoint=False)
        stops=np.r_[trunk,distance[-1]-np.array(tip)]
        path=np.column_stack([np.interp(stops,distance,c) for c in curve.T])
        # Use the same skin field as the adjoining lock, including the
        # transition from the head into the side chains at the temples.
        rows=[]
        for i,p in enumerate(path):
            w=lock_weight(p[2],side)
            rows.append([m.add(p,w)[0] for _ in range(3 if i<n else 1)])
        fair(m,rows,frames)
        path=np.array([m.p[row[0]] for row in rows])
        steps=np.diff(path,axis=0)
        arc=np.r_[0,np.cumsum(np.linalg.norm(steps,axis=1))]
        m.strand_lengths.append(arc[-1])
        center=32+48*lane
        directions=steps/np.linalg.norm(steps,axis=1)[:,None]
        tangent=np.vstack([directions[0],directions[:-1]+directions[1:]])
        for i,row in enumerate(rows[:-1]):
            d=unit(tangent[i])
            t=arc[i]/arc[-1]
            a=radians(mix(*turn,smooth(t)))
            across=unit(np.cross(v(sin(a),-cos(a),0),d))
            facing=np.cross(d,across)
            nominal=(7.45 if lane<2 else 8.50)+.37*sin(pi*t)
            # Leave room for stretching under the hair bones in the 60 mm limit.
            width=nominal*np.interp(arc[-1]-arc[i],[TIP_MM,TAPER_MM],[.52,1])
            band=[]
            for j,(u,h) in enumerate(((-.5,-.29),(0,.58),(.5,-.29))):
                m.p[row[j]]=path[i]+width*(across*u+facing*h)
                band.append((row[j],center+18*(j-1),12+488*t))
            if i:m.band(prev,band)
            prev=band
        # Finish the stroke on its centreline with a true point.
        m.band(prev,[(rows[-1][0],center,500)])

    # The roots emerge through the turned hairline above each brow.
    stroke(0,[(37,-78,1666),(43,-81.5,1646),(49,-79.5,1625),(55,-72,1605),
              (59,-66,1586),(61,-60.5,1565),(63,-56,1543),(67,-50.5,1524),(74,-43.5,1505)],
           11,.99,(44,43))
    stroke(1,[(-37,-79,1668),(-43,-82,1647),(-49,-79.5,1627),(-55,-71.5,1607),
              (-59,-65,1587),(-63,-58,1564),(-68,-50.5,1541),(-75,-44,1518),
              (-84.5,-39.5,1498),(-97,-37,1480)],
           13,-.99,(-40,-51))
    # A windward accent, another at the quiet shoulder, and one lifting
    # away from the very longest lock. Each starts under its parent sheet.
    stroke(2,[(-114,74,1436),(-150,92,1394),(-188,113,1344),(-218,131,1279),
              (-235,143,1208),(-238,148,1139),(-232,145,1062),(-236,137,990),(-255,126,932)],
           17,-.8125,(-14,24))
    stroke(3,[(175,159,1258),(209,178,1192),(235,194,1120),(248,202,1046),
              (253,213,971),(257,233,902),(269,249,847),(293,261,798)],
           12,.69,(15,-21))
    stroke(4,[(24,233,1092),(36,261,1018),(53,283,940),(69,301,863),
              (78,321,789),(77,346,714),(83,365,646),(98,374,594)],
           11,.06,(9,36))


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
    return cuts(m.strand_lengths)

def cuts(lengths):
    """One uninterrupted sweep in each lane, with ink carried into the gutter."""
    cut=np.zeros((512,256,4))
    cut[:,:,:3]=v(38,34,31)
    for j,length in enumerate(lengths):
        left=8+48*j
        u,t=pixels(left,0,48,512)
        x=(u-.5)*48
        t=sat((512*t-12)/488)
        # Solid to the root. No fine gaps for the 0.5 mask to break open.
        end=(1-t)*length
        edge=21.5*np.minimum(1,end/TIP_MM)
        a=sat(edge+.5-abs(x))
        # Broad, warm reflected light where the lock passes the cheek.
        peak=gauss((x+4-4*np.sin(5*t+j))/8.4)
        edge_light=gauss((x+15-2*np.sin(4.5*t))/3.0)
        glow=gauss((t-.64)/.31) if j<2 else gauss((t-.45)/.30)
        value=34+4*np.sin(6*t+j)+3*np.cos(x*.34+t*6)
        value+=(7*peak+8*edge_light+4)*glow
        color=value[...,None]*v(1.06,.985,.955)
        if j<2:
            color+=glow[...,None]*(.42+.44*peak+.38*edge_light)[...,None]*v(24,17,11)
        # Broken highlights are changes of value only. Hold the silhouette
        # together all the way through the crown and the soft cheek light.
        grain=x+1.9*np.sin(5*t+.28*x+j)+1.4*np.sin(8*t+.34*x)
        dry=np.sin(1.12*grain+2*t)+.65*np.cos(2.4*grain+t*2)
        if j<2:
            # Pick up the local values of the dark turn under the part.
            root=np.interp(length*t,[0,4,9,18,29,42],[64,56,48,46,44,42])
            color=blend(root[...,None]*v(1,.935,.908),color,smooth((length*t-17)/28))
            color+=(gauss((x+(11 if j==0 else -11)-2*np.cos(t*6))/5.0)*glow)[...,None]*v(40,32,25)
            color+=smooth((t-.75)/.24)[...,None]*v(17,12,9)
        color+=(dry*(2.3+2.6*glow))[...,None]
        cut[:,left:left+48,:3]=color
        cut[:,left:left+48,3]=a*255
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
