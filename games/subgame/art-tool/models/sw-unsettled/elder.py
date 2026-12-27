"""Clay portrait. Section half-contours from midline to nape, in mm."""
import numpy as np
from math import pi, sin,cos
# x, y, z in a head-aligned coordinate frame. 
profiles=[
[(0,-176,1513),(18,-166,1517),(31,-150,1520),(44,-130,1529),(49,-109,1538),(53,-86,1538),(49,-69,1536),(42,-51,1536),(32,-36,1535),(17,-25,1535),(0,-21,1535)],
[(0,-196,1522),(16,-190,1525),(32,-174,1532),(48,-152,1540),(54,-125,1550),(54,-95,1551),(54,-75,1549),(50,-50,1550),(38,-29,1550),(20,-17,1548),(0,-13,1548)],
[(0,-194,1536),(15,-192,1539),(30,-176,1548),(48,-153,1556),(54,-126,1564),(59,-100,1567),(59,-77,1563),(57,-47,1567),(42,-24,1564),(23,-12,1562),(0,-8,1562)],
[(0,-203,1554),(15,-196,1555),(29,-182,1561),(44,-159,1572),(55,-130,1579),(62,-96,1582),(69,-74,1573),(63,-43,1580),(49,-21,1577),(26,-9,1577),(0,-4,1577)],
[(0,-202,1574),(15,-197,1574),(28,-179,1579),(45,-156,1589),(59,-130,1594),(65,-96,1597),(79,-70,1586),(68,-39,1594),(54,-16,1594),(29,-5,1593),(0,-1,1593)],
[(0,-228,1587),(14,-207,1587),(30,-183,1595),(52,-166,1604),(64,-134,1609),(70,-99,1610),(85,-67,1603),(71,-35,1608),(58,-14,1610),(32,0,1610),(0,4,1610)],
[(0,-221,1606),(14,-197,1605),(35,-186,1611),(56,-172,1618),(66,-136,1624),(72,-101,1624),(87,-64,1625),(72,-32,1624),(60,-11,1627),(32,3,1627),(0,7,1627)],
[(0,-206,1632),(16,-189,1632),(35,-181,1631),(56,-165,1634),(65,-135,1639),(75,-96,1639),(86,-66,1640),(74,-32,1640),(60,-11,1645),(32,2,1645),(0,6,1645)],
[(0,-210,1650),(17,-209,1655),(37,-198,1653),(58,-177,1651),(67,-138,1655),(72,-101,1654),(73,-68,1655),(73,-34,1659),(57,-14,1666),(31,-2,1665),(0,3,1665)],
[(0,-201,1676),(21,-198,1678),(39,-188,1677),(57,-173,1675),(70,-139,1676),(77,-101,1676),(76,-69,1678),(69,-43,1683),(53,-21,1687),(28,-9,1687),(0,-5,1687)],
[(0,-183,1704),(24,-180,1707),(42,-167,1707),(57,-150,1706),(67,-132,1704),(72,-106,1705),(69,-81,1706),(57,-56,1708),(44,-38,1710),(22,-27,1711),(0,-24,1712)],
[(0,-156,1730),(17,-154,1731),(32,-146,1732),(44,-135,1732),(51,-122,1732),(54,-103,1731),(52,-85,1731),(45,-69,1732),(34,-56,1732),(17,-50,1733),(0,-48,1732)],
[(0,-129,1744),(9,-128,1745),(18,-123,1745),(23,-117,1744),(27,-111,1744),(28,-101,1745),(27,-92,1745),(24,-84,1746),(17,-78,1745),(9,-75,1745),(0,-74,1745)]]
# break the even fall on the two sides of the face
a,b=map(np.radians,(6.,-7.5))
R=np.array([[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]]) @ np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
pivot=np.array([-12,-100,1625])
def local(x,y,z):
    return ((np.array([x,y,z]).T-pivot)@R+[0,-100,1625]).T
def skull(i,j):
    s=1 if j<11 else -1
    x,y,z=profiles[i][min(j,20-j)]
    if j not in (0,10):
        x+=1.48*sin(i*.79+j*3.1)
        y+=1.34*cos(i*1.09+1.21*j)
        z+=.98*sin(i+j*1.32)
    if i==12:
        x*=1.47
        y=-101+(y+101)*1.47
        z-=4
    if i==11:
        x*=1.055
        y=-101+(y+101)*1.055
        z-=3
    x*=s
    return pivot+R@[x,y+100,z-1625]

