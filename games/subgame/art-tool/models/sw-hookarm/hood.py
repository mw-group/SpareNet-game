"""Section drawings in mm with positive depth towards the viewer.
The hanging leather and the sweep back under its torn edge are continuous
with the cheek. Its upper fold rolls over the other at the bridge.
"""
import numpy as np
from tailor import join

# The shared collar loop starts a quarter turn earlier on the coat.
throat=(1,3,7,9,11,13,17,19)

# Along the centre of the hood. Also used to register the painted features.
stations=np.array([0,17,35,59,74,89,107,124,135,186,211,235,250])/250

def head(m,base):
    sections=[
        # under the jaw
        [(0,99,1771),(17,96,1773),(31,88,1778),(41,73,1787),(48,49,1795),
         (51,24,1799),(50,0,1800),(46,-19,1800),(36,-37,1799),(21,-47,1797),(0,-50,1797)],
        # chin
        [(0,120,1786),(16,118,1786),(30,109,1788),(43,89,1797),(50,62,1808),
         (55,32,1816),(54,2,1818),(49,-22,1817),(39,-44,1816),(22,-56,1815),(0,-59,1814)],
        [(0,111,1810),(15,110,1810),(30,102,1812),(44,89,1818),(51,65,1827),
         (57,34,1833),(58,3,1836),(53,-26,1836),(41,-51,1836),(23,-63,1835),(0,-68,1835)],
        # compressed lips, alar notch and the tip of the nose
        [(0,116,1823),(15,113,1822),(30,101,1823),(45,87,1830),(53,65,1838),
         (59,34,1843),(60,2,1847),(55,-29,1849),(43,-54,1848),(24,-68,1848),(0,-73,1847)],
        [(0,121,1837),(13,115,1838),(32,102,1838),(47,88,1842),(56,66,1849),
         (61,34,1854),(62,1,1857),(57,-32,1860),(44,-57,1860),(25,-72,1859),(0,-77,1858)],
        [(0,152,1846),(13,129,1847),(33,105,1850),(49,91,1853),(57,69,1859),
         (63,35,1864),(64,0,1868),(59,-35,1871),(46,-60,1871),(26,-76,1871),(0,-80,1870)],
        [(0,134,1865),(12,121,1862),(34,108,1862),(51,95,1862),(59,70,1868),
         (64,36,1875),(65,0,1879),(61,-36,1882),(47,-62,1882),(27,-78,1882),(0,-82,1881)],
        # Ends of the undercut. The intervening lip is cut to shape below.
        [None,None,None,None,(63,78,1876),
         (66,39,1886),(67,0,1892),(62,-36,1894),(48,-63,1894),(27,-79,1894),(0,-83,1893)],
        [(0,122,1928),(20,120,1930),(39,115,1926),(55,104,1924),(64,78,1923),
         (67,40,1926),(67,1,1927),(62,-36,1928),(48,-65,1928),(27,-80,1928),(0,-84,1927)],
        # forehead, temples and occiput
        [(0,115,1954),(19,112,1954),(37,105,1954),(51,92,1953),(61,66,1953),
         (64,37,1954),(63,3,1956),(57,-30,1959),(45,-55,1958),(25,-69,1957),(0,-73,1956)],
        [(0,84,1981),(15,81,1981),(29,73,1981),(41,62,1981),(48,44,1981),
         (51,23,1982),(49,-1,1984),(43,-22,1984),(33,-39,1983),(18,-49,1982),(0,-52,1981)],
        [(0,46,1999),(7,44,1998),(13,39,1998),(17,32,1998),(20,24,1998),
         (21,14,1998),(20,3,1998),(17,-6,1998),(13,-13,1998),(7,-18,1998),(0,-20,1999)]]
    rows=[base]
    for i,section in enumerate(sections):
        row=[]
        for j in range(20):
            p=section[min(j,20-j)]
            if not p:
                row.append(None)
                continue
            x,d,z=p
            wt='head' if i else {'neck':.11,'head':.89}
            row.append(m.pt((x if j<=10 else -x,-d,z),wt))
        rows.append(row)
    # The chin and face keep the original stations. Space out the courses
    # behind the head where the cap is taut, and taper into the crown.
    longer=[(i,14,26) for i in (2,4,6)]+[(8,15,25)]
    trim={0:[(j+5)%20 for j in throat],10:[1,4,16,19],12:list(range(1,20,2))}
    m.cloth('head',398,250,[a[10:]+a[:10] for a in rows],stations,
        lambda i,j: i in (7,8) and 6<=j<14,trim=trim,longer=longer)

    # Each tuple describes the position on the portrait, x, depth and
    # height. The knotted corner pulls one fold diagonally past the nose.
    def profile(v,points):
        return [(m.pt((x,-d,z),'head'),.5+j/20,v/250) for j,x,d,z in points]
    def arc(i):
        return [(rows[i][j],.5+j/20,stations[i]) for j in range(-4,5)]
    lip=[arc(8)[0]]+profile(135,[
        (-3.65,-63,104,1846),(-3.13,-55,118,1854),(-2.75,-47,125,1851),
        (-2.1,-37,131,1864),(-1.72,-30,135,1861),(-1,-17,139,1867),
        (0,0,144,1876),(.82,14,134,1864),(1.02,19,127,1872),
        (1.83,32,133,1851),(2.05,39,126,1864),(2.77,49,119,1853),
        (3.08,57,106,1857),(3.62,62,96,1848)])+[arc(8)[-1]]
    drape=profile(157,[(-3.55,-62,93,1892),(-2.7,-52,114,1883),
        (-1.6,-32,127,1888),(-.6,-13,129,1896),(.64,12,134,1897),
        (1,19,124,1898),(1.63,30,129,1889),(2.66,49,117,1885),
        (3.54,60,91,1893)])
    # Meet the original temple edge without introducing a T-junction.
    join(m,'head',arc(7),lip)
    join(m,'head',lip,drape)
    join(m,'head',drape,arc(9))
    for k in [0,-1]:
        pts=[lip[k],arc(9)[k],drape[k]]
        if k==0:pts.reverse()
        m.poly('head',[p for p,u,v in pts],[(u,v) for p,u,v in pts])
    m.sizes['crown']=(53,52)
    top=m.pt((0,-14,2000),'head')
    def uv(j):
        a=j*np.pi/10
        return (.5+.5*np.sin(a),.5-.5*np.cos(a))
    for j in range(0,20,2):
        m.poly('crown',[row[j],row[(j+2)%20],top],[uv(j),uv(j+2),(.5,.5)])
