# Chin projects from the upper neck, with the same vertex path running to the nape.
tile('jaw',152,46)
prev=throat
for j,(w,front,rear) in enumerate([(46,50,47),(48,76,54),(51,99,60)]):
    row=[]
    for i in range(24):
        a=i*pi/12
        z=[1508,1513,1518][j]-[7,17,24][j]*max(0,cos(a))**3
        x=w*sin(a);y=-(front if cos(a)>0 else rear)*cos(a)
        row.append(vtx(x,y,z,mix('neck','head',.48+.24*j)))
    band(rot(prev,12),rot(row,12),j/3,(j+1)/3)
    prev=row
# horizontal planes of the face. Specified midsagittal profile, eye hollow, cheek and nasal projection
tile('face',375,200)
planes=[
(1490,53,110,63,0,0),(1499,57,114,68,0,0),
(1511,62,112,73,0,0),(1521,65,116,77,0,0),
(1530,67,114,80,0,0),(1540,70,112,84,5,0),
(1547,72,111,86,15,0),(1554,74,109,88,18,0),
(1566,77,107,89,14,2),(1578,78,105,90,10,5),
(1594,79,104,91,6,7),(1605,79,106,92,5,4),
(1616,80,109,91,2,0),(1634,81,107,89,0,0),
(1651,80,103,86,0,0)]
N=36
for j,(h,w,d,r,nose,hollow) in enumerate(planes):
    row=[]
    for i in range(N):
        a=i*2*pi/N
        # central narrow contour cuts through the tip of the nose
        k=min(i,N-i)
        if k<=4:a=math.copysign([0,.103,.228,.426,.638][k],1 if i<=N//2 else -1)
        x=w*sin(a);c=max(0,cos(a))
        y=-d*c**.76 if c>0 else -r*cos(a)
        if c>0:
            y-=nose*math.exp(-(x/11.5)**2)
            y+=hollow*math.exp(-((abs(x)-34)/19)**2)
            y-=max(0,1-abs(h-1572)/29)*5*math.exp(-((abs(x)-46)/18)**2)
            y-=max(0,1-abs(h-1524)/13)*3*math.exp(-(x/24)**2)
        z=h+max(0,1536-h)*.74*(1-c**3)
        if j in [2,3,4]:z+=max(0,1-abs(x-29)/19)*3
        row.append(vtx(x,y,z,'head'))
    if j==0:ringjoin(rot(prev,12),rot(row,18),0,.041)
    else:band(rot(prev,18),rot(row,18),vv,.041+.959*(h-1490)/161)
    prev=row;vv=.041+.959*(h-1490)/161
hairline=row
tile('crown',171,62)
for j,(h,dx,w,cy,d) in enumerate([(1673,-2,86,0,105),(1697,-4,69,-1,86),(1713,-7,45,-9,60),(1719,-9,20,-10,26)]):
    row=[]
    for i in range(24):
        a=i*pi/12
        row.append(vtx(dx+w*sin(a),cy-d*cos(a),h,'head'))
    ringjoin(rot(prev,len(prev)//2),rot(row,12),j/4,(j+1)/4);prev=row
tile('part',31,30);cap(row,vtx(-9,-11,1720,'head'))
# Swept, lenticular sections. Width direction follows each lock, depth across it.
# point = xyz, half width, thickness radius
locks=[
# part to the long side, across the temple
(1,(-.64,.77,0),[(-22,-77,1682,14,11),(1,-92,1695,26,20),(35,-103,1675,31,24),(62,-105,1642,29,20),(84,-92,1609,27,18),(98,-77,1579,23,14),(100,-65,1544,15,11),(91,-64,1514,5,5)]),
(1,(-.83,.54,0),[(-20,-68,1691,10,7),(5,-69,1706,18,11),(39,-71,1699,26,16),(73,-68,1675,29,17),(96,-59,1646,30,19),(108,-35,1610,22,14),(124,-17,1583,14,10),(126,-10,1554,5,4)]),
(1,(0,1,0),[(44,-20,1685,27,17),(71,-25,1660,38,26),(86,-32,1625,43,23),(88,-40,1584,46,23),(92,-51,1545,39,20),(97,-91,1511,28,16),(87,-116,1467,17,12),(64,-128,1422,5,5)]),
(1,(0,1,0),[(64,17,1669,23,12),(84,15,1645,32,22),(94,8,1614,34,24),(100,2,1578,33,24),(103,-8,1540,34,19),(95,-19,1518,23,13),(75,-25,1492,6,5)]),
(1,(.62,.79,0),[(6,30,1695,23,12),(38,52,1684,35,20),(65,61,1655,38,23),(81,56,1615,35,23),(88,49,1576,32,20),(92,39,1537,28,18),(92,28,1523,15,13),(82,18,1495,5,4)]),
# swept bangs and exposed ear side
(-1,(.66,.75,0),[(-9,-79,1684,8,7),(-30,-87,1683,17,13),(-54,-86,1664,24,17),(-72,-69,1647,24,15),(-80,-54,1623,19,12),(-83,-49,1596,11,7),(-74,-56,1572,4,4)]),
(-1,(0,1,0),[(-20,-34,1693,20,12),(-51,-23,1687,35,19),(-74,-15,1670,42,18),(-84,-9,1646,45,16),(-85,2,1627,38,15),(-88,18,1605,28,14),(-90,30,1579,7,5)]),
(-1,(-.65,.76,0),[(-20,24,1692,22,13),(-50,40,1682,31,15),(-67,55,1661,36,20),(-79,62,1634,33,23),(-87,56,1605,32,19),(-84,47,1576,24,14),(-70,30,1538,6,4)]),
(-1,(.9,-.42,0),[(-14,56,1685,20,9),(-40,79,1665,35,12),(-53,89,1632,35,18),(-59,92,1598,36,21),(-62,83,1562,30,18),(-66,67,1527,16,11),(-65,49,1499,5,4)]),
(1,(.84,.54,0),[(1,40,1699,16,10),(18,73,1681,34,19),(34,90,1652,39,22),(39,97,1615,41,19),(41,91,1573,36,19),(43,79,1534,31,18),(52,49,1506,7,5)]),
(1,(.97,.22,0),[(-13,59,1689,16,9),(-12,83,1671,26,16),(-11,98,1645,35,15),(-13,103,1607,31,18),(-18,99,1572,34,18),(-21,88,1542,19,13),(-30,65,1511,6,5)]),
(1,(-.32,.94,0),[(-2,-98,1687,8,5),(6,-110,1674,15,11),(13,-115,1656,14,9),(15,-118,1633,9,7),(12,-116,1612,4,4)])]
def sweep(key,s,vec,path,n,w,h):
    tile(key,w,h)
    last=None
    for j,p in enumerate(path):
        xyz=Vector(p[:3]);e=Vector(path[min(len(path)-1,j+1)][:3])-Vector(path[max(0,j-1)][:3])
        e.normalize()
        b=e.cross(Vector(vec)).normalized();a=b.cross(e).normalized()
        row=[]
        for i in range(n):
            ang=i*pi*2/n
            q=xyz+a*(p[3]*cos(ang))+b*(p[4]*sin(ang))
            if key.startswith('lock'):
                blend=smooth((1625-q.z)/127)
                wt=mix('head','hair'+side(s),blend)
            else:wt='head'
            row.append(vtx(*q,wt))
        t=.07+.86*j/(len(path)-1)
        if last is not None:band(last,row,old,t,range(n) if key=='moon' else ())
        if j in (0,len(path)-1):
            for i in range(1,n-1):
                face((row[0],row[i],row[i+1]),[(k/n,t+(-1 if j==0 else 1)*.068*(max(0,k-1)/(n-2))**1.6) for k in [0,i,i+1]],int(key=='moon'))
        old=t;last=row
for k,(s,vec,path) in enumerate(locks):
    sweep('lock'+str(k),s,vec,path,10,78 if k in (0,1,2,3,4,9) else 61,140 if k<=4 else 95)
sweep('ear',-1,(.26,1,0),[(-71,-17,1600,7,6),(-78,-20,1594,15,11),(-81,-20,1582,18,12),(-82,-19,1568,15,10),(-79,-20,1553,9,8),(-76,-22,1548,5,5)],10,51,52)
sweep('moon',-1,(1,.55,0),[(-91,-30,1585,4,4),(-94,-25,1592,4,4),(-96,-14,1591,5,5),(-97,-9,1581,5,5),(-97,-11,1568,5,5),(-95,-18,1560,5,5),(-92,-27,1559,4,4),(-89,-32,1564,3.5,3.5)],6,26,46)
# strip interior construction guides
live=sorted(set(i for f in F for i in f));idx={old:new for new,old in enumerate(live)}
V=[V[i] for i in live];W=[W[i] for i in live]
F=[tuple(idx[i] for i in f) for f in F]
throat=[idx[i] for i in throat]