def old_bones(m):
    # Restore more breadth at the acromia, hollow at the sternal notch.
    # Displacements taper to zero at the lower ribs and the rear flakes.
    for i,dx in enumerate([0,0,0,0,0,0,7,13,15,16,19,19,8,-4,-2]):
        for j in range(20):
            a=20*i+j
            x,y,z=m.p[a]*1000
            s=1 if x>0 else -1
            side=abs(sin(j*pi/10));front=max(0,cos(j*pi/10))
            x+=s*dx*side**2
            if 7<=i<=11:
                y-=front**2*(7+7*side)
            if i in (11,12):z+=side*6-(1-side)*front*(10 if i==12 else 8)
            if i>=13:
                y-=8*front**3
                if j in [2,18]:y-=5
            m.p[a]=np.array([x,y,z])*.001
    for k,s in [('L',1),('R',-1)]:
        for i in range(4):
            for j in range(10):
                idx=m.tag.index(('arm'+k,i,j))
                a=next((pts[0] for index,start,pts in m.lift if index==idx),m.face[idx][3])
                u,_,h,_=m.param[a]
                m.p[a]+=np.array([s*[19,19,14,0][i],-h*([6,4,2,0][i]),max(0,u)*[15,6,0,0][i]])*.001
        for index,start,points in m.lift:
            if m.tag[index][0]=='arm'+k:m.p[points[4:],0]+=s*.009
    # Narrow diagonal flare below the patella. Preserve the foot contact points.
    for k,s in [('L',1),('R',-1)]:
        for i in range(4,11):
            for j in range(12):
                idx=m.tag.index(('leg'+k,i,j));a=m.face[idx][3]
                u,_,h,_=m.param[a]
                m.p[a,1]-=.001*max(0,h)**7*[3,10,0,4,6,5,2][i-4]
                m.p[a,0]+=s*.001*u*[0,1,-3,-2,-2,-1,0][i-4]

# Each blade follows a distinct stem and falls under its own weight.
stems=[
[(155,-19,1500),(181,-31,1521),(215,-46,1539),(242,-62,1544),(269,-77,1536),(291,-91,1510)],
[(146,12,1516),(159,21,1557),(185,33,1585),(210,47,1592),(231,61,1579),(248,75,1540)],
[(128,59,1503),(136,87,1524),(151,120,1539),(166,152,1541),(187,181,1529),(203,208,1498)]]
def grasses(m):
    for j,path in enumerate(stems):
        ind=m.tag.index(('trunk',12,4+j))
        base=m.face[ind];a,b,d,e=base
        c=sum(m.p[a] for a in base)*250
        w={'shoulderL':.64,'chest':.36}
        m.ringcut(base)
        controls=np.array([c,*path])
        for k,center in enumerate(controls[1:-1],1):
            def unit(v):return v/np.linalg.norm(v)
            tangent=unit(controls[k+1]-controls[k-1])
            if k==1:
                # Start the flat of the blade parallel to the root.
                span=unit((m.p[b]-m.p[a])+m.p[d]-m.p[e])
            out=unit(np.cross(span,tangent));span=unit(np.cross(tangent,out))
            width=9.25-.6*k
            depth=9.6-.36*k
            A,B,D=[m.point(p,w,[j,k,r,s]) for p,r,s in [
                (center+out*depth*.59+width*span,1,1),
                (center+out*depth*.59-width*span,-1,1),
                (center-out*depth*.99,0,-1)]]
            if k==1:
                m.face[ind]=[a,b,A,B];m.zone[ind]='grass'
                for f in [[b,d,D,A],[d,e,D],[e,a,B,D]]:m.f(f,'grass')
                m.cut(a,B)
            else:
                U,V,W=prior
                for f in [[V,U,A,B],[U,W,D,A],[W,V,B,D]]:m.f(f,'grass')
                m.cut(V,B)
            prior=A,B,D
        E=m.point(path[-1],w,[j,6,0,0])
        for f in [[B,A,E],[A,D,E],[D,B,E]]:m.f(f,'grass')
        m.cut(B,E)
