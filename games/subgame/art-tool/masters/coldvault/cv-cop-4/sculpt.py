"""Detective, second pass. All loops are part of one skin, including helix and twist."""
from design import *
# Each record fixes a section of the mandible, midface, or forehead in mm.
# center height, half breadth, front, back, coronal center, height at ear, nape height
planes=[
 (1531,53,98,55,-22,1545,1545),
 (1534,55,102,58,-21,1548,1549),
 (1541,58,104,62,-18,1552,1554),
 (1547,60,104,66,-14,1557,1559),
 (1553,62,103,70,-11,1563,1564),
 (1560,64,104,74,-8,1569,1570),
 (1571,66,105,79,-6,1578,1578),
 (1585,68,104,86,-5,1590,1590),
 (1600,70.5,102,92,-4,1601,1602),
 (1612,72,100,95,-4,1612,1613),
 (1623,72,99,97,-4,1623,1623),
 (1634,71.5,99,98,-4,1634,1634),
 (1644,71.8,102,99,-4,1644,1644),
 (1651,72.3,103,98,-4,1651,1651),
 (1656,72.2,102,97,-4,1656,1656)]
sections=[1531,1534,1541,1547,1551,1555,1558,1561,1564,1565.7,1567,1568.3,1570,1573,1576,1581,1585,1587,1589,1591,1594,1597,1601,1606,1612,1616,1620,1623,1625,1626,1627,1630,1633,1634.5,1636,1638,1640,1643,1646,1651,1656]
# dense samples across the eyes and lips, more space between meridians behind the ear
angles=np.interp(np.arange(49),[0,7,15,21,24,26,28,29,30,31,32,33,48],
                 [0,.217,.475,.71,.90,1.075,1.254,1.341,1.423,1.507,1.591,1.701,pi])
def mix_angle(i,f=0):
    return lerp(copysign(angles[abs(i)],i),i*pi/48,f)
def hairline(t):
    return interp(abs(t),[(0,1696),(.25,1699),(.5,1694),(.68,1687),(.85,1673),(1.05,1654),(1.26,1626),(1.42,1610),(1.6,1603),(1.78,1576),(2.32,1555),(3.15,1545)])[0]+1.7*sin(7*t+.7)+1.3*sin(17*t)
def comb(x,y,z):
    # projected longitude around the hair tie, over the occiput
    a=atan2(x-.07*(z-1640),.623*(z-1640)-.78*(y+4))
    b=(.63*(y+4)+.78*(z-1640))*.01
    return a+.14*sin(4*b+2*a)+.052*sin(8*b+a*3.0)+.105*b
def sweep(x,y,z,t,nx,ny,nz,blend=1):
    alpha=smooth((z-hairline(t)+6)/17)*blend
    if alpha==0:return x,y,z
    a=comb(x,y,z)
    grooves=1.42*sin(14*a)+1.25*cos(8*a+.3)+.52*cos(24*a+1.8)+.32*sin(31*a)
    lift=6.2+6*G((z-1707)/29)*G((y+67)/45)+grooves
    lift+=1.4*sin(t*3+z*.049)
    lift-=3.7*G((x-9-.12*(z-1690))/8)*G((y+73)/29)
    return x+nx*lift*alpha,y+ny*lift*alpha,z+nz*lift*alpha
def lower(i,j):
    zh=sections[j]
    smoothside=smooth((abs(i)-22)/6)
    t=mix_angle(i,.28*smooth((1550-zh)/20)+.08*smooth((zh-1642)/15))
    c=cos(t);s=sin(t);k=max(0,c)
    r,df,db,mid,sidez,backz=interp(zh,planes)
    z=lerp(sidez,zh if c>=0 else backz,c*c)
    # even intervals along rear neck and pinna despite tight lid loops on face
    sidefit=interp(j,[(0,1545),(7,1570),(12,1582),(16,1594),(23,1613),(31,1633),(35,1642),(40,1656)])[0]
    z=lerp(z,sidefit,smoothside)
    if abs(i)>=28:r,df,db,mid,_,__=interp(lerp(zh,z-3*smooth((1601-z)/35),smooth((abs(i)-28)/8)),planes)
    x=r*s
    y=mid-(df+mid if c>0 else db-mid)*powr(c,lerp(.80,.97,smooth((zh-1638)/20)) if c>0 else 1)
    if c>0:
        # gentle arc of the jaw, separate from the cranial width
        y+=6.5*G((zh-1533)/21)*s*s*k+2.7*G((zh-1536)/18)*k*k
        y-=2.2*smooth((zh-1550)/42)*G((abs(t)-.72)/.34)*G((zh-1603)/50)
        X=abs(x-.3);e=X-31.7
        mask=G((e/17)**4)
        canthus=.072*e-.45-.2*x/33
        aperture=sqrt(max(.05,1-(e/15.6)**2))
        dy=zh-1630
        z+=mask*G((dy/11)**2)*(canthus+dy*(aperture-1)*.87)
        z+=.38*sin(x*.061+.4)*G((zh-1640)/13)
        # lip seam, upper tubercle, lower pillow and central labial sulcus
        seam=.45*G((X-11)/5)-.22*G(X/3.7)-.48*G((X-21)/4)+.34*x/23
        z+=seam*G((X/27)**4)*G((zh-1567)/8)
        m=zh-1567
        flesh=G((X/21.3)**2)
        d=(3.78*G((m-3.1-.7*G((X-6)/4))/5.25)+4.12*G((m+4.1)/5.96)-2.8*G(m/1.24)-.95*G((m+11)/4.2))*flesh
        d-=1.8*G((X-24)/3.6)*G(m/3.1)
        d+=1.1*G((X-3.6)/2.2)*G((zh-1578)/7)
        # lower face volume, with no crease from the zygoma to the jaw
        d+=1.3*G(X/20)*G((zh-1542)/10)+3.7*G((X-40)/24)*G((zh-1582)/24)
        d-=.85*G((X-(17+.46*(1590-zh)))/3.3)*G((zh-1580)/12)
        # septum and tip profile; paired wings and nostril depressions
        ht,width=interp(zh,[(1581,0,5),(1585,2,5),(1587,6,5),(1589,11,6),(1591,15,8.5),(1594,19.1,10.1),(1597,20.4,10.9),(1601,19.6,10.8),(1606,17.4,10.3),(1616,13.8,9.5),(1631,7.3,10.6),(1645,1.9,12),(1655,0,14)])
        d+=ht*G(X/width)+9.7*G((X-11.7)/5.1)*G((zh-1594)/6.6)
        d-=2.88*G((X-8.9)/3.5)*G((zh-1590)/2.4)+1.14*G((X-17)/2.4)*G((zh-1593)/6)
        # orbital cavity, exposed globe arc, lid margins and crease
        d+=4.45*G((X-41)/20)*G((zh-1609)/16)
        d-=6*G(e/22)*G((dy-2)/13)+1.2*G((e+6)/12)*G((dy+8)/5)
        d+=7*G(e/14.8)*G(dy/10.4)
        d+=mask*(1.28*G((dy-4.8)/2.05)+.72*G((dy+5.4)/2.3)-.76*G((dy-8)/2.0))
        d-=.52*G((dy+9.8)/2.4)*G((e+3)/13)
        d+=1.75*G((dy-15-.12*e)/7.9)*G(e/22)
        y-=d*smooth(k*2.5)
        # barely asymmetric soft tissue
        x+=.78*G((zh-1562)/39)*G(x/29)-.41*G((zh-1598)/18)*G(x/24)
        y+=.55*sin(x*.035)*G((zh-1603)/27)
    # Let the hair grow around the ear rather than passing under its outer rim.
    base=sqrt(((y+7-.13*(z-1611))/19)**2+((z-1610)/32)**2)
    return sweep(x,y,z,t,s,-c,(z-1640)*.009,smooth((base-.94)/.62))
def dome(i,j):
    u=j/18
    t=mix_angle(i,.08+.92*smooth(u*1.4))
    # Rotate the pole toward the gathering point whilst following the skull.
    a=.16+1.09*u
    b=.665*u
    nx=sin(t)*cos(a)
    ny=-cos(t)*cos(a)*cos(b)+sin(a)*sin(b)
    nz=sin(a)*cos(b)+cos(t)*cos(a)*sin(b)
    x=73.15*nx;y=-4+ny*(102 if ny>0 else 99.3);z=1640+98*nz
    if ny<0:
        y-=2.4*G((z-1663)/32)*ny*ny
    return sweep(x,y,z,atan2(nx,-ny),nx,ny,nz,1-.52*smooth((u-.78)/.22))
def pinna(s,rows):
    # The helix turns over into a continuous concha on the same mesh.
    cols=list(range(29,35));levels=list(range(11,36))
    border=[(i,11) for i in cols[:-1]]+[(34,j) for j in levels[:-1]]+[(i,35) for i in cols[:0:-1]]+[(29,j) for j in levels[:0:-1]]
    ring=[rows[j][48+s*i] for i,j in border]
    outer=np.array([V[p] for p in ring])
    a=np.unwrap(np.arctan2((outer[:,2]-1610)/28,(outer[:,1]+7)/18))
    rr=[ring]
    for k,(r,width) in enumerate([(1.065,70),(.98,76),(.86,79.7),(.73,78),(.60,75.8),(.44,77.3),(.29,75.5),(.11,73.7)]):
        rim=[]
        for n,t in enumerate(a):
            t=lerp(t,a[0]+tau*n/len(a),.19 if k==0 else .49)
            h=sin(t);c=cos(t)
            z=1610+27.2*r*h
            y=-7.2+14.75*c*r*(1+.17*h)+.194*(z-1611)
            x=width+(3.55*c+2.67*h)*r
            x-=1.98*max(0,-c)*G((h-.49)/.53)*G((k-2)/1.95)
            x+=3.55*G((h+.23)/.31)*max(0,-c)*G((k-4.6)/1.2)
            x-=1.93*G((h-.43)/.5)*G((k-4)/.76)
            x+=2.34*G((h+.85)/.25)*G((k-4.2)/1.4)
            if k==0:
                x=lerp(abs(outer[n,0]),x,.66)
                y=lerp(y,outer[n,1],.12)
                z=lerp(z,outer[n,2],.12)
            rim.append(v((s*x,y,z),'head'))
        rr.append(rim)
    patch(rr,'ear',s<0,head=1)
    cap(rr[-1],'ear',s<0,1)
def chignon(base):
    # Wrapped pleats spiral around a tilted oval instead of separate ropes.
    rings=[base[::2]]
    loops=[(8,30),(10,33),(12,37),(15,40),(19,44),(25,47),(32,48),(38,46),(44,40),(49,33),(51,26),(50,19),(47,13),(41,8),(39,4)]
    points=[]
    for j,(h,r) in enumerate(loops):
        def fn(a):
            q=a+.118*j+.14*sin(2*a+.6)
            amp=smooth((j+1)/6)*smooth((16-j)/5)
            fold=2.8*sin(q*5+.6)+2.8*cos(q*3+.05*j)+1.95*sin(q*8-.1*j)+1.15*cos(12*q)
            b=a-.033*j
            R=r+amp*fold
            height=h+amp*(3.8*sin(5*q+.2)+1.6*cos(8*q)-3.6*cos(q+2))
            return (R*sin(b)*1.04+5.7*amp,56+.63*height-.765*R*cos(b),1716+.72*height+.57*R*cos(b))
        points.append([fn(-pi+k*pi/24) for k in range(48)])
    m=max(z for p in points for x,y,z in p)
    for j,ps in enumerate(points):
        rings.append([v((x,y,z+(1779.9-m)*smooth((z-1730)/44)),'head') for x,y,z in ps])
    # stagger the reduction in the gathering crease
    patch([base,[i for i in rings[1] for _ in range(2)]],'bun',head=1)
    patch(rings[1:],'bun',head=1)
    cap(rings[-1],'hair',head=1)
def head(neck):
    rows=[]
    for j in range(len(sections)):
        rows.append([v(lower(i,j),'head') for i in range(-48,48)])
    rim=neck[18:]+neck[:18]
    # Ease the nuchal curve into the skull above the existing collar weights.
    for a,idx in enumerate(rim):
        x,y,z=V[idx]
        q=smooth((y+19)/52)
        V[idx]=(x*(1+.031*smooth((y+54)/55)),y+3.2*q,z+1.8*q)
    # Loft the throat under the mandible. Keep the existing blend to head at the join.
    jaw=[[] for _ in range(4)]
    for i in range(-48,48):
        t=mix_angle(i,.28)
        k=18+t*18/pi
        h=int(k)
        p=lerp(np.array(V[rim[h]]),np.array(V[rim[(h+1)%36]]),k-h)
        jaw[0].append(rim[round(k)%36])
        q=np.array(V[rows[0][i+48]])
        f=max(0,cos(t))**3
        for j,(u,b,ht,w) in enumerate([(.21,5,5,.58),(.5,6,5,.76),(.79,2,-.35,.94)]):
            co=lerp(p,q,u)+np.array([0,b*f,ht*f])
            rear=max(0,-cos(t))
            co[1]-=rear**1.6*[2.7,4.3,2.6][j]
            co[2]+=rear**1.6*[1.2,1.75,.7][j]
            jaw[j+1].append(v(co,{'neck':1-w,'head':w}))
    patch(jaw+[rows[0]],'jaw',head=1)
    def skip(i,j):
        return (14<=i<19 or 77<=i<82) and 11<=j<35
    patch(rows,'face',head=1,skip=skip,scale=1.3,vspacing=[z-1531 for z in sections])
    for s in (-1,1):pinna(s,rows)
    roof=[rows[-1]]
    for j in range(1,19):
        roof.append([v(dome(i,j),'head') for i in range(-48,48)])
    patch(roof,'crown',head=1,scale=1.14)
    chignon(roof[-1])
    # Fair the junction from the cheek around to the jaw angle in three dimensions.
    conn={}
    for inds,_,ch in F:
        if charts[ch][0] not in ('jaw','face','crown'):continue
        for a,b in zip(inds,inds[1:]+inds[:1]):
            conn.setdefault(a,set()).add(b);conn.setdefault(b,set()).add(a)
    region={}
    for k in conn:
        x,y,z=V[k]
        q=smooth((abs(x)-27)/25)*smooth((1595-z)/35)*smooth((z-1518)/15)
        if q>0:region[k]=q
    for _ in range(6):
        points=np.array(V)
        for k,q in region.items():
            V[k]=tuple(lerp(points[k],points[list(conn[k])].mean(0),.52*q))
